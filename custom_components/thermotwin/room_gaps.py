"""Reconstruct bounded outages in the passive SHADOW model's input history."""

from __future__ import annotations

from datetime import timedelta

from .observe_quality import _Span
from .recorder_merge import RECORDER_HELD

SHORT_GAP = timedelta(minutes=5)
MAX_GAP = timedelta(minutes=30)
FLOW_SETTLE = timedelta(minutes=10)
OUTAGE = {"unavailable", "unknown"}


def command_value(span):
    if span.unit is None and 0 <= span.value <= 1:
        return span.value
    if span.unit == "%" and 0 <= span.value <= 100:
        return span.value / 100
    return None


def _outages(blocked):
    """Coalesce adjacent explicit outages; unverified intervals interrupt them."""
    left = right = None
    for span in sorted(blocked, key=lambda span: span.start):
        explicit = span.value is None and span.quality in OUTAGE
        if right is not None and (span.start != right or not explicit):
            yield left, right
            left = right = None
        if explicit:
            left = span.start if left is None else left
            right = span.end
    if right is not None:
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


def reconstruct(config, spans, evidence, start, end):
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
    for entity, kind in kinds.items():
        observed = spans.get(entity)
        if not observed or not evidence.blocked.get(entity):
            continue
        by_end = {span.end: span for span in observed}
        by_start = {span.start: span for span in observed}
        estimated = []
        for left, right in _outages(evidence.blocked[entity]):
            duration = right - left
            if right <= start or end <= right or not timedelta(0) < duration <= MAX_GAP:
                continue
            if left not in by_end or right not in by_start or not any(
                lower < left and right < upper for lower, upper in evidence.gap_bounds.get(entity, ())
            ):
                continue
            if entity in pipe_valves:
                settled = left - FLOW_SETTLE
                if not _fully_on(spans.get(pump, ()), settled, right) or not any(
                    _fully_on(spans.get(valve, ()), settled, right) for valve in pipe_valves[entity]
                ):
                    continue
            replacement, uncertain = _replacements(kind, left, right, by_end[left], by_start[right])
            if replacement:
                estimated.extend(replacement)
                summary["count"] += 1
                summary["uncertain"] += uncertain
                summary["max_seconds"] = max(summary["max_seconds"], duration.total_seconds())
        if estimated:
            shadow[entity] = sorted([*observed, *estimated], key=lambda span: span.start)
    return shadow, summary
