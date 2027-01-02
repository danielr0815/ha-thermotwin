"""Reconstruct bounded outages in the passive SHADOW model's input history."""

from __future__ import annotations

from datetime import timedelta
from itertools import pairwise

from .observe_quality import _Span
from .recorder_merge import RECORDER_HELD, SHADOW_OUTAGE

SHORT_GAP = timedelta(minutes=5)
MAX_GAP = timedelta(minutes=30)
FLOW_SETTLE = timedelta(minutes=10)
RECORDER_OUTAGE_FRAGMENT = SHADOW_OUTAGE | {"missing"}


def span_overlaps(spans, entities, start, end):
    """Yield the exact overlaps of usable spans across all requested entities."""
    streams = [[s for s in spans.get(entity, ()) if s.start < end and start < s.end] for entity in entities]
    if not streams or not all(streams):
        return
    indexes = [0] * len(streams)
    while all(index < len(stream) for index, stream in zip(indexes, streams, strict=True)):
        active = [stream[index] for index, stream in zip(indexes, streams, strict=True)]
        left, right = max(start, *(s.start for s in active)), min(end, *(s.end for s in active))
        if left < right:
            yield left, right, active
        if right >= end:
            break
        for index, span in enumerate(active):
            if span.end == right:
                indexes[index] += 1


def command_value(span):
    if span.unit is None and 0 <= span.value <= 1:
        return span.value
    if span.unit == "%" and 0 <= span.value <= 100:
        return span.value / 100
    return None


def _covered_by_recorder(start, end, recorder_outages):
    return any(left <= start and end <= right for left, right in recorder_outages)


def _outages(blocked, recorder_outages):
    """Coalesce outages, including missing spans proved by bounded Recorder outages."""
    left = right = None
    for span in sorted(blocked, key=lambda span: span.start):
        explicit = span.value is None and (
            span.quality in SHADOW_OUTAGE
            or span.quality == "missing" and _covered_by_recorder(span.start, span.end, recorder_outages)
        )
        if right is not None and (span.start != right or not explicit):
            yield left, right
            left = right = None
        if explicit:
            left = span.start if left is None else left
            right = span.end
    if right is not None:
        yield left, right


def _fragmented_outages(kind, blocked, observed, recorder_outages, by_end, by_start):
    """Use a complete Recorder interval across holes between live outage fragments."""
    for left, right in recorder_outages:
        before, after = by_end.get(left), by_start.get(right)
        if before is None or after is None:
            continue
        if kind == "temperature":
            if before.value != after.value or any(
                span.unit != "°C" or span.quality == RECORDER_HELD for span in (before, after)
            ):
                continue
        else:
            value = command_value(before)
            if value is None or value != command_value(after) or kind == "window" and value not in (0, 1):
                continue
        if any(span.start < right and left < span.end for span in observed):
            continue
        fragments = sorted((span for span in blocked if span.start < right and left < span.end),
                           key=lambda span: span.start)
        if (
            any(span.quality == "missing" for span in fragments)
            and all(a.end <= b.start for a, b in pairwise(fragments))
            and all(
                left <= span.start < span.end <= right
                and span.value is None and span.quality in RECORDER_OUTAGE_FRAGMENT
                for span in fragments
            )
        ):
            yield left, right


def _fully_on(spans, start, end):
    cursor = start
    for span in spans:
        if span.end <= cursor:
            continue
        if span.start > cursor or span.origin != "observed" or command_value(span) != 1:
            return False
        if span.end >= end:
            return True
        cursor = span.end
    return False


def _replacements(kind, left, right, before, after):
    if any(s.origin != "observed" or s.value is None for s in (before, after)):
        return (), False
    uncertain = right - left > SHORT_GAP
    if kind == "temperature":
        if any(s.unit != "°C" or s.quality == RECORDER_HELD for s in (before, after)):
            return (), False
        quality = "shadow_uncertain" if uncertain else "shadow_reconstructed"
        return (_Span(left, right, before.value, "°C", quality, "estimated", after.value),), uncertain

    a, b = command_value(before), command_value(after)
    if a is None or b is None or kind == "window" and (a not in (0, 1) or b not in (0, 1)):
        return (), False
    uncertain |= a != b
    quality = "shadow_uncertain" if uncertain else "shadow_reconstructed"
    if a == b or kind == "window":
        return (_Span(left, right, max(a, b), None, quality, "estimated"),), uncertain
    midpoint = left + (right - left) / 2
    return tuple(_Span(start, end, value, None, quality, "estimated")
                 for start, end, value in ((left, midpoint, a), (midpoint, right, b))
                 if start < end), uncertain


def coverage_gaps(observed, start, end, usable):
    """Find uncovered intervals and whether comparable evidence surrounds them."""
    cursor = start
    before = False
    for span in observed:
        if not usable(span):
            continue
        if span.end <= start:
            before = True
            continue
        if cursor < min(span.start, end):
            yield cursor, min(span.start, end), before, True
        if span.end >= end:
            return
        cursor = max(cursor, span.end)
        before = True
    if cursor < end:
        yield cursor, end, before, False


def reconstruct(config, spans, evidence, start, end, *, diagnostic=None):
    """Return a separate model history and report every reconstructed signal outage."""
    circuits = config["circuits"].values()
    valves = {circuit["valve"] for circuit in circuits}
    pump = config["pump"]
    windows = set(config["contacts"]).union(*(zone["windows"] for zone in config["zones"].values()))
    temperatures = {config["outdoor"], config["fallback_outdoor"], config["hall"]}
    for zone in config["zones"].values():
        temperatures.update((zone["indoor"], zone["neighbor"]))
    pipe_valves = {config["supply"]: valves}
    for circuit in circuits:
        pipe_valves.setdefault(circuit["return_sensor"], set()).add(circuit["valve"])
    kinds = dict.fromkeys(temperatures | pipe_valves.keys(), "temperature")
    kinds.update(dict.fromkeys(windows, "window"))
    kinds.update(dict.fromkeys(valves | {pump}, "command"))

    shadow = dict(spans)
    summary = {"count": 0, "uncertain": 0, "max_seconds": 0.0}
    for entity in sorted(kinds.keys() - {None}):
        kind = kinds[entity]
        observed = spans.get(entity, ())
        invalid = evidence.blocked.get(entity, ())
        if not invalid:
            continue
        by_end = {span.end: span for span in observed}
        by_start = {span.start: span for span in observed}
        estimated = []
        fragmented_outages = list(_fragmented_outages(
            kind, invalid, observed, evidence.shadow_fragmented_outages.get(entity, ()), by_end, by_start,
        )) if entity not in pipe_valves else []
        remaining = (span for span in invalid if not _covered_by_recorder(span.start, span.end, fragmented_outages))
        outages = _outages(remaining, evidence.shadow_raw_outages.get(entity, ()))
        for left, right in sorted([*outages, *fragmented_outages]):
            if right <= start or end <= left:
                continue
            # A primary outage can already contain backup estimates. Never
            # integrate that interval twice or interpolate from estimated edges.
            if any(s.start < right and left < s.end for s in observed):
                continue
            before, after = by_end.get(left), by_start.get(right)

            def blocked(detail):
                if diagnostic is not None:
                    diagnostic(entity, "reconstruction_blocked", max(left, start), min(right, end),
                               detail, "before" if before else "no_before", "after" if after else "no_after")

            duration = right - left
            if end <= right:
                blocked("gap_open")
                continue
            if not timedelta(0) < duration <= MAX_GAP:
                blocked("gap_too_long")
                continue
            if before is None or after is None:
                blocked("missing_adjacent_evidence")
                continue
            if not any(
                lower < left and right < upper for lower, upper in evidence.gap_bounds.get(entity, ())
            ):
                blocked("binding_boundary")
                continue
            if entity in pipe_valves:
                settled = left - FLOW_SETTLE
                if not _fully_on(spans.get(pump, ()), settled, right) or not any(
                    _fully_on(spans.get(valve, ()), settled, right) for valve in pipe_valves[entity]
                ):
                    blocked("flow_unverified")
                    continue
            replacement, uncertain = _replacements(kind, left, right, before, after)
            if replacement:
                estimated.extend(replacement)
                summary["count"] += 1
                summary["uncertain"] += uncertain
                summary["max_seconds"] = max(summary["max_seconds"], duration.total_seconds())
            else:
                blocked("incompatible_adjacent_evidence")
        if estimated:
            shadow[entity] = sorted([*observed, *estimated], key=lambda span: span.start)
    return shadow, summary
