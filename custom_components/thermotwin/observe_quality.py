"""Evaluate OBSERVE observations and derive a UTC minute raster without actuation."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from itertools import groupby, pairwise
from math import isfinite
from statistics import median

_MINUTE = timedelta(minutes=1)
_BINARY = {
    "window",
    "window_contact",
    "presence_contact",
    "pump",
    "pump_command",
    "pump_feedback",
    "valve",
    "valve_command",
    "valve_feedback",
    "heat_feedback",
    "interlock",
    "door_contact",
}
_FEEDBACK = {"pump_feedback", "valve_feedback", "heat_feedback"}
PRESENCE_KINDS = {"presence_contact", "presence_state"}
PRESENCE_STATES = {"home": 1, "visit": 2, "vacation": 3, "unclear": 4}
_STATE_KINDS = {"pump_command", "valve_command", "window_contact", "presence_contact", "presence_state"}
_PIPE_TEMPERATURES = {"supply_temperature", "return_temperature"}
_BINARY_VALUES = {
    "on": 1,
    "off": 0,
    "open": 1,
    "closed": 0,
    "true": 1,
    "false": 0,
    "1": 1,
    "0": 0,
}
_TEMPERATURE_UNITS = {"°C", "C", "°F", "F", "K"}
_OBSERVED_STATE_QUALITY = {"measured", "held", "recorded"}
_NON_USABLE = {"suspect"}


def utc(value: str | datetime) -> datetime:
    """Normalize an explicitly zoned instant for arithmetic and comparison."""
    parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
    if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
        raise ValueError("a timestamp with an explicit UTC offset is required")
    return parsed.astimezone(UTC)


def utc_text(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _bounds(start: str | datetime, end: str | datetime) -> tuple[datetime, datetime]:
    start, end = utc(start), utc(end)
    if start >= end:
        raise ValueError("the observation interval must be nonempty")
    return start, end


def _seconds(value: object, default: float | None = None) -> float | None:
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not isfinite(value) or value <= 0:
        raise ValueError("policy intervals must be finite positive seconds")
    return float(value)


@dataclass(frozen=True)
class _Span:
    start: datetime
    end: datetime
    value: float | None
    unit: str | None
    quality: str
    origin: str | None = None
    end_value: float | None = None
    # A connection snapshot may report a measurement made before this span.
    measurement_at: datetime | None = None

    def integral(self, start: datetime, end: datetime) -> float:
        if self.value is None:
            return 0
        seconds = (end - start).total_seconds()
        if self.end_value is None:
            return self.value * seconds
        midpoint = ((start - self.start).total_seconds() + seconds / 2) / (self.end - self.start).total_seconds()
        return (self.value + (self.end_value - self.value) * midpoint) * seconds


@dataclass(frozen=True)
class _Sample:
    at: datetime
    event: dict
    value: float | None
    unit: str | None
    reason: str | None

    @property
    def snapshot(self) -> bool:
        return _is_snapshot(self.event)

    @property
    def measurement_at(self) -> datetime:
        recorded_at = self.event.get("measurement_at")
        return utc(recorded_at) if recorded_at is not None else self.at

    @property
    def lineage(self) -> tuple[str | None, str | None, str]:
        return self.event.get("source"), self.event.get("entity_id"), self.event.get("origin", "observed")


def _type(mapping: dict) -> str:
    return mapping.get("value_type", "binary" if mapping["kind"] in _BINARY else "continuous")


def unmeasured_room_state(attributes) -> bool:
    return any(attributes.get(key) for key in ("restored", "assumed_state", "optimistic"))


def _normalize(event: dict, mapping: dict) -> _Sample:
    at = utc(event["event_at"])
    attributes = event.get("attributes") or {}
    if mapping["kind"] == "room_temperature" and unmeasured_room_state(attributes):
        return _Sample(at, event, None, event.get("unit"), "unknown")
    if mapping["kind"] in PRESENCE_KINDS and (
        event.get("restored") or attributes.get("restored")
    ):
        return _Sample(at, event, None, None, "unverified_sample_age")
    raw = event.get("value", event.get("state"))
    availability = event.get("availability", "available")
    unit = event.get("unit")
    if raw is None or str(raw).strip().lower() in ("", "unknown", "unavailable") or availability != "available":
        reason = availability if availability != "available" else str(raw).strip().lower()
        return _Sample(
            at, event, None, unit, reason if reason in ("unknown", "unavailable", "indeterminate") else "missing"
        )
    if event.get("quality") in ("missing", "unavailable"):
        return _Sample(at, event, None, unit, event["quality"])
    if event.get("measurement_at") is not None:
        try:
            measured_at = utc(event["measurement_at"])
        except ValueError:
            return _Sample(at, event, None, unit, "invalid_measurement_time")
        if measured_at > at:
            return _Sample(at, event, None, unit, "invalid_measurement_time")
    if mapping["kind"] == "presence_state":
        code = PRESENCE_STATES.get(str(raw).strip().lower())
        return _Sample(at, event, code, None, "invalid_state" if code is None else None)
    value_type = _type(mapping)
    if value_type == "binary":
        value = _BINARY_VALUES.get(str(raw).strip().lower())
        return _Sample(at, event, value, None, "invalid_state" if value is None else None)
    if value_type == "text":
        return _Sample(at, event, None, unit, "unsupported_value_type")
    if isinstance(raw, bool):
        return _Sample(at, event, None, unit, "invalid_value")
    try:
        value = float(raw)
    except (TypeError, ValueError, OverflowError):
        return _Sample(at, event, None, unit, "invalid_value")
    if not isfinite(value):
        return _Sample(at, event, None, unit, "invalid_value")
    if "temperature" in mapping["kind"]:
        if unit not in _TEMPERATURE_UNITS:
            return _Sample(at, event, None, unit, "missing_unit" if unit is None else "unsupported_unit")
        if unit in ("°F", "F"):
            value = (value - 32) * (5 / 9)
        elif unit == "K":
            value -= 273.15
        unit = "°C"
    elif mapping["kind"] == "humidity":
        if unit != "%" or not 0 <= value <= 100:
            return _Sample(at, event, None, unit, "invalid_humidity")
    elif mapping["kind"] == "co2":
        if unit != "ppm" or not 250 <= value <= 100_000:
            return _Sample(at, event, None, unit, "invalid_co2")
    elif not isinstance(unit, str) or not unit.strip():
        if mapping.get("dimensionless") is not True:
            return _Sample(at, event, None, unit, "missing_unit")
        unit = "1"
    return _Sample(at, event, value, unit, None)


def _active_entity(mapping: dict, time: datetime) -> str:
    for alias in mapping.get("aliases", ()):
        if (alias.get("from") is None or utc(alias["from"]) <= time) and (
            alias.get("until") is None or time < utc(alias["until"])
        ):
            return alias["entity_id"]
    return mapping["entity_id"]


def _rename_times(mapping: dict, start: datetime, end: datetime) -> list[dict]:
    dates = {
        utc(alias[key]) for alias in mapping.get("aliases", ()) for key in ("from", "until") if alias.get(key)
    }
    renames = []
    for time in sorted(dates):
        if start <= time < end:
            before = _active_entity(mapping, time - timedelta(microseconds=1))
            after = _active_entity(mapping, time)
            if before != after:
                renames.append({"at": utc_text(time), "from_entity": before, "to_entity": after})
    return renames


def _event_order(event: dict) -> tuple:
    # At the same instant a real update follows a snapshot of the prior state.
    return (
        utc(event["event_at"]),
        not _is_snapshot(event),
        event.get("source_order") or 0,
        event.get("event_id", ""),
    )


def _is_snapshot(event: dict) -> bool:
    return bool(event.get("boundary") or event.get("snapshot") or event.get("event_role") in ("prior", "snapshot"))


@dataclass(frozen=True)
class _CaptureWindows:
    starts: list[datetime]
    ends: list[datetime]
    prior_starts: dict[datetime, datetime]


def _coverage(rows: Iterable[dict]) -> dict[tuple, _CaptureWindows]:
    by_lineage = defaultdict(list)
    for row in rows:
        if row.get("complete") is True:
            lineage = row["source"], row["entity_id"], row.get("origin", "observed")
            by_lineage[lineage].append((*_bounds(row["start"], row["end"]), row.get("prior_at")))
    merged = {}
    for lineage, windows in by_lineage.items():
        starts, ends = [], []
        prior_starts = {}
        for start, end, prior_at in sorted(windows, key=lambda window: window[:2]):
            if starts and start <= ends[-1]:
                ends[-1] = max(ends[-1], end)
            else:
                starts.append(start)
                ends.append(end)
            if prior_at is not None:
                prior = utc(prior_at)
                if prior <= start:
                    prior_starts[prior] = min(start, prior_starts.get(prior, start))
        merged[lineage] = _CaptureWindows(starts, ends, prior_starts)
    return merged


def _continuous_window(coverage: dict, sample: _Sample) -> tuple[datetime, datetime]:
    windows = coverage.get(sample.lineage)
    if windows is not None:
        index = bisect_right(windows.starts, sample.at) - 1
        if index >= 0 and sample.at < windows.ends[index]:
            return sample.at, windows.ends[index]
        seed = windows.prior_starts.get(sample.at, sample.at)
        index = bisect_right(windows.starts, seed) - 1
        if index >= 0 and seed < windows.ends[index]:
            return seed, windows.ends[index]
    return sample.at, sample.at


def _old_binary(sample: _Sample) -> int | None:
    old = sample.event.get("old_state")
    if isinstance(old, dict):
        old = old.get("state")
    return _BINARY_VALUES.get(str(old).strip().lower())


def _measurement_interval(samples: list[_Sample]) -> list[float]:
    gaps = []
    last = None
    for sample in samples:
        if sample.snapshot:
            continue
        if sample.value is None:
            last = None
            continue
        if last is not None and last.lineage == sample.lineage and sample.at > last.at:
            gaps.append((sample.at - last.at).total_seconds())
        last = sample
    return gaps


def measurement_warning_seconds(cadence: float | None, *, persistent: bool) -> float | None:
    """Use three reporting intervals with a floor for nonpersistent measurements."""
    if cadence is not None:
        return max(300, 3 * cadence)
    return None if persistent else 300


def _append_span(spans: list[_Span], candidate: _Span, start: datetime, end: datetime) -> None:
    # Keep the original bounds for a linear integral. Consumers clip only when measuring.
    if candidate.start < end and start < candidate.end and candidate.start < candidate.end:
        spans.append(candidate)


def _fresh_until(sample, start, end, max_age):
    measured = sample.measurement_at
    if max_age is None or (end - measured).total_seconds() <= max_age:
        return end
    return max(start, measured + timedelta(seconds=max_age))


def _binary_spans(samples, coverage, start, end, max_age):
    spans = []
    edges = []
    previous = None
    for sample in [*samples, None]:
        boundary = min(sample.at, end) if sample is not None else end
        state_read = sample is not None and (sample.snapshot or sample.event.get("event_role") == "report")
        previous_known = False
        conflict = False
        if previous is not None:
            previous_known = (
                previous.value is not None and previous.event.get("quality", "measured") in _OBSERVED_STATE_QUALITY
            )
            confirmed_from, capture_until = _continuous_window(coverage, previous)
            confirmed_until = min(boundary, capture_until)
            if (
                sample
                and sample.lineage == previous.lineage
                and previous_known
                and confirmed_from <= sample.at <= capture_until
                and capture_until > confirmed_from
            ):
                old = None if state_read else _old_binary(sample)
                conflict = (state_read and sample.value is not None and sample.value != previous.value) or (
                    old is not None and old != previous.value
                )
            if previous_known and not conflict:
                fresh_until = _fresh_until(previous, confirmed_from, confirmed_until, max_age)
                _append_span(
                    spans,
                    _Span(previous.at, min(boundary, confirmed_from), None, None, "unverified_availability"),
                    start,
                    end,
                )
                _append_span(
                    spans,
                    _Span(confirmed_from, fresh_until, previous.value, None, "confirmed", previous.lineage[2],
                          measurement_at=previous.measurement_at),
                    start,
                    end,
                )
                _append_span(spans, _Span(fresh_until, confirmed_until, None, None, "stale"), start, end)
                gap_start, reason = max(min(boundary, confirmed_from), confirmed_until), "unverified_availability"
                if (
                    confirmed_until < boundary
                    and sample
                    and sample.lineage == previous.lineage
                    and sample.value is not None
                    and sample.value != previous.value
                ):
                    reason = "missing_edge"
            else:
                gap_start = min(previous.at, boundary)
                reason = "missing_edge" if conflict else previous.reason or "unconfirmed_state"
            _append_span(spans, _Span(gap_start, boundary, None, None, reason), start, end)
        if sample and start <= sample.at < end and sample.value is not None and not state_read:
            old = _old_binary(sample)
            explicit_old = old is not None
            contiguous = (
                previous is not None
                and previous_known
                and not conflict
                and previous.lineage == sample.lineage
                and confirmed_from <= sample.at <= capture_until
                and capture_until > confirmed_from
            )
            if contiguous and old is None:
                old = previous.value
            # A change in the observed value across a gap has no known occurrence time.
            if old is not None and old != sample.value:
                measured = sample.event.get("quality", "measured") in {"measured", "recorded"}
                if measured and (explicit_old or contiguous):
                    edges.append(
                        {
                            "at": utc_text(sample.at),
                            "state": int(sample.value),
                            "quality": "confirmed",
                            "origin": sample.lineage[2],
                        }
                    )
                else:
                    edges.append(
                        {
                            "observed_at": utc_text(sample.at),
                            "state": int(sample.value),
                            "quality": "estimated"
                            if sample.event.get("quality") == "estimated"
                            else "unconfirmed",
                            "origin": sample.lineage[2],
                        }
                    )
            elif (
                previous is not None
                and previous.value is not None
                and previous.value != sample.value
                and previous.lineage == sample.lineage
            ):
                edges.append(
                    {
                        "observed_at": utc_text(sample.at),
                        "state": int(sample.value),
                        "quality": "unconfirmed",
                        "origin": sample.lineage[2],
                    }
                )
        previous = sample
    return spans, edges


def _analog_spans(samples, mapping, coverage, hold, start, end):
    spans = []
    step = mapping["kind"] in _STATE_KINDS
    interpolation = None if step else _seconds(mapping.get("interpolation_max_gap_seconds"))
    for index, sample in enumerate(samples):
        if sample.at >= end:
            break
        next_sample = samples[index + 1] if index + 1 < len(samples) else None
        boundary = min(next_sample.at, end) if next_sample else end
        if sample.value is None:
            _append_span(
                spans, _Span(sample.at, boundary, None, sample.unit, sample.reason or "missing"), start, end
            )
            continue
        origin = sample.lineage[2]
        connected_from, connected_until = sample.at, boundary
        source_kind = sample.event.get("source_kind")
        live = source_kind == "ha_live"
        if live or (step and source_kind == "ha_rest"):
            evidence_start, evidence_end = _continuous_window(coverage, sample)
            connected_from = min(boundary, evidence_start)
            connected_until = min(boundary, evidence_end)
        next_live = next_sample is not None and next_sample.event.get("source_kind") == "ha_live"
        if (live or next_live) and next_sample is not None:
            evidence_start, evidence_end = _continuous_window(coverage, sample)
            can_bridge = evidence_start <= sample.at and next_sample.at < evidence_end
        else:
            can_bridge = True
        if (
            interpolation
            and next_sample
            and next_sample.value is not None
            and can_bridge
            and not (sample.snapshot or next_sample.snapshot)
            and sample.lineage == next_sample.lineage
            and sample.unit == next_sample.unit
            and sample.event.get("quality", "measured") in {"measured", "recorded"}
            and next_sample.event.get("quality", "measured") in {"measured", "recorded"}
            and sample.measurement_at == sample.at
            and next_sample.measurement_at == next_sample.at
            and 0 < (next_sample.at - sample.at).total_seconds() <= min(interpolation, hold)
        ):
            _append_span(
                spans,
                _Span(
                    sample.at, next_sample.at, sample.value, sample.unit, "estimated", origin, next_sample.value
                ),
                start,
                end,
            )
            continue
        quality = sample.event.get("quality", "measured")
        quality = "held" if quality in {"measured", "recorded", "held"} else quality
        fresh_until = _fresh_until(sample, connected_from, connected_until, hold)
        _append_span(
            spans, _Span(sample.at, connected_from, None, sample.unit, "unverified_availability"), start, end
        )
        _append_span(
            spans, _Span(connected_from, fresh_until, sample.value, sample.unit, quality, origin,
                         measurement_at=sample.measurement_at), start, end
        )
        _append_span(spans, _Span(fresh_until, connected_until, None, sample.unit, "stale"), start, end)
        _append_span(
            spans, _Span(connected_until, boundary, None, sample.unit, "unverified_availability"), start, end
        )
    return spans


@dataclass(frozen=True)
class _Binding:
    mapping: dict
    samples: list[_Sample]
    spans: list[_Span]
    edges: list[dict]
    renames: list[dict]
    intervals: list[float]
    warning: float | None
    max_age: float | None
    hold: float | None
    available_origins: set[str]


def _resolve_order(samples: list[_Sample]) -> list[_Sample]:
    """Keep ordered same-instant events, but mask conflicting independent deliveries."""
    ordered = []
    for _, items in groupby(samples, key=lambda sample: (sample.at, sample.snapshot)):
        group = list(items)
        signatures = {(sample.value, sample.unit, sample.reason) for sample in group}
        orders = {sample.event.get("order_group") for sample in group}
        same_delivery = len(orders) == 1 and None not in orders
        sequence = {sample.event.get("source_order") for sample in group}
        if len(signatures) > 1 and (not same_delivery or None in sequence or len(sequence) != len(group)):
            sample = group[0]
            ordered.append(_Sample(sample.at, sample.event, None, sample.unit, "ambiguous_order"))
        else:
            ordered.extend(group)
    return ordered


def _collect_version(mapping, events, coverage, start, end):
    renames = _rename_times(mapping, start, end)
    samples = []
    for event in sorted(events, key=_event_order):
        at = utc(event["event_at"])
        if event["source"] != mapping["source"] or event["entity_id"] != _active_entity(mapping, at):
            continue
        samples.append(_normalize(event, mapping))
    origins = {sample.lineage[2] for sample in samples}
    if "observed" in origins:
        samples = [sample for sample in samples if sample.lineage[2] == "observed"]
    # Frontend CSV exports are unverified and cannot override authoritative
    # Recorder or live state evidence for the same binding.
    if any(sample.event.get("source_kind") != "ha_csv" for sample in samples):
        samples = [sample for sample in samples if sample.event.get("source_kind") != "ha_csv"]
    value_type = _type(mapping)
    persistent = value_type == "binary" or mapping["kind"] in _STATE_KINDS
    max_age = _seconds(mapping.get("max_age_seconds"))
    state_samples = []
    for sample in _resolve_order(samples):
        must_verify_time = (not persistent or mapping["kind"] in PRESENCE_KINDS
                            or (max_age is not None and sample.event.get("source_kind") == "ha_rest"))
        if must_verify_time and sample.snapshot and sample.event.get("measurement_at") is None:
            # Query-start values prove what was stored, without proving when it was measured.
            if (
                state_samples
                and state_samples[-1].lineage == sample.lineage
                and state_samples[-1].value == sample.value
            ):
                continue
            if sample.value is not None:
                sample = _Sample(sample.at, sample.event, None, sample.unit, "unverified_sample_age")
        state_samples.append(sample)
    measurement_intervals = _measurement_interval(state_samples)
    expected = _seconds(mapping.get("expected_interval_seconds"))
    cadence = (
        expected if expected is not None else (median(measurement_intervals) if measurement_intervals else None)
    )
    if expected is None and persistent:
        cadence = None
    warning = measurement_warning_seconds(cadence, persistent=persistent)
    hold = max_age if max_age is not None or persistent else warning
    resolved_samples = list(state_samples)
    if renames:
        rename_instants = {utc(rename["at"]) for rename in renames}
        # At the alias boundary the old entity can no longer support any hold.
        state_samples.extend(_Sample(time, {}, None, None, "renamed") for time in rename_instants)
        state_samples.sort(key=lambda sample: (sample.at, sample.reason != "renamed"))
    if state_samples and state_samples[0].at > start:
        state_samples.insert(0, _Sample(start, {}, None, None, "missing_prior"))
    signal_coverage = _coverage(coverage)
    if value_type == "binary":
        spans, edges = _binary_spans(state_samples, signal_coverage, start, end, hold)
    else:
        spans, edges = _analog_spans(state_samples, mapping, signal_coverage, hold, start, end), []
    return _Binding(
        mapping, resolved_samples, spans, edges, renames, measurement_intervals, warning, max_age, hold, origins
    )


@dataclass(frozen=True)
class _BindingPeriod:
    start: datetime
    end: datetime
    binding: _Binding


@dataclass(frozen=True)
class _Timeline:
    template: dict
    periods: list[_BindingPeriod]
    unverified: int


def _version_periods(mapping: dict, start: datetime, end: datetime):
    versions = {}
    for configuration in (*mapping.get("config_history", ()), mapping):
        key = configuration.get("config_version", 1)
        variants = versions.get(key, {})
        versions[key] = variants | {
            name: value for name, value in configuration.items() if name != "config_history"
        }
    dated = []
    for version in versions.values():
        effective_at = version.get("effective_from")
        if effective_at is not None or len(versions) == 1 or version.get("config_version", 1) == 1:
            dated.append(
                (utc(effective_at) if effective_at is not None else datetime.min.replace(tzinfo=UTC), version)
            )
    dated.sort(key=lambda item: item[0])
    for index, (effective, policy) in enumerate(dated):
        next_effective = dated[index + 1][0] if index + 1 < len(dated) else end
        left, right = max(effective, start), min(next_effective, end)
        if left < right:
            yield policy, effective, left, right


def _collect(mappings, events, coverage, start, end):
    by_version, undated, coverage_by_signal = defaultdict(list), defaultdict(int), defaultdict(list)
    for event in events:
        event_at = utc(event["event_at"])
        if event_at >= end:
            continue
        identity = event["source"], event["signal_id"]
        version = event.get("config_version", 1)
        if version is None or event.get("binding_version_unverified"):
            if event_at >= start:
                undated[identity] += 1
        else:
            by_version[(*identity, version)].append((event_at, event))
    for row in coverage:
        coverage_by_signal[row["source"], row["signal_id"]].append(row)
    timelines = {}
    for mapping in mappings:
        signal_id = mapping["signal_id"]
        if signal_id in timelines:
            raise ValueError(f"duplicate mapping for signal {signal_id}")
        identity = mapping["source"], signal_id
        periods = []
        for policy, effective, left, right in _version_periods(mapping, start, end):
            version = policy.get("config_version", 1)
            observed = [value for at, value in by_version[(*identity, version)] if effective <= at < right]
            certified = []
            for row in coverage_by_signal[identity]:
                if row.get("config_version", version) != version:
                    continue
                lower = max(effective, utc(row["start"]))
                upper = min(right, utc(row["end"]))
                if lower < upper:
                    clipped = row | {"start": lower, "end": upper}
                    if row.get("prior_at") is not None and utc(row["prior_at"]) < effective:
                        clipped.pop("prior_at", None)
                    certified.append(clipped)
            periods.append(_BindingPeriod(left, right, _collect_version(policy, observed, certified, left, right)))
        timelines[signal_id] = _Timeline(mapping, periods, undated[identity])
    return timelines


def _gap_report(spans: list[_Span], start: datetime, end: datetime) -> tuple[float, list[dict]]:
    covered = 0.0
    gaps = []
    cursor = start
    for span in spans:
        left, right = max(start, span.start), min(end, span.end)
        if left > cursor:
            gaps.append((cursor, left, "missing_prior" if cursor == start else "missing"))
        if span.value is None:
            if gaps and gaps[-1][1] == left and gaps[-1][2] == span.quality:
                gaps[-1] = (gaps[-1][0], right, span.quality)
            else:
                gaps.append((left, right, span.quality))
        else:
            covered += (right - left).total_seconds()
        cursor = right
    if cursor < end:
        gaps.append((cursor, end, "missing"))
    return covered, [
        {"start": utc_text(left), "end": utc_text(right), "reason": reason} for left, right, reason in gaps
    ]


def _pwm(edges: list[dict], spans: list[_Span]) -> dict | None:
    rising = [utc(edge["at"]) for edge in edges if edge["quality"] == "confirmed" and edge["state"] == 1]
    if len(rising) < 3:
        return None
    durations = []
    index = 0
    for start, end in pairwise(rising):
        cursor = start
        origins = set()
        while index < len(spans) and spans[index].end <= end:
            span = spans[index]
            index += 1
            if span.end <= start:
                continue
            if span.start > cursor or span.value is None:
                break
            cursor = span.end
            origins.add(span.origin)
        if cursor == end and len(origins) == 1:
            durations.append((end - start).total_seconds())
    if len(durations) < 2:
        return None
    typical = median(durations)
    if any(abs(duration - typical) > max(1, typical * 0.1) for duration in durations):
        return None
    return {"status": "hypothesis", "period_seconds": typical, "observed_periods": len(durations)}


def _state_change_at(binding: _Binding, start: datetime) -> str | None:
    for sample in reversed(binding.samples):
        if sample.at < start:
            break
        if (
            sample.value is None
            or sample.snapshot
            or sample.event.get("event_role") == "report"
            or sample.event.get("quality", "measured") not in {"measured", "recorded"}
        ):
            continue
        if _type(binding.mapping) == "binary":
            old = _old_binary(sample)
            current = sample.value
        else:
            raw = sample.event.get("old_state")
            if isinstance(raw, dict):
                raw = raw.get("state")
            if raw is None or isinstance(raw, bool):
                continue
            try:
                old = float(raw)
                current = float(sample.event.get("value", sample.event.get("state")))
            except (TypeError, ValueError, OverflowError):
                continue
            if not isfinite(old):
                continue
        if old is not None and old != current:
            return utc_text(sample.at)
    return None


def _freshness(binding: _Binding, start: datetime, end: datetime) -> dict:
    last = binding.samples[-1] if binding.samples else None
    binary = _type(binding.mapping) == "binary"
    persistent = binary or binding.mapping["kind"] in _STATE_KINDS
    latest = None
    if last:
        if last.value is not None:
            latest = last.measurement_at
        elif binary:
            latest = last.at
    age = (end - latest).total_seconds() if latest is not None else None
    tail = binding.spans[-1] if binding.spans and binding.spans[-1].end >= end else None
    if tail is None:
        status = "missing"
    elif tail.value is None or tail.quality in _NON_USABLE:
        status = tail.quality
    elif binding.hold is not None and age is not None and age >= binding.hold:
        status = "stale"
    else:
        status = "available" if persistent else "fresh"
    last_report = max(
        (
            sample.measurement_at
            for sample in binding.samples
            if sample.value is not None
            and sample.event.get("quality", "measured") in _OBSERVED_STATE_QUALITY
            and (not sample.snapshot or sample.event.get("measurement_at") is not None)
        ),
        default=None,
    )
    report = {
        "status": status,
        "age_seconds": age,
        "warning_seconds": binding.warning,
        "max_age_seconds": binding.max_age,
        "last_change_at": _state_change_at(binding, start),
        "last_report_at": utc_text(last_report) if last_report is not None else None,
        "critical_max_age_missing": (
            "temperature" in binding.mapping["kind"]
            and binding.mapping.get("critical", False)
            and binding.max_age is None
        ),
    }
    if persistent:
        report["state_status"] = {
            "available": "unchanged",
            "stale": "aged",
            "unavailable": "unavailable",
        }.get(status)
    return report


def _binding_report(binding: _Binding, start: datetime, end: datetime) -> dict:
    mapping = binding.mapping
    in_window = [sample for sample in binding.samples if start <= sample.at and not sample.snapshot]
    unit_changes = []
    previous_unit = None
    units = set()
    for sample in binding.samples:
        unit = sample.event.get("unit")
        if unit is not None:
            if sample.at >= start:
                units.add(unit)
                if previous_unit is not None and unit != previous_unit:
                    unit_changes.append({"at": utc_text(sample.at), "from_unit": previous_unit, "to_unit": unit})
            previous_unit = unit
    covered, gaps = _gap_report(binding.spans, start, end)
    feedback = mapping["kind"] in _FEEDBACK or mapping.get("role") == "feedback"
    origins = {sample.lineage[2] for sample in in_window}
    origins.update(span.origin for span in binding.spans if span.origin is not None)
    covered_by_origin, usable_by_origin, seconds_by_quality = Counter(), Counter(), Counter()
    for span in binding.spans:
        if span.value is not None:
            duration = (min(end, span.end) - max(start, span.start)).total_seconds()
            covered_by_origin[span.origin] += duration
            seconds_by_quality[span.quality] += duration
            if span.quality not in _NON_USABLE:
                usable_by_origin[span.origin] += duration
    usable = sum(usable_by_origin.values())
    confirmed = mapping.get("confirmed") is True
    latest = binding.samples[-1] if binding.samples else None
    return {
        "source": mapping["source"],
        "entity_id": mapping["entity_id"],
        "kind": mapping["kind"],
        "config_version": mapping.get("config_version", 1),
        "room_id": mapping.get("room_id"),
        "confirmation_required": not confirmed,
        "coverage_fraction": covered / (end - start).total_seconds(),
        "covered_seconds": covered,
        "usable_coverage_fraction": usable / (end - start).total_seconds(),
        "usable_seconds": usable,
        "missing_seconds": (end - start).total_seconds() - covered,
        "gaps": gaps,
        "freshness": _freshness(binding, start, end),
        "latest": {
            "at": utc_text(latest.at if _type(mapping) == "binary" else latest.measurement_at),
            "value": latest.value,
            "unit": latest.unit,
            "value_type": _type(mapping),
            "quality": latest.event.get("quality", "measured"),
        }
        if latest is not None and latest.value is not None
        else None,
        "unit_changes": unit_changes,
        "units": sorted(units),
        "renames": binding.renames,
        "origins": sorted(origins),
        "available_origins": sorted(binding.available_origins),
        "edges": binding.edges,
        "intervals": {
            "updates": len(in_window),
            "count": len(binding.intervals),
            "median_seconds": median(binding.intervals) if binding.intervals else None,
            "maximum_seconds": max(binding.intervals, default=None),
        },
        "pwm_hypothesis": _pwm(binding.edges, binding.spans),
        "covered_by_origin_seconds": dict(covered_by_origin),
        "seconds_by_quality": dict(seconds_by_quality),
        "feedback": {"mapped": feedback, "observed_signal": feedback and usable_by_origin["observed"] > 0},
    }


def _timeline_report(timeline: _Timeline, start: datetime, end: datetime) -> dict:
    versions = [
        _binding_report(period.binding, period.start, period.end)
        | {"start": utc_text(period.start), "end": utc_text(period.end)}
        for period in timeline.periods
    ]
    if versions:
        report = dict(versions[-1])
    else:
        unconfigured = _collect_version(timeline.template, [], [], start, end)
        report = _binding_report(unconfigured, start, end) | {"config_version": None}
    duration = (end - start).total_seconds()
    covered = sum(version["covered_seconds"] for version in versions)
    usable = sum(version["usable_seconds"] for version in versions)
    gaps = []
    cursor = start
    for period, version in zip(timeline.periods, versions, strict=True):
        if cursor < period.start:
            gaps.append(
                {"start": utc_text(cursor), "end": utc_text(period.start), "reason": "configuration_unknown"}
            )
        gaps.extend(version["gaps"])
        cursor = period.end
    if cursor < end:
        gaps.append({"start": utc_text(cursor), "end": utc_text(end), "reason": "configuration_unknown"})
    by_origin, by_quality = Counter(), Counter()
    for version in versions:
        by_origin.update(version["covered_by_origin_seconds"])
        by_quality.update(version["seconds_by_quality"])
    report.update(
        start=utc_text(start),
        end=utc_text(end),
        covered_seconds=covered,
        coverage_fraction=covered / duration,
        usable_seconds=usable,
        usable_coverage_fraction=usable / duration,
        missing_seconds=duration - covered,
        covered_by_origin_seconds=dict(by_origin),
        seconds_by_quality=dict(by_quality),
        gaps=gaps,
        renames=[rename for version in versions for rename in version["renames"]],
        versions=versions,
        unverified_config_events=timeline.unverified,
    )
    return report


def _pipe_relevance(timelines: dict, reports: dict, end: datetime) -> None:
    pumps = defaultdict(list)
    for key, report in reports.items():
        if report["kind"] in {"pump_command", "pump_feedback"} and timelines[key].periods:
            pumps[report["source"]].append(key)
    for report in reports.values():
        if report["kind"] not in _PIPE_TEMPERATURES:
            continue
        report["heating_relevance"] = "unknown"
        candidates = pumps[report["source"]]
        if len(candidates) != 1:
            continue
        key = candidates[0]
        period = timelines[key].periods[-1]
        binding = period.binding
        if (
            period.end != end
            or reports[key]["freshness"]["status"] != "available"
            or not binding.spans
        ):
            continue
        tail = binding.spans[-1]
        if tail.value == 0 and tail.origin == "observed":
            if binding.mapping["kind"] == "pump_command":
                report["heating_relevance"] = "pump_command_off"
            elif binding.mapping.get("confirmed") is True:
                report["heating_relevance"] = "pump_off"


def _minute_signal(binding: _Binding, start: datetime, end: datetime, index: int) -> tuple[dict, int]:
    spans = binding.spans
    while index < len(spans) and spans[index].end <= start:
        index += 1
    cursor = index
    covered = 0.0
    usable_seconds = 0.0
    integral = 0.0
    units = set()
    origins = set()
    qualities = set()
    issues = set()
    while cursor < len(spans) and spans[cursor].start < end:
        span = spans[cursor]
        left, right = max(start, span.start), min(end, span.end)
        if span.value is not None:
            duration = (right - left).total_seconds()
            covered += duration
            if span.quality not in _NON_USABLE:
                usable_seconds += duration
            integral += span.integral(left, right)
            units.add(span.unit)
            origins.add(span.origin)
            qualities.add(span.quality)
        else:
            issues.add(span.quality)
        cursor += 1
    duration = (end - start).total_seconds()
    complete = abs(covered - duration) < 1e-8
    if not complete and not issues:
        issues.add("missing")
    if len(units) > 1:
        issues.add("unit_conflict")
    if len(origins) > 1:
        issues.add("mixed_origin")
    if len(units) > 1 or len(origins) > 1:
        usable_seconds = 0.0
    binary = _type(binding.mapping) == "binary"
    usable = complete and len(units) == 1 and len(origins) == 1 and not (qualities & _NON_USABLE)
    report = {
        "value": (integral / covered) if usable else None,
        "unit": "fraction" if binary else (next(iter(units)) if len(units) == 1 else None),
        "coverage_fraction": min(1.0, covered / duration),
        "covered_seconds": covered,
        "usable_seconds": usable_seconds,
        "usable_coverage_fraction": min(1.0, usable_seconds / duration),
        "missing_seconds": max(0.0, duration - covered),
        "origin": next(iter(origins)) if len(origins) == 1 else None,
        "qualities": sorted(qualities),
        "issues": sorted(issues),
        "config_version": binding.mapping.get("config_version", 1),
    }
    if binary:
        report["confirmed_on_seconds"] = integral
    elif covered and len(units) == 1 and len(origins) == 1:
        report["covered_time_mean"] = integral / covered
    return report, index


def fuse_temperatures(values: dict[str, float], weights: dict[str, float] | None = None) -> dict:
    """Use a median-absolute-deviation filter, then an explicitly weighted mean."""
    if not values:
        return {"value": None, "used": [], "excluded": [], "weights": {}, "spread_kelvin": None}
    center = median(values.values())
    mad = median(abs(value - center) for value in values.values())
    threshold = max(0.5, 3 * mad)
    used = sorted(key for key, value in values.items() if abs(value - center) <= threshold)
    applied = {key: _seconds((weights or {}).get(key), 1.0) for key in used}
    total = sum(applied.values())
    return {
        "value": sum(values[key] * applied[key] for key in used) / total,
        "used": used,
        "excluded": sorted(set(values) - set(used)),
        "weights": applied,
        "spread_kelvin": max(values.values()) - min(values.values()),
    }


def _fused(bindings, signals):
    rooms = defaultdict(lambda: defaultdict(dict))
    weights = {}
    for key, binding in bindings.items():
        item = signals[key]
        room = binding.mapping.get("room_id")
        if (
            room
            and binding.mapping["kind"] == "room_temperature"
            and item["unit"] == "°C"
            and item["value"] is not None
        ):
            rooms[room][item["origin"]][key] = item["value"]
            weights[key] = binding.mapping.get("fusion_weight", 1.0)
    return {
        room: {origin: fuse_temperatures(values, weights) for origin, values in by_origin.items()}
        for room, by_origin in rooms.items()
    }


def _minutes(timelines, start, end):
    indices = dict.fromkeys(timelines, 0)
    periods = dict.fromkeys(timelines, 0)
    while start < end:
        next_minute = start.replace(second=0, microsecond=0) + _MINUTE
        right = min(next_minute, end)
        signals, compatible = {}, {}
        for key, timeline in timelines.items():
            index = periods[key]
            while index < len(timeline.periods) and timeline.periods[index].end <= start:
                index += 1
                indices[key] = 0
            periods[key] = index
            active = timeline.periods[index] if index < len(timeline.periods) else None
            if active is None or active.start > start or active.end < right:
                duration = (right - start).total_seconds()
                signals[key] = {
                    "value": None,
                    "unit": None,
                    "coverage_fraction": 0.0,
                    "covered_seconds": 0.0,
                    "usable_seconds": 0.0,
                    "usable_coverage_fraction": 0.0,
                    "missing_seconds": duration,
                    "origin": None,
                    "qualities": [],
                    "config_version": None,
                    "issues": [
                        "configuration_change" if active and active.start < right else "configuration_unknown"
                    ],
                }
                continue
            binding = compatible[key] = active.binding
            signals[key], indices[key] = _minute_signal(binding, start, right, indices[key])
        yield {
            "start": utc_text(start),
            "end": utc_text(right),
            "signals": signals,
            "room_temperatures": _fused(compatible, signals),
        }
        start = right


def iter_minutes(mappings, events, start, end, *, coverage=()) -> Iterator[dict]:
    """Yield clipped UTC minute windows and explicit masks for incomplete data."""
    start, end = _bounds(start, end)
    yield from _minutes(_collect(mappings, events, coverage, start, end), start, end)


def _phase_status(timelines: dict, start: datetime, end: datetime) -> dict:
    bindings = {
        key: timeline.periods[0].binding
        for key, timeline in timelines.items()
        if len(timeline.periods) == 1 and timeline.periods[0].start == start and timeline.periods[0].end == end
    }
    room_feedback = defaultdict(list)
    temperature_rooms = {
        binding.mapping["room_id"]
        for binding in bindings.values()
        if binding.mapping["kind"] == "room_temperature" and binding.mapping.get("room_id")
    }
    pumps = []
    for key, binding in bindings.items():
        mapping = binding.mapping
        if mapping.get("confirmed") is not True or _type(mapping) != "binary":
            continue
        if mapping["kind"] == "pump_feedback":
            pumps.append(key)
        elif mapping["kind"] in ("valve_feedback", "heat_feedback") and mapping.get("room_id"):
            room_feedback[mapping["room_id"]].append(key)
    phases = {room: [] for room in sorted(temperature_rooms)}
    pending = {}

    def finish(room, origin):
        phase = pending.pop((room, origin), None)
        if phase and (utc(phase["end"]) - utc(phase["start"])).total_seconds() >= 300:
            change = phase.pop("last_temperature") - phase.pop("first_temperature")
            if (phase["kind"] == "heating" and change >= 0.1) or (phase["kind"] == "cooling" and change <= -0.1):
                phases[room].append(phase | {"temperature_change_kelvin": change})

    candidates = temperature_rooms & room_feedback.keys()
    phase_signals = set(pumps)
    for room in candidates:
        phase_signals.update(room_feedback[room])
    subset = {
        key: binding
        for key, binding in bindings.items()
        if key in phase_signals
        or (binding.mapping["kind"] == "room_temperature" and binding.mapping.get("room_id") in candidates)
    }
    minutes = _minutes({key: timelines[key] for key in subset}, start, end) if candidates else ()
    for row in minutes:
        full = (utc(row["end"]) - utc(row["start"])).total_seconds() == 60
        for room in sorted(candidates):
            for origin in ("observed", "synthetic"):
                temperatures = row["room_temperatures"].get(room, {}).get(origin, {})
                temperature = temperatures.get("value")
                trusted = temperatures and all(
                    bindings[key].mapping.get("confirmed") is True and row["signals"][key]["qualities"] == ["held"]
                    for key in temperatures["used"]
                )
                # Room-scoped heat feedback can stand on its own. Valve feedback
                # also needs documented pump operation to demonstrate heat supply.
                direct = [key for key in room_feedback[room] if bindings[key].mapping["kind"] == "heat_feedback"]
                valves = [key for key in room_feedback[room] if key not in direct]
                evidence = direct + valves + (pumps if valves else [])
                states = {
                    key: row["signals"][key]["value"] if row["signals"][key]["origin"] == origin else None
                    for key in evidence
                }
                kind = None
                if (
                    full
                    and trusted
                    and temperature is not None
                    and evidence
                    and all(state in (0, 1) for state in states.values())
                ):
                    if any(states[key] == 1 for key in direct) or (
                        any(states[key] == 1 for key in valves) and len(pumps) == 1 and states[pumps[0]] == 1
                    ):
                        kind = "heating"
                    elif all(states[key] == 0 for key in direct + valves):
                        kind = "cooling"
                current = pending.get((room, origin))
                if current and current["kind"] == kind and current["end"] == row["start"]:
                    current.update(end=row["end"], last_temperature=temperature)
                else:
                    finish(room, origin)
                    if kind:
                        pending[room, origin] = {
                            "kind": kind,
                            "origin": origin,
                            "start": row["start"],
                            "end": row["end"],
                            "signals": sorted(evidence),
                            "first_temperature": temperature,
                            "last_temperature": temperature,
                        }
    for room, origin in list(pending):
        finish(room, origin)
    result = {}
    for room, candidates in phases.items():
        counts = Counter((phase["origin"], phase["kind"]) for phase in candidates)
        result[room] = {
            "evidence": sorted(candidates, key=lambda phase: (phase["start"], phase["origin"])),
            "observed_heating": counts["observed", "heating"],
            "observed_cooling": counts["observed", "cooling"],
            "synthetic_heating": counts["synthetic", "heating"],
            "synthetic_cooling": counts["synthetic", "cooling"],
            "status": "observed_phase_candidates"
            if min(counts["observed", "heating"], counts["observed", "cooling"]) >= 2
            else "insufficient_observed_phases",
        }
    return result


def build_quality_report(
    mappings, events, start, end, *, coverage=(), retention_days=None, include_phases=True
) -> dict:
    """Summarize bound signals. Completeness and retention have independent evidence."""
    start, end = _bounds(start, end)
    bindings = _collect(mappings, events, coverage, start, end)
    reports = {signal: _timeline_report(timeline, start, end) for signal, timeline in bindings.items()}
    _pipe_relevance(bindings, reports, end)
    return {
        "schema_version": 1,
        "start": utc_text(start),
        "end": utc_text(end),
        "bindings": reports,
        "retention": {
            "configured_days": retention_days,
            "covers_365_days_by_configuration": None if retention_days is None else retention_days >= 365,
        },
        "forecast_archive": {"status": "missing"},
        "phases": _phase_status(bindings, start, end) if include_phases else None,
    }
