"""Use Recorder as the primary state history, supplemented by newer live evidence."""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field, replace
from datetime import timedelta
from itertools import groupby
from math import isfinite

from .observe_quality import PRESENCE_KINDS, _Span, _active_entity, _normalize, _rename_times, utc
from .room_ventilation import MAX_REPORT_GAP

HOUR = timedelta(hours=1)
RECORDER_RAW = "recorder_raw"
RECORDER_MEAN = "recorder_mean"
RECORDER_HELD = "recorder_held"
USABLE = {"confirmed", "held", "recorded", "measured", "derived"}
SHADOW_OUTAGE = {"unknown", "unavailable"}
EXPLICIT_OUTAGE = SHADOW_OUTAGE | {"indeterminate", "missing"}
UNVERIFIED = {"stale", "missing_prior", "missing_edge", "unverified_availability", "unverified_sample_age", "renamed"}


@dataclass
class RecorderEvidence:
    """Whole-hour estimates and explicitly unusable intervals kept out of the samples."""

    means: dict = field(default_factory=dict)
    blocked: dict = field(default_factory=dict)
    gap_bounds: dict = field(default_factory=dict)
    shadow_raw_outages: dict = field(default_factory=dict)
    shadow_command_outages: dict = field(default_factory=dict)


def _signature(sample):
    return sample.value, sample.unit, sample.reason


def _raw_samples(rows, mapping):
    for at, same_time in groupby(rows, key=lambda row: row[0]):
        samples = [_normalize({"event_at": at, "state": state, "unit": unit}, mapping)
                   for _, state, unit in same_time]
        sample = samples[0]
        if any(_signature(other) != _signature(sample) for other in samples[1:]):
            sample = replace(sample, value=None, reason="ambiguous_order")
        yield sample


def _raw_spans(recorded, binding, start, end):
    """Bound Recorder carries by freshness and subsequent contradictory observations."""
    mapping = binding.mapping
    kind = mapping["kind"]
    temperature = "temperature" in kind
    max_age = binding.max_age or (MAX_REPORT_GAP.total_seconds() if kind == "co2" else binding.warning)
    presence = kind in PRESENCE_KINDS
    if presence:
        max_age = binding.max_age
    journal = [sample for sample in binding.samples if sample.reason not in UNVERIFIED]
    journal_times = [sample.at for sample in journal]
    for index, sample in enumerate(recorded):
        left = max(start, sample.at)
        right = min(end, recorded[index + 1].at) if index + 1 < len(recorded) else end
        first = bisect_left(journal_times, sample.at)
        for live in journal[first:bisect_left(journal_times, right)]:
            if live.value is not None and live.measurement_at <= sample.at:
                continue
            if _signature(live) != _signature(sample):
                right = live.at
                break
        if left < right:
            unit = sample.unit
            if unit == "1" and kind in {"pump_command", "valve_command"}:
                unit = None
            span = _Span(left, right, sample.value, unit, sample.reason or RECORDER_RAW, "observed",
                         measurement_at=sample.at)
            if (sample.value is not None and max_age is not None
                    and (temperature or presence or kind in {"co2", "power"})
                    and (right - sample.at).total_seconds() > max_age):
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


def _shadow_return_value(sample, kind):
    if sample.value is None:
        return False
    if "temperature" in kind:
        return sample.unit == "°C"
    if kind == "window_contact":
        return (sample.unit is None and sample.value in (0, 1)
                or sample.unit == "%" and sample.value in (0, 100))
    if kind in {"pump_command", "valve_command"}:
        return (sample.unit in (None, "1") and 0 <= sample.value <= 1
                or sample.unit == "%" and 0 <= sample.value <= 100)
    return False


def _closed_raw_outages(recorded, binding, start):
    """Prove complete raw outage chains with a consistent Recorder recovery."""
    journal = [sample for sample in binding.samples if sample.reason not in UNVERIFIED]
    journal_times = [sample.at for sample in journal]
    kind = binding.mapping["kind"]
    command = kind in {"pump_command", "valve_command"}
    first_outage = None
    before_outage = previous = None
    removed = False
    for sample in recorded:
        if sample.reason in SHADOW_OUTAGE:
            if first_outage is None:
                first_outage = sample.at
                before_outage = previous
            previous = sample
            continue
        previous = sample
        if first_outage is None:
            continue
        if command and sample.reason == "missing" and sample.event.get("state") == "":
            # HA history exposes Recorder's entity-removal rows as empty
            # states. Only continue an already explicit command outage.
            removed = True
            continue
        left = max(start, first_outage)
        first = bisect_left(journal_times, first_outage)
        last = bisect_right(journal_times, sample.at)
        matching_command = False
        if command and before_outage is not None and _shadow_return_value(before_outage, kind):
            # A newer conflicting report invalidates the left Recorder bound.
            prior = bisect_left(journal_times, before_outage.at)
            expected = _signature(before_outage)
            matching_command = expected == _signature(sample) and all(
                _signature(live) == expected for live in journal[prior:first]
            )
        if left < sample.at and (matching_command or not removed) and _shadow_return_value(sample, kind):
            during = journal[first:last]
            closed = all(
                live.reason == "missing"
                or (live.reason in SHADOW_OUTAGE if live.at < sample.at else _signature(live) == _signature(sample))
                for live in during
            )
            # An equal live restart value may have no certified capture
            # window. It does not contradict Recorder, but any actual usable
            # overlap is checked before the SHADOW gap is reconstructed.
            stable = matching_command and all(
                _signature(live) == _signature(sample)
                or live.at < sample.at and (live.reason in SHADOW_OUTAGE or live.reason == "missing")
                for live in during
            )
            if closed or stable:
                yield left, sample.at, closed, stable
        first_outage = None
        removed = False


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
    effective = mapping.get("effective_from")
    bounds = [at for at in renames if at <= start]
    if effective is not None:
        bounds.append(utc(effective))
    lower = max(bounds, default=None)
    for right in [*(at for at in renames if start < at < end), end]:
        if _active_entity(mapping, start) == entity:
            selected = [row for row in rows if row[0] < right and (lower is None or lower <= row[0])
                        and _active_entity(mapping, row[0]) == entity]
            yield start, right, list(_raw_samples(selected, mapping))
        start = lower = right


def _journal_spans(binding, recorded):
    """End each live carry at newer Recorder evidence, even across a subsequent gap."""
    use_measurement = binding.mapping["kind"] not in {"window_contact", "pump_command", "valve_command"}
    samples = binding.samples
    live_times = [sample.at for sample in samples]
    recorded_times = [sample.at for sample in recorded]
    for span in binding.spans:
        if span.quality in UNVERIFIED:
            continue
        index = bisect_right(live_times, span.start) - 1
        if index < 0:
            continue
        sample = samples[index]
        # A coincident live outage cannot be replaced by a usable value with
        # indistinguishable timing. For equal usable observations use Recorder.
        if span.value is None:
            cutoff = bisect_right(recorded_times, sample.at)
        else:
            at = sample.measurement_at if use_measurement else sample.at
            cutoff = bisect_left(recorded_times, at)
        right = min(span.end, recorded_times[cutoff]) if cutoff < len(recorded_times) else span.end
        if span.start < right:
            yield replace(span, end=right)


def _co2_observations(recorded, live, usable):
    """Keep actual reports whose value is supported by the merged state at that instant."""
    observations = {}
    spans = iter(usable)
    span = next(spans, None)
    samples = sorted([*live, *recorded], key=lambda sample: sample.at)
    for sample in samples:
        while span is not None and span.end <= sample.at:
            span = next(spans, None)
        if (span is not None and span.start <= sample.at and sample.unit == "ppm"
                and sample.value == span.value
                and sample.event.get("quality", "measured") in {"measured", "recorded"}):
            observations[sample.measurement_at] = sample
    return [observations[at] for at in sorted(observations)]


def merge(periods, selected, entry, end, evidence, *, samples=None):
    """Return nonoverlapping usable spans and retain hard gaps for diagnosis."""
    alias, entity, kind = (selected[key] for key in ("input_entity", "entity_id", "kind"))
    rows = sorted((row for row in entry.get("events", ()) if row[0] < end), key=lambda row: row[0])
    means = entry.get("means", {})
    usable, blocked, estimate_ranges, gap_bounds = [], [], [], []
    shadow_raw_outages, shadow_command_outages = [], []
    live_samples, recorder_samples = [], []
    for period in periods:
        mapping = period.binding.mapping
        if mapping["kind"] != kind or not mapping.get("enabled", True):
            continue
        # A binding revision or rename during an outage can invalidate a
        # comparison even when the signal ID and the outer values agree.
        cuts = [period.start, *(utc(rename["at"]) for rename in period.binding.renames
                                if period.start < utc(rename["at"]) < period.end), period.end]
        gap_bounds.extend(zip(cuts, cuts[1:]))
        raw, recorded = [], []
        has_missing = any(sample.reason == "missing" for sample in period.binding.samples)
        for start, right, states in _raw_periods(period, entity, rows):
            estimate_ranges.append((start, right))
            raw.extend(_raw_spans(states, period.binding, start, right))
            if has_missing or kind in {"pump_command", "valve_command"}:
                for left, recovery, closed, stable in _closed_raw_outages(states, period.binding, start):
                    if closed:
                        shadow_raw_outages.append((left, recovery))
                    if stable:
                        shadow_command_outages.append((left, recovery))
            recorded.extend(states)
        journal = list(_journal_spans(period.binding, recorded))
        observed = [s for s in journal if s.value is not None and s.quality in USABLE and s.origin == "observed"]
        invalid = [s for s in journal if s.value is None or s.quality not in USABLE]
        usable.extend(observed)
        blocked.extend(invalid)
        authority = sorted([*observed, *invalid], key=lambda span: span.start)
        for span in _uncovered(raw, authority):
            (usable if span.value is not None else blocked).append(span)
        if samples is not None and kind == "co2":
            live_samples.extend(period.binding.samples)
            recorder_samples.extend(recorded)

    usable.sort(key=lambda span: span.start)
    if samples is not None and kind == "co2":
        samples[alias] = _co2_observations(recorder_samples, live_samples, usable)
    evidence.blocked[alias] = blocked
    evidence.gap_bounds[alias] = gap_bounds
    evidence.shadow_raw_outages[alias] = shadow_raw_outages
    evidence.shadow_command_outages[alias] = shadow_command_outages
    if "temperature" in kind:
        for start, value in means.items():
            right = start + HOUR
            if (start == start.replace(minute=0, second=0, microsecond=0) and right <= end
                    and isfinite(value) and any(a <= start and right <= b for a, b in estimate_ranges)
                    and not any(gap.start < right and start < gap.end for gap in blocked)):
                evidence.means[alias, start] = value
    return usable
