"""Merge forecast-only Recorder evidence into gaps in the live journal."""
from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass, field, replace
from datetime import timedelta
from itertools import groupby
from math import isfinite

from .observe_quality import _Span, _active_entity, _normalize, _rename_times, utc

HOUR = timedelta(hours=1)
RECORDER_RAW = "recorder_raw"
RECORDER_MEAN = "recorder_mean"
RECORDER_HELD = "recorder_held"
USABLE = {"confirmed", "held", "recorded", "measured", "derived"}
EXPLICIT_OUTAGE = {"unknown", "unavailable", "indeterminate", "missing"}
UNVERIFIED = {"stale", "missing_prior", "missing_edge", "unverified_availability", "unverified_sample_age", "renamed"}


@dataclass
class RecorderEvidence:
    """Whole-hour estimates and explicitly unusable intervals kept out of the samples."""

    means: dict = field(default_factory=dict)
    blocked: dict = field(default_factory=dict)


def _raw_spans(rows, binding, entity, start, end):
    """Read the recorded state as a step function bounded by changes and outages."""
    mapping = binding.mapping
    journal = binding.samples
    journal_times = [sample.at for sample in journal]
    normalized = []
    for at, same_time in groupby(rows, key=lambda row: row[0]):
        samples = [_normalize({"event_at": at, "state": state, "unit": unit}, mapping)
                   for _, state, unit in same_time]
        sample = samples[0]
        if any((s.value, s.unit, s.reason) != (sample.value, sample.unit, sample.reason) for s in samples[1:]):
            sample = replace(sample, value=None, reason="ambiguous_order")
        normalized.append(sample)

    for index, sample in enumerate(normalized):
        left = max(start, sample.at)
        right = min(end, normalized[index + 1].at) if index + 1 < len(normalized) else end
        if left >= right or _active_entity(mapping, sample.at) != entity:
            continue
        if sample.value is not None or sample.reason in EXPLICIT_OUTAGE:
            # A journal transition missing from Recorder, for example during
            # its commit interval, also invalidates the older Recorder hold.
            first = bisect_left(journal_times, sample.at)
            for live in journal[first:bisect_left(journal_times, right)]:
                if live.reason in UNVERIFIED:
                    continue
                restored = sample.value is None and live.value is not None
                disagrees = sample.value is not None and (live.value, live.unit) != (sample.value, sample.unit)
                if restored or disagrees:
                    right = live.at
                    break
        if left < right:
            unit = sample.unit
            if unit == "1" and mapping["kind"] in {"pump_command", "valve_command"}:
                unit = None
            span = _Span(left, right, sample.value, unit, sample.reason or RECORDER_RAW, "observed")
            temperature = "temperature" in mapping["kind"]
            if sample.value is not None and (temperature or mapping["kind"] in {"co2", "power"}):
                max_age = binding.max_age or binding.warning
                if max_age is not None:
                    fresh_until = sample.at + timedelta(seconds=max_age)
                    if not temperature:
                        if left < min(right, fresh_until):
                            yield replace(span, end=min(right, fresh_until))
                        continue
                    if left < fresh_until < right:
                        yield replace(span, end=fresh_until)
                    if fresh_until < right:
                        span = replace(span, start=max(left, fresh_until), quality=RECORDER_HELD)
            yield span


def _uncovered(raw, journal):
    """Subtract higher-priority intervals while preserving exact boundaries."""
    index = 0
    for span in raw:
        cursor = span.start
        while index < len(journal) and journal[index].start < span.end:
            other = journal[index]
            if cursor < other.start:
                yield replace(span, start=cursor, end=other.start)
            cursor = max(cursor, other.end)
            if cursor >= span.end:
                break
            index += 1
        if cursor < span.end:
            yield replace(span, start=cursor)


def _raw_periods(period, entity, rows):
    """Only attach Recorder data to intervals of the actual queried entity."""
    start, end = period.start, period.end
    mapping = period.binding.mapping
    previous = rows[0][0] if rows else start
    renames = [utc(rename["at"]) for rename in _rename_times(mapping, min(start, previous), end)]
    lower = max((at for at in renames if at <= start), default=None)
    for right in [*(at for at in renames if start < at < end), end]:
        if _active_entity(mapping, start) == entity:
            selected = [row for row in rows if row[0] < right and (lower is None or lower <= row[0])]
            yield start, right, list(_raw_spans(selected, period.binding, entity, start, right))
        start = lower = right


def _journal_masks(period, outages):
    """A journal hold cannot restart after a Recorder outage without a new observation."""
    updates = [s.at for s in period.binding.samples if s.value is not None]
    for outage in outages:
        index = bisect_left(updates, outage.end)
        end = updates[index] if index < len(updates) else period.end
        yield replace(outage, end=end)


def merge(periods, selected, entry, end, evidence):
    """Return nonoverlapping usable spans and retain hard gaps for diagnosis."""
    alias, entity, kind = (selected[key] for key in ("input_entity", "entity_id", "kind"))
    rows = sorted((row for row in entry.get("events", ()) if row[0] < end), key=lambda row: row[0])
    means = entry.get("means", {})
    usable, blocked, estimate_ranges = [], [], []
    for period in periods:
        mapping = period.binding.mapping
        if mapping["kind"] != kind:
            continue
        journal = [s for s in period.binding.spans if s.quality not in UNVERIFIED]
        observed = [s for s in journal if s.value is not None and s.quality in USABLE and s.origin == "observed"]
        invalid = [s for s in journal if s.value is None or s.quality not in USABLE]
        if not mapping.get("enabled", True):
            usable.extend(observed)
            blocked.extend(invalid)
            continue
        raw = []
        for start, right, intervals in _raw_periods(period, entity, rows):
            estimate_ranges.append((start, right))
            raw.extend(intervals)
        outages = [s for s in raw if s.quality in EXPLICIT_OUTAGE]
        observed = list(_uncovered(observed, list(_journal_masks(period, outages)))) if outages else observed
        # An older Recorder state was already cut at the conflicting live
        # outage event. A subsequent Recorder update can prove recovery
        # while the journal is disconnected.
        journal_outages = (s for s in invalid if s.quality in EXPLICIT_OUTAGE)
        recoveries = [s for s in raw if s.value is not None]
        invalid = [*(s for s in invalid if s.quality not in EXPLICIT_OUTAGE),
                   *_uncovered(journal_outages, recoveries)]
        usable.extend(observed)
        blocked.extend(outages)
        blocked.extend(invalid)
        authority = sorted([*observed, *invalid], key=lambda span: span.start)
        for span in _uncovered((s for s in raw if s.quality not in EXPLICIT_OUTAGE), authority):
            (usable if span.value is not None else blocked).append(span)

    evidence.blocked[alias] = blocked
    if "temperature" in kind:
        for start, value in means.items():
            right = start + HOUR
            if (start == start.replace(minute=0, second=0, microsecond=0) and right <= end
                    and isfinite(value) and any(a <= start and right <= b for a, b in estimate_ranges)
                    and not any(gap.start < right and start < gap.end for gap in blocked)):
                evidence.means[alias, start] = value
    return sorted(usable, key=lambda span: span.start)
