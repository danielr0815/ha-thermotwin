"""Passive water, screed and effective room storage balance. Units h, W, Wh, K."""

from collections import Counter
from datetime import timedelta
from math import pi

from . import room_transfer
from .recorder_merge import RECORDER_HELD
from .room_gaps import command_value, span_overlaps
from .room_hydronics import _chronological

LIMITS = {
    "open_min": (.1, 60), "close_min": (.1, 60),
    "supply_c": (5, 65), "inner_mm": (1, 50), "fallback_lph": (.01, 2000),
    "pipe_w_mk": (.01, 100), "surface_w_m2k": (.01, 100),
    "floor_wh_m2k": (.1, 1000), "room_wh_m2k": (.1, 1000), "loss_w_m2k": (0, 100),
}
MIN = timedelta(minutes=1)


def validate(raw, number):
    if raw.keys() != LIMITS.keys():
        raise ValueError("Incomplete or unknown heat balance parameters")
    return {k: number(raw[k], *bounds) for k, bounds in LIMITS.items()}


def stroke(position, target, minutes, params):
    """End and interval mean of a rate-limited stroke, including time at rest."""
    duration = params["open_min" if target > position else "close_min"]
    moving = min(minutes, abs(target - position) * duration)
    end = target if moving < minutes else position + (1 if target > position else -1) * moving / duration
    return end, end + (position - end) * moving / (2 * minutes)


def step(state, branches, flows, hours, area, params, outside, measured=None):
    """Implicit Euler. Eliminate water and room temperatures into one floor equation."""
    water, floor, room = state
    surface = area * params["surface_w_m2k"]
    loss = area * params["loss_w_m2k"]
    cr = area * params["room_wh_m2k"] / hours
    cf = area * params["floor_wh_m2k"] / hours
    if measured is None:
        a = (cr * room + loss * outside) / (cr + surface + loss)
        b = surface / (cr + surface + loss)
    else:
        a, b = measured, 0.
    rhs, diagonal = cf * floor + surface * a, cf + surface * (1 - b)
    terms = []
    for temp, (valve, capacity, link, rated) in zip(water, branches, strict=True):
        cw = capacity / hours
        flow = rated * flows[valve]
        total = cw + link + flow
        x, y = (cw * temp + flow * params["supply_c"]) / total, link / total
        terms.append((x, y))
        rhs += link * x
        diagonal += link * (1 - y)
    floor = rhs / diagonal
    return [x + y * floor for x, y in terms], floor, a + b * floor


def history_start(spans, entities, now):
    """Use only the uninterrupted tail, never reconstruct a missing command."""
    start = now - 720 * MIN
    for entity in entities:
        cursor = now
        for s in reversed(spans.get(entity, ())):
            if s.start >= cursor:
                continue
            if s.end < cursor or command_value(s) is None:
                break
            cursor = s.start
            if cursor <= start:
                break
        start = max(start, cursor)
    return start


def supply_history(config, spans, valves, start, now):
    """Measured mixed supply only after uninterrupted full demand on one path."""
    supply = config.get("supply")
    if not supply:
        return
    eligible = []
    for valve in valves:
        eligible.extend(room_transfer.settled_runs(config, spans, valve, start, now))
    # Scan both streams in order. Never extend a reading across a command gap.
    samples = list(_chronological(spans.get(supply, ())))
    intervals = []
    index = 0
    for left, right, ready in sorted(eligible):
        while index < len(samples) and samples[index].end <= left:
            index += 1
        j = index
        while j < len(samples) and samples[j].start < right:
            sample = samples[j]
            if (sample.measurement_at or sample.start) >= ready and 5 <= sample.value <= 60:
                intervals.append((max(left, sample.start), min(right, sample.end), sample.value))
            j += 1
    # Parallel circuits qualify the same sensor. A shorter overlapping run
    # must not truncate an observation still supported by another circuit.
    merged = []
    for left, right, value in sorted(intervals):
        if merged and left <= merged[-1][1] and value == merged[-1][2]:
            a, b, _ = merged[-1]
            merged[-1] = a, max(b, right), value
        else:
            merged.append((left, right, value))
    yield from merged


def project(config, zone, spans, now, indoor, outdoor, pump, valves, minutes):
    """Replay up to twelve hours with measured room boundary, then release the room node."""
    p = config["physics"]
    area = zone["area_m2"]
    branches = []
    counts = Counter(c["valve"] for c in config["circuits"].values())
    for key, path in zone["paths"].items():
        if not path["own"]:
            continue
        circuit = config["circuits"][key]
        valve = circuit["valve"]
        if valve not in valves:
            return None
        length = path["meters"]
        litres = pi * (p["inner_mm"] / 2) ** 2 * length / 1000
        flow = circuit["flow_lph"]
        if flow is None and "flow_by_stage_lph" not in circuit:
            flow = p["fallback_lph"] / counts[valve]
        branches.append((valve, 1.163 * litres, length * p["pipe_w_mk"], None if flow is None else 1.163 * flow * path["fraction"]))
    cursor = history_start(spans, [config["pump"], *valves], now)
    if now - cursor < 240 * MIN:
        return None
    unknown = {v for v, _, _, rate in branches if rate is None}
    if unknown:
        # Even a partially open branch with an unknown rate makes its heat
        # input indeterminate. Never substitute another pressure stage.
        branches = [(v, capacity, link, rate or 0.) for v, capacity, link, rate in branches]
    supply = supply_history(config, spans, valves, cursor, now)
    mixed = next(supply, None)
    transfer = p.get("transfer")
    boundaries = {}
    if transfer:
        # Equal sensor and pipe settings can still represent distinct zone
        # keys. Only accept detached copies when their mapping is unambiguous.
        zone_key = next((k for k, z in config["zones"].items() if z is zone), None)
        if zone_key is None:
            matches = [k for k, z in config["zones"].items() if z == zone]
            if len(matches) != 1:
                return None
            zone_key = matches[0]
        p = p | transfer.get("room_by_zone", {}).get(zone_key, {})
        p = p | {"surface_w_m2k": transfer["surface_by_zone"].get(zone_key, p["surface_w_m2k"])}
        keys = [k for k, part in zone["paths"].items() if part["own"]]
        weights = transfer["weights"].get(zone_key) or {k: zone["paths"][k]["meters"] for k in keys}
        total = sum(weights.values())
        branches = [(*branch, area * weights[k] / total, k) for k, branch in zip(keys, branches, strict=True)]
        for a, b, key, value in room_transfer.return_history(config, keys, spans, cursor, now):
            boundaries.setdefault(a, {})[key] = value
            boundaries.setdefault(b, {})[key] = None
    changes = iter(sorted(boundaries))
    change = next(changes, None)
    outlets = {}
    positions = {}
    history = iter(s for s in spans.get(zone["indoor"], ())
                   if s.unit == "°C" and s.quality != RECORDER_HELD and s.end > cursor and s.start < now)
    sample = next(history, None)
    air = sample.value if sample else indoor
    state = ([(air, air, air)] * len(branches), air) if transfer else ([air] * len(branches), air, air)
    advance = room_transfer.step if transfer else step
    for left, right, samples in span_overlaps(spans, [config["pump"], *valves], cursor, now):
        calls = [command_value(s) for s in samples]
        if left != cursor or None in calls:
            return None
        while cursor < right:
            while mixed and mixed[1] <= cursor:
                mixed = next(supply, None)
            end = min(right, cursor + 5 * MIN)
            if mixed:
                end = min(end, mixed[0] if mixed[0] > cursor else mixed[1])
            if change == cursor:
                outlets.update(boundaries[change])
                change = next(changes, None)
            if change is not None:
                end = min(end, change)
            while sample and sample.end <= cursor:
                sample = next(history, None)
            air = sample.value if sample and sample.start <= cursor else None
            dt = (end - cursor) / MIN
            flows = {}
            for v, demand in zip(valves, calls[1:], strict=True):
                positions[v], mean = stroke(positions.get(v, demand), demand, dt, p)
                flows[v] = mean * calls[0]
            if any(flows[v] for v in unknown):
                return None
            boundary = p if not mixed or mixed[0] > cursor else p | {"supply_c": mixed[2]}
            if transfer:
                state = advance(state, branches, flows, dt / 60, area, boundary, outdoor, air, outlets)
            else:
                state = advance(state, branches, flows, dt / 60, area, boundary, outdoor, air)
            cursor = end
    if cursor != now:
        return None
    if mixed and mixed[1] == now:
        p = p | {"supply_c": mixed[2]}
    state = (*state[:-1], indoor)
    result = []
    elapsed = 0
    for minute in minutes:
        while elapsed < minute:
            dt = min(5, minute - elapsed, 60 - elapsed if elapsed < 60 else 5)
            flows = {}
            for v, demand in valves.items():
                positions[v], mean = stroke(positions[v], demand if elapsed < 60 else 0, dt, p)
                flows[v] = pump * mean if elapsed < 60 else 0.
            if any(flows[v] for v in unknown):
                return None
            state = advance(state, branches, flows, dt / 60, area, p, outdoor)
            elapsed += dt
        result.append(state[-1])
    return result
