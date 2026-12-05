#!/usr/bin/env python3
"""Normalize original Home Assistant History CSV downloads for one source.

Example from the repository root:
  python3 -m scripts.history_csv --source local-ha \
    --from 2025-02-08T23:00:00Z --until 2025-02-13T23:00:00Z \
    --input 2025-02-08T22:00:00Z private/history.csv \
    --entity number.demo_pump --entity number.demo_valve --output private/normalized.json

Repeat --input for downloads from the same source. For each file, supply the
actual UTC query start. Output remains private (atomic replacement, mode 0600).
Treat an export's first value at the query start as boundary context. The three
columns identify neither a transition at that instant nor the provenance of a
sensor row as a recorder state or a frontend statistic.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from pathlib import Path
from statistics import median

if __package__:
    from .history_import import _save_private, _timestamp, _utc_text
else:
    from history_import import _save_private, _timestamp, _utc_text


@dataclass(frozen=True)
class _Point:
    at: datetime
    state: str
    boundary: bool

    @property
    def availability(self) -> str:
        if self.state == "":
            return "missing"
        return self.state if self.state in {"unknown", "unavailable"} else "available"

    def reading(self) -> dict:
        return {
            "last_changed": _utc_text(self.at),
            "state": self.state,
            "availability": self.availability,
            "origin": "query_start_value" if self.boundary else "csv_state_row",
        }


def _csv_reader(data: bytes) -> csv.DictReader:
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)


def _classify(previous: _Point | None, row: _Point) -> str:
    if previous is None:
        return "first_observation"
    if previous.state == row.state:
        return "unchanged"
    if previous.availability != "available" or row.availability != "available":
        return "availability_change"
    return "state_change"


def _report_entity(points: dict[_Point, set[int]], start: datetime, end: datetime) -> dict:
    prior = None
    sections = {name: Counter() for name in ("before", "in_interval", "after")}
    timeline = []
    start_values = []
    changes = Counter()
    boundary_conflicts = []
    interval_start_context = None
    previous = None
    first_at, last_at = None, None
    instants: dict[datetime, dict[bool, _Point]] = {}
    for point in points:
        instants.setdefault(point.at, {})[point.boundary] = point
    for at, observations in sorted(instants.items()):
        section = "before" if at < start else "after" if at >= end else "in_interval"
        boundary, row = observations.get(True), observations.get(False)
        for point in observations.values():
            sections[section][point.availability] += 1
        disagrees = boundary is not None and row is not None and boundary.state != row.state
        boundary_reading = None
        if boundary is not None:
            evidence = "conflict" if disagrees else "corroborated" if row else "boundary_only"
            boundary_reading = boundary.reading() | {
                "inputs": sorted(points[boundary]),
                "evidence": evidence,
            }
            start_values.append(boundary_reading)
            if at == start:
                interval_start_context = boundary_reading
        if disagrees:
            timestamp = _utc_text(at)
            boundary_conflicts.append(timestamp)
            reading = {
                "last_changed": timestamp,
                "state": None,
                "availability": "indeterminate",
                "origin": "conflicting_csv_rows",
                "inputs": sorted(points[boundary] | points[row]),
                "evidence": [boundary_reading, row.reading() | {"inputs": sorted(points[row])}],
            }
            if section == "before":
                prior = reading
            elif section == "in_interval":
                timeline.append(reading | {"kind": "indeterminate"})
                changes["indeterminate"] += 1
            previous = None
            continue
        if row is not None:
            reading = row.reading() | {"inputs": sorted(points[row])}
        else:
            reading = boundary_reading
        if section == "before":
            prior = reading
        elif section == "in_interval":
            if row is None:
                if previous is not None and previous.state != boundary.state:
                    boundary_conflicts.append(_utc_text(at))
            else:
                kind = _classify(previous, row)
                changes[kind] += 1
                timeline.append(reading | {"kind": kind})
                first_at = first_at or at
                last_at = at
        previous = row or boundary
    return {
        "prior_status": prior["availability"] if prior else "missing",
        "prior": prior,
        "interval_start_context": interval_start_context,
        "rows": {
            name: {category: counts[category] for category in ("available", "unknown", "unavailable", "missing")}
            for name, counts in sections.items()
        },
        "first_observation": _utc_text(first_at) if first_at is not None else None,
        "last_observation": _utc_text(last_at) if last_at is not None else None,
        "changes": {
            kind: changes[kind]
            for kind in ("state_change", "availability_change", "first_observation", "unchanged", "indeterminate")
        },
        "query_start_values": start_values,
        "boundary_state_conflicts": boundary_conflicts,
        "timeline": timeline,
    }


def normalize(source: str, inputs: list[tuple[datetime, Path]], entities: set[str], start: datetime, end: datetime) -> dict:
    """Deduplicate CSV observations within one declared Home Assistant source."""
    if not source.strip() or start >= end or not entities or not inputs:
        raise ValueError("a source label, a nonempty interval, allowed entities and CSV inputs are required")
    by_digest = {}
    grouped: dict[str, dict[_Point, set[int]]] = {entity: {} for entity in entities}
    values_at = {}
    for query_start, path in sorted(inputs):
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest in by_digest:
            if by_digest[digest]["query_from"] != _utc_text(query_start):
                raise ValueError("the same CSV is labeled with conflicting query starts")
            continue
        input_id = len(by_digest) + 1
        info = {"id": input_id, "file": path.name, "sha256": digest, "query_from": _utc_text(query_start),
                "raw_rows": 0, "excluded_entity_rows": 0, "accepted_rows": 0}
        by_digest[digest] = info
        reader = _csv_reader(raw)
        if reader.fieldnames != ["entity_id", "state", "last_changed"]:
            raise ValueError("expected original History CSV header entity_id,state,last_changed")
        seen_entities = set()
        for row in reader:
            info["raw_rows"] += 1
            if None in row or any(value is None for value in row.values()):
                raise ValueError("malformed History CSV row")
            entity = row["entity_id"]
            if entity not in grouped:
                info["excluded_entity_rows"] += 1
                continue
            at = _timestamp(row["last_changed"], explicit_utc=False)
            boundary = entity not in seen_entities and at == query_start
            seen_entities.add(entity)
            point = _Point(at, row["state"], boundary)
            key = entity, at, boundary
            if values_at.setdefault(key, point.state) != point.state:
                raise ValueError("conflicting states for one entity and timestamp")
            grouped[entity].setdefault(point, set()).add(input_id)
            info["accepted_rows"] += 1
    return {
        "version": 1,
        "format": "home_assistant_history_csv",
        "source": source,
        "from": _utc_text(start),
        "until": _utc_text(end),
        "sensor_row_provenance": "recorder_state_or_frontend_statistic",
        "inputs": list(by_digest.values()),
        "entities": {entity: _report_entity(grouped[entity], start, end) for entity in sorted(entities)},
    }


def _number(value: str) -> float | None:
    try:
        parsed = float(value)
    except (ValueError, TypeError):
        return None
    return parsed if isfinite(parsed) else None


def compare_manual(report: dict, path: Path, channels: dict[str, str], context: list[str], max_offset: int) -> dict:
    """Compare known columns to nearby numeric observations and carry command context."""
    signals = report["entities"]
    if max_offset < 0 or not (set(channels) | set(context)) <= signals.keys():
        raise ValueError("manual comparison needs allowed entities and a nonnegative time tolerance")
    raw = path.read_bytes()
    reader = _csv_reader(raw)
    required = {"timestamp_local_assumed", "timestamp_precision_s", *channels.values()}
    if reader.fieldnames is None or not required <= set(reader.fieldnames):
        raise ValueError("manual measurement CSV is missing configured columns")

    start, end = _timestamp(report["from"]), _timestamp(report["until"])
    numeric_series = {}
    context_series = {}
    for entity in set(channels) | set(context):
        signal = signals[entity]
        if entity in channels:
            entries = [item for item in signal["timeline"] if _number(item["state"]) is not None]
            numeric_series[entity] = ([_timestamp(item["last_changed"]) for item in entries], entries)
        if entity in context:
            entries = ([signal["prior"]] if signal["prior"] else []) + signal["timeline"]
            entries += [
                item for item in signal["query_start_values"]
                if item.get("evidence") != "conflict" and start <= _timestamp(item["last_changed"]) < end
            ]
            entries.sort(key=lambda item: (_timestamp(item["last_changed"]), item["origin"] == "csv_state_row"))
            context_series[entity] = ([_timestamp(item["last_changed"]) for item in entries], entries)

    output = []
    deltas = {key: [] for key in channels}
    offsets = {key: [] for key in channels}
    manual_available = Counter()
    context_states = {key: Counter() for key in context}
    outside = 0
    for source in reader:
        at = _timestamp(source["timestamp_local_assumed"], explicit_utc=False)
        if not start <= at < end:
            outside += 1
            continue
        comparisons, commands = {}, {}
        for entity in sorted(channels):
            target = _number(source[channels[entity]])
            if target is None:
                continue
            manual_available[entity] += 1
            times, observations = numeric_series[entity]
            insertion = bisect_left(times, at)
            if not times:
                continue
            choices = range(max(0, insertion - 1), min(len(times), insertion + 1))
            adjacent = min(choices, key=lambda idx: abs(times[idx] - at))
            offset = (times[adjacent] - at).total_seconds()
            if abs(offset) <= max_offset:
                state = float(observations[adjacent]["state"])
                offset_c = state - target
                comparisons[entity] = {"manual": target, "csv": state, "csv_time": _utc_text(times[adjacent]),
                                       "csv_minus_manual_s": offset, "csv_minus_manual": offset_c}
                deltas[entity].append(abs(offset_c))
                offsets[entity].append(abs(offset))
        for entity in sorted(context):
            times, observations = context_series[entity]
            preceding = bisect_right(times, at) - 1
            reading = observations[preceding] if preceding >= 0 else None
            commands[entity] = reading
            state = "missing"
            if reading:
                state = reading["state"] or reading["availability"]
            context_states[entity][state] += 1
        output.append({"manual_time_utc": _utc_text(at), "source_precision_s": int(source["timestamp_precision_s"]),
                       "nearest_numeric": comparisons, "latest_state_context": commands})

    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "in_interval": len(output),
        "outside_interval": outside,
        "max_offset_seconds": max_offset,
        "numeric_summary": {
            key: {"manual_valid": manual_available[key], "matched": len(deltas[key]),
                  "max_abs_offset_seconds": max(offsets[key], default=None),
                  "median_abs_offset_seconds": median(offsets[key]) if offsets[key] else None,
                  "median_abs_difference": median(deltas[key]) if deltas[key] else None}
            for key in sorted(channels)
        },
        "context_states": {key: dict(context_states[key]) for key in sorted(context)},
        "rows": output,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--source", required=True, help="one Home Assistant instance label for these exports")
    parser.add_argument("--from", dest="start", required=True)
    parser.add_argument("--until", required=True)
    parser.add_argument("--input", nargs=2, action="append", required=True, metavar=("QUERY_FROM_UTC", "CSV"))
    parser.add_argument("--entity", action="append", required=True, help="allow an entity ID explicitly; repeat as needed")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manual", type=Path, help="normalized manual measurement CSV")
    parser.add_argument("--compare", nargs=2, action="append", default=[], metavar=("ENTITY", "MANUAL_COLUMN"))
    parser.add_argument("--context", action="append", default=[], help="carry latest known CSV state at each manual time")
    parser.add_argument("--max-offset-seconds", type=int, default=300)
    args = parser.parse_args(argv)
    try:
        inputs = [(_timestamp(start), Path(path)) for start, path in args.input]
        sources = {path.resolve() for _, path in inputs}
        if args.manual:
            sources.add(args.manual.resolve())
        if args.output.resolve() in sources:
            raise ValueError("output must be separate from source inputs")
        report = normalize(args.source, inputs, set(args.entity), _timestamp(args.start), _timestamp(args.until))
        if args.manual:
            report["manual_comparison"] = compare_manual(
                report, args.manual, dict(args.compare), sorted(set(args.context)), args.max_offset_seconds
            )
        elif args.compare or args.context:
            raise ValueError("manual comparisons require --manual")
        _save_private(args.output, report)
    except (OSError, ValueError, TypeError, csv.Error, KeyError) as error:
        parser.exit(2, f"History CSV import failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
