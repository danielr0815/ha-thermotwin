"""Passive 24 h shared-pump scenario with a further day of thermal carryover."""

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from math import ceil, fsum
from zoneinfo import ZoneInfo

from . import room_timeline
from .comfort import comfort_ceiling
from .observe_quality import utc_text
from .room_heat_plan import _band, _opening
from .room_shadow import response_hours

_QUARTER = timedelta(minutes=15)
_STEPS = range(96)
_LAGS = tuple(response_hours(0, .25, q / 4) for q in range(193))
_WEIGHTS = tuple(tuple(_LAGS[max(0, h * 4 - q)] for h in range(1, 49)) for q in _STEPS)


def group_flows(config):
    """Sum branches sharing a valve only when every branch has a reference."""
    refs = {}
    circuits = config["circuits"]
    for zone in config["zones"].values():
        for key in zone["shadow"]["groups"]:
            paths = [c.get("flow_lph") for c in circuits.values() if c["valve"] == circuits[key]["valve"]]
            refs[key] = None if None in paths else fsum(paths)
    return refs


def _flow(groups, refs):
    if any(refs[k] is None for k in groups):
        return None
    return fsum(refs[k] for k in groups)


def _fits(groups, key, refs, limits):
    count = limits.get("max_groups")
    if count is not None and len(groups) >= count:
        return False
    limit = limits.get("max_flow_lph")
    if limit is None:
        return True
    flow = _flow((*groups, key), refs)
    return flow is not None and flow <= limit


@dataclass
class _Zone:
    base: list
    ceiling: list
    targets: list
    tail_max: list
    gains: dict
    available: set
    added: list = field(default_factory=lambda: [0.] * 48)
    chosen: dict = field(default_factory=dict)
    timeline: room_timeline.Timeline | None = None
    weights: tuple = _WEIGHTS

    def branch(self):
        """Isolate trial edits while reusing the immutable pulse table."""
        return deepcopy(self, {id(self.weights): self.weights})

    def checks(self):
        if self.timeline:
            return self.timeline.checks()
        return [(timedelta(hours=i + 1), i) for i in range(24)]

    def room_for(self, added):
        return all(b + a <= cap for b, a, cap in zip(self.base, added, self.ceiling))

    def gap(self, goal, i):
        return max(0., self.targets[goal][i] - (self.base[i] + self.added[i]))


def _zone(zone, state, hour, now, *, extra=()):
    rows = state["shadow_plan"]["rows"]
    model = zone["shadow"]
    schedule = model["schedule"]
    tz = ZoneInfo(schedule["timezone"])
    tail = [comfort_ceiling(_band(schedule["periods"], (hour + timedelta(hours=h)).astimezone(tz))[0]["maximum_c"])
            for h in range(25, 49)]
    # Persist the unheated hour-24 reference, never its heated temperature.
    base = [r["baseline_c"] for r in rows] + state.get("tail_baseline", [rows[-1]["baseline_c"]] * 24)
    caps = [comfort_ceiling(r["maximum_c"]) for r in rows] + tail
    vent = state["ventilation"]["3"]
    _, start, close, loss = _opening(hour, vent)
    free = {q for q in range(ceil((now - hour) / _QUARTER), 96)
            if close is None or hour + q * _QUARTER >= close or hour + (q + 1) * _QUARTER <= start}
    if state.get("paused"):
        free.clear()
    targets = [[r[key] + (loss[i] if loss else 0.) if not goal or r["nominal_due"] else float("-inf")
                for i, r in enumerate(rows)] for goal, key in enumerate(("minimum_c", "nominal_c"))]
    result = _Zone(base, [max(b, cap) for b, cap in zip(base, caps)], targets, tail,
                   {k: g["gain_k_per_h"] for k, g in model["groups"].items() if g["gain_k_per_h"]}, free)
    grid = room_timeline.build(schedule, hour, now, base, state.get("indoor"), vent, start, close, loss, extra)
    if grid:
        result.timeline = grid
        result.weights = grid.weights(_WEIGHTS)
        result.base.extend(grid.base)
        result.added.extend([0.] * len(grid.base))
        result.ceiling.extend(max(cap, v) for cap, v in zip(grid.caps, grid.base, strict=True))
        for target, key in zip(targets, ("minimum_c", "nominal_c"), strict=True):
            target.extend([-float("inf")] * 24)
            target.extend(b[key] + drop for b, drop in zip(grid.bands, grid.loss, strict=True))
    return result


def _offer(zone, demand, i, slots, refs, limits):
    best = None
    for q in tuple(zone.available):
        weights = zone.weights[q]
        if not weights[i]:
            continue
        feasible = False
        for key, gain in zone.gains.items():
            if not _fits(slots[q], key, refs, limits):
                continue
            effect = gain * weights[i]
            rank = (min(demand, effect), -effect, refs[key] is not None, q, key)
            if feasible and rank <= best:
                continue
            updated = (a + gain * w for a, w in zip(zone.added, weights))
            if zone.room_for(updated):
                feasible = True
                if best is None or rank > best:
                    best = rank
        if not feasible:
            # Remaining flow capacity and thermal headroom only decrease here.
            zone.available.remove(q)
    return best


def _allocate(zones, refs, limits):
    slots = [set() for _ in _STEPS]
    deadlines = {}
    for name, zone in zones.items():
        for at, i in zone.checks():
            deadlines.setdefault((at, i >= 48), {})[name] = i
    for goal in (0, 1):
        for _, indexes in sorted(deadlines.items()):
            waiting = set(indexes)
            while waiting:
                name = max(waiting, key=lambda z: (zones[z].gap(goal, indexes[z]), z))
                zone = zones[name]
                i = indexes[name]
                demand = zone.gap(goal, i)
                if not demand:
                    break
                choice = _offer(zone, demand, i, slots, refs, limits)
                if choice is None:
                    waiting.remove(name)
                    continue
                q, key = choice[-2:]
                zone.chosen[q] = key
                zone.available.remove(q)
                slots[q].add(key)
                zone.added = [a + zone.gains[key] * w for a, w in zip(zone.added, zone.weights[q])]
    return slots


def _bundle(zones, slots, refs, limits):
    """Move isolated load onto occupied quarters without worsening any target."""
    occupied = {q for q in _STEPS if slots[q]}
    for name in sorted(zones):
        zone = zones[name]
        for q, key in sorted(zone.chosen.items()):
            if len(slots[q]) != 1 or (q - 1 in occupied and q + 1 in occupied):
                continue  # Removing an interior quarter would split a pump run.
            gain = zone.gains[key]
            floors = [min(zone.base[i] + zone.added[i], max(t[i] for t in zone.targets))
                      for i in range(len(zone.targets[0]))]
            for dest in sorted(zone.available & occupied, key=lambda d: (abs(q - d), d)):
                if not _fits(slots[dest], key, refs, limits):
                    continue
                added = [max(0., a + gain * (new - old)) for a, old, new in
                         zip(zone.added, zone.weights[q], zone.weights[dest])]
                if not zone.room_for(added) or any(b + a < floor for b, a, floor in zip(zone.base, added, floors)):
                    continue
                zone.chosen[dest] = zone.chosen.pop(q)
                zone.available.remove(dest)
                zone.added = added
                slots[q].remove(key)
                slots[dest].add(key)
                occupied.remove(q)
                break


def _pump(slots, hour, refs):
    periods = []
    active = parallel = starts = 0
    for q, groups in enumerate(slots):
        if not groups:
            continue
        active += 1
        parallel += len(groups) > 1
        starts += q == 0 or not slots[q - 1]
        if q == 0 or groups != slots[q - 1]:
            periods.append(dict(start=utc_text(hour + q * _QUARTER), groups=sorted(groups),
                                flow_lph=_flow(groups, refs)))
        periods[-1]["end"] = utc_text(hour + (q + 1) * _QUARTER)
    rates = [_flow(groups, refs) for groups in slots]
    return dict(pump_minutes=15 * active, parallel_minutes=15 * parallel, starts=starts, intervals=periods,
                peak_lph=None if None in rates else max(rates), volume_l=None if None in rates else fsum(rates) / 4)


def _summary(zone, hour):
    peak = max(zone.added[24:48])
    out = dict(minutes=len(zone.chosen) * 15,
               min_gap_kh=fsum(zone.gap(0, i) for i in range(24)),
               nominal_gap_kh=fsum(zone.gap(1, i) for i in range(24)),
               peak_tail_k=peak, peak_tail_at=utc_text(hour + timedelta(hours=zone.added.index(peak, 24) + 1)),
               tail_excess_k=max(0., max(zone.base[i] + zone.added[i] - cap for i, cap in enumerate(zone.tail_max, 24))),
               delta_k=zone.added[:48])
    if grid := zone.timeline:
        dry = [b + a for b, a in zip(zone.base, zone.added, strict=True)]
        out.update(grid.report(dry))
        for key in ("min_gap_kh", "nominal_gap_kh"):
            out[key] = fsum(row[key] for row in out["timeline"])
        out["tail_excess_k"] = max(out["tail_excess_k"], max(
            dry[grid.offset + i] - grid.caps[i] for i in range(grid.count - 1, len(grid.times))
        ))
    return out


def joint_plan(*, config, current, hour, now, bundle=True):
    """Compare synchronous zones, never issue or store a control command."""
    hour, now = hour.astimezone(timezone.utc), now.astimezone(timezone.utc)
    if not hour <= now < hour + timedelta(hours=1):
        return None
    independent = set()
    zones = {}
    for name, zone in config["zones"].items():
        state = current.get(name, {})
        plan = state.get("shadow_plan")
        if not plan or plan["anchor"] != utc_text(hour):
            return None
        for segment in plan["intervals"]:
            start, end = ((datetime.fromisoformat(segment[k]) - hour) // _QUARTER for k in ("start", "end"))
            independent.update(range(start, end))
        zones[name] = _zone(zone, state, hour, now)
    refs = group_flows(config)
    limits = config["shadow_joint"]
    slots = _allocate(zones, refs, limits)
    if bundle:
        _bundle(zones, slots, refs, limits)
    return dict(anchor=utc_text(hour), group_flow_lph=refs, independent_minutes=len(independent) * 15,
                max_groups=limits.get("max_groups"), max_flow_lph=limits.get("max_flow_lph"),
                blocked_groups=sorted(k for k in refs if refs[k] is None and limits.get("max_flow_lph") is not None),
                zones={name: _summary(zone, hour) for name, zone in zones.items()},
                **_pump(slots, hour, refs))
