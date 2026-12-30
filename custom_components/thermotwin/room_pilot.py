"""One-hour synthetic rehearsal of a *server-generated* joint SHADOW report.

No transport, actuator, real-time clock or write access. SHADOW uses exact
quarter-hour intervals, asymmetric strokes and a separate hydraulic stop.
The PWM sequencer's duty periods and adapter commands cannot represent this
contract. A single event clock below runs the normal and both fault cases.
"""

from datetime import timedelta
from math import ceil, fsum, isclose, isfinite

from .observe_quality import utc, utc_text
from .room_joint_plan import _pump, group_flows
from .room_shadow import HORIZONS

_QUARTER = timedelta(minutes=15)
_HOUR = timedelta(hours=1)
_SITE = ("site_approval", "legacy_writer", "bindings", "outage", "hardware_interlock",
         "supply_limits", "floor_limits", "hydraulic_limits", "travel_times",
         "model_validation", "pilot_period")
_TIMES = {"minimum_run_s", "minimum_pause_s", "opening_s", "closing_s", "watchdog_s", "stop_s"}
_FIELDS = _TIMES | {"maximum_groups", "minimum_flow_lph", "maximum_flow_lph"}
_INVALID = (KeyError, TypeError, ValueError, OverflowError, AttributeError, IndexError)


def _number(value):
    return type(value) in (float, int) and isfinite(value)


def validate_limits(limits):
    """Only explicit trial assumptions. No actual commissioning flags."""
    try:
        if (type(limits) is dict and limits.keys() == _FIELDS
                and all(type(limits[k]) is int and 0 < limits[k] <= 3600 for k in _TIMES)
                and type(limits["maximum_groups"]) is int and 1 <= limits["maximum_groups"] <= 32
                and all(_number(limits[k]) for k in ("minimum_flow_lph", "maximum_flow_lph"))
                and 0 < limits["minimum_flow_lph"] <= limits["maximum_flow_lph"]):
            return limits.copy()
    except OverflowError:
        pass
    raise ValueError("Invalid synthetic pilot assumptions")


def _block(output, code, **scope):
    item = dict(code=code, **scope)
    if item not in output:
        output.append(item)


def _matched(outcome, zone, now, *, shadow=False):
    """Check independent comparison coverage. Never infer a site approval."""
    try:
        split = outcome["split"]
        if (outcome["status"] != "tested" or outcome["reasons"] or not shadow and outcome["models"] != zone["models"]
                or not utc(split["selection_start"]) < utc(split["test_start"]) < utc(split["end"]) <= now):
            return False
        if shadow and (outcome["shadow_reasons"] or outcome["shadow"] != {
            k: zone["shadow"][k] for k in ("baseline", "groups")
        }):
            return False
        rows = outcome["shadow_metrics" if shadow else "metrics"]
        return rows.keys() == set(HORIZONS) and all(
            all(type(row[k]) is int and row[k] >= n for k, n in (
                ("train", 96), ("train_days", 5), ("selection", 24), ("selection_days", 2),
                ("test", 24), ("test_days", 2)))
            and all(_number(row[k]) and row[k] >= 0 for k in ("mae_k", "p90_k", "persistence_mae_k"))
            for row in rows.values())
    except _INVALID:
        return False


def _topology(result, report, config, plan, evidence, now):
    zones, circuits = config["zones"], config["circuits"]
    blockers, site = result["blockers"], result["site_blockers"]
    selected = set(result["selected"])
    owners, by_valve = {}, {}
    if plan["zones"].keys() != zones.keys() or report["current"].keys() != zones.keys():
        _block(blockers, "plan_invalid")
    if report.get("shadow_gaps"):
        _block(blockers, "history_gap")
    for key, zone in zones.items():
        state = report["current"].get(key, {})
        detail = plan["zones"].get(key, {})
        if key not in selected:
            _block(site, "other_zone", zone=key)
            if any(zone["paths"].keys() & zones[other]["paths"].keys()
                   or zone.get("neighbor") == zones[other]["indoor"]
                   or zones[other].get("neighbor") == zone["indoor"] for other in selected):
                _block(blockers, "linked_zone", zone=key)
        if zone.get("provisional", True):
            _block(site, "provisional", zone=key)
        if (not _number(state.get("indoor")) or state.get("mode") != "idle"
                or not state.get("measurement_key") or not state.get("revision")
                or (result["source"] != "shadow_joint" and detail.get("window") != "closed")):
            _block(blockers, "room_unavailable", zone=key)
        if state.get("gaps") or set(state["quality"]) & {
            "missing_required", "reduced", "short_history", "missing_contact", "no_outside", "warming_up",
        }:
            _block(blockers, "history_gap", zone=key)
        if detail.get("active_groups"):
            _block(blockers, "pump_busy", zone=key)
        fit = evidence.get("zones", {}).get(key, {})
        if not _matched(fit, zone, now):
            _block(site, "fit_missing", zone=key)
        shadow = zone["shadow"]
        gain_fit = evidence.get("gains", evidence.get("zones", {})).get(key, {})
        matched = _matched(gain_fit, zone, now, shadow=True)
        for group, gain in shadow["groups"].items():
            valve = circuits[group]["valve"]
            if (valve in by_valve or group in owners or not zone["paths"][group]["own"]):
                _block(blockers, "unassigned_path", group=group)
            owners[group] = key
            by_valve[valve] = group
            if (not _number(gain["gain_k_per_h"]) or gain["gain_k_per_h"] <= 0
                    or type(gain["training_days"]) is not int or gain["training_days"] <= 0):
                _block(blockers, "model_missing", zone=key, group=group)
            record = gain_fit.get("groups", {}).get(group, {}) if matched else {}
            if (not record or record.get("reason") is not None
                    or record.get("training_days") != gain["training_days"] or gain["training_days"] < 5
                    or record.get("gain_k_per_h") != gain["gain_k_per_h"]
                    or type(record.get("test_days")) is not int or record["test_days"] < 2
                    or not _number(record.get("independent_rms_h")) or record["independent_rms_h"] < .05
                    or not _number(record.get("sensitivity_k_per_h"))
                    or not gain["gain_k_per_h"] > 2 * record["sensitivity_k_per_h"] >= 0):
                _block(site, "gain_missing", zone=key, group=group)
    for path, circuit in circuits.items():
        owner = owners.get(by_valve.get(circuit["valve"]))
        own = [z for z, zone in zones.items() if zone["paths"].get(path, {}).get("own")]
        if not owner or own != [owner]:
            _block(blockers, "unassigned_path", group=path)
        if not _number(circuit.get("flow_lph")) or circuit["flow_lph"] <= 0:
            _block(blockers, "flow_missing", group=path)
        length = fsum(zone["paths"].get(path, {}).get("meters", 0) for zone in zones.values())
        if not isclose(length, circuit["length_m"], abs_tol=0.01):
            _block(site, "path_coverage", group=path)
    return owners


def _limits(config, plan, limits, blockers):
    joint = config.get("shadow_joint", {})
    for field, internal in (("maximum_groups", "max_groups"), ("maximum_flow_lph", "max_flow_lph")):
        cap = plan[internal]
        if joint.get(internal) != cap and ("shadow_joint" in config or cap != limits[field]):
            _block(blockers, "plan_invalid")
        if cap is not None:
            limits[field] = min(limits[field], cap)
    if "stability" in joint:
        stability = plan["stability"]
        if stability["unmet_run_groups"] or stability["pump_run_interrupted"] is not False:
            _block(blockers, "interrupted_run")
        for field in ("opening", "closing", "minimum_run", "minimum_pause"):
            minutes = joint["stability"][field + "_minutes"]
            if stability[field + "_minutes"] != minutes:
                _block(blockers, "plan_invalid")
            limits[field + "_s"] = max(limits[field + "_s"], minutes * 60)


def _window(config, plan, owners, start, hour, result, limits):
    """Check the complete source schedule before cropping the first hour."""
    blockers = result["blockers"]
    flows = group_flows(config)
    if flows != plan["group_flow_lph"] or len(plan["intervals"]) > 96:
        _block(blockers, "plan_invalid")
        return []
    runs = []
    slots = [set() for _ in range(96)]
    previous_end = start
    for part in plan["intervals"]:
        left, right = utc(part["start"]), utc(part["end"])
        groups = part["groups"]
        if (not previous_end <= left < right <= hour + 24 * _HOUR
                or (left - hour) % _QUARTER or (right - hour) % _QUARTER
                or type(groups) is not list or not groups or sorted(set(groups)) != groups
                or not set(groups) <= owners.keys() or len({owners[g] for g in groups}) != len(groups)):
            _block(blockers, "plan_invalid")
            return []
        previous_end = right
        for index in range((left - hour) // _QUARTER, (right - hour) // _QUARTER):
            slots[index].update(groups)
        if any(flows[g] is None for g in groups):
            _block(blockers, "flow_missing")
            continue
        rate = fsum(flows[g] for g in groups)
        if not _number(part["flow_lph"]) or not isclose(part["flow_lph"], rate, rel_tol=1e-12):
            _block(blockers, "plan_invalid")
        if left >= start + _HOUR:
            continue
        for g in groups:
            if owners[g] not in result["selected"]:
                _block(blockers, "other_zone_demand", zone=owners[g], group=g)
        if len(groups) > limits["maximum_groups"]:
            _block(blockers, "too_many_groups")
        if rate < limits["minimum_flow_lph"]:
            _block(blockers, "flow_low")
        if rate > limits["maximum_flow_lph"]:
            _block(blockers, "flow_high")
        begin = int((left - start).total_seconds())
        end = min(3600, int((right - start).total_seconds()))
        if runs and runs[-1][1] == begin and runs[-1][2] == groups:
            runs[-1] = (runs[-1][0], end, groups.copy(), rate)
        else:
            runs.append((begin, end, groups.copy(), rate))
    expected = _pump(slots, hour, flows)
    if any(plan[field] != value for field, value in expected.items()):
        _block(blockers, "plan_invalid")
    for key, detail in plan["zones"].items():
        names = config["zones"][key]["shadow"]["groups"].keys()
        if detail["minutes"] != 15 * sum(bool(s & names) for s in slots):
            _block(blockers, "plan_invalid", zone=key)
        if result["source"] != "shadow_joint" and detail["next_groups"] != sorted(
                slots[(start - hour) // _QUARTER] & names):
            _block(blockers, "plan_invalid", zone=key)
    if not runs:
        _block(blockers, "no_demand")
    return runs


def _sequence(runs, timing, fault=None):
    """Event-driven dry run from an explicitly synthetic stopped, closed state."""
    events = []
    pump_seconds = 0
    closed = ready = stopped = None
    latched = False

    def event(at, kind, groups, flow):
        if events and events[-1]["at_s"] > at:
            raise ValueError("sequence_invalid")
        events.append(dict(at_s=at, kind=kind, groups=groups.copy(), flow_lph=flow))

    def permitted(at, *, legacy_active=False):
        return not legacy_active and not latched and ready is not None and at >= ready and (
            stopped is None or at - stopped >= timing["minimum_pause_s"])

    for begin, end, groups, rate in runs:
        if closed is not None and begin < closed:
            raise ValueError("pause_too_short")
        event(begin, "opening", groups, 0.)
        ready = begin + timing["opening_s"]
        if not permitted(ready):
            raise ValueError("pause_too_short")
        if permitted(ready, legacy_active=True) or permitted(ready - 1):
            raise ValueError("sequence_invalid")
        event(ready, "running", groups, rate)
        off = end - timing["stop_s"]
        if off - ready < timing["minimum_run_s"]:
            raise ValueError("run_too_short")
        if fault:
            # Inject while running. Abort bypasses normal dwell; without the
            # controller only the separate synthetic watchdog remains.
            failed = ready + 1
            trip = failed + (timing["watchdog_s"] if fault == "watchdog" else 0)
            if failed >= off or trip > off:
                raise ValueError("watchdog_window")
            off = trip
            latched = True
        pump_seconds += off - ready
        event(off, "electrical_off", groups, rate)
        stopped = off + timing["stop_s"]
        event(stopped, "hydraulic_stop", groups, 0.)
        closed = stopped + timing["closing_s"]
        event(closed, "closed", groups, 0.)
        if fault:
            restart_blocked = not permitted(closed + timing["minimum_pause_s"])
            return dict(running_at_s=ready, failure_at_s=failed, electrical_off_at_s=off,
                        hydraulic_still_at_s=stopped, closed_at_s=closed, events=events,
                        flow_path_preserved=closed >= stopped, restart_blocked=restart_blocked,
                        stopped=restart_blocked and ready < failed <= off < stopped <= closed)
    return dict(events=events, starts=len(runs), pump_seconds=pump_seconds, stopped=closed is not None,
                legacy_rejected=True, premature_start_rejected=True,
                minimum_flow_lph=min(r[3] for r in runs), maximum_flow_lph=max(r[3] for r in runs))


def _simulate(runs, timing):
    result = _sequence(runs, timing)
    for case in ("watchdog", "abort"):
        trial = _sequence(runs, timing, case)
        if not trial["stopped"] or not trial["flow_path_preserved"] or not trial["restart_blocked"]:
            raise ValueError("sequence_invalid")
        result[case] = trial
    return result


def preview(report, selected, limits, *, now, evidence=None):
    """Use only the strongest configured joint plan, never an older fallback."""
    result = dict(scope="synthetic", site_takeover_authorized=False, minimum_14_days=False,
                  status="blocked", source=None, start=None, end=None, selected=[], other_zones=[],
                  blockers=[], site_blockers=[dict(code=k) for k in _SITE], simulation=None)
    blockers = result["blockers"]
    try:
        timing = validate_limits(limits)
    except ValueError:
        _block(blockers, "invalid_limits")
        return result
    try:
        config = report.get("profile")
        if not config or config.get("schema_version") != 2 or not report.get("configured") or not config["zones"]:
            _block(blockers, "profile_missing")
            return result
        if (type(selected) is not list or not selected or any(type(k) is not str for k in selected)
                or len(set(selected)) != len(selected) or not set(selected) <= config["zones"].keys()):
            _block(blockers, "invalid_selection")
            return result
        result.update(selected=sorted(selected), other_zones=sorted(config["zones"].keys() - set(selected)))
        joint = config.get("shadow_joint", {})
        source = ("shadow_stable" if "stability" in joint else
                  "shadow_rolling" if joint.get("rolling") or "shadow_joint" not in config else "shadow_joint")
        result["source"] = source
        plan = report.get(source)
        if not plan:
            _block(blockers, "plan_missing")
            return result
        now = utc(now)
        hour = now.replace(minute=0, second=0, microsecond=0)
        start = hour + ceil((now - hour) / _QUARTER) * _QUARTER
        if utc(plan["anchor"]) != hour or source != "shadow_joint" and (
                utc(plan["calculated_at"]) != now or utc(plan["next_start"]) != start):
            _block(blockers, "plan_stale")
            return result
        result.update(start=utc_text(start), end=utc_text(start + _HOUR))
        if source != "shadow_joint" and plan["pump_running"] is not False:
            _block(blockers, "pump_busy")
        owners = _topology(result, report, config, plan, evidence or {}, now)
        _limits(config, plan, timing, blockers)
        runs = _window(config, plan, owners, start, hour, result, timing)
        if not blockers:
            try:
                result["simulation"] = _simulate(runs, timing)
            except ValueError as exc:
                _block(blockers, str(exc))
            else:
                result["status"] = "simulated"
    except _INVALID:
        _block(blockers, "plan_invalid")
    return result
