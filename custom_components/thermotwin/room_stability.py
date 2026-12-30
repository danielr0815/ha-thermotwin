"""Passive comparison of dwell-constrained requests, including shared valve travel."""

from datetime import datetime, timedelta
from hashlib import sha256
import json
from math import ceil, fsum, isfinite
from zoneinfo import ZoneInfo

from .room_heat_plan import _band, _opening
from .room_hour import stabilize
from .room_hydronics import elapsed_pulses
from . import room_airing, room_reserve
from .room_joint_plan import _QUARTER, _allocate, _bundle, _flow, _pump, _summary, _zone
from .room_recovery import recovery_target
from .room_shadow import response_hours

_SECONDS = 900


def _stroke(position, target, seconds, settings):
    """Return end position and mean aperture of a linear, reversible stroke."""
    travel = settings["opening_minutes" if target > position else "closing_minutes"] * 60
    ramp = min(seconds, abs(target - position) * travel)
    end = position + (1 if target > position else -1) * ramp / travel
    if ramp < seconds:
        end = target
    return end, (position + end) / 2 * (ramp / seconds) + target * (1 - ramp / seconds)


def _age(history, hold=0.):
    """Duration of the current positive or zero request, independent of modulation."""
    on = history[-1][1] > 0
    seconds = 0
    for duration, value in reversed(history):
        if (value > 0) != on:
            break
        seconds += duration
    return on, seconds + hold


def _observed(valve, pump, elapsed, settings):
    """Integrate simultaneous requests. Only the unfinished hour adds new heat."""
    position = 0.
    cursor = elapsed - fsum(t for t, _ in valve)
    vi = pi = 0
    vr, pr = valve[0][0], pump[0][0]
    pulses = []
    while vi < len(valve) and pi < len(pump):
        seconds = min(vr, pr)
        if cursor < 0 < cursor + seconds:
            seconds = -cursor
        position, aperture = _stroke(position, valve[vi][1], seconds, settings)
        if cursor >= 0 and aperture and pump[pi][1]:
            pulses.append((cursor / 3600, (cursor + seconds) / 3600, aperture * pump[pi][1]))
        cursor += seconds
        vr -= seconds
        pr -= seconds
        if vr < 1e-8:
            vi += 1
            if vi < len(valve):
                vr = valve[vi][0]
        if pr < 1e-8:
            pi += 1
            if pi < len(pump):
                pr = pump[pi][0]
    return position, pulses


def _inputs(config, snapshots, hour, now, reference, settings, hold):
    """Rebuild the targets using the actual weather baseline and corrected elapsed heat."""
    zones, positions, ages, bases = {}, {}, {}, {}
    for key, zone in config["zones"].items():
        state = snapshots[key]
        old = reference["zones"][key]
        model = zone["shadow"]
        pulses, projected = [], []
        for group, values in model["groups"].items():
            history = state["valves"][group]
            ages[group] = _age(history, hold)
            positions[group], observed = _observed(
                history, state["pump_history"], (now - hour).total_seconds(), settings,
            )
            gain = values["gain_k_per_h"]
            pulses.extend((a, b, duty * gain) for a, b, duty in observed)
            # The next decision block may be several minutes away. Keep the
            # current requests until then, separately from measured exposure.
            if hold:
                positions[group], mean = _stroke(positions[group], history[-1][1], hold, settings)
                projected.append(mean * state["pump_history"][-1][1] * gain)
        # Replacing the nominal elapsed signal also replaces its spread
        # correction. Restore that difference once, after integrating stroke.
        pulses.extend(elapsed_pulses(state, model["groups"]))
        heat = [fsum(gain * response_hours(left, right, h) for left, right, gain in pulses)
                for h in range(1, 49)]
        elapsed_h = (now - hour).total_seconds() / 3600
        power = fsum(projected)
        bridge = [power * response_hours(elapsed_h, elapsed_h + hold / 3600, h) for h in range(1, 49)]
        dry = [base - raw + corrected + future for base, raw, corrected, future in
               zip(old["baseline_c"], old["elapsed_delta_k"], heat, bridge, strict=True)]
        bases[key] = dict(baseline_c=dry, elapsed_delta_k=heat, bridge_delta_k=bridge)
        if event := old.get("shared_ventilation"):
            # Replacing nominal demand with valve travel must not add the
            # already observed part of the corrected pulse a second time.
            replaced = room_airing.replaced_heat(state, pulses)
            change = event["replaced_heat_k"] - replaced
            dry[0] += change
            delta = event["delta_k"].copy()
            delta[0] += change
            bases[key]["shared_ventilation"] = event | {"replaced_heat_k": replaced, "delta_k": delta}
        if not all(map(isfinite, dry)):
            raise OverflowError
        schedule = model["schedule"]
        tz = ZoneInfo(schedule["timezone"])
        rows = []
        for i in range(24):
            period, due = _band(schedule["periods"], (hour + timedelta(hours=i + 1)).astimezone(tz))
            rows.append(period | dict(nominal_due=due, baseline_c=dry[i]))
        extra = []
        if minutes := settings.get("ventilation_recovery_minutes"):
            close = _opening(hour, state["vent"])[2]
            extra = [t + timedelta(minutes=minutes) for t in (state.get("last_window_closed_at"), close) if t]
        zones[key] = _zone(zone, dict(shadow_plan={"rows": rows}, ventilation={"3": state["vent"]},
                                     indoor=state.get("indoor", state.get("vent_indoor_c")),
                                     paused=state["window"] == "open", tail_baseline=dry[24:]), hour, now, extra=extra)
    ages[None] = _age(state["pump_history"], hold)
    return zones, positions, ages, bases


def _slots(plan, hour):
    slots = [set() for _ in range(96)]
    for segment in plan["intervals"]:
        first, end = ((datetime.fromisoformat(segment[k]) - hour) // _QUARTER for k in ("start", "end"))
        for q in range(max(first, 0), min(end, 96)):
            slots[q].update(segment["groups"])
    return slots


def _valve_runs(slots):
    return sum(len(groups - slots[i - 1]) if i else len(groups) for i, groups in enumerate(slots))


class _Schedule:
    """Reserve contiguous runs and check every changed hydraulic and thermal contribution."""

    def __init__(self, config, zones, positions, ages, first, refs, recoveries):
        self.recoveries = recoveries
        self.limits = config["shadow_joint"]
        self.settings = self.limits["stability"]
        self.first = first
        self.positions, self.ages, self.refs = positions, ages, refs
        self.owner = {k: z for z, profile in config["zones"].items() for k in profile["shadow"]["groups"]}
        self.zones = zones
        self.slots = [set() for _ in range(96)]
        self.opening = [{} for _ in range(96)]
        self.heat = {z: [0.] * len(zone.base) for z, zone in zones.items()}
        self.run = self.settings["minimum_run_minutes"] * 60
        self.pause = self.settings["minimum_pause_minutes"] * 60

    def _required(self, group, q):
        """Earliest legal end of a new or continuing valve/pump request."""
        if q == self.first:
            on, age = self.ages[group]
        else:
            def active(i):
                return bool(self.slots[i]) if group is None else group in self.slots[i]

            on = active(q - 1)
            if on:
                # Any accepted start has its minimum duration already reserved.
                return 1
            previous = q - 1
            while previous >= self.first and not active(previous):
                previous -= 1
            age = (q - 1 - previous) * _SECONDS
            if previous < self.first and not self.ages[group][0]:
                age += self.ages[group][1]
        if not on and age < self.pause:
            return None
        return max(1, ceil((self.run - (age if on else 0)) / _SECONDS))

    def _travel(self, slots, q):
        if not slots[q]:
            return {}
        prior = self.positions if q == self.first else dict.fromkeys(slots[q - 1], 1.)
        carrying = slots[q] | {k for k, position in prior.items() if position > 0}
        # Reserve full reference flows for closing paths as a conservative bound.
        count, limit = self.limits["max_groups"], self.limits["max_flow_lph"]
        if count is not None and len(carrying) > count:
            return None
        if limit is not None:
            rate = _flow(carrying, self.refs)
            if rate is None or rate > limit:
                return None
        if any(q not in self.zones[self.owner[k]].available for k in carrying):
            return None
        return {k: _stroke(prior.get(k, 0.), float(k in slots[q]), _SECONDS, self.settings)[1]
                for k in sorted(carrying)}

    def reserve(self, group, q):
        if group in self.slots[q]:
            return True
        owner = self.owner[group]
        if group not in self.zones[owner].gains:
            return False
        valve = self._required(group, q)
        pump = 1 if self.slots[q] else self._required(None, q)
        if valve is None or pump is None:
            return False
        end = q + max(valve, pump)
        if end > 96:
            return False
        trial = self.slots.copy()
        for i in range(q, end):
            if any(self.owner[k] == owner for k in trial[i]):
                return False
            trial[i] = trial[i] | {group}
        # A change affects the closing ramp in the following block too.
        apertures, updated = {}, {}
        for i in range(q, min(96, end + 1)):
            values = self._travel(trial, i)
            if values is None:
                return False
            apertures[i] = values
            for k in sorted(values.keys() | self.opening[i].keys()):
                z = self.owner[k]
                zone = self.zones[z]
                gain = zone.gains.get(k, 0.)
                delta = (values.get(k, 0.) - self.opening[i].get(k, 0.)) * gain
                if delta:
                    weights = zone.weights[i]
                    updated[z] = [a + delta * w for a, w in zip(updated.get(z, self.heat[z]), weights)]
                    if zone.timeline:
                        # At a change inside a stroke use only the travel
                        # completed before that instant, including a closing valve.
                        for index, seconds in zone.timeline.partial.get(i, ()):
                            change = self._partial(trial, values, i, k, seconds) - self._partial(
                                self.slots, self.opening[i], i, k, seconds,
                            )
                            updated[z][index] += (gain * change - delta) * weights[index]
        if any(not self.zones[z].room_for(heat) for z, heat in updated.items()):
            return False
        self.slots = trial
        self.heat.update(updated)
        for i, values in apertures.items():
            self.opening[i] = values
        return True

    def _partial(self, slots, opening, q, key, seconds):
        if key not in opening:
            return 0.
        start = self.positions[key] if q == self.first else float(key in slots[q - 1])
        return _stroke(start, float(key in slots[q]), seconds, self.settings)[1]

    def mean_until(self, q, key, at_h):
        """Use only the travelled part of a stroke in the deadline quarter."""
        seconds = (at_h * 4 - q) * _SECONDS
        if seconds >= _SECONDS:
            return self.opening[q][key]
        start = self.positions[key] if q == self.first else float(key in self.slots[q - 1])
        return _stroke(start, float(key in self.slots[q]), seconds, self.settings)[1]

    def _recover(self, q):
        # Check the estimated temperature at the deadline, not the next
        # hourly mean. Do not credit heat which would arrive too late.
        for z, goal in sorted(self.recoveries.items(), key=lambda item: (item[1].deadline, item[0])):
            zone = self.zones[z]
            if not goal.weights[q] or q not in zone.available or not goal.gap(zone, self):
                continue
            if any(k in self.slots[q] for k in zone.gains):
                continue
            for group in sorted(zone.gains, key=lambda g: (-zone.gains[g], g)):
                if self.reserve(group, q):
                    break

    def build(self, requested, preferred=None):
        first = self.first
        pump, age = self.ages[None]
        active = sorted(k for k in self.owner if self.ages[k][0])
        required = sorted((k for k in active if self.ages[k][1] < self.run), key=lambda k: self.ages[k][1])
        if pump:
            for k in required:
                self.reserve(k, first)
            if age < self.run and not self.slots[first]:
                for k in sorted(active, key=lambda g: (g not in requested[first], g)):
                    if self.reserve(k, first):
                        break
            # A different group may have covered the remaining pump run.
            # Previously rejected shorter continuations can then fit.
            if self.slots[first]:
                for k in required:
                    self.reserve(k, first)
        for q in range(first, 96):
            if self.recoveries:
                empty = not self.slots[q]
                self._recover(q)
                if q == first and empty and self.slots[q]:
                    for pending in required:
                        self.reserve(pending, first)
            choices = preferred if q == first and preferred is not None else requested[q]
            previous = active if q == first else self.slots[q - 1]
            for k in sorted(choices, key=lambda k: (k not in previous, k)):
                first_request = q == first and not self.slots[q]
                if self.reserve(k, q) and first_request:
                    # Even a regular request can make the shorter remaining
                    # valve run feasible without extending the pump block.
                    for pending in required:
                        self.reserve(pending, first)
        return self

    def interruptions(self):
        pump, age = self.ages[None]
        groups = [k for k in self.owner if self.ages[k][0] and self.ages[k][1] < self.run
                  and k not in self.slots[self.first]]
        return sorted(groups), pump and age < self.run and not self.slots[self.first]

    def summary(self, name, hour):
        zone = self.zones[name]
        zone.added = self.heat[name]
        zone.chosen = {q: k for q, groups in enumerate(self.slots) for k in groups if self.owner[k] == name}
        duration = fsum(v * 15 for row in self.opening for k, v in row.items() if self.owner[k] == name)
        return _summary(zone, hour) | dict(effective_minutes=duration,
                                          next_groups=sorted(self.slots[self.first] & zone.gains.keys()))


def _acceptable(fresh, retained):
    """Bound each hourly comfort concession. Never sacrifice an attained minimum."""
    if retained.interruptions() != fresh.interruptions():
        return False
    tolerance = fresh.settings["switch_tolerance_k"]
    for name, zone in fresh.zones.items():
        goal = fresh.recoveries.get(name)
        if goal and goal.gap(zone, retained) > goal.gap(zone, fresh):
            return False
        for _, i in zone.checks():
            old = zone.base[i] + fresh.heat[name][i]
            new = zone.base[i] + retained.heat[name][i]
            if new >= old:
                continue
            minimum, nominal = (targets[i] for targets in zone.targets)
            if new < minimum <= old or min(old, max(minimum, nominal)) - new > tolerance:
                return False
    return True


def stable_plan(*, config, snapshots, hour, now, reference, previous=None):
    """Prefer the preceding proposal for the same next block when still feasible."""
    if not reference or not hour <= now < hour + timedelta(hours=1):
        return None
    settings = config["shadow_joint"]["stability"]
    # A separate transit-only valve has no fitted zone gain. Do not ignore
    # its flow or assume a future shut-off. Require a completed closing stroke.
    owners = {config["circuits"][k]["valve"] for z in config["zones"].values()
              for k in z["shadow"]["groups"]}
    if any(c["valve"] not in owners for c in config["circuits"].values()):
        closed = next(iter(snapshots.values())).get("other_closed_seconds")
        if closed is None or closed < settings["closing_minutes"] * 60:
            return None
    revision = sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    first = ceil((now - hour) / _QUARTER)
    hold = (hour + first * _QUARTER - now).total_seconds()
    requested = _slots(reference, hour)
    reference_runs = _valve_runs(requested)
    manual = settings.get("manual_ventilation", False)
    # A CO2 estimate is a scenario, not a sensor contact. Rebuild the joint
    # allocation without the forecast dip, its pause or its recovery allowance.
    measured = snapshots
    if manual:
        measured = {key: state | {"vent": {"status": "unknown"}} for key, state in snapshots.items()}
    try:
        zones, positions, ages, bases = _inputs(config, measured, hour, now, reference, settings, hold)
        recovery = {}
        if minutes := settings.get("ventilation_recovery_minutes"):
            for name, zone in zones.items():
                schedule = config["zones"][name]["shadow"]["schedule"]
                goal = recovery_target(zone, measured[name], schedule, hour, now, minutes)
                if goal:
                    recovery[name] = goal
        goals = {key: goal for key, goal in recovery.items() if goal.deadline}
        if manual or any(any(goal.allowance) or zones[key].timeline for key, goal in goals.items()):
            # Reallocate against the adjusted lower band. The original rolling
            # plan is retained unmodified as the comparison in the report.
            candidates = {name: zone.branch() for name, zone in zones.items()}
            refs = reference["group_flow_lph"]
            requested = _allocate(candidates, refs, config["shadow_joint"])
            _bundle(candidates, requested, refs, config["shadow_joint"])
        args = config, zones, positions, ages, first, reference["group_flow_lph"], goals
        def rebuild(slots, preferred=None):
            return _Schedule(*args).build(slots, preferred)

        fresh = plan = rebuild(requested)
        reports, reserves = {}, {}
        if settings.get("anticipate_ventilation") and not manual:
            reports, reserves = room_reserve.reserves(config, snapshots, zones, hour, now)
            plan, requested = room_reserve.advance(
                plan, requested, reserves, rebuild, lambda candidate: _acceptable(fresh, candidate))

        def acceptable(candidate):
            return _acceptable(fresh, candidate) and room_reserve.no_lost_reserve(reserves, plan, candidate)

        prior = window = comparison = None
        if previous and previous.get("stability", {}).get("revision") == revision:
            age = now - datetime.fromisoformat(previous["calculated_at"])
            if timedelta(0) <= age <= _QUARTER:
                window = _slots(previous, hour)[first:first + 4]
                prior = window[0]
                if plan.slots[first] != prior:
                    # Do not keep heating a zone with no remaining demand.
                    eligible = {k for k in prior if any(k in s for s in requested[first:])}
                    retained = rebuild(requested, eligible)
                    if len(retained.slots[first] ^ prior) < len(plan.slots[first] ^ prior) and acceptable(retained):
                        plan = retained
        if settings.get("stabilize_hour"):
            plan, comparison = stabilize(plan, requested, window, rebuild, acceptable)
        if manual:
            reports, reserves = room_reserve.reserves(config, snapshots, zones, hour, now, bridges=bases)
            # Compare to the stabilized, contact-based schedule. A shift may
            # redistribute later heat but never disturb the entire first hour.
            plan, _ = room_reserve.advance(
                plan, plan.slots, reserves, rebuild,
                lambda candidate: (_acceptable(fresh, candidate) and _acceptable(plan, candidate)
                                   and room_reserve.manual_shift(plan, candidate)))
        unmet, interrupted = plan.interruptions()
        stable = dict(settings, revision=revision, bridge_minutes=hold / 60, previous_used=prior is not None,
                      previous_groups=sorted(prior or ()), revised=prior is not None and prior != plan.slots[first],
                      reference_pump_minutes=reference["pump_minutes"], reference_starts=reference["starts"],
                      unmet_run_groups=unmet, pump_run_interrupted=interrupted,
                      valve_starts=_valve_runs(plan.slots), reference_valve_starts=reference_runs)
        rows = {k: reference["zones"][k] | bases[k] | plan.summary(k, hour) for k in zones}
        for key, goal in recovery.items():
            rows[key]["recovery"] = goal.report(zones[key], plan)
        if comparison:
            stable["hour_comparison"] = comparison
        if reports:
            room_reserve.summarize(plan, reports, reserves)
            for key, row in reports.items():
                rows[key]["floor_reserve"] = row
        return reference | _pump(plan.slots, hour, plan.refs) | dict(zones=rows, stability=stable)
    except OverflowError:
        return None
