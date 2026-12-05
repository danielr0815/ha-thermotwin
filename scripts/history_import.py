#!/usr/bin/env python3
"""Read private Home Assistant REST History exports without contacting Home Assistant.

Input manifest schema 1:
  {"version": 1, "source": "local-recorder", "entities": ["switch.pump"],
   "from": "2025-02-08T23:00:00Z", "until": "2025-02-13T23:00:00Z",
   "blocks": [{"query_from": "2025-02-08T22:59:00Z",
               "query_until": "2025-02-13T23:01:00Z",
               "exported_at": "2026-01-16T15:00:00Z", "path": "history.json"}]}

Each path refers to a raw full /api/history/period response (list of entity
lists). Use filter_entity_id, end_time and significant_changes_only=0. Omit
skip_initial_state, minimal_response and no_attributes. Keep raw inputs and the
output outside version control. The import identifies synthetic initial values
by last_updated equal to the query start, which is excluded for real updates.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass(frozen=True)
class _Record:
    entity: str
    time: datetime
    state: str
    attributes_json: str
    boundary: bool

    @property
    def availability(self) -> str:
        if self.state == "":
            return "missing"
        return self.state if self.state in ("unknown", "unavailable") else "available"

    def as_row(self, hashes: set[str]) -> dict:
        return {
            "time": _utc_text(self.time),
            "state": self.state,
            "availability": self.availability,
            "attributes": json.loads(self.attributes_json),
            "origin": "query_start_value" if self.boundary else "recorded_update",
            "source_sha256": sorted(hashes),
        }


def _timestamp(value: str, *, explicit_utc: bool = True) -> datetime:
    if not isinstance(value, str):
        raise ValueError("a timestamp must be an ISO 8601 string")
    parsed = datetime.fromisoformat(value)
    offset = parsed.utcoffset()
    if offset is None or (explicit_utc and offset != timedelta(0)):
        raise ValueError("manifest timestamps must specify UTC and raw timestamps must specify an offset")
    return parsed.astimezone(timezone.utc)


def _utc_text(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _require_overlap(intervals: set[tuple[datetime, datetime]], start: datetime, end: datetime) -> None:
    ordered = sorted(intervals)
    if not ordered or ordered[0][0] >= start:
        raise ValueError("queries must begin before the logical interval")
    cursor = ordered[0][1]
    for query_start, query_end in ordered[1:]:
        if query_start >= cursor:
            raise ValueError("query blocks must overlap across their boundaries")
        cursor = max(cursor, query_end)
    if cursor <= end:
        raise ValueError("queries must end after the logical interval")


def _read_rows(raw: bytes, entities: set[str], query_start: datetime, query_end: datetime) -> Iterator[_Record]:
    payload = json.loads(raw)
    if not isinstance(payload, list):
        raise ValueError("a history response must be a list of entity lists")
    for group in payload:
        if not isinstance(group, list):
            raise ValueError("invalid history response entity list")
        group_entity = None
        for row in group:
            required = {"entity_id", "last_updated", "state", "attributes"}
            if not isinstance(row, dict) or not required <= row.keys():
                raise ValueError("expected a full history row with entity_id, last_updated, state and attributes")
            entity, state, attributes = row["entity_id"], row["state"], row["attributes"]
            if not isinstance(entity, str) or entity not in entities or group_entity not in (None, entity):
                raise ValueError("invalid or unexpected entity in history response")
            group_entity = entity
            at = _timestamp(row["last_updated"], explicit_utc=False)
            if not query_start <= at < query_end:
                raise ValueError("history row is outside its query bounds")
            if not isinstance(state, str) or not isinstance(attributes, dict):
                raise ValueError("invalid state or attributes in history response")
            yield _Record(entity, at, state, json.dumps(attributes, sort_keys=True, allow_nan=False), at == query_start)


def _change_kind(previous: _Record | None, current: _Record) -> str:
    if previous is None:
        return "first_observation"
    if previous.state != current.state:
        if previous.availability != "available" or current.availability != "available":
            return "availability_change"
        return "state_change"
    if previous.attributes_json != current.attributes_json:
        return "attribute_change"
    return "unchanged"


def _entity_report(
    observations: dict[tuple[datetime, bool], tuple[_Record, set[str]]],
    start: datetime,
    end: datetime,
) -> dict:
    ordered = sorted(observations.values(), key=lambda entry: (entry[0].time, not entry[0].boundary))
    prior = None
    for record, hashes in ordered:
        if record.time >= start:
            break
        prior = record, hashes
    previous = prior[0] if prior else None
    events = []
    boundary_state_conflicts = []
    for record, hashes in ordered:
        if not start <= record.time < end:
            continue
        if record.boundary:
            if previous is not None and previous.state != record.state:
                boundary_state_conflicts.append(_utc_text(record.time))
            previous = record
            if record.time == start:
                prior = record, hashes
            continue
        events.append(record.as_row(hashes) | {"kind": _change_kind(previous, record)})
        previous = record
    return {
        "prior_status": prior[0].availability if prior else "missing",
        "prior": prior[0].as_row(prior[1]) if prior else None,
        "events": events,
        "query_start_values": [record.as_row(hashes) for record, hashes in ordered if record.boundary],
        "boundary_state_conflicts": boundary_state_conflicts,
        "recorded_before": sum(not record.boundary and record.time < start for record, _ in ordered),
        "recorded_in_interval": len(events),
        "recorded_after": sum(not record.boundary and record.time >= end for record, _ in ordered),
    }


def import_history(manifest_path: Path, *, output_path: Path | None = None) -> dict:
    """Merge fully saved overlapping responses into one deterministic report."""
    if output_path is not None and output_path == manifest_path.resolve():
        raise ValueError("output must be separate from the manifest")
    manifest = json.loads(manifest_path.read_bytes())
    if not isinstance(manifest, dict) or type(manifest.get("version")) is not int or manifest["version"] != 1:
        raise ValueError("unsupported history manifest version")
    source = manifest["source"]
    if not isinstance(source, str) or not source.strip():
        raise ValueError("provide a local source label")
    entities = manifest["entities"]
    if not isinstance(entities, list) or not entities or any(not isinstance(item, str) or not item for item in entities):
        raise ValueError("provide explicit requested entity IDs")
    if len(entities) != len(set(entities)):
        raise ValueError("requested entity IDs must be unique")
    start, end = _timestamp(manifest["from"]), _timestamp(manifest["until"])
    if start >= end:
        raise ValueError("the logical interval must be nonempty")
    if not isinstance(manifest["blocks"], list):
        raise ValueError("provide a list of query blocks")

    intervals = set()
    blocks: dict[tuple[datetime, datetime, str], set[datetime]] = {}
    entity_ids = set(entities)
    grouped: dict[str, dict[tuple[datetime, bool], tuple[_Record, set[str]]]] = {entity: {} for entity in entities}
    for block in manifest["blocks"]:
        if not isinstance(block, dict):
            raise ValueError("invalid query block")
        query_start, query_end = _timestamp(block["query_from"]), _timestamp(block["query_until"])
        if query_start >= query_end:
            raise ValueError("each query interval must be nonempty")
        exported = _timestamp(block["exported_at"])
        path = manifest_path.parent / block["path"]
        if output_path is not None and output_path == path.resolve():
            raise ValueError("output must be separate from source responses")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        key = query_start, query_end, digest
        intervals.add((query_start, query_end))
        if key in blocks:
            blocks[key].add(exported)
            continue
        blocks[key] = {exported}
        for record in _read_rows(raw, entity_ids, query_start, query_end):
            timestamp_key = record.time, record.boundary
            known, hashes = grouped[record.entity].setdefault(timestamp_key, (record, set()))
            if known != record:
                raise ValueError("conflicting observations for one entity and timestamp")
            hashes.add(digest)
    _require_overlap(intervals, start, end)

    return {
        "version": 1,
        "source": source,
        "from": _utc_text(start),
        "until": _utc_text(end),
        "blocks": [
            {
                "query_from": _utc_text(query_start),
                "query_until": _utc_text(query_end),
                "sha256": digest,
                "exported_at": [_utc_text(timestamp) for timestamp in sorted(export_times)],
            }
            for (query_start, query_end, digest), export_times in sorted(blocks.items())
        ],
        "entities": {key: _entity_report(grouped[key], start, end) for key in sorted(entities)},
    }


def _check_report_destination(path: Path, *, new_only: bool) -> None:
    target = path.resolve()
    if (".storage" in target.parts or target.name in {"configuration.yaml", "secrets.yaml", "thermotwin_compute.json"}
            or target.name.startswith("home-assistant_v2.db")):
        raise ValueError("Choose a report destination outside Home Assistant's configuration and databases")
    if new_only and (path.exists() or path.is_symlink()):
        raise FileExistsError("Choose a new file for the private report")


def _save_private(path: Path, report: dict, *, new_only: bool = False) -> None:
    """Publish a complete private report atomically."""
    _check_report_destination(path, new_only=new_only)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump(report, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        if new_only:
            os.link(temporary, path)
        else:
            os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("manifest", type=Path, help="version 1 manifest of local full history responses")
    parser.add_argument("--output", type=Path, required=True, help="private output JSON outside version control")
    args = parser.parse_args(argv)
    try:
        report = import_history(args.manifest, output_path=args.output.resolve())
        _save_private(args.output, report)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"History import failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
