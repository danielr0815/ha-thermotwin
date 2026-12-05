"""Simulation-only routing for ventilation evidence, forecasts and energy reports."""

from copy import deepcopy
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from .anticipation import AnticipationSettings, Opening, VentilationBin, learn_ventilation
from .anticipation_air import AirAssist, AirSettings, _reading
from .anticipation_budget import ventilation_budget
from .energy import energy_report
from .fallback_windows import CLOSE_DEBOUNCE_SECONDS, DEFAULT_GRACE_SECONDS, OPEN_DEBOUNCE_SECONDS
from .observe_store import utc_text

_OUTDOOR = "outdoor"
_MEASUREMENTS = {
    "temperature": ("temperature_c", "°C"),
    "humidity": ("relative_humidity_pct", "%"),
    "co2": ("co2_ppm", "ppm"),
    "pm25": ("pm25_ug_m3", "µg/m³"),
    "voc": ("voc_index", "device_index"),
    "surface_temperature": ("surface_temperature_c", "°C"),
    "presence": ("presence", "bool"),
    "routine": ("routine_known", "bool"),
}
_OUTSIDE_KINDS = {"temperature", "humidity", "pm25", "routine"}
_LIFETIME_S = 1800
_REGIMES = {"closed": "normal", "opening": "unknown", "short": "short_ventilation",
            "long": "long_ventilation", "unknown": "unknown", "recovery": "recovery"}


def _at(value):
    return datetime.fromisoformat(utc_text(value))


def _slot(at, window_s):
    return int(at.timestamp()) // window_s


def _boundary(slot, window_s):
    return datetime.fromtimestamp(slot * window_s, timezone.utc)


@dataclass
class _Pending:
    features: tuple[tuple[str, float], ...]
    covered: bool = True
    openings: dict[str, Opening] = field(default_factory=dict)
    active: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class _Completed:
    slot: int
    features: tuple[tuple[str, float], ...]
    openings: tuple[Opening, ...]
    available_at: datetime


class PlanningAssistance:
    """Listen to virtual plant observations without changing targets or contact state."""

    def __init__(self, time_zone="UTC"):
        ZoneInfo(time_zone)
        self.time_zone = time_zone
        self.air = AirAssist(AirSettings(time_zone=time_zone))
        self.anticipation = AnticipationSettings()
        self.energy_settings = {}
        self.readings = {}
        self.last_assessments = {}
        self.last_observed = None
        self.last_second = None
        self.last_window_modes = {}
        self.current_slot = None
        self.pending = {}
        self.episodes = {}
        self.history = ()
        self._last_duplicate_slot = -1
        self.metrics = {}
        self.metric_start = None
        self.metric_at = None
        self.metric_sample = {}
        self.metric_last_pump = None
        self.metric_pump_s = 0
        self.metric_pump_unknown_s = 0
        self.metric_gap_s = 0
        self._forecast_cache = self._budget_cache = None

    def __deepcopy__(self, memo):
        result = type(self)(self.time_zone)
        memo[id(self)] = result
        for key, value in vars(self).items():
            if key == "history":
                # Completed days contain only immutable records. Each append replaces a tuple.
                result.history = value
            elif key not in {"_forecast_cache", "_budget_cache"}:
                setattr(result, key, deepcopy(value, memo))
        return result

    def configure(self, settings):
        if not isinstance(settings, dict) or set(settings) - {"air", "anticipation", "energy"}:
            raise ValueError("invalid assistance settings")
        old_air = asdict(self.air.settings)
        proposed_air = dict(settings.get("air", {}))
        if set(proposed_air) - {"rules", "cooldown_s", "validity_s", "notification_channel", "quiet_hours"}:
            raise ValueError("invalid air assistance settings")
        rules = proposed_air.pop("rules", {})
        for key, values in rules.items():
            if key not in old_air["rules"]:
                raise ValueError("unknown air assistance channel")
            old_air["rules"][key].update(values)
        air = AirSettings.from_dict(dict(old_air, **proposed_air))
        antenna = AnticipationSettings(**dict(asdict(self.anticipation), **settings.get("anticipation", {})))
        energy = dict(self.energy_settings, **settings.get("energy", {}))
        if set(energy) - {"meter_installation", "comparison", "pump", "estimates"}:
            raise ValueError("invalid energy report settings")
        energy_report({"readings": [], "intervals": []}, **energy)
        if antenna.window_s != self.anticipation.window_s or antenna.learning_enabled != self.anticipation.learning_enabled:
            self.history = ()
            self._last_duplicate_slot = -1
            self.pending.clear()
            self.episodes.clear()
            self.current_slot = None
        self.anticipation = antenna
        self.air.configure(air)
        self.energy_settings = deepcopy(energy)
        self._forecast_cache = self._budget_cache = None

    def event(self, event):
        allowed = {"event_id", "at", "room", "kind", "value", "unit", "origin", "device_id"}
        if (not isinstance(event, dict) or set(event) - allowed or event.get("origin") != "synthetic"
            or not isinstance(event.get("event_id"), str) or not event["event_id"]
            or not isinstance(event.get("room"), str) or not event["room"]):
            raise ValueError("assistance requires a normalized synthetic observation")
        at = _at(event["at"])
        room, kind, value, unit = (event[key] for key in ("room", "kind", "value", "unit"))
        if self.last_observed is not None and at != self.last_observed:
            raise ValueError("assistance event must match the current virtual clock")
        if kind == "resident_response":
            if unit != "response" or not isinstance(value, dict) or set(value) != {"recommendation_id", "response"}:
                raise ValueError("invalid resident response event")
            return self.air.acknowledge(at, room, value["recommendation_id"], value["response"])
        if kind not in _MEASUREMENTS or (room == _OUTDOOR and kind not in _OUTSIDE_KINDS):
            raise ValueError("unknown air quality observation")
        if kind == "routine" and room != _OUTDOOR:
            raise ValueError("routine status is site-wide")
        if self.last_window_modes and room != _OUTDOOR and room not in self.last_window_modes:
            raise ValueError("unknown observation room")
        key, expected = _MEASUREMENTS[kind]
        if unit != expected:
            raise ValueError("incorrect air channel unit")
        if expected == "bool":
            if value is not None and type(value) is not bool:
                raise ValueError("invalid boolean observation")
        else:
            _reading({key: value}, key)
        device = event.get("device_id")
        if kind == "voc" and (not isinstance(device, str) or not device.strip()):
            raise ValueError("VOC index requires a device identifier")
        if kind != "voc" and device is not None:
            raise ValueError("unexpected device-specific index")
        channels = self.readings.setdefault(room, {})
        previous = channels.get(kind)
        retained = previous[1] if previous and previous[1][0] != at else previous[0] if previous else None
        channels[kind] = (retained, (at, value, device))
        # Features at a prediction-bin boundary include measurements captured at that instant.
        # A later measurement cannot backfill a past predictor or change a completed target.
        if (self.current_slot in self.pending and
            at == _boundary(self.current_slot, self.anticipation.window_s)):
            self.pending[self.current_slot].features = self._features(at)[0]
        self._forecast_cache = self._budget_cache = None
        return {"event_id": event["event_id"], "accepted": True}

    def _value(self, at, room, kind):
        previous, current = self.readings.get(room, {}).get(kind, (None, None))
        entry = current if current and current[0] <= at else previous
        return entry if entry and 0 <= (at - entry[0]).total_seconds() <= _LIFETIME_S else None

    def _air_channels(self, sim, room):
        at = sim._now
        result = {}
        for kind, (key, _unit) in _MEASUREMENTS.items():
            if kind not in {"presence", "routine"} and (entry := self._value(at, room, kind)):
                result[key] = entry[1]
                if kind == "voc":
                    result["voc_device_id"] = entry[2]
            if kind in _OUTSIDE_KINDS and kind != "routine" and (entry := self._value(at, _OUTDOOR, kind)):
                result[f"outdoor_{key}"] = entry[1]
        offline = sim._local_control and room in sim._local_control.room_offline
        if "temperature_c" not in result and sim._rooms[room].temperature_sensor is not None and not offline:
            result["temperature_c"] = sim._plant[room].air
        return result

    def _features(self, at):
        values = {}
        for kind in ("co2", "humidity", "presence"):
            samples = [self._value(at, room, kind) for room in self.readings if room != _OUTDOOR]
            samples = [row for row in samples if row is not None and row[1] is not None]
            if samples:
                values[_MEASUREMENTS[kind][0]] = max(row[1] for row in samples)
        slopes = []
        for room, channels in self.readings.items():
            if room == _OUTDOOR:
                continue
            earlier, latest = channels.get("co2", (None, None))
            if earlier and latest and earlier[1] is not None and latest[1] is not None and latest[0] <= at:
                dt = (latest[0] - earlier[0]).total_seconds()
                if 60 <= dt <= _LIFETIME_S and (at - latest[0]).total_seconds() <= _LIFETIME_S:
                    slopes.append((latest[1] - earlier[1]) * 300 / dt)
        if slopes:
            values["co2_rise_ppm"] = max(slopes)
        outside = self._value(at, _OUTDOOR, "temperature")
        if outside and outside[1] is not None:
            values["outdoor_temperature_c"] = outside[1]
        routine = self.readings.get(_OUTDOOR, {}).get("routine", (None, None))[1]
        routine_known = not routine or (routine[0] <= at and routine[1] is True)
        return tuple(sorted(values.items())), routine_known

    @staticmethod
    def _window(sim, room):
        state = sim._windows[room]
        mode = state.mode(sim._seconds)
        opened = state.opened_at if mode in {"short", "long"} else -1
        grace = getattr(state, "grace_s", DEFAULT_GRACE_SECONDS)
        return mode, opened, grace, state.is_open

    def _tracks(self, sim, slot, modes, continuous):
        window = self.anticipation.window_s
        at = sim._now
        if not continuous:
            for pending in self.pending.values():
                pending.covered = False
                pending.active.clear()
            self.episodes.clear()
        if slot != self.current_slot:
            self.pending[slot] = _Pending(self._features(at)[0], covered=at == _boundary(slot, window))
            self.current_slot = slot
        row = self.pending[slot]
        if any(mode == "unknown" for mode, _, _, _ in modes.values()):
            row.covered = False
        for room, (mode, opened_s, _, _) in modes.items():
            active = self.episodes.get(room)
            if mode == "unknown" and active:
                origin, _ = self.episodes.pop(room)
                affected = self.pending[origin]
                affected.covered = False
                affected.active.discard(room)
            elif opened_s >= 0 and not active:
                seconds = sim._seconds - opened_s
                opened_at = at - timedelta(seconds=seconds)
                origin = _slot(opened_at, window)
                if origin in self.pending and self.pending[origin].covered and room not in self.pending[origin].openings:
                    self.episodes[room] = origin, opened_s
                    self.pending[origin].active.add(room)
            elif active and mode in {"closed", "recovery"}:
                origin, started = self.episodes.pop(room)
                state = sim._windows[room]
                closed = getattr(state, "closed_at", state.changed_at if hasattr(state, "changed_at") else -1)
                duration = closed - started
                pending = self.pending[origin]
                pending.active.discard(room)
                offset = int((at - timedelta(seconds=sim._seconds - started) - _boundary(origin, window)).total_seconds())
                if 1 <= duration <= 86400 and 0 <= offset < window:
                    pending.openings[room] = Opening(room, duration, offset)
                else:
                    pending.covered = False

        # Give a raw start just before a boundary time to pass the real contact debounce.
        ready_through = _slot(at - timedelta(seconds=OPEN_DEBOUNCE_SECONDS), window) - 1
        for origin, pending in list(self.pending.items()):
            if origin > ready_through:
                continue
            if (at - _boundary(origin, window)).total_seconds() > 86400 + window + CLOSE_DEBOUNCE_SECONDS:
                for room in pending.active:
                    self.episodes.pop(room, None)
                pending.covered = False
                pending.active.clear()
            if not pending.active:
                del self.pending[origin]
                if pending.covered:
                    self._append(_Completed(origin, pending.features, tuple(
                        sorted(pending.openings.values(), key=lambda item: item.room)), at))

    def _append(self, record):
        day = record.slot * self.anticipation.window_s // 86400
        last_day = self.history[-1][0] if self.history else None
        if record.slot <= self._last_duplicate_slot:
            # A correction to an earlier wall-clock date must not duplicate ready labels.
            if any(row.slot == record.slot for _, rows in self.history for row in rows):
                return
        self._last_duplicate_slot = max(self._last_duplicate_slot, record.slot)
        if last_day == day:
            self.history = (*self.history[:-1], (day, (*self.history[-1][1], record)))
        else:
            self.history = (*self.history, (day, (record,)))
        earliest_day = max(day, last_day if last_day is not None else day) - self.anticipation.history_days
        self.history = tuple((known_day, rows) for known_day, rows in self.history if known_day >= earliest_day)
        self._forecast_cache = self._budget_cache = None

    def _account(self, sim, modes):
        now = sim._now
        if self.metric_start is None:
            self.metric_start = now
        if self.metric_at is not None:
            elapsed = (now - self.metric_at).total_seconds()
            if elapsed > 120:
                self.metric_gap_s += elapsed
            elif elapsed > 0:
                for room, (regime, low, high, value) in self.metric_sample.items():
                    totals = self.metrics.setdefault(room, {}).setdefault(regime, [0.0, 0.0, 0])
                    if value is None:
                        totals[2] += elapsed
                        continue
                    totals[0] += max(0, low - value) * elapsed / 3600
                    totals[1] += max(0, value - high) * elapsed / 3600
        self.metric_sample = {}
        for room, target in sim._targets().items():
            offline = sim._local_control and room in sim._local_control.room_offline
            observed = sim._rooms[room].temperature_sensor is not None and not offline
            self.metric_sample[room] = (_REGIMES[modes[room][0]], target.minimum, target.maximum,
                                        sim._plant[room].air if observed else None)
        self.metric_at = now

    @staticmethod
    def _pump_state(sim):
        control = sim._local_control
        if control is None:
            return bool(sim._actuators.pump_on)
        if control.sequence.profile.mode == "EXTERNAL_DUTY":
            return None
        state = control.sequence._pump.electrical_state
        return bool(state) if state in {0, 100} else None

    def observe(self, sim, *, refresh_air=False):
        at = sim._now
        prior_modes = self.last_window_modes
        modes = {room: self._window(sim, room) for room in sim._windows}
        new_clock = at != self.last_observed
        elapsed = (at - self.last_observed).total_seconds() if self.last_observed else None
        continuous = elapsed == 1 and self.last_second + 1 == sim._seconds and modes.keys() == prior_modes.keys()
        if continuous:
            if self.metric_last_pump is None:
                self.metric_pump_unknown_s += 1
            elif self.metric_last_pump:
                self.metric_pump_s += 1
        elif elapsed is not None and elapsed > 0:
            self.metric_pump_unknown_s += elapsed
        # A same-second command changes the state used for the next elapsed second.
        self.metric_last_pump = self._pump_state(sim)
        if not new_clock and modes == prior_modes and not refresh_air:
            return
        if elapsed is not None and elapsed != 1 and new_clock:
            # Information before an episode/time discontinuity cannot justify new active work.
            self._forecast_cache = self._budget_cache = None
            self.air.rooms.clear()
            self.last_assessments = {}
            self.pending.clear()
            self.episodes.clear()
            self.current_slot = None
            if elapsed < 0:
                self.history = ()
                self._last_duplicate_slot = -1
                self.readings.clear()
                self.metric_at = self.metric_start = None
                self.metrics = {}
                self.metric_sample = {}
                self.metric_pump_s = self.metric_pump_unknown_s = self.metric_gap_s = 0
        slot = _slot(at, self.anticipation.window_s)
        if self.anticipation.learning_enabled:
            self._tracks(sim, slot, modes, continuous or not new_clock)
        threshold_reached = any(started >= 0 and started + grace == sim._seconds
                                for _, started, grace, _ in modes.values())
        if refresh_air or sim._seconds % 30 == 0 or modes != prior_modes or threshold_reached:
            for room, (mode, started, grace, _) in modes.items():
                episode = f"{room}:{started}" if started >= 0 else None
                short_until = at + timedelta(seconds=started + grace - sim._seconds) if started >= 0 else None
                self.last_assessments[room] = self.air.update(at, room, self._air_channels(sim, room),
                                                              window_mode=mode, window_episode=episode,
                                                              short_until=short_until)
            self.last_assessments = {room: self.last_assessments[room] for room in modes}
        if new_clock and (sim._seconds % 60 == 0 or modes != prior_modes or self.metric_at is None):
            self._account(sim, modes)
        self.last_observed, self.last_second, self.last_window_modes = at, sim._seconds, modes

    def _get_forecast(self, sim):
        at, window = sim._now, self.anticipation.window_s
        features, routine = self._features(at)
        slot = _slot(at, window)
        pending = self.pending.get(slot)
        features = pending.features if pending is not None else features
        # A confirmed event already observed in this bin cannot justify a second anticipation.
        if pending is not None and (pending.openings or pending.active or not pending.covered):
            routine = False
        key = slot, features, routine
        cache = self._forecast_cache
        if cache is None or key != cache[0]:
            bins = (VentilationBin(_boundary(row.slot, window), row.openings, dict(row.features),
                                   available_at=row.available_at) for _, rows in self.history for row in rows)
            forecast = learn_ventilation(bins, at, dict(features), self.anticipation,
                                         time_zone=self.time_zone, routine_known=routine, window_start=_boundary(slot, window))
            cache = self._forecast_cache = key, forecast
        return replace(cache[1], at=at)

    def _loss(self, sim, forecast):
        lab = sim._model_lab
        estimate = lab.observer.estimate if lab is not None else None
        if estimate is None or estimate.state is None:
            return None
        active_window = any(self._window(sim, room)[0] in {"opening", "short", "long", "unknown"}
                            for room in sim._windows)
        registry = lab.learning.registry if lab.learning else None
        qualified = (registry is not None and not registry.fallback_required and registry.active_id != registry.base_id
                     and not lab.trial.current)
        if self.last_observed != sim._now or sim._seconds - lab.last_sample > 60:
            qualified = False
        key = forecast.at, active_window, lab.model.version, qualified, forecast
        cache = self._budget_cache
        if cache is None or key != cache[0]:
            _, disturbances = lab.inputs(sim)
            outside = self._value(sim._now, _OUTDOOR, "temperature")
            if outside is not None:
                disturbances = replace(disturbances, outdoor_c=outside[1])
            budget = ventilation_budget(forecast, self.anticipation, lab.model, estimate.state, disturbances,
                                        short_active=active_window, model_qualified=qualified)
            cache = self._budget_cache = key, budget
        return cache[1]

    def forecast_for_planner(self, sim):
        if not self.anticipation.active_enabled or not self.anticipation.learning_enabled:
            return None
        forecast = self._get_forecast(sim)
        if not forecast.active:
            return None
        budget = self._loss(sim, forecast)
        return budget if budget and budget.budget > 0 else None

    def report(self, sim, meters=None):
        forecast = self._get_forecast(sim)
        budget = self._loss(sim, forecast)
        meter_data = {"readings": [], "intervals": []} if meters is None else meters
        period = (self.metric_start, sim._now) if self.metric_start and self.metric_start < sim._now else None
        metrics = {
            "comfort_degree_hours": {room: {mode: data[0] for mode, data in values.items()}
                                    for room, values in self.metrics.items()},
            "overheating_degree_hours": {room: {mode: data[1] for mode, data in values.items()}
                                         for room, values in self.metrics.items()},
            "data_gaps": [{"room": room, "regime": mode, "seconds": data[2]}
                          for room, values in self.metrics.items() for mode, data in values.items() if data[2]],
            "forecast_quality": forecast.metrics,
        }
        if self.metric_gap_s:
            metrics["data_gaps"].append({"channel": "virtual_clock", "seconds": self.metric_gap_s})
        if self.metric_pump_unknown_s:
            metrics["data_gaps"].append({"channel": "pump_feedback", "seconds": self.metric_pump_unknown_s})
        settings = deepcopy(self.energy_settings)
        if "pump" not in settings and period and not self.metric_pump_unknown_s and not self.metric_gap_s:
            settings["pump"] = {"runtime_s": self.metric_pump_s, "runtime_source": "virtual_pump_state",
                                "origin": "synthetic"}
        elif settings.get("pump") and "energy_kwh" not in settings["pump"]:
            if self.metric_pump_unknown_s or self.metric_gap_s:
                estimate = {key: value for key, value in settings.pop("pump").items()
                            if key in {"power_w", "power_source", "power_uncertainty_w"}}
                if "power_w" in estimate:
                    settings["pump"] = estimate
            else:
                settings["pump"] = dict(settings["pump"], runtime_s=self.metric_pump_s,
                                        runtime_source="virtual_pump_state", origin="synthetic")
        return {
            "air": deepcopy(self.last_assessments),
            "recommendations": deepcopy(self.air.log),
            "ventilation_forecast": forecast.to_dict(),
            "ventilation_budget": budget.to_dict() if budget else None,
            "energy": energy_report(meter_data, period=period, metrics=metrics, **settings),
            "settings": {"air": asdict(self.air.settings), "anticipation": asdict(self.anticipation),
                         "energy": deepcopy(self.energy_settings)},
        }

    def export(self):
        return {
            "schema_version": 1, "time_zone": self.time_zone, "air": deepcopy(self.air.snapshot()),
            "anticipation": asdict(self.anticipation), "energy_settings": deepcopy(self.energy_settings),
            "readings": {room: {kind: [[utc_text(t), value, device] if entry else None
                                       for entry in pair for t, value, device in [entry or (None, None, None)]]
                                for kind, pair in rows.items()} for room, rows in self.readings.items()},
            "last_assessments": deepcopy(self.last_assessments),
            "last_observed": utc_text(self.last_observed) if self.last_observed else None,
            "last_second": self.last_second, "last_window_modes": dict(self.last_window_modes),
            "current_slot": self.current_slot, "episodes": dict(self.episodes),
            "pending": [{"slot": slot, "features": row.features, "covered": row.covered,
                         "openings": [asdict(item) for item in row.openings.values()], "active": sorted(row.active)}
                        for slot, row in self.pending.items()],
            "history": [[day, [{"slot": row.slot, "features": row.features,
                                "openings": [asdict(item) for item in row.openings],
                                "available_at": utc_text(row.available_at)} for row in rows]]
                        for day, rows in self.history],
            "metrics": deepcopy(self.metrics),
            "metric_start": utc_text(self.metric_start) if self.metric_start else None,
            "metric_at": utc_text(self.metric_at) if self.metric_at else None,
            "metric_sample": dict(self.metric_sample), "metric_last_pump": self.metric_last_pump,
            "metric_pump_s": self.metric_pump_s, "metric_pump_unknown_s": self.metric_pump_unknown_s,
            "metric_gap_s": self.metric_gap_s,
        }

    @classmethod
    def restore(cls, data):
        if data.get("schema_version") != 1:
            raise ValueError("invalid assistance checkpoint version")
        result = cls(data["time_zone"])
        result.configure({"anticipation": data["anticipation"], "energy": data["energy_settings"]})
        result.air = AirAssist.restore(deepcopy(data["air"]))
        for key in ("last_observed", "metric_start", "metric_at"):
            setattr(result, key, _at(data[key]) if data[key] else None)
        for key in ("last_second", "current_slot", "metrics", "metric_pump_s", "metric_pump_unknown_s",
                    "metric_gap_s", "last_assessments"):
            setattr(result, key, deepcopy(data[key]))
        result.last_window_modes = {room: tuple(value) for room, value in data["last_window_modes"].items()}
        result.episodes = {room: tuple(value) for room, value in data["episodes"].items()}
        result.readings = {room: {kind: tuple((_at(entry[0]), entry[1], entry[2]) if entry else None for entry in pair)
                                  for kind, pair in rows.items()} for room, rows in data["readings"].items()}
        result.pending = {
            row["slot"]: _Pending(tuple(map(tuple, row["features"])), row["covered"],
                                  {item["room"]: Opening(**item) for item in row["openings"]}, set(row["active"]))
            for row in data["pending"]
        }
        result.history = tuple(
            (day, tuple(_Completed(row["slot"], tuple(map(tuple, row["features"])),
                                   tuple(Opening(**item) for item in row["openings"]), _at(row["available_at"]))
                        for row in rows)) for day, rows in data["history"]
        )
        result._last_duplicate_slot = max((row.slot for _, rows in result.history for row in rows), default=-1)
        result.metric_sample = {room: tuple(value) for room, value in data.get("metric_sample", {}).items()}
        result.metric_last_pump = data.get("metric_last_pump")
        return result
