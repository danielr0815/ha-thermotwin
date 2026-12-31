"""Causal heat phase identification."""

from datetime import timedelta

from .room_gaps import command_value, span_overlaps

HOUR = timedelta(hours=1)


def heat_phase(spans, pump, valves, now):
    """Trace the latest continuous zone request back to a witnessed edge.

    A gap cannot prove a start or a stop. A switch between simultaneous
    circuits does not restart the zone clock. Partial duty remains a request.
    """
    cursor = now
    runs = []
    for left, right, samples in span_overlaps(spans, [pump, *valves], now - 5 * HOUR, now):
        values = [command_value(s) for s in samples]
        if left != cursor or None in values:
            runs.clear()
        cursor = right
        if None in values:
            continue
        active = bool(values[0] and any(values[1:]))
        if not runs or runs[-1][0] != active:
            runs.append((active, left))
    if cursor != now or not runs:
        return None
    active, since = runs[-1]
    if active:
        if now - since >= HOUR:
            return "heating"
        return "startup" if len(runs) > 1 else None
    return "cooling" if len(runs) > 1 and now - since <= 4 * HOUR else None
