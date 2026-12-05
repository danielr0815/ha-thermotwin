#!/usr/bin/env python3
"""Import Home Assistant history into the private OBSERVE SQLite database.

Run from the repository root with ``python -m scripts.observe_import``.
Use ``inventory`` to inspect candidates, then create a JSON mapping with a
``mappings`` list. Each binding needs source, signal_id, entity_id and kind.
``rest`` samples the selected signals and resumes in local
calendar-day blocks. ``csv`` accepts the original History CSV downloads via
repeated ``--input QUERY_FROM FILE``. Credentials are only needed for HA access.
"""

from __future__ import annotations

import argparse
import asyncio
from contextlib import contextmanager
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import stat
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, time, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from custom_components.thermotwin.observe_store import (
    ObserveStore,
    instant,
    signal_id_for_entity,
    utc_now,
    utc_text,
)

from .history_csv import _csv_reader
from .history_import import _check_report_destination, _save_private

_OVERLAP = timedelta(seconds=1)
_ENTITY_ID = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+\Z")


class _RejectRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"Home Assistant API redirected (HTTP {code}); use its final base URL")


def _base_url(value: str) -> str:
    url = urlsplit(value)
    if (url.scheme not in {"http", "https"} or not url.hostname or url.username is not None
            or url.password is not None or url.query or url.fragment or not url.netloc.isascii()
            or any(char.isspace() or char in "\\%" for char in url.netloc)):
        raise ValueError("provide a Home Assistant HTTP(S) base URL without credentials, query, or fragment")
    return value.rstrip("/")


def _read_token(path: Path) -> str:
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), encoding="utf-8") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("token file must be a regular file owned by you and private (mode 0600)")
        token = file.read(4096).strip()
    if not token or len(token) >= 4096 or any(not 33 <= ord(char) <= 126 for char in token):
        raise ValueError("token file must contain one token")
    return token


class HistoryClient:
    """Fixed, read-only client for Home Assistant's documented API endpoints."""

    def __init__(self, base_url: str, token: str, *, timeout: float = 60):
        self.base_url = _base_url(base_url)
        self._token = token
        self._timeout = timeout
        self._opener = build_opener(_RejectRedirect(), ProxyHandler({}))

    def _get(self, path: str) -> bytes:
        request = Request(self.base_url + path, method="GET", headers={
            "Authorization": "Bearer " + self._token, "Accept": "application/json",
        })
        try:
            with self._opener.open(request, timeout=self._timeout) as response:
                return response.read()
        except HTTPError as error:
            error.close()
            raise ValueError(f"Home Assistant API returned HTTP {error.code}") from None
        except URLError as error:
            raise ValueError(f"Home Assistant API request failed ({type(error.reason).__name__})") from None

    def config(self) -> bytes:
        return self._get("/api/config")

    def states(self) -> bytes:
        return self._get("/api/states")

    def history(self, query_start: datetime, query_end: datetime, entities: list[str]) -> bytes:
        if not entities or any(not _ENTITY_ID.fullmatch(entity) for entity in entities):
            raise ValueError("History needs an explicit list of valid entity IDs")
        query = urlencode({"filter_entity_id": ",".join(entities), "end_time": utc_text(query_end),
                           "significant_changes_only": "0"})
        return self._get(f"/api/history/period/{quote(utc_text(query_start), safe='')}?{query}")

    async def registries(self) -> dict[str, bytes]:
        """Read both registries via the two fixed WebSocket list commands."""
        try:
            from aiohttp import ClientError, ClientSession, ClientTimeout, ClientWSTimeout, TraceConfig
        except ImportError:
            raise ValueError("registry discovery uses aiohttp from the Home Assistant test environment") from None

        async def reject_redirect(_session, _context, params):
            raise ValueError(f"Home Assistant WebSocket redirected (HTTP {params.response.status})")

        traces = TraceConfig()
        traces.on_request_redirect.append(reject_redirect)
        try:
            async with (ClientSession(timeout=ClientTimeout(total=self._timeout), trace_configs=[traces]) as session,
                        session.ws_connect(self.base_url + "/api/websocket",
                                           timeout=ClientWSTimeout(ws_receive=self._timeout),
                                           max_msg_size=0) as socket):
                if (await socket.receive_json())["type"] != "auth_required":
                    raise ValueError("unexpected Home Assistant WebSocket handshake")
                await socket.send_json({"type": "auth", "access_token": self._token})
                if (await socket.receive_json())["type"] != "auth_ok":
                    raise ValueError("Home Assistant WebSocket authentication failed")
                results = {}
                for request_id, registry in enumerate(("entity", "device"), 1):
                    await socket.send_json({"id": request_id, "type": f"config/{registry}_registry/list"})
                    message = await socket.receive_str()
                    reply = json.loads(message)
                    if (reply.get("id") != request_id or reply.get("type") != "result"
                            or not reply.get("success") or not isinstance(reply.get("result"), list)):
                        raise ValueError(f"Home Assistant {registry} registry read failed")
                    results[registry] = message.encode()
                return results
        except (ClientError, TimeoutError) as error:
            raise ValueError(f"Home Assistant WebSocket request failed ({type(error).__name__})") from None


def _key(*parts) -> str:
    value = json.dumps(parts, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(value.encode()).hexdigest()


def _serialize_window(start, end) -> dict:
    return {"start": utc_text(start), "end": utc_text(end)}


def _days(start, end, zone: ZoneInfo):
    while start < end:
        tomorrow = start.astimezone(zone).date() + timedelta(days=1)
        boundary = min(end, instant(datetime.combine(tomorrow, time(), zone)))
        yield start, boundary
        start = boundary


def _entity_spans(mapping: dict, start, end):
    """Split the logical window at explicit historical entity boundaries."""
    bounds = {start, end}
    for alias in mapping.get("aliases", []):
        for key in ("from", "until"):
            if alias.get(key):
                boundary = instant(alias[key])
                if start < boundary < end:
                    bounds.add(boundary)
    previous_entity, left = _entity_at(mapping, start), start
    for boundary in sorted(bounds - {start, end}):
        entity = _entity_at(mapping, boundary)
        if entity != previous_entity:
            yield previous_entity, left, boundary
            previous_entity, left = entity, boundary
    if left < end:
        yield previous_entity, left, end


def _entity_at(mapping: dict, at) -> str:
    for alias in mapping.get("aliases", []):
        if ((alias.get("from") is None or instant(alias["from"]) <= at)
                and (alias.get("until") is None or at < instant(alias["until"]))):
            return alias["entity_id"]
    return mapping["entity_id"]


def _groups(mappings, start, end):
    grouped = defaultdict(list)
    for mapping in mappings:
        for profile, left, right in _profile_spans(mapping, start, end):
            for entity, lower, upper in _entity_spans(profile, left, right):
                grouped[entity].append((profile, lower, upper))
    return grouped


def _profile_spans(mapping: dict, start, end):
    profile = dict(mapping, config_version=None)
    left = start
    for candidate in mapping["config_history"]:
        effective = candidate.get("effective_from")
        if effective is None or instant(effective) <= left:
            profile = candidate
            continue
        boundary = instant(effective)
        if boundary >= end:
            break
        yield profile, left, boundary
        profile, left = candidate, boundary
    yield profile, left, end


def _cursor_mappings(mappings: list[dict]) -> list[dict]:
    # Keep the existing cursor for initial bindings without an effective date.
    # Later versions include the history that changes how rows are classified.
    keys = {"config_history", "config_history_complete", "effective_from"}
    return [
        {key: value for key, value in item.items() if key not in keys}
        if item["config_version"] == 1 and item["effective_from"] is None else item
        for item in mappings
    ]


def _episode_anchor(mapping: dict, entity: str, at, left) -> bool:
    # A previous use of the same entity ID is insufficient at a rename.
    effective = mapping.get("effective_from")
    return (effective is None or instant(effective) <= at) and list(_entity_spans(mapping, at, left)) == [
        (entity, at, left)
    ]


def _rows(raw: bytes, query_start, query_end, requested: list[str]) -> dict:
    payload = json.loads(raw)
    if not isinstance(payload, list):
        raise ValueError("expected a full History response containing entity lists")
    grouped = {}
    for group in payload:
        if not isinstance(group, list):
            raise ValueError("expected entity lists in the History response")
        if not group:
            continue
        entity = group[0].get("entity_id") if isinstance(group[0], dict) else None
        if entity not in requested or entity in grouped:
            raise ValueError("unexpected entity list in History response")
        entries = []
        for order, row in enumerate(group):
            if (not isinstance(row, dict) or row.get("entity_id") != entity
                    or not isinstance(row.get("attributes"), dict) or not isinstance(row.get("state"), str)):
                raise ValueError("expected uncompressed, full History state with attributes")
            at = instant(row["last_updated"])
            if not query_start <= at < query_end or (entries and entries[-1][0] > at):
                raise ValueError("History rows are outside query bounds or out of order")
            if at == query_start and order:
                raise ValueError("multiple History values at the query boundary")
            entries.append((at, order, at == query_start, row))
        grouped[entity] = entries
    return grouped


def _csv_rows(raw: bytes, query_start, requested: set[str]) -> tuple[dict, int]:
    reader = _csv_reader(raw)
    if reader.fieldnames != ["entity_id", "state", "last_changed"]:
        raise ValueError("expected original HA History CSV header entity_id,state,last_changed")
    grouped = defaultdict(list)
    count = 0
    for count, row in enumerate(reader, 1):
        if None in row or any(value is None for value in row.values()):
            raise ValueError("malformed History CSV row")
        entity = row["entity_id"]
        if entity not in requested:
            continue
        at = instant(row["last_changed"])
        entries = grouped[entity]
        entries.append((at, count, not entries and at == query_start, row))
    for entries in grouped.values():
        entries.sort(key=lambda entry: (entry[0], entry[1]))
    return grouped, count


def _event(mapping: dict, entity: str, entry: tuple, origin: str, source_kind: str, order_group: str) -> dict:
    at, order, boundary, row = entry
    attributes = row.get("attributes", {})
    event = {
        "source": mapping["source"], "signal_id": mapping["signal_id"], "entity_id": entity,
        "binding_id": mapping["binding_id"], "config_version": mapping["config_version"],
        "event_at": utc_text(at), "source_order": order, "order_group": order_group,
        "state": row["state"], "attributes": attributes, "unit": attributes.get("unit_of_measurement"),
        "origin": origin, "source_kind": source_kind, "boundary": boundary,
        "evidence": "query_start_value" if boundary else (
            "recorded_update" if source_kind == "ha_rest" else "csv_state_or_statistic"),
        "raw": row,
    }
    if row.get("last_changed"):
        event["last_changed_utc"] = utc_text(row["last_changed"])
    if source_kind == "ha_csv" and mapping.get("csv_unit"):
        event.update(unit=mapping["csv_unit"], unit_basis="explicit_csv_mapping")
    return event


def _verified_span(mapping, left, right) -> bool:
    # This optional input is a locally verified Recorder retention/filter and
    # continuity contract, per binding. Responses alone cannot establish it.
    return any(instant(span["start"]) <= left and right <= instant(span["end"])
               for span in mapping.get("verified_recorder_coverage", []))


def _block_events(rows, bindings, origin, source_kind, order_group):
    events, coverage = [], []
    for entity, entries in bindings.items():
        observations = rows.get(entity, [])
        for mapping, left, right in entries:
            first = bisect_left(observations, left, key=lambda entry: entry[0])
            stop = bisect_left(observations, right, lo=first, key=lambda entry: entry[0])
            preceding = []
            for index in range(first - 1, -1, -1):
                entry = observations[index]
                at = entry[0]
                if preceding and preceding[-1][0] != at:
                    break
                if not _episode_anchor(mapping, entity, at, left):
                    break
                preceding.append(entry)
            preceding.reverse()
            selected = observations[first:stop]
            events += [_event(mapping, entity, entry, origin, source_kind, order_group)
                       for entry in preceding + selected]
            # A row/projection exactly at left can establish the first state
            # from that instant without providing a previous physical state.
            has_left_state = bool(preceding or (selected and selected[0][0] == left))
            verified = (source_kind == "ha_rest" and mapping["config_version"] is not None
                        and _verified_span(mapping, left, right))
            complete = verified and has_left_state
            if source_kind == "ha_csv":
                reason = "csv_detail_and_continuity_unverified"
            elif not has_left_state:
                reason = "missing_left_state"
            elif not verified:
                reason = "recorder_continuity_unverified"
            else:
                reason = "locally_verified_recorder_coverage"
            prior_state = preceding[-1][3]["state"] if preceding else None
            if prior_state in (None, ""):
                prior_status = "missing"
            elif prior_state in ("unknown", "unavailable"):
                prior_status = prior_state
            else:
                prior_status = "available"
            coverage.append({
                "source": mapping["source"], "signal_id": mapping["signal_id"], "entity_id": entity,
                "origin": origin, "source_kind": source_kind, "config_version": mapping["config_version"],
                **_serialize_window(left, right), "complete": complete, "reason": reason,
                "prior_status": prior_status, "prior_at": utc_text(preceding[-1][0]) if preceding else None,
                "interval_rows": len(selected), "prior_rows": len(preceding),
            })
    return events, coverage


def _row_counts(coverage: list[dict]) -> list[dict]:
    fields = ("signal_id", "entity_id", "config_version", "start", "end", "interval_rows", "prior_rows")
    return [{field: row[field] for field in fields} for row in coverage]


def _candidate(source, entity, state, registry):
    classes = {"temperature": "temperature", "opening": "binary", "window": "binary", "door": "binary",
               "energy": "energy", "power": "power", "flow_rate": "analog"}
    attributes = state.get("attributes", {})
    device_class = attributes.get("device_class") or registry.get("device_class") or registry.get("original_device_class")
    domain = entity.split(".", 1)[0]
    kind = classes.get(device_class)
    reason = "device_class"
    if kind is None and domain in {"switch", "number", "input_number", "climate", "water_heater", "valve", "weather"}:
        kind, reason = "unclassified", "entity_domain"
    if kind is None:
        return None
    registry_id = registry.get("id")
    binding_id = signal_id_for_entity(source, entity, registry_id)
    value_type = {"binary": "binary", "unclassified": "text"}.get(kind, "continuous")
    return {
        "source": source, "signal_id": binding_id, "binding_id": binding_id, "entity_id": entity,
        "registry_id": registry_id, "device_id": registry.get("device_id"), "role": "unconfirmed",
        "kind": kind, "unit": attributes.get("unit_of_measurement"), "device_class": device_class,
        "value_type": value_type,
        "mapping_evidence": reason, "confirmed": False, "config_version": 1,
    }


def discover(store: ObserveStore, client: HistoryClient, source: str, *, with_registry: bool = True,
             origin: str = "observed", run_id: str = "default", refresh: bool = False) -> dict:
    """Persist inventory response bytes and return unconfirmed mapping candidates."""
    inventory_key = _key("ha_inventory", source, origin, run_id, with_registry)
    existing = store.inventory_snapshot(inventory_key)
    if existing is not None and not refresh:
        return existing
    captured_at = utc_now()
    config, states = client.config(), client.states()
    config_obj, state_list = json.loads(config), json.loads(states)
    if not isinstance(config_obj, dict) or not isinstance(state_list, list):
        raise ValueError("unexpected Home Assistant config or states response")
    raw = {"config": config, "states": states}
    if with_registry:
        raw.update(asyncio.run(client.registries()))
    registry = {row["entity_id"]: row for row in json.loads(raw["entity"])["result"]} if with_registry else {}
    devices = json.loads(raw["device"])["result"] if with_registry else []
    state_by_entity = {row["entity_id"]: row for row in state_list}
    candidates = []
    for entity in sorted(state_by_entity.keys() | registry.keys()):
        candidate = _candidate(source, entity, state_by_entity.get(entity, {}), registry.get(entity, {}))
        if candidate is not None:
            candidates.append(candidate)
    report = {"source": source, "origin": origin, "captured_at": captured_at,
              "ha_version": config_obj.get("version"), "time_zone": config_obj.get("time_zone"),
              "entities": len(state_by_entity), "registry_entities": len(registry) if with_registry else None,
              "registry_devices": len(devices) if with_registry else None,
              "recorder": {"run_started_at": None, "retention_days": None, "status": "not_exposed_by_config_api"},
              "recorder_retention_verified": False, "candidates": candidates}
    store.record_inventory(inventory_key, report, raw)
    return store.inventory_snapshot(inventory_key)


def import_rest(store: ObserveStore, client: HistoryClient, source: str, start, end, *,
                zone: ZoneInfo, origin: str = "observed", batch_size: int = 20,
                run_id: str = "default", sample: bool = True, signal_ids=None) -> dict:
    """Import bounded day/entity batches. Successfully committed blocks are skipped on retry."""
    start, end = instant(start), instant(end)
    mappings = store.mappings(source=source, signal_ids=signal_ids, with_history=True)
    if not mappings or start >= end or batch_size <= 0:
        raise ValueError("REST import requires mappings, a nonempty interval, and a positive batch size")
    if end > datetime.now(end.tzinfo):
        raise ValueError("REST History import requires a closed interval")
    cursor_mappings = _cursor_mappings(mappings)
    windows = list(_days(start, end, zone))
    if sample:
        windows.insert(0, (start, min(windows[0][1], start + timedelta(minutes=10))))
    written, skipped = 0, 0
    for index, (left, right) in enumerate(windows):
        kind = "rest_sample" if sample and index == 0 else "rest_day"
        by_entity = _groups(mappings, left, right)
        entities = sorted(by_entity)
        for base in range(0, len(entities), batch_size):
            batch = entities[base:base + batch_size]
            page = {entity: by_entity[entity] for entity in batch}
            block_id = _key(kind, run_id, source, origin, utc_text(left), utc_text(right), batch, cursor_mappings)
            if store.has_block(block_id):
                skipped += 1
                continue
            query_start, query_end = left - _OVERLAP, right + _OVERLAP
            raw = client.history(query_start, query_end, batch)
            received_at = utc_now()
            rows = _rows(raw, query_start, query_end, batch)
            events, coverage = _block_events(rows, page, origin, "ha_rest", block_id)
            metadata = {
                "kind": kind, "source": source, "origin": origin, "received_at": received_at,
                "query_start": utc_text(query_start), "query_end": utc_text(query_end),
                **_serialize_window(left, right), "entities": batch, "run_id": run_id,
                "raw_rows": sum(map(len, rows.values())), "raw_rows_scope": "overlapping_query_response",
                "signal_row_counts": _row_counts(coverage), "resume_at": utc_text(right),
                "batch_index": base // batch_size + 1,
                "batch_count": (len(entities) + batch_size - 1) // batch_size,
            }
            committed = store.record_block(block_id, metadata, raw, events, coverage if kind == "rest_day" else ())
            written += committed
            skipped += not committed
    return {"written": written, "skipped": skipped}


def import_csv(store: ObserveStore, source: str, start, end, inputs, *, zone: ZoneInfo,
               origin: str = "observed", requested_entities: set[str] | None = None,
               received_at: str | None = None, query_end: str | None = None, signal_ids=None) -> dict:
    """Read original M0 History CSV files without a Home Assistant credential."""
    start, end = instant(start), instant(end)
    mappings = store.mappings(source=source, signal_ids=signal_ids, with_history=True)
    if not mappings or start >= end or not inputs:
        raise ValueError("CSV import requires mappings, a nonempty interval, and original CSV input")
    if query_end is not None and end > instant(query_end):
        raise ValueError("the logical CSV window extends past the export query")
    windows = list(_days(start, end, zone))
    cursor_mappings = _cursor_mappings(mappings)
    entities = set(_groups(mappings, start, end))
    if requested_entities is not None:
        if not requested_entities or requested_entities - entities:
            raise ValueError("every requested CSV entity needs a mapping")
        entities = requested_entities
    written, skipped = 0, 0
    for query_start, path in inputs:
        query_start = instant(query_start)
        if query_start > start:
            raise ValueError("the logical CSV window begins before the export query")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        pages = [(left, right, _key("csv_day", source, origin, utc_text(left), utc_text(right),
                                  utc_text(query_start), query_end, digest, sorted(entities), cursor_mappings))
                 for left, right in windows]
        pending = [(left, right, key) for left, right, key in pages if not store.has_block(key)]
        skipped += len(pages) - len(pending)
        if not pending:
            continue
        rows, raw_count = _csv_rows(raw, query_start, entities)
        selected_count = sum(len(entries) for entries in rows.values())
        archive = raw
        scope = "entire_original_file"
        if selected_count != raw_count:
            output = io.StringIO(newline="")
            writer = csv.DictWriter(output, fieldnames=["entity_id", "state", "last_changed"])
            writer.writeheader()
            writer.writerows(row for row in _csv_reader(raw) if row["entity_id"] in entities)
            archive = output.getvalue().encode()
            scope = "mapped_rows_of_original_file"
        for left, right, block_id in pending:
            bindings = {entity: spans for entity, spans in _groups(mappings, left, right).items()
                        if entity in entities}
            events, coverage = _block_events(rows, bindings, origin, "ha_csv", digest)
            metadata = {"kind": "csv_day", "source": source, "origin": origin, "file": path.name,
                        "query_start": utc_text(query_start), "query_end": utc_text(query_end) if query_end else None,
                        **_serialize_window(left, right),
                        "entities": sorted(bindings), "raw_rows": selected_count, "raw_rows_scope": scope,
                        "original_sha256": digest,
                        "signal_row_counts": _row_counts(coverage), "resume_at": utc_text(right)}
            if received_at is not None:
                metadata["received_at"] = utc_text(received_at)
            committed = store.record_block(block_id, metadata, archive, events, coverage)
            written += committed
            skipped += not committed
    return {"written": written, "skipped": skipped}


def _mapping_input(path: Path, source: str) -> list[dict]:
    payload = json.loads(path.read_bytes())
    values = payload.get("mappings") if isinstance(payload, dict) else payload
    if not isinstance(values, list) or not values:
        raise ValueError("provide a nonempty mapping list")
    if (any(not isinstance(item, dict) or item.get("source") != source for item in values)
            or len({item["signal_id"] for item in values}) != len(values)):
        raise ValueError("mapping needs unique signal IDs from the requested source")
    return values


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inventory", "rest", "csv"):
        command = commands.add_parser(name)
        command.add_argument("--db", type=Path, required=True, help="private SQLite database")
        command.add_argument("--source", required=True, help="stable, local identifier of this HA source")
        command.add_argument("--output", type=Path, help="private JSON inventory, mapping and journal")
        command.add_argument("--origin", choices=("observed", "synthetic"), default="observed")
        if name in ("rest", "csv"):
            command.add_argument("--mapping", type=Path, required=True)
            command.add_argument("--from", dest="start", required=True)
            command.add_argument("--until", dest="end", required=True)
            command.add_argument("--zone", help="calendar zone for daily blocks (CSV default Europe/Berlin)")
        if name in ("inventory", "rest"):
            command.add_argument("--url", required=name == "rest")
            command.add_argument("--token-file", type=Path)
            command.add_argument("--run-id", default="default", help="new value starts a fresh read of committed blocks")
            command.add_argument("--no-registry", action="store_true", help="discover config and states via REST alone")
        if name == "rest":
            command.add_argument("--batch-size", type=int, default=20, help="entities per History request")
        if name == "csv":
            command.add_argument("--input", nargs=2, action="append", required=True, metavar=("QUERY_FROM", "CSV"))
    return parser


@contextmanager
def _project_import_lock(db: Path, *, inventory: bool = False):
    """Share the offline backup lock when writing either project storage layout."""
    from custom_components.thermotwin.project_data import ProjectData

    path = db.resolve()
    storage = next((p for p in path.parents if p.name == ".storage"), None)
    if storage is None:
        if path.name == "home-assistant_v2.db":
            raise ValueError("The HA recorder is not a project import destination")
        yield
        return
    parts = path.relative_to(storage).parts
    if inventory:
        raise ValueError("Choose a separate private database outside HA storage for a site inventory")
    if len(parts) == 2 and parts[0].startswith("thermotwin_observe_") and parts[1] == "observe.sqlite3":
        entry_id = parts[0].removeprefix("thermotwin_observe_")
    elif len(parts) == 3 and parts[0].startswith("thermotwin_project_") and parts[1:] == ("observe", "observe.sqlite3"):
        entry_id = parts[0].removeprefix("thermotwin_project_")
    else:
        raise ValueError("Choose a project OBSERVE database inside HA storage")
    project = ProjectData(storage, entry_id)
    with project.offline():
        if project.observations / "observe.sqlite3" != path:
            raise ValueError("Choose the active project storage layout")
        yield


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        source_files = [getattr(args, name, None) for name in ("mapping", "token_file")]
        inputs = [(started, Path(path)) for started, path in getattr(args, "input", [])]
        source_files += [path for _, path in inputs]
        protected = {path.resolve() for path in source_files if path is not None}
        if args.db.resolve() in protected or (args.output and args.output.resolve() in protected | {args.db.resolve()}):
            raise ValueError("database and output must use separate paths from original inputs")
        if bool(getattr(args, "url", None)) != bool(getattr(args, "token_file", None)):
            raise ValueError("online imports require both a Home Assistant URL and a private token file")
        if args.output is not None:
            _check_report_destination(args.output, new_only=True)
        with _project_import_lock(args.db, inventory=args.command == "inventory" and bool(args.url)):
            store = ObserveStore(args.db)
            if args.command != "inventory":
                start, end = instant(args.start), instant(args.end)
                if start >= end:
                    raise ValueError("require --from earlier than --until")
                mappings = _mapping_input(args.mapping, args.source)
                store.put_mappings(mappings, import_only=True)
                signal_ids = [mapping["signal_id"] for mapping in mappings]
            settings = {}
            if getattr(args, "url", None):
                client = HistoryClient(args.url, _read_token(args.token_file))
                if args.command == "inventory":
                    settings = discover(store, client, args.source, with_registry=not args.no_registry,
                                        origin=args.origin, run_id=args.run_id, refresh=True)
                elif not args.zone:
                    # Only the zone is needed to choose calendar-day boundaries.
                    settings = {"time_zone": json.loads(client.config()).get("time_zone")}
            if args.command == "rest":
                result = import_rest(store, client, args.source, start, end,
                                     zone=ZoneInfo(args.zone or settings.get("time_zone") or "Europe/Berlin"),
                                     origin=args.origin, batch_size=args.batch_size, run_id=args.run_id, signal_ids=signal_ids)
            elif args.command == "csv":
                result = import_csv(store, args.source, start, end, inputs,
                                    zone=ZoneInfo(args.zone or "Europe/Berlin"), origin=args.origin, signal_ids=signal_ids)
            else:
                result = {}
            report = store.inventory(source=args.source)
            if args.output is not None:
                _save_private(args.output, dict(report, result=result), new_only=True)
            print(json.dumps({"mappings": len(report["mappings"]), "blocks": len(report["blocks"]),
                              "inventories": len(report["inventories"]), **result}))
    except (OSError, sqlite3.Error, ValueError, TypeError, csv.Error, KeyError, ZoneInfoNotFoundError) as error:
        parser.exit(2, f"OBSERVE import failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
