"""Observed shared airing and a conditional manual-ventilation scenario in SHADOW."""

from datetime import datetime, timedelta
from math import expm1, fsum, log
from collections import Counter

from . import room_rewarming
from .observe_quality import utc_text
from .recorder_merge import RECORDER_RAW, USABLE
from .room_gaps import command_value, span_overlaps
from .room_shadow import response_hours

_HOUR = timedelta(hours=1)
_QUALITY = USABLE | {RECORDER_RAW}


def _observed(span):
    return span.origin == "observed" and span.quality in _QUALITY and span.value is not None


def _episode(spans, windows, now):
    """Last proven local opening. A gap resets the evidence, a second pane does not."""
    start = now - 12 * _HOUR
    cursor, previous = start, None
    opened = closed = None
    for left, right, active in span_overlaps(spans, windows, start, now):
        values = [command_value(s) if _observed(s) else None for s in active]
        current = any(values) if all(v in (0, 1) for v in values) else None
        if left != cursor or current is None:
            previous = opened = closed = None
        if current and previous is False:
            opened, closed = left, None
        elif current is False and previous:
            closed = left
        cursor, previous = right, current
    return (opened, closed) if cursor == now and opened is not None else (None, None)


def _overlap(others, start, end):
    """Count directly overlapping zones and the union of their exposure once."""
    peers = set()
    minutes = 0.
    cursor = start
    for left, right, key in others:
        if left >= end:
            break
        if right <= start:
            continue
        peers.add(key)
        until = min(right, end)
        minutes += max(0., (until - max(cursor, left)).total_seconds() / 60)
        cursor = max(cursor, until)
    return len(peers), minutes


def _temperature(span):
    return _observed(span) and span.unit == "°C"


def _elapsed(samples, hour, now):
    """Return the contribution of the already measured part of the target hour."""
    cursor, integral = hour, 0.
    for sample in samples:
        left, right = max(hour, sample.start), min(now, sample.end)
        if left >= right:
            continue
        if left != cursor or not _temperature(sample):
            return None
        integral += sample.integral(left, right) / 3600
        cursor = right
    return integral if cursor == now else None


def observe(config, snapshots, spans, hour, now):
    """Attach evidence only to participants, using original contacts before gap repair."""
    zones = config["zones"]
    grace = timedelta(minutes=config["shadow_joint"]["stability"]["ventilation_recovery_minutes"])
    intervals = sorted((s.start, min(now, s.end), key)
                       for key, zone in zones.items() for contact in zone["windows"]
                       for s in spans.get(contact, ())
                       if s.start < now and s.end > s.start and _observed(s) and command_value(s) == 1)
    for key, zone in zones.items():
        state = snapshots.get(key)
        if not state:
            continue
        opened, closed = _episode(spans, zone["windows"], now)
        if opened is None or (closed and now > closed + grace):
            continue
        if closed != state["last_window_closed_at"] or (closed is None) != (state["window"] == "open"):
            continue
        count, minutes = _overlap((r for r in intervals if r[2] != key), opened, closed or now)
        if not count:
            continue
        samples = spans.get(zone["indoor"], ())
        before = next((s for s in reversed(samples) if s.start < opened <= s.end), None)
        current = next((s for s in reversed(samples) if s.start < now <= s.end), None)
        gap = elapsed = None
        if (before and current and _temperature(before) and _temperature(current)
                and (current.measurement_at or current.start) >= opened):
            gap = max(0., before.value - current.value)
            elapsed = _elapsed(samples, hour, now)
        state["shared_ventilation"] = dict(
            status="recovery" if closed else "open", zones=count + 1, overlap_minutes=minutes,
            opened_at=utc_text(opened), closed_at=utc_text(closed) if closed else None, residual_k=gap,
        )
        state["airing_elapsed"] = ((now - hour) / _HOUR, elapsed)
        if closed and gap and (profile := config["shadow_joint"].get("shared_rewarming")):
            state["airing_rewarming"] = (
                (now - closed).total_seconds() / 60, room_rewarming.Rewarming(**profile),
            )


def adjustment(snapshot, base):
    """Substitute one short-lived measurement anchor for the old hourly dip.

    Retain weather, heat pulses, slab and activity separately. Anchor the
    observed residual at *now*. The default half-life is one hour.
    """
    event = snapshot["shared_ventilation"]
    delta = [0.] * 48
    gap = event["residual_k"]
    if gap is None:
        return delta
    elapsed, measured = snapshot["airing_elapsed"]
    indoor = snapshot["vent_indoor_c"]
    recovering = event["status"] == "recovery"
    for i in range(2 if recovering else 1):
        previous = base[i] + snapshot["dip"] * .5**i
        if i == 0 and measured is not None:
            delta[i] = measured - elapsed * previous
        left, right = max(0., i - elapsed), i + 1 - elapsed
        duration = right - left
        # Mean remaining deficit on [left, right]. While open, withhold
        # any recovery credit. Ease back to the original model in hour two.
        if not recovering:
            regained = 0.
        elif curve := snapshot.get("airing_rewarming"):
            age, profile = curve
            regained = gap * duration - room_rewarming.integral(gap, age, 60 * left, 60 * right, profile) / 60
        else:
            remaining = 2 ** -left * -expm1(-log(2) * duration) / log(2)
            regained = gap * (duration - remaining)
        weight = 1. if i == 0 else .5
        delta[i] += weight * ((indoor - previous) * duration + regained)
    return delta


def replaced_heat(snapshot, pulses):
    """The measured temperature integral already contains the past part of every pulse."""
    elapsed, measured = snapshot["airing_elapsed"]
    if measured is None or not elapsed:
        return 0.
    return fsum(power * response_hours(left, right, elapsed) for left, right, power in pulses)


def scenarios(snapshots, zones, now):
    """Align independently expected overlapping manual openings for reserve checks only."""
    sources = Counter(zone.get("co2") for zone in zones.values() if zone.get("co2"))
    candidates = {}
    result = {}
    for key, state in snapshots.items():
        vent = state["vent"]
        if state["window"] == "open" or vent["status"] != "expected":
            continue
        start = datetime.fromisoformat(vent["threshold_at"])
        if start <= now:
            continue
        presence = state.get("presence", {})
        if presence.get("status") == "available" and presence.get("occupancy") == "vacation":
            result[key] = {"status": "away"}
            continue
        if (vent.get("duration_min") and (vent.get("drop_k") or 0.) > 0
                and vent.get("recovery_k") is not None and vent["recovery_k"] >= 0):
            if sources[zones[key].get("co2")] > 1:
                continue
            candidates[key] = start, start + timedelta(minutes=vent["duration_min"])
    for key, (start, end) in sorted(candidates.items(), key=lambda item: item[1][0]):
        if key in result:
            continue
        # Require a common intersection. A chain of overlaps is insufficient.
        group = [k for k, (t, _) in candidates.items() if k not in result and start <= t < end]
        stop = min(candidates[k][1] for k in group)
        group = [k for k in group if candidates[k][0] < stop]
        if len(group) > 1:
            for k in group:
                result[k] = dict(status="expected", zones=len(group), opening=utc_text(start))
    return result
