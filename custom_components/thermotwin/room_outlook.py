"""Read-only, rolling estimates. Never an input to control or settlement."""

from datetime import timedelta
from math import isfinite

from .observe_quality import utc_text
from .recorder_merge import RECORDER_HELD
from .room_gaps import command_value, span_overlaps
from .room_phases import heat_phase
from .room_balance import project
from .room_shadow import instantaneous_response
from .room_thermal import predict

HOUR = timedelta(hours=1)
MINUTES = (*range(0, 61, 5), *range(75, 181, 15), *range(210, 361, 30), *range(420, 1441, 60))


def _history(spans, start, now):
    """Retain the actual boundaries of gaps, including sub-minute restarts."""
    points = []
    end = start
    for s in spans:
        if s.origin == "estimated" or s.unit != "°C" or s.quality == RECORDER_HELD or s.end <= start or s.start >= now:
            continue
        left, right = max(start, s.start), min(s.end, now)
        if left > end:
            points.append([utc_text(end), None])
        points.append([utc_text(left), s.value])
        end = right
        points.append([utc_text(end), s.value])
    if end < now:
        points.append([utc_text(now), None])
    return points


def _events(spans, groups, start, now, *, contact=False):
    intervals = []
    for entities in groups:
        for left, right, samples in span_overlaps(spans, entities, start, now):
            if (command_value(samples[0]) == 1 if contact else all(command_value(s) for s in samples)):
                intervals.append((left, right))
    merged = []
    for left, right in sorted(intervals):
        if merged and left <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(right, merged[-1][1])
        else:
            merged.append((left, right))
    return merged


def _estimate(knots, hour):
    for (a, x), (b, y) in zip(knots, knots[1:]):
        if hour <= b:
            return x + (y - x) * (hour - a) / (b - a)
    return knots[-1][1]


def timeline(config, zone, spans, now, indoor, features, opened, pump, valves, closed_at, *, outdoor=None):
    start = now - 6 * HOUR
    heat = _events(spans, [(config["pump"], v) for v in valves], start, now)
    air = _events(spans, [(w,) for w in zone["windows"]], start, now, contact=True)
    phase = "idle"
    if opened:
        phase = "ventilating"
    elif opened is None or pump is None or None in valves.values():
        phase = "unknown"
    elif closed_at and now - closed_at < HOUR:
        phase = "recovery"
    elif pump and any(valves.values()):
        phase = "heating"
    elif heat and now - heat[-1][1] <= 4 * HOUR:
        phase = "cooling"
    witnessed = None
    if phase in ("heating", "cooling"):
        witnessed = heat_phase(spans, config["pump"], valves, now)
        if witnessed == "startup":
            phase = witnessed
        elif witnessed is None:
            phase = "unknown"
    result = dict(as_of=utc_text(now), measured=_history(spans.get(zone["indoor"], ()), start, now),
                  forecast=[], phase=phase, method="reduced",
                  events=[dict(start=utc_text(a), end=utc_text(b), kind=kind)
                          for kind, periods in (("heating", heat), ("ventilating", air)) for a, b in periods])
    if indoor is None:
        return result
    if "physics" in config and outdoor is not None and phase in ("startup", "heating", "cooling", "idle"):
        curve = project(config, zone, spans, now, indoor, outdoor, pump, valves, MINUTES)
        if curve is not None:
            result["method"] = "physical"
            result["forecast"] = [[utc_text(now + timedelta(minutes=m)), round(t, 4)]
                                  for m, t in zip(MINUTES, curve, strict=True)]
            return result
    shadow = zone.get("shadow")
    models = shadow["baseline"] if shadow else zone["models"]
    # Recompute increments at the observed air temperature. The trailing
    # frames already include past heat and ventilation, including recovery.
    knots = [(0., indoor)]
    gain = 0.
    limit = 3
    if features:
        for h in sorted(models, key=int):
            value = predict(indoor, features, models[h])
            if isfinite(value):
                knots.append((int(h), value))
        if len(knots) > 1:
            limit = knots[-1][0]
            result["method"] = "thermal"
            if shadow and pump and None not in valves.values():
                gain = pump * sum(group["gain_k_per_h"] * valves[config["circuits"][key]["valve"]]
                                  for key, group in shadow["groups"].items())
    if not isfinite(gain):
        return result
    for minute in MINUTES:
        if minute > limit * 60:
            break
        hour = minute / 60
        value = _estimate(knots, hour) + gain * instantaneous_response(0, 1, hour)
        if not isfinite(value):
            result["forecast"].clear()
            break
        result["forecast"].append([utc_text(now + timedelta(minutes=minute)), round(value, 4)])
    return result
