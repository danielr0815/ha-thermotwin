"""Compact, exportable OBSERVE diagnostics for Home Assistant's state machine."""

from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from statistics import median

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, MAX_LENGTH_STATE_STATE
from homeassistant.core import State, callback

from .observe_quality import PRESENCE_KINDS, _normalize, _type, measurement_warning_seconds, utc_text
from .room_forecast import STEP_KINDS, _contact
from .room_gaps import command_value
from .room_ventilation import MAX_REPORT_GAP

SHADOW_DIAGNOSTIC_INTERVAL = timedelta(minutes=5)
_MAX_BLOCKERS = 16
_RECENT_INTERVALS = 32
_PRIORITY = {
    "window_open": 0,
    "missing_binding": 1,
    "foreign_valve": 2,
    "heating_active": 3,
    "invalid_unit": 4,
    "blocked_quality": 5,
    "missing_frame": 6,
    "history_gap": 7,
}


@dataclass(frozen=True)
class DiagnosticRow:
    name: str
    value: str | datetime | None
    attributes: dict
    timestamp: bool = False


class ShadowDiagnostics:
    """Publish changed state snapshots and remember real reports between calculations."""

    def __init__(self):
        self.rows: dict[str, DiagnosticRow] = {}
        self._listeners: list[Callable[[], None]] = []
        self._measurements: dict[str, datetime] = {}
        self._previous_live: dict[str, datetime] = {}
        self._intervals = defaultdict(lambda: deque(maxlen=_RECENT_INTERVALS))

    @callback
    def async_add_listener(self, listener):
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def async_publish(self, rows):
        if rows != self.rows:
            self.rows = rows
            for listener in tuple(self._listeners):
                listener()

    def remember(self, signal_id, reported_at, *, boundary=False):
        previous = self._measurements.get(signal_id)
        if previous is None or reported_at > previous:
            self._measurements[signal_id] = reported_at
        if not boundary:
            previous_live = self._previous_live.get(signal_id)
            if previous_live is None or reported_at > previous_live:
                self._previous_live[signal_id] = reported_at
                if previous_live is not None:
                    self._intervals[signal_id].append((reported_at - previous_live).total_seconds())

    def observe_state(self, binding, state, reported_at, now, *, boundary):
        signal = binding["signal_id"]
        if _valid_measurement(binding, state, now):
            self.remember(signal, reported_at or state.last_reported, boundary=boundary)
        elif not boundary:
            self._previous_live.pop(signal, None)

    def forget(self, signal_id):
        self._measurements.pop(signal_id, None)
        self._previous_live.pop(signal_id, None)
        self._intervals.pop(signal_id, None)

    def signal_rows(self, bindings, states, now):
        rows = {}
        for binding in bindings:
            # Detector report timestamps could reveal movement outside the admin report.
            if binding["kind"] in PRESENCE_KINDS:
                continue
            signal = binding["signal_id"]
            entity, kind = binding["entity_id"], binding["kind"]
            state = states.get(entity)
            reported = self._measurements.get(signal)
            max_age = _measurement_deadline(binding, self._intervals.get(signal))
            expires = None
            if reported is not None and max_age is not None:
                try:
                    expires = reported + timedelta(seconds=max_age)
                except OverflowError:
                    # No datetime can reach a deadline beyond the supported calendar.
                    pass
            quality = _signal_quality(binding, state, reported, expires, now)
            title = f"ThermoTwin SHADOW · {entity}"
            attrs = dict(entity_id=entity, kind=kind, last_reported_at=_format(reported),
                         max_age_seconds=max_age, expires_at=_format(expires))
            rows[signal] = DiagnosticRow(f"{title} quality", quality, attrs)
            rows[f"{signal}_last_reported"] = DiagnosticRow(
                f"{title} last report", reported, {"entity_id": entity}, timestamp=True,
            )
        return rows


def _format(value):
    return utc_text(value) if value is not None else None


def _measurement_deadline(binding, intervals):
    if maximum := binding.get("max_age_seconds"):
        return maximum
    kind = binding["kind"]
    if kind == "co2":
        return MAX_REPORT_GAP.total_seconds()
    persistent = kind in STEP_KINDS or _type(binding) == "binary" or kind in {"weather_forecast", "presence_state"}
    if persistent:
        return None
    cadence = binding.get("expected_interval_seconds") or (median(intervals) if intervals else None)
    return measurement_warning_seconds(cadence, persistent=persistent)


def _state_sample(binding, state, now):
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    if unit is not None and not isinstance(unit, str):
        return None
    return _normalize({
        "event_at": now,
        "state": state.state,
        "unit": unit,
    }, binding)


def _valid_measurement(binding, state, now):
    if state is None or state.attributes.get("restored") or state.state in {"unknown", "unavailable"}:
        return False
    kind = binding["kind"]
    if kind == "weather_forecast":
        return True
    sample = _state_sample(binding, state, now)
    if sample is None or sample.value is None:
        return False
    if kind == "window_contact":
        return _contact(sample) is not None
    return kind not in STEP_KINDS or command_value(sample) is not None


def open_contact(binding, state, now):
    if state is None or state.attributes.get("restored"):
        return False
    sample = _state_sample(binding, state, now)
    return sample is not None and sample.value is not None and _contact(sample) == 1


def _signal_quality(binding, state: State | None, reported, expires, now):
    if state is None or state.attributes.get("restored"):
        return "missing"
    if state.state in {"unknown", "unavailable"}:
        return "unavailable"
    if not _valid_measurement(binding, state, now):
        return "invalid"
    if reported is None:
        return "missing"
    if expires is None:
        return "reported"
    return "stale" if now >= expires else "fresh"


def _blockers(diagnostics, entity_ids, plan, zone=None, *, include_zones=False):
    pairs = set()
    for row in diagnostics:
        level = row["level"]
        stable_closing = row["detail"].partition(";")[0] == "stable_closing"
        if (
            level == plan and (zone is None or row["zone"] == zone) and not stable_closing
            or include_zones and level == "zone" or plan == "stable" and level == "rolling"
        ):
            entity = row["entity_id"]
            pairs.add((row["reason"], entity_ids.get(entity, entity)))
    return sorted(pairs, key=lambda pair: (_PRIORITY.get(pair[0], len(_PRIORITY)), *pair))


def _plan_rows(key, title, plan, blockers, windows, *, error):
    non_window_blockers = [pair for pair in blockers if pair[0] != "window_open"]
    if error:
        status = "error"
        blockers = [("calculation_error", None)]
    elif windows:
        status = "blocked_window_paused" if plan is None and non_window_blockers else "window_paused"
    else:
        status = "blocked" if plan is None else "ready"
    if windows:
        blockers = [
            pair for pair in blockers if pair[0] != "window_open" or pair[1] not in windows
        ] + [("window_open", entity) for entity in windows]
    if plan is None and not blockers:
        blockers = [("calculation_error" if error else "insufficient_evidence", None)]
    primary = ":".join(part for part in blockers[0] if part) if blockers else "none"
    attrs = dict(
        window_paused=bool(windows),
        blockers=[dict(reason=reason, entity_id=entity) for reason, entity in blockers[:_MAX_BLOCKERS]],
        blocker_count=len(blockers),
    )
    if plan is not None:
        attrs.update(plan_anchor=plan.get("anchor"), interval_count=len(plan.get("intervals", ())))
        attrs.update({name: plan[name] for name in ("pump_minutes", "starts", "next_start") if name in plan})
    return {
        key: DiagnosticRow(title, status, attrs),
        f"blocker_{key}": DiagnosticRow(f"{title} blocker", primary[:MAX_LENGTH_STATE_STATE], {}),
    }


def plan_rows(profile, report, calculated_at, open_contacts, entity_ids, *, error=False):
    """Select only the configured plans and reduce their details for Recorder."""
    current = report.get("current", {})
    diagnostics = report.get("shadow_diagnostics", ())
    joint = profile.get("shadow_joint", {})
    rows = {"last_run": DiagnosticRow("ThermoTwin SHADOW last run", calculated_at, {
        "valid_until": _format(calculated_at + 2 * SHADOW_DIAGNOSTIC_INTERVAL),
    }, timestamp=True)}
    paused = set()
    for zone_key, zone in profile["zones"].items():
        if "schedule" not in zone.get("shadow", {}):
            continue
        windows = sorted(entity_ids.get(entity, entity) for entity in open_contacts.intersection(zone["windows"]))
        paused.update(windows)
        plan = current.get(zone_key, {}).get("shadow_plan")
        blockers = _blockers(diagnostics, entity_ids, "zone", zone_key) if plan is None else []
        rows.update(_plan_rows(f"zone_{zone_key}", f"ThermoTwin SHADOW {zone['name']} zone plan",
                               plan, blockers, windows, error=error))
    for key, configured in (("joint", "shadow_joint" in profile), ("rolling", joint.get("rolling")),
                            ("stable", "stability" in joint)):
        if configured:
            plan = report.get(f"shadow_{key}")
            blockers = _blockers(diagnostics, entity_ids, key, include_zones=key == "joint") if plan is None else []
            rows.update(_plan_rows(key, f"ThermoTwin SHADOW {key} plan", plan,
                                   blockers, sorted(paused), error=error))
    if mpc := report.get("mpc"):
        for key, zone in mpc["zones"].items():
            title = profile["zones"][key]["name"]
            attrs = {k: zone[k] for k in ("blocked", "peak_at", "peak_c", "min_gap_kh",
                                            "max_excess_k", "nominal_error_k2h")}
            attrs.update(as_of=mpc["as_of"], revision=mpc["revision"], first=next(iter(zone["pulses"]), None),
                         pulses=len(zone["pulses"]), complete=mpc["complete"],
                         optimized_minutes=mpc["optimized_minutes"], refresh_reason=mpc["refresh_reason"],
                         unfinished_minutes=mpc["unfinished"],
                         trajectory=[point[:4] for point in zone["points"]
                                     if (datetime.fromisoformat(point[0]) - datetime.fromisoformat(mpc["origin"]))
                                     .total_seconds() in (900, 1800, 3600, 10800, 21600, 43200, 86400, 172800)])
            rows[f"mpc_{key}"] = DiagnosticRow(f"ThermoTwin SHADOW {title} MPC", mpc["status"], attrs)
    return rows
