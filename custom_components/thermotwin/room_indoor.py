"""Causal indoor temperature estimates for the passive room model only."""

from dataclasses import replace
from datetime import timedelta
from statistics import median

from .recorder_merge import _uncovered
from .room_gaps import command_value, span_overlaps
from .room_hydronics import _chronological, _command_spans

_HISTORY = timedelta(hours=13)
_QUIET = timedelta(minutes=10)
_MAX_DRIFT_K = 0.25
_MAX_OFFSET_K = 2.
_DISAGREEMENT_K = 0.75


def _temperatures(samples, start, end):
    """Keep actual fresh steps only. The source binding already bounds their age."""
    for s in _chronological(samples):
        if s.start < end and start < s.end:
            if s.start < start or s.end > end:
                s = replace(s, start=max(start, s.start), end=min(end, s.end),
                            measurement_at=s.measurement_at or s.start)
            yield s


def _dated(s):
    # A source change that splits a span is not a new measurement.
    return s if s.measurement_at else replace(s, measurement_at=s.start)


def _without_startup_zero(rows, other):
    """Suppress a zero only during direct contradiction by plausible room air."""
    if all(s.value != 0 for s in rows):
        return rows
    # Use the observer's indoor range and require more than 5 K disagreement.
    conflicting = [s for s in other if 5 < s.value <= 35]
    zero = _uncovered((_dated(s) for s in rows if s.value == 0), conflicting)
    return sorted([*(s for s in rows if s.value != 0), *zero], key=lambda s: s.start)


def _pairs(streams, primary, backup, windows, start, end):
    """One vote per independent pair, only after a quiet, fully closed interval."""
    if not windows:
        return
    until = None
    last = None
    for left, right, (p, b, *_) in span_overlaps(streams, [primary, backup, *windows], start, end):
        if left != until:
            closed_since = left
        if left != until or max(abs(p.value - ref_p), abs(b.value - ref_b)) > _MAX_DRIFT_K:
            since, ref_p, ref_b = left, p.value, b.value
        until = right
        at = max(left, since + _QUIET)
        measured = p.measurement_at or p.start, b.measurement_at or b.start
        if at > right or min(measured) < closed_since or abs(measured[0] - measured[1]) > _QUIET:
            continue
        if last and (measured[0] <= last[0] or measured[1] <= last[1]):
            continue
        yield at, p.value - b.value
        last = measured
        since, ref_p, ref_b = at, p.value, b.value


def _offset(pairs, cutoff):
    """Learn only from completed comparisons preceding the gap being filled."""
    values = [value for at, value in pairs if at <= cutoff]
    if len(values) < 3:
        return None
    center = median(values)
    if abs(center) > _MAX_OFFSET_K or median(abs(x - center) for x in values) > _MAX_DRIFT_K:
        return None
    return center


def fuse(config, spans, anchor):
    """Return separate model inputs and current provenance for dual-sensor zones."""
    result, status = dict(spans), {}
    start = anchor - _HISTORY
    for key, zone in config["zones"].items():
        backup = zone.get("indoor_backup")
        if not backup:
            continue
        primary, windows = zone["indoor"], zone["windows"]
        raw_p, raw_b = (list(_temperatures(spans.get(k, ()), start, anchor)) for k in (primary, backup))
        streams = {primary: _without_startup_zero(raw_p, raw_b), backup: _without_startup_zero(raw_b, raw_p)}
        for w in windows:
            streams[w] = [s for s in _command_spans(spans.get(w, ())) if command_value(s) == 0]
        pairs = list(_pairs(streams, primary, backup, windows, start, anchor))
        estimates = []
        for s in _uncovered(map(_dated, streams[backup]), streams[primary]):
            offset = _offset(pairs, s.start)
            estimates.append(replace(s, value=s.value + (offset or 0.), origin="estimated",
                                     quality="indoor_backup" if offset is not None else "indoor_backup_raw"))
        result[primary] = sorted([*streams[primary], *estimates], key=lambda s: s.start)

        p, b = (rows[-1] if rows and rows[-1].end == anchor else None
                for rows in (streams[primary], streams[backup]))
        offset = _offset(pairs, anchor)
        difference = None
        if raw_p and raw_b and raw_p[-1].end == raw_b[-1].end == anchor:
            difference = abs(raw_p[-1].value - raw_b[-1].value - (offset or 0.))
        status[key] = dict(
            source="primary" if p else "backup" if b else "missing",
            entity_id=primary if p else backup if b else None,
            offset_k=offset, pairs=len(pairs), disagreement_k=difference,
            uncertain=p is None or (difference is not None and difference > _DISAGREEMENT_K),
            calibrated=offset is not None, used_backup=bool(estimates),
        )
    return result, status


def current_temperature(zone, measured, anchor, reading, source):
    """Estimate at the forecast origin only. Never rewrite a historical interval."""
    from .room_sensor_physics import estimate

    if source is None:
        return reading.value if reading else None
    start = anchor - _HISTORY
    primary, backup = (list(_temperatures(measured.get(zone[k], ()), start, anchor))
                       for k in ("indoor", "indoor_backup"))
    fit = estimate(_without_startup_zero(primary, backup), _without_startup_zero(backup, primary),
                   anchor, source["offset_k"])
    source["response"] = fit
    if reading is None:
        return None
    if source["source"] == "backup" and fit["status"] == "applied":
        return reading.value + fit["correction_k"]
    return reading.value
