"""Hydraulic replay of hypothetical requests. All times are minutes from now."""

from dataclasses import dataclass
from itertools import pairwise
from math import fsum, isfinite

END = 48 * 60


@dataclass
class Trace:
    """Piecewise linear thermal inputs and the hydraulic cost of one sequence."""

    pulses: list
    pump_intervals: list
    heat: dict
    residual_minutes: dict
    energy_wh: float | None
    switches: int
    edges: set
    direct: dict


def normalize(requests):
    """Union overlapping/adjacent requests for each valve before testing dwell."""
    merged = {}
    for start, end, key in sorted(requests):
        if not 0 <= start < end <= END:
            raise ValueError("invalid MPC interval")
        runs = merged.setdefault(key, [])
        if runs and start <= runs[-1][1]:
            start = runs[-1][0]
            end = max(end, runs.pop()[1])
        runs.append((start, end, key))
    return tuple(sorted(run for runs in merged.values() for run in runs))


def _dwell(state, runs, run, pause):
    """Include actual command history, even if a candidate has no new starts."""
    on, age = state["on"], state["age_min"]
    continuing = on and runs and runs[0][0] == 0
    if on and not continuing and age < run:
        return None
    previous = 0 if on else -age
    switches = int(on and not continuing)
    for start, end in runs:
        if continuing and start == 0:
            if end + age < run:
                return None
        elif start - previous < pause or end - start < run:
            return None
        else:
            switches += 1
        switches += 1
        previous = end
    return switches


def _wh(group, minutes):
    flow, spread = group["flow_lph"], group["spread_k"]
    if flow is None or spread is None:
        return None
    energy = 1.163 * flow * spread * minutes / 60
    if not isfinite(energy):
        raise OverflowError("nonfinite MPC energy")
    return energy


def disabled(group, zones, limits):
    """A closed contact lock also protects zones served by shared branches."""
    cap = limits.get("max_flow_lph")
    return (zones[group["zone"]]["blocked"]
            or any(zones[z]["blocked"] for z in group["gains"])
            or (cap is not None and (group["flow_lph"] is None or group["flow_lph"] > cap)))


def replay(sequence, groups, zones, pump, limits):
    """Reject the entire sequence on a conflict, never clip a conflicting run.

    On each command edge recompute stroke completion from the actual position.
    A closing path reserves its full reference flow until shut. Only a running
    pump transfers heat and consumes thermal energy. Its binary request is the
    union of the valve requests.
    """
    settings = limits["stability"]
    run, pause = settings["minimum_run_minutes"], settings["minimum_pause_minutes"]
    runs = {key: [] for key in groups}
    changes = {0: {}, END: {}}
    pulses, periods = [], []
    for start, end, key in sequence:
        runs[key].append((start, end))
        pulse = dict(start=start, end=end, group=key, effective_minutes=0.)
        pulses.append(pulse)
        changes.setdefault(start, {})[key] = pulse
        changes.setdefault(end, {})[key] = None
        if periods and periods[-1]["end"] >= start:
            periods[-1]["end"] = max(periods[-1]["end"], end)
        else:
            periods.append(dict(start=start, end=end, percent=100))
    pump_runs = [(p["start"], p["end"]) for p in periods]
    switches = _dwell(pump, pump_runs, run, pause)
    if switches is None:
        return None
    for key, group in groups.items():
        count = _dwell(group, runs[key], run, pause)
        if count is None:
            return None
        switches += count

    heat = {key: [] for key in zones}
    direct = {key: [] for key in zones}
    position = {key: group["position"] for key, group in groups.items()}
    active, last, residual = {}, {}, {}
    edges = set(changes)
    for left, right in pairwise(sorted(changes)):
        for key, pulse in changes[left].items():
            if pulse is None:
                active.pop(key)
            else:
                last[key] = active[key] = pulse
        carrying = sorted(active.keys() | {key for key, v in position.items() if v > 0})
        if active:
            if any(disabled(groups[key], zones, limits) for key in carrying):
                return None
            if (count := limits.get("max_groups")) is not None and len(carrying) > count:
                return None
            if (cap := limits.get("max_flow_lph")) is not None and fsum(
                groups[key]["flow_lph"] for key in carrying
            ) > cap:
                return None
        # Integrate each linear stroke independently, splitting again at full
        # travel. This preserves fractional dwell and reversal times exactly.
        for key in carrying:
            target = float(key in active)
            travel = settings["opening_minutes" if target else "closing_minutes"]
            start = position[key]
            finish = left + abs(target - start) * travel
            cut = min(right, finish)
            end = target if finish <= right else start + (1 if target else -1) * (right - left) / travel
            position[key] = end
            edges.add(cut)
            if not active:
                continue
            minutes = (start + end) / 2 * (cut - left) + target * (right - cut)
            if not minutes:
                continue
            if key in last:
                last[key]["effective_minutes"] += minutes
            else:
                residual[key] = residual.get(key, 0.) + minutes
            # A pre-existing stroke and the mandatory remainder of an
            # already running valve cannot be withdrawn. Their energy stays
            # in the total response, just like heat stored before the solve.
            group = groups[key]
            required = max(0., run - group["age_min"]) if group["on"] else 0.
            optional = key in last and (last[key]["start"] > 0 or last[key]["end"] > required)
            for z, gain in group["gains"].items():
                # Keep the originating command through stroke completion,
                # including a closing valve carried by another active group.
                source = (last[key]["start"],) if optional and zones[z].get("preheat") else ()
                if gain > 0:
                    if left < cut:
                        heat[z].append((left, cut, gain * start, gain * end))
                        if optional and group["zone"] == z:
                            direct[z].append(heat[z][-1] + source)
                    if cut < right and target:
                        if optional and group["zone"] == z:
                            direct[z].append((cut, right, gain, gain) + source)
                        # A different group may have switched while this flow
                        # remained steady. Coalesce to reuse unaffected rooms.
                        spans = heat[z]
                        if spans and spans[-1][1:] == (cut, gain, gain):
                            cut_start = spans.pop()[0]
                        else:
                            cut_start = cut
                        spans.append((cut_start, right, gain, gain))
    costs = [_wh(groups[k], minutes) for k, minutes in residual.items()]
    for pulse in pulses:
        pulse["wh"] = _wh(groups[pulse["group"]], pulse["effective_minutes"])
        costs.append(pulse["wh"])
    return Trace(pulses, periods, heat, residual, None if None in costs else fsum(costs), switches, edges, direct)
