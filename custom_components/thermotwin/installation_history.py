"""Causal, read-only survey of the Recorder history for a pinned room profile."""
from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
from math import isfinite

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE, session_scope

from . import room_forecast, room_thermal
from .observe_quality import _Span, _normalize, _seconds, measurement_warning_seconds, utc
from .room_air_wind import WIND
from .observe_store import signal_id_for_entity
from .recorder_history import RecorderHistory
from .recorder_merge import _raw_samples
from .room_gaps import FLOW_SETTLE, command_value
from .room_ventilation import MAX_REPORT_GAP

HOUR = timedelta(hours=1)


class SurveyChanged(RuntimeError):
    """A completed Recorder query no longer belongs to the selected scope."""


@dataclass(frozen=True)
class _Target:
    alias: str
    signal_id: str
    entity_id: str
    registry_id: str
    identity_start: datetime
    config_version: int
    kind: str
    value_type: str
    dimensionless: bool
    age: float | None
    identity_end: datetime | None = None

    @property
    def step(self):
        return self.kind in room_forecast.STEP_KINDS

    @property
    def mapping(self):
        return dict(kind=self.kind, value_type=self.value_type, dimensionless=self.dimensionless)


@dataclass(frozen=True)
class _Scope:
    recorder_id: int
    targets: tuple
    excluded: tuple
    proxies: tuple = ()

    def identity(self):
        """Return the restart-stable part of this scope in JSON-native form."""
        return {
            "targets": [{k: v for k, v in asdict(t).items() if k != "identity_end"}
                        | {"identity_start": t.identity_start.isoformat()}
                        | ({"identity_end": t.identity_end.isoformat()} if t.identity_end else {})
                        for t in self.targets],
            "excluded": [list(item) for item in self.excluded],
        }


def _hour(value):
    point = utc(value)
    if point.minute or point.second or point.microsecond:
        raise ValueError("Expected a complete UTC hour boundary")
    return point


def _age(binding):
    if binding["kind"] in {"presence_contact", "presence_state"}:
        return _seconds(binding.get("max_age_seconds")) or None
    if binding["kind"] in room_forecast.STEP_KINDS:
        return None
    if maximum := _seconds(binding.get("max_age_seconds")):
        return maximum
    if binding["kind"] == "co2":
        return MAX_REPORT_GAP.total_seconds()
    # Do not infer the age of an early sample from later rows in this block.
    return measurement_warning_seconds(_seconds(binding.get("expected_interval_seconds")), persistent=False)


class InstallationHistory:
    """Use HA's Recorder executor and reject results crossing an identity change."""

    def __init__(self, observer):
        self._history = RecorderHistory(observer.hass, observer.entry_id)

    def _target(self, recorder, alias, kind, binding):
        if not binding or binding["kind"] != kind:
            return None
        target = (self._history._target(recorder, binding, wind=True) if kind == "weather_forecast"
                  else self._history._target(recorder, binding))
        if target is None or target.signal_id != signal_id_for_entity(
            "ha-local", target.entity_id, target.registry_id
        ):
            return None
        if alias != target.entity_id and not any(a["entity_id"] == alias for a in binding.get("aliases", ())):
            return None
        lower = target.identity_start
        # The first binding has no lower bound unless explicitly supplied.
        # Never backdate a later role or an unverified legacy migration.
        if effective := binding.get("effective_from"):
            lower = max(lower, utc(effective))
        elif target.config_version != 1:
            return None
        value_type = binding.get("value_type", "binary" if kind in room_forecast.STEP_KINDS else "continuous")
        if value_type != "continuous" and (value_type != "binary" or kind not in room_forecast.STEP_KINDS | {"presence_contact"}):
            return None
        return _Target(
            alias, target.signal_id, target.entity_id, target.registry_id, lower, target.config_version,
            kind, value_type, binding.get("dimensionless") is True, _age(binding),
        )

    def scope(self, profile, bindings, cutoff, *, airing=False):
        """Freeze V2 inputs. Only the separate airing survey includes presence."""
        _hour(cutoff)
        recorder = self._history.hass.data.get(DATA_INSTANCE)
        if not self._history._ready(recorder):
            raise RuntimeError("Recorder is unavailable")
        if profile.get("schema_version") != 2:
            raise ValueError("Installation history requires a V2 profile")
        expected = room_forecast.required_entities(dict(profile, legacy=None, shadow_joint={}))
        expected = {e: k for e, k in expected.items() if k != "humidity"}
        if airing:
            expected = {e:k for e,k in room_forecast.required_entities(dict(profile, legacy=None)).items()
                        if k in {"window_contact", "co2", "humidity", "room_temperature", "outdoor_temperature",
                                 "presence_contact", "presence_state"}}
        pinned = profile["signal_ids"]
        identities = Counter(pinned.values())
        active = defaultdict(list)
        for binding in bindings:
            active[binding["signal_id"]].append(binding)
        selected, excluded = [], []
        for alias, kind in sorted(expected.items()):
            signal = pinned.get(alias)
            candidates = active.get(signal, ())
            binding = candidates[0] if len(candidates) == 1 and identities[signal] == 1 else None
            if target := self._target(recorder, alias, kind, binding):
                rule = profile.get("history_rules", {}).get("windows", {}).get(alias)
                if rule:
                    # Pairing, testing and mounting can be weeks apart.
                    target = replace(target, identity_start=max(target.identity_start, utc(rule["until"])))
                selected.append(target)
            else:
                excluded.append((alias, kind, signal))
        archive = profile.get("history_rules", {}).get("outdoor")
        if archive and not airing:
            entity = archive["entity_id"]
            # A retired outdoor binding may remain in the journal. Only an
            # unreferenced historical mapping is compatible with this role.
            remnants = [b for bs in active.values() for b in bs if b.get("entity_id") == entity]
            compatible = len(remnants) <= 1 and all(
                b["kind"] == "outdoor_temperature" and b.get("source") == "ha-local"
                and b.get("origin") == "observed" and b["signal_id"] not in identities
                for b in remnants
            )
            # A renamed live signal may already own the historical interval.
            overlap = any(
                alias["entity_id"] == entity
                and (not alias.get("until") or utc(alias["until"]) > utc(archive["start"]))
                and (not alias.get("from") or utc(alias["from"]) < utc(archive["until"]))
                for bs in active.values() for b in bs for alias in b.get("aliases", ())
            )
            if (er.async_get(self._history.hass).async_get(entity) is None
                    and self._history.hass.states.get(entity) is None
                    and compatible and not overlap
                    and (recorder.entity_filter is None or recorder.entity_filter(entity))
                    and all(t.entity_id != entity for t in selected)):
                selected.append(_Target(entity, "history:" + entity, entity, "", utc(archive["start"]),
                                        1, "outdoor_temperature", "continuous", False,
                                        archive["max_age_seconds"], utc(archive["until"])))
            else:
                excluded.append((entity, "outdoor_temperature", None))
        if airing:
            weather = [b for values in active.values() for b in values
                       if b["kind"] == "weather_forecast" and b.get("enabled") and b.get("live")]
            if len(weather) == 1:
                b = weather[0]
                if target := self._target(recorder, b["entity_id"], "weather_forecast", b):
                    selected.append(replace(target, alias=WIND, age=_seconds(b.get("max_age_seconds")) or 3600))
        proxies = window_limits(profile, selected) if airing else {}
        return _Scope(id(recorder), tuple(selected), tuple(excluded), tuple(proxies.items()))

    async def _query(self, profile, bindings, start, end):
        scope = self.scope(profile, bindings, end)
        recorder = self._history.hass.data[DATA_INSTANCE]
        result = await recorder.async_add_executor_job(_read, recorder, scope, deepcopy(profile), start, end)
        if not self._history._current(recorder) or self.scope(profile, bindings, end) != scope:
            raise SurveyChanged("Recorder scope changed during survey")
        return result

    async def async_inventory(self, profile, bindings, cutoff):
        """Return inclusive raw edges and exclusive ends for completed statistics."""
        return await self._query(profile, bindings, None, _hour(cutoff))

    async def async_block(self, profile, bindings, start, end):
        """Return one row per UTC hour, including intervals with no usable evidence."""
        start, end = _hour(start), _hour(end)
        if not start < end <= start + timedelta(days=7):
            raise ValueError("Expected a non-empty history block of at most seven days")
        return await self._query(profile, bindings, start, end)


def window_limits(profile, targets):
    """Never extrapolate the proxy beyond the confirmed mounting boundary."""
    starts = {t.alias: t.identity_start for t in targets if t.kind == "window_contact"}
    return {key: (rule["source"], utc(rule["until"]))
            for key, rule in profile.get("history_rules", {}).get("windows", {}).items()
            if key in starts and rule["source"] in starts}


def _read(recorder, scope, profile, start, end):
    from . import installation_history_db as db

    with session_scope(session=recorder.get_session(), read_only=True) as session:
        if start is None:
            result = db.inventory(session, scope.targets, end)
            for alias, kind, signal in scope.excluded:
                result["signals"][alias] = dict(
                    kind=kind, signal_id=signal, entity_id=alias, status="ineligible", identity_start=None,
                    raw_start=None, raw_end=None, statistics_start=None, statistics_end=None,
                )
            return result
        hours = {}
        stamp = start
        while stamp < end:
            hours[stamp] = dict(start=stamp.isoformat(), values={}, sources={})
            stamp += HOUR
        raw, means = db.sources(session, scope.targets, end)
        runs = db.runs(session, start - FLOW_SETTLE, end) if raw else []
        commands = defaultdict(dict)
        pipe_spans = {} if profile.get("_passive_path_power") else None
        # A separate passive candidate can use Recorder's hourly means.
        # It never fills gaps in the raw path or supplies a step transition.
        statistical = ({t: dict(start=row["start"], values={}, sources={}) for t, row in hours.items()}
                       if pipe_spans is not None or profile.get("history_rules") else {})
        rules = profile.get("history_rules", {})
        for target in scope.targets:
            stop = min(end, target.identity_end) if target.identity_end else end
            if stop <= start or target.identity_start >= stop:
                continue
            entity = target.entity_id
            rows = (db.events(session, raw[entity], target.identity_start, start - FLOW_SETTLE, stop,
                              measured=bool(statistical)) if entity in raw else ())
            series = None
            if pipe_spans is not None and target.kind in (
                    "supply_temperature", "return_temperature", "pump_command", "valve_command"):
                series = pipe_spans.setdefault(target.alias, [])
            hold = rules.get("hold_seconds", {}).get(target.alias)
            first = _integrate(target, rows, runs, hours, commands, start, stop, series, hold)
            if entity in means:
                # A mean is a coarser, separate source for hours before raw
                # history. Never cover a known outage, stale carry or ambiguity.
                lower = max(start, target.identity_start)
                limit = stop if statistical else min(stop, first)
                for at, value, unit in db.means(session, means[entity], lower, limit):
                    sample = _normalize(dict(event_at=at, value=value, unit=unit), target.mapping)
                    if (value := _value(sample, target)) is not None:
                        if statistical and not target.step:
                            statistical[at]["values"][target.alias] = value
                            statistical[at]["sources"][target.alias] = "statistics"
                        if at + HOUR <= first:
                            hours[at]["values"][target.alias] = value
                            hours[at]["sources"][target.alias] = "statistics"

    steps = {t.alias for t in scope.targets if t.step}
    windows = window_limits(profile, scope.targets)
    for at, hour in hours.items():
        # Copy the actual span sequence, not a rounded hourly fraction. Never
        # fill the commissioning hour, later gaps, or a gap in the donor.
        for key, (source, until) in windows.items():
            if (at + HOUR <= until and key not in hour["values"]
                    and hour["sources"].get(source) == "raw"):
                hour["values"][key] = hour["values"][source]
                hour["sources"][key] = "proxy"
                commands[at][key] = commands[at][source]
        _project(profile, hour, commands[at], at)
        if statistical:
            separate = statistical[at]
            for alias in steps.intersection(hour["values"]):
                separate["values"][alias] = hour["values"][alias]
                separate["sources"][alias] = hour["sources"][alias]
            # A retired outdoor source may have raw events but no long-term
            # statistics. Its integrated hourly mean is an input, never a label.
            archive = rules.get("outdoor", {}).get("entity_id")
            if archive and archive not in separate["values"] and hour["sources"].get(archive) == "raw":
                separate["values"][archive] = hour["values"][archive]
                separate["sources"][archive] = "raw"
            _project(profile, separate, commands[at], at)
            if rules and pipe_spans is None:
                hour["comparison"] = {k: separate[k] for k in ("zones", "duties")}
    signals = {}
    for key in [*(target.alias for target in scope.targets), *(key for key, _, _ in scope.excluded)]:
        counts = Counter(hour["sources"].get(key) for hour in hours.values())
        signals[key] = dict(raw_hours=counts["raw"], statistics_hours=counts["statistics"], missing_hours=counts[None])
        for origin in ("held", "proxy"):
            if counts[origin]:
                signals[key][origin + "_hours"] = counts[origin]
        if key == rules.get("outdoor", {}).get("entity_id"):
            signals[key]["archive_hours"] = sum(row.get("archive_used", False) for row in hours.values())
    result = dict(hours=list(hours.values()), signals=signals)
    if statistical:
        result["hours_statistics"] = list(statistical.values())
    if pipe_spans:
        from .room_pipe_history import extract
        result["pipe_events"] = extract(profile, pipe_spans)
    return result


def _value(sample, target):
    value = sample.value
    if value is None:
        return None
    if target.step:
        value = value if sample.unit == "1" else command_value(sample)
        if value is None or not 0 <= value <= 1 or target.kind == "window_contact" and value not in (0, 1):
            return None
    elif target.kind == "power":
        if sample.unit == "kW":
            value *= 1000
        elif sample.unit != "W":
            return None
        if abs(value) > 1_000_000:
            return None
    return value


def _integrate(target, rows, runs, hours, commands, start, end, series=None, hold=None):
    """Stream weighted values and retain steps only for joint duty and contacts."""
    held = set()
    age = max(target.age, hold) if target.age and hold else target.age
    totals = defaultdict(float)
    covered = defaultdict(timedelta)
    samples = iter(_raw_samples(rows, target.mapping))
    sample = next(samples, None)
    first = sample.at if sample else end
    run = 0
    while sample is not None:
        following = next(samples, None)
        while run < len(runs) and sample.at >= runs[run][1]:
            run += 1
        value = _value(sample, target)
        if run < len(runs) and runs[run][0] <= sample.at and value is not None:
            right = min(runs[run][1], following.at if following else end)
            if age is not None and (right - sample.at).total_seconds() > age:
                right = sample.at + timedelta(seconds=age)
            if series is not None and sample.at < right:
                series.append((sample.at, right, value))
            left = max(sample.at, start - FLOW_SETTLE if target.step else start)
            while left < right:
                at = max(start, left.replace(minute=0, second=0, microsecond=0))
                finish = min(right, at + HOUR)
                if target.step:
                    span = _Span(left, finish, value, None, "recorder_raw", "observed")
                    commands[at].setdefault(target.alias, []).append(span)
                    if finish > at + HOUR - FLOW_SETTLE and at + HOUR < end:
                        commands[at + HOUR].setdefault(target.alias, []).append(span)
                if finish > at:
                    if hold and target.age and (finish - sample.at).total_seconds() > target.age:
                        held.add(at)
                    duration = finish - max(left, at)
                    totals[at] += value * (duration / HOUR)
                    covered[at] += duration
                left = finish
        sample = following

    for at, duration in covered.items():
        if duration == HOUR and isfinite(totals[at]):
            hours[at]["values"][target.alias] = totals[at]
            hours[at]["sources"][target.alias] = "held" if at in held else "raw"
    return first


def _project(profile, hour, spans, at):
    """Keep unknown commands out of all heat paths, including crossing pipes."""
    values = hour["values"]
    pump = profile["pump"]
    circuits = profile["circuits"]
    pairs = {}
    for valve in {c["valve"] for c in circuits.values()}:
        if pump in values and valve in values:
            duty, settled = room_forecast._joint(spans, pump, valve, at)
            pairs[valve] = (min(1.0, duty), settled)
    if profile.get("starter"):
        hour["duties"] = {key: pairs.get(path["valve"], (None,))[0] for key, path in circuits.items()}
        hour["zones"] = {}
        return
    returns = {key: values.get(path["return_sensor"]) for key, path in circuits.items()}
    heat = room_thermal.heat_inputs(circuits, pairs, values.get(profile["supply"]), returns)
    if profile.get("_passive_path_power"):
        hour["path_w"] = {key: value[0] for key, value in heat.items()}
    hour["duties"] = {key: heat[key][2] if key in heat else None for key in circuits}
    outside = values.get(profile["outdoor"], values.get(profile["fallback_outdoor"]))
    archive = profile.get("history_rules", {}).get("outdoor")
    if outside is None and archive and archive["entity_id"] in values:
        outside = values[archive["entity_id"]]
        hour["archive_used"] = True
    power = {key: sum(values[k] for k in sources) for key, sources in profile["power"].items()
             if all(k in values for k in sources)}
    zones = hour["zones"] = {}
    for key, zone in profile["zones"].items():
        windows = zone["windows"]
        known = all(k in values for k in windows)
        if not zone["paths"].keys() <= heat.keys():
            zones[key] = None
            continue
        zones[key] = room_thermal.frame(
            zone, heat, indoor=values.get(zone["indoor"]), outdoor=outside,
            neighbor=values.get(zone["neighbor"]), hall=values.get(profile["hall"]),
            opened=room_forecast._windows(spans, windows, at) if known else None,
            end_open=max(room_forecast._window_at(spans, w, at + HOUR) for w in windows) if known else None,
            others=sum(min(1, 4 * values[k]) for k in profile["contacts"] if k not in windows and k in values
                       and hour.get("sources", {}).get(k) != "proxy"),
            power=power, ppm=values.get(zone["co2"]),
        )
        if zones[key] and hour.get("sources", {}).get(zone["indoor"]) == "held":
            zones[key]["indoor_held"] = True
