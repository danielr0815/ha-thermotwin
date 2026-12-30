"""Use the existing floor contribution once, and compare heat before a predicted airing."""

from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta
from math import fsum

from . import room_airing
from .observe_quality import utc_text
from .room_heat_plan import hourly_baseline
from .room_joint_plan import _QUARTER
from .room_recovery import _point_baseline, recovery_target
from .room_shadow import HORIZONS

_STORAGE = ("floor_own", "floor_cross", "slab_own", "slab_cross", "heating_tail")


# The next eligible calculation can be one quarter later and compare four
# blocks. Keep its final comparison block free of forecast-only changes too.
_PROTECTED = 5


def _storage_effect(model, snapshot, hour, now, at_h):
    """Diagnostic contrast in K, already included by the thermal forecast."""
    features = snapshot["features"]
    effects = {
        h: fsum(model["baseline"][h].get(k, 0.) * features.get(k, 0.) for k in _STORAGE)
        for h in HORIZONS
    }
    # Interpolate just the storage terms with the same current-reading anchor
    # and midpoint convention as the dry temperature at the recovery deadline.
    baseline = hourly_baseline(effects)
    if "shared_ventilation" in snapshot:
        # Contrast the same measured episode with and without storage.
        with_storage = room_airing.adjustment(snapshot, baseline)
        without_storage = room_airing.adjustment(snapshot, [0.] * 24)
        for i in (0, 1):
            baseline[i] += with_storage[i] - without_storage[i]
    elapsed = (now - hour).total_seconds() / 3600
    return _point_baseline(baseline, 0., elapsed, at_h)


def reserves(config, snapshots, zones, hour, now, *, bridges=None):
    """Include a second anticipated airing while a measured recovery is still pending."""
    minutes = config["shadow_joint"]["stability"]["ventilation_recovery_minutes"]
    reports, goals = {}, {}
    scenarios = (room_airing.scenarios(snapshots, config["zones"], now)
                 if config["shadow_joint"].get("shared_ventilation") else {})
    for key, zone in zones.items():
        state = snapshots[key]
        vent = state["vent"]
        status = vent["status"]
        if state["window"] == "open":
            status = "open"
        row = reports[key] = dict(
            status=status if status in ("due", "open") else "none",
            opening=None, deadline=None, gap_final_k=None, stored_wh_m2=state["slab"], stored_effect_k=None,
            gap_before_k=None, gap_after_k=None, preheat_minutes=0,
            probability=vent.get("probability"),
        )
        if key in scenarios:
            row["manual_scenario"] = scenario = scenarios[key]
            if scenario["status"] == "away":
                continue
            vent = vent | {"threshold_at": scenario["opening"]}
            state = state | {"vent": vent}
        if status != "expected":
            if status == "unknown":
                row["status"] = "insufficient_data"
            continue
        start = datetime.fromisoformat(vent["threshold_at"])
        model = config["zones"][key]["shadow"]
        scenario = zone.branch()
        if bridges is not None and start < hour + ((now - hour) // _QUARTER + 1) * _QUARTER:
            # At an off-grid query, withhold the whole uncertain bridge when
            # it touches the airing. Leave measured exposure and dry plan intact.
            scenario.base[:48] = [v - b for v, b in zip(zone.base[:48], bridges[key]["bridge_delta_k"], strict=True)]
        goal = recovery_target(scenario, state | {"last_window_closed_at": None},
                               model["schedule"], hour, now, minutes)
        if not goal or not goal.deadline or start <= now:
            row["status"] = "insufficient_data"
            continue
        first_blocked = (start - hour) // _QUARTER
        if config["shadow_joint"]["stability"].get("manual_ventilation"):
            # Contact is still closed. Keep normal demand, but for the conditional
            # scenario give no credit for heat in any quarter touching the airing.
            close = start + timedelta(minutes=vent["duration_min"])
            goal = replace(goal, weights=tuple(
                w if q < first_blocked or hour + q * _QUARTER >= close else 0.
                for q, w in enumerate(goal.weights)))
        goals[key] = goal, first_blocked
        row.update(status="expected", opening=vent["threshold_at"], deadline=utc_text(goal.deadline),
                   stored_effect_k=_storage_effect(model, state, hour, now, goal.at_h),
                   gap_before_k=max(0., goal.required_k))
    return reports, goals


def _advance(slots, plan, zone, stop):
    """Offer earlier starts for a zone which already has later demand."""
    first = plan.first + (_PROTECTED if plan.settings.get("manual_ventilation") else 0)
    early = [q for q in range(first, stop)
             if q in zone.available and not plan.slots[q] & zone.gains.keys()]
    later = [q for q in range(stop, 96) if slots[q] & zone.gains.keys()]
    if not early or not later:
        return
    trial = slots.copy()
    for dst, src in zip(early, later):
        trial[dst] = slots[dst] | (slots[src] & zone.gains.keys())
    # Dwell and ceiling checks may already displace later requests.
    yield trial
    moved = trial.copy()
    for src in later[:len(early)]:
        moved[src] = slots[src] - zone.gains.keys()
    yield moved


def _before(plan, zone, goal, stop):
    """Credit only pulses in complete quarters preceding the opening."""
    gain = fsum(goal.weights[q] * aperture * zone.gains.get(key, 0.)
                for q in range(plan.first, stop) for key, aperture in plan.opening[q].items())
    return max(0., goal.required_k - gain)


def no_lost_reserve(goals, baseline, trial):
    for key, (goal, stop) in goals.items():
        zone = baseline.zones[key]
        if (goal.gap(zone, trial) > goal.gap(zone, baseline) or
                _before(trial, zone, goal, stop) > _before(baseline, zone, goal, stop)):
            return False
    return True


def advance(plan, requested, goals, rebuild, acceptable):
    """Try earlier warmth only to close an unmet conditional return target."""
    for key, (goal, stop) in sorted(goals.items(), key=lambda item: (item[1][1], item[0])):
        zone = plan.zones[key]
        gap = goal.gap(zone, plan)
        if not gap or not any(goal.weights[plan.first:stop]):
            continue
        def budget(schedule):
            return sum(bool(s & zone.gains.keys()) for s in schedule.slots)

        trials = (trial for source in (requested, plan.slots)
                  for trial in _advance(source, plan, zone, stop))
        for trial in trials:
            candidate = rebuild(trial)
            if (goal.gap(zone, candidate) < gap
                    and _before(candidate, zone, goal, stop) < _before(plan, zone, goal, stop)
                    and budget(candidate) <= budget(plan)
                    and sum(map(len, candidate.slots)) <= sum(map(len, plan.slots))
                    and acceptable(candidate) and no_lost_reserve(goals, plan, candidate)):
                plan, requested = candidate, trial
                break
    return plan, requested


def manual_shift(base, trial):
    """The hint alone cannot revise the next hour or add demand or pump cycles."""
    first = base.first
    if base.slots[first:first + _PROTECTED] != trial.slots[first:first + _PROTECTED]:
        return False

    def usage(plan):
        valves = Counter(k for slot in plan.slots for k in slot)
        starts = sum(bool(slot) and (i == 0 or not plan.slots[i - 1])
                     for i, slot in enumerate(plan.slots))
        return valves, sum(map(bool, plan.slots)), starts

    valves, blocks, starts = usage(base)
    proposed, demand, runs = usage(trial)
    return proposed <= valves and demand <= blocks and runs <= starts


def summarize(plan, reports, goals):
    for key, (goal, stop) in goals.items():
        zone = plan.zones[key]
        reports[key].update(gap_final_k=goal.gap(zone, plan),
                            gap_after_k=_before(plan, zone, goal, stop),
                            preheat_minutes=15 * sum(bool(s & zone.gains.keys())
                                                     for s in plan.slots[plan.first:stop]))
