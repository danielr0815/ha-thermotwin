"""Optional, passive occupancy residual for the rolling SHADOW baseline."""
from __future__ import annotations

from datetime import timedelta

from .observe_quality import PRESENCE_STATES
from .room_shadow import HORIZONS


def validate(raw, zones, entity, number):
    """Keep the contact partition explicit. A sensor may contribute only once."""
    if not isinstance(raw, dict) or raw.keys() - {"sensors", "shared", "state", "gains_k"}:
        raise ValueError("Invalid presence options")
    sensors, gains = raw.get("sensors"), raw.get("gains_k")
    if (not isinstance(sensors, dict) or not sensors or not sensors.keys() <= zones.keys()
            or not isinstance(gains, dict) or gains.keys() != sensors.keys()):
        raise ValueError("Presence requires contacts and gains for the same configured zones")
    used = set()

    def contacts(items, minimum):
        if not isinstance(items, list) or not minimum <= len(items) <= 32:
            raise ValueError("Expected a list of presence contacts")
        for item in items:
            if not entity(item).startswith("binary_sensor.") or item in used:
                raise ValueError("Presence contacts must be unique binary sensors")
            used.add(item)
        return sorted(items)

    result = dict(sensors={k: contacts(v, 1) for k, v in sensors.items()},
                  shared=contacts(raw.get("shared", []), 0), gains_k={})
    if "state" in raw:
        if not entity(raw["state"]).startswith("sensor."):
            raise ValueError("Presence state requires a sensor")
        result["state"] = raw["state"]
    for key, values in gains.items():
        if not isinstance(values, dict) or values.keys() != set(HORIZONS):
            raise ValueError("Expected presence gains for every horizon")
        result["gains_k"][key] = {h: number(values[h], 0, 1) for h in HORIZONS}
    return result


def _minutes(intervals):
    """Measure the union, even with multiple detectors or simultaneous motion."""
    end = None
    total = timedelta()
    for left, right in sorted(intervals):
        if end is None or end < left:
            end = left
        if right > end:
            total += right - end
            end = right
    return total.total_seconds() / 60


def _active(spans, start, now):
    cursor = start
    active = []
    for span in spans:
        left, right = max(span.start, start), min(span.end, now)
        if left >= right:
            continue
        if left != cursor or span.value not in (0, 1):
            return None
        if span.value == 1:
            active.append((left, right))
        cursor = right
    return active if cursor == now else None


def activity_weight(local, apartment, occupancy):
    """Provisional centred activity proxy, not a head count or a heat measurement."""
    # Suppress isolated short pulses. Household status gates the quiet end
    # only. Sustained contrary activity invalidates a vacation assumption.
    if occupancy == "vacation":
        return 0. if apartment > 4 else -.4
    score = .7 * min(1., max(0., local - 4) / 26) + .3 * min(1., max(0., apartment - 4) / 41)
    weight = score - .2
    return max(0., weight) if occupancy in ("home", "visit") else weight


def observe(options, spans, now):
    """Use only the last complete hour ending at the request, without gap repair."""
    start = now - timedelta(hours=1)
    states = spans.get(options.get("state"), ())
    code = next((s.value for s in reversed(states) if s.start < now <= s.end), None)
    occupancy = next((k for k, v in PRESENCE_STATES.items() if v == code), "unknown")
    sensors = options["sensors"]
    contacts = [e for items in sensors.values() for e in items] + options["shared"]
    ranges = {e: _active(spans.get(e, ()), start, now) for e in contacts}
    complete = all(v is not None for v in ranges.values())
    apartment = _minutes(p for items in ranges.values() for p in items) if complete else None
    conflict = complete and occupancy == "vacation" and apartment > 4
    result = {}
    for key, items in sensors.items():
        local = (_minutes(p for e in items for p in ranges[e])
                 if all(ranges[e] is not None for e in items) else None)
        weight = activity_weight(local, apartment, occupancy) if complete else 0.
        result[key] = dict(
            status="conflict" if conflict else "available" if complete else "missing",
            occupancy=occupancy, active_minutes=local, shared_minutes=apartment, weight=weight,
            delta_k={h: gain * weight for h, gain in options["gains_k"][key].items()},
        )
    return result
