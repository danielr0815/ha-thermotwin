"""Verify OBSERVE persistence, resumable import, and the actual HA Recorder response."""

import asyncio
import json
import socket
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
from unittest.mock import Mock
from zoneinfo import ZoneInfo

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer
from homeassistant.auth.const import GROUP_ID_ADMIN
from homeassistant.components import history
from homeassistant.components.recorder import get_instance
from homeassistant.core import HomeAssistant

from custom_components.thermotwin.observe_store import ObserveStore, instant, signal_id_for_entity, utc_text
from scripts import ha_demo, observe_import
from scripts.observe_import import HistoryClient, _days, discover, import_csv, import_rest

SOURCE = "local-fixture"
BEGIN = "2025-02-08T23:00:00Z"
DAY = "2025-02-09T23:00:00Z"
END = "2025-02-10T23:00:00Z"
ZONE = ZoneInfo("Europe/Berlin")


def mapping(signal, entity, **options):
    return {"source": SOURCE, "signal_id": signal, "entity_id": entity,
            "kind": "window_contact", **options}


def event(state, at=DAY, **options):
    return {"source": SOURCE, "signal_id": "pump", "entity_id": "switch.pump",
            "state": state, "event_at": at, **options}


def test_store_keeps_order_raw_receipt_and_distinct_provenance(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.put_mappings([mapping("pump", "switch.pump", binding_id="shared-pump", config_version=2)])
    first = event("0", source_order=3, received_at="2025-02-11T12:00:00Z", raw={"raw": "0"}, source_kind="ha_live")
    second = event("on", source_order=4, received_at="2025-02-11T12:00:01Z", old_state="off", source_kind="ha_live")
    first_id, second_id = store.append_events([first, second])
    digest = store.append_event(event("0", source_kind="ha_rest", received_at="2025-02-12T12:00:00Z"))
    assert digest == first_id
    assert store.append_event(event("0", origin="synthetic", source_kind="ha_rest")) != first_id
    assert store.raw_event(first_id) == {"raw": "0"}
    assert store.raw_event(second_id)["old_state"] == "off"

    rows = store.events("2025-02-10T00:00:00Z", END, source=SOURCE, origin="observed")
    assert [row["event_id"] for row in rows] == [first_id, second_id]
    assert all(row["prior"] and row["binding_id"] == "shared-pump" and row["config_version"] == 2 for row in rows)
    assert rows[0]["value"] == 0
    assert rows[0]["occurred_at_utc"] == utc_text(DAY)
    assert rows[0]["received_at_utc"] == utc_text(first["received_at"])
    assert store.events(DAY, END, source="different") == []
    assert store.events(BEGIN, DAY, source=SOURCE) == []
    assert store.path.stat().st_mode & 0o077 == 0


def test_block_failure_and_concurrent_retry_are_atomic(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    with pytest.raises(ValueError):
        store.record_block("broken", {"source": SOURCE}, b"raw-data",
                           [event("unknown"), event("on", source_order="invalid")])
    assert store.events(BEGIN, END) == []
    assert not store.has_block("broken")
    assert store.inventory()["blocks"] == []

    def write(_):
        return ObserveStore(store.path).record_block("day", {"source": SOURCE}, b"raw-data", [event("unavailable")])

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(write, range(4))) == 1
    rows = store.events(BEGIN, END)
    assert len(rows) == 1 and rows[0]["quality"] == "unavailable" and rows[0]["value"] is None
    assert store.raw_input(rows[0]["source_sha256"][0]) == b"raw-data"


def test_late_live_corroboration_keeps_original_and_previous_state(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.record_block("recorder", {"source": SOURCE, "received_at": END},
                       b"recorder-response", [event("on", source_kind="ha_rest", raw={"old": "original"})])
    offered = event("on", source_kind="ha_live", old_state="off",
                    received_at="2025-02-11T01:00:00Z", raw={"new": "live"})
    event_id = store.append_event(offered)
    assert store.append_event(offered) == event_id
    _, events, _ = store.report_inputs(BEGIN, END, source=SOURCE)
    assert len(events) == 1 and events[0]["received_at"] == utc_text(END)
    assert events[0]["old_state"] == "off"
    assert events[0]["old_state_received_at"] == utc_text(offered["received_at"])
    assert store.raw_event(event_id) == {"old": "original"}
    assert store.additional_observations(event_id) == [{
        "received_at": utc_text(offered["received_at"]), "source_kind": "ha_live",
        "original": {"new": "live"}, "old_state": "off",
    }]
    store.append_event(dict(offered, old_state="on"))
    assert store.events(BEGIN, END)[0]["old_state"] is None
    assert store.events(BEGIN, END)[0]["old_state_conflict"]


def test_report_inputs_include_coverage_back_to_the_prior_state(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.put_mappings([mapping("pump", "switch.pump")])
    zero = instant(BEGIN)
    boundaries = [utc_text(zero + timedelta(minutes=minute)) for minute in range(5)]
    store.append_event(event("on", at=boundaries[0], source_kind="ha_live"))
    coverage = [
        {"source": SOURCE, "signal_id": "pump", "entity_id": "switch.pump", "origin": "observed",
         "source_kind": "ha_live", "start": boundaries[i], "end": boundaries[i + 1], "complete": True,
         "config_version": 1}
        for i in (0, 1, 3)
    ]
    store.put_coverage(coverage)
    _, events, windows = store.report_inputs(boundaries[1], boundaries[4], source=SOURCE)
    assert len(events) == 1 and events[0]["prior"]
    assert [(row["start"], row["end"]) for row in windows] == [
        (boundaries[0], boundaries[1]), (boundaries[1], boundaries[2]), (boundaries[3], boundaries[4]),
    ]


def test_mappings_retain_versions_and_reject_stale_imports_atomically(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    original = mapping("pump", "switch.pump", live=True, enabled=True)
    original["kind"] = "pump_command"
    store.put_mappings([original])
    store.append_event(event("on", at=BEGIN))
    revised = dict(original, kind="pump_feedback", config_version=2, effective_from=DAY)
    store.put_mappings([revised])
    with pytest.raises(ValueError, match="newer published version"):
        store.put_mappings([mapping("other", "switch.other"), original], import_only=True)
    with pytest.raises(ValueError, match="different content"):
        store.put_mappings([dict(revised, live=False)], import_only=True)
    with pytest.raises(ValueError, match="managed by live OBSERVE"):
        store.put_mappings([dict(revised, config_version=3, effective_from=END, live=False)], import_only=True)

    mappings, rows, _ = store.report_inputs(BEGIN, END, source=SOURCE)
    assert len(mappings) == 1 and mappings[0]["live"] and mappings[0]["enabled"]
    assert mappings[0]["kind"] == "pump_feedback"
    assert [(m["kind"], m["effective_from"]) for m in mappings[0]["config_history"]] == [
        ("pump_command", None), ("pump_feedback", utc_text(DAY)),
    ]
    assert [row["config_version"] for row in rows] == [1]

    path = tmp_path / "history.csv"
    path.write_text(f"entity_id,state,last_changed\nswitch.pump,on,{BEGIN}\nswitch.pump,off,{DAY}\n")
    query = "2025-02-08T22:00:00Z"
    import_csv(store, SOURCE, BEGIN, END, [(query, path)], zone=ZONE)
    assert [row["config_version"] for row in store.events(BEGIN, END) if row["source_kind"] == "ha_csv"] == [1, 2]


def test_legacy_migration_leaves_unavailable_versions_unverified(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.put_mappings([mapping("pump", "switch.pump")])
    store.append_event(event("on", at=BEGIN))
    store.put_mappings([mapping("pump", "switch.pump", config_version=2, effective_from=DAY)])
    with sqlite3.connect(store.path) as db:
        db.execute("DROP TABLE mapping_versions")
        db.execute("UPDATE mappings SET data = json_remove(data, '$.effective_from')")
        db.execute("PRAGMA user_version=2")

    store = ObserveStore(store.path)
    mappings, rows, _ = store.report_inputs(BEGIN, END, source=SOURCE)
    assert not mappings[0]["config_history_complete"]
    assert len(mappings[0]["config_history"]) == 1
    assert mappings[0]["effective_from_basis"] == "legacy_mapping_observed_at_migration"
    assert rows[0]["config_version"] == 1 and rows[0]["binding_version_unverified"]
    path = tmp_path / "history.csv"
    path.write_text(f"entity_id,state,last_changed\nswitch.pump,off,{DAY}\n")
    import_csv(store, SOURCE, BEGIN, END, [(BEGIN, path)], zone=ZONE)
    rows = store.events(BEGIN, END)
    assert rows[-1]["config_version"] is None and rows[-1]["binding_version_unverified"]


class FakeHistory:
    def __init__(self):
        self.calls = []
        self.fail = True

    def history(self, query_start, query_end, entities):
        self.calls.append((query_start, query_end, entities))
        if self.fail and len(self.calls) == 2:
            raise TimeoutError("interrupted")
        entity = entities[0]

        def state(at, value, unit=None):
            return {"entity_id": entity, "last_updated": utc_text(at), "last_changed": utc_text(at),
                    "state": value, "attributes": {"unit_of_measurement": unit} if unit else {}}

        rows = [state(query_start, "on")]
        if query_start < instant(DAY) < query_end:
            rows += [state(DAY, "0", "C"), state(DAY, "32", "F")]
        return json.dumps([rows]).encode()


def test_rest_resumes_two_overlapping_day_blocks_and_keeps_real_midnight_updates(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.put_mappings([mapping("pump", "switch.pump", verified_recorder_coverage=[{"start": BEGIN, "end": END}])])
    client = FakeHistory()
    with pytest.raises(TimeoutError):
        import_rest(store, client, SOURCE, BEGIN, END, zone=ZONE, sample=False)
    assert len(store.inventory()["blocks"]) == 1
    client.fail = False
    assert import_rest(store, client, SOURCE, BEGIN, END, zone=ZONE, sample=False) == {"written": 1, "skipped": 1}
    assert import_rest(store, client, SOURCE, BEGIN, END, zone=ZONE, sample=False) == {"written": 0, "skipped": 2}
    assert len(client.calls) == 3
    assert client.calls[0][1] > instant(DAY) > client.calls[-1][0]
    events = store.events(DAY, END)
    assert events[0]["boundary"] and events[0]["prior"] and events[0]["quality"] == "held"
    assert [(row["value"], row["unit"], row["source_order"]) for row in events[1:]] == [(0, "C", 1), (32, "F", 2)]
    assert all(row["event_at"] == utc_text(DAY) and not row["boundary"] for row in events[1:])
    assert all(row["complete"] for row in store.coverage(BEGIN, END))
    assert store.coverage(DAY, END)[0]["prior_at"] == events[0]["event_at"]
    first, second = sorted(store.inventory()["blocks"], key=lambda block: block["start"])
    assert first["raw_rows_scope"] == "overlapping_query_response" and first["raw_rows"] == 3
    assert first["signal_row_counts"][0]["interval_rows"] == 0
    assert second["signal_row_counts"][0]["interval_rows"] == 2
    assert second["signal_row_counts"][0]["prior_rows"] == 1
    assert second["normalization"] == [{
        "signal_id": "pump", "config_version": 1, "new_events": 3, "matches_existing": 0,
    }]


def test_csv_original_remains_unverified_with_rename_and_missing_values(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.put_mappings([mapping("pump", "switch.pump", aliases=[{"entity_id": "switch.old_pump", "until": DAY}])])
    path = tmp_path / "history.csv"
    raw = ("entity_id,state,last_changed\n"
           f"switch.old_pump,on,{BEGIN}\n"
           "switch.old_pump,unavailable,2025-02-09T16:00:00Z\n"
           f"switch.old_pump,off,{DAY}\n"
           f"switch.pump,0,{DAY}\n"
           "switch.pump,,2025-02-10T10:00:00Z\n"
           "switch.pump,NaN,2025-02-10T10:01:00Z\n").encode()
    path.write_bytes(raw)
    assert import_csv(store, SOURCE, BEGIN, END, [(BEGIN, path)], zone=ZONE) == {"written": 2, "skipped": 0}
    assert import_csv(store, SOURCE, BEGIN, END, [(BEGIN, path)], zone=ZONE) == {"written": 0, "skipped": 2}
    rows = store.events(BEGIN, END)
    assert [r["state"] for r in rows] == ["on", "unavailable", "0", "", "NaN"]
    assert [r["value"] for r in rows] == ["on", None, 0, None, None]
    assert rows[0]["boundary"] and rows[0]["event_role"] == "prior"
    assert rows[2]["quality"] == "suspect" and rows[3]["quality"] == "missing"
    assert rows[4]["availability"] == "indeterminate"
    assert len({r["source_sha256"][0] for r in rows}) == 1
    assert store.raw_input(rows[0]["source_sha256"][0]) == raw
    coverage = store.coverage(BEGIN, END)
    assert [r["entity_id"] for r in coverage] == ["switch.old_pump", "switch.pump"]
    assert all(not r["complete"] and r["prior_status"] == "missing" for r in coverage)
    assert all(block["raw_rows_scope"] == "entire_original_file" and block["raw_rows"] == 6
               for block in store.inventory()["blocks"])


def test_stable_registry_id_and_returning_alias(tmp_path):
    a, b = "switch.pump", "switch.replacement_name"
    signal_id = signal_id_for_entity(SOURCE, a, "stable-uuid")
    assert signal_id_for_entity(SOURCE, b, "stable-uuid") == signal_id
    assert signal_id_for_entity("elsewhere", b, "stable-uuid") != signal_id
    assert signal_id_for_entity(SOURCE, a) != signal_id_for_entity(SOURCE, b)

    mid = "2025-02-10T11:00:00Z"
    store = ObserveStore(tmp_path / "observe.sqlite3")
    aliases = [{"entity_id": a, "until": DAY},
               {"entity_id": b, "from": DAY, "until": mid}]
    store.put_mappings([mapping(signal_id, a, aliases=aliases)])
    with pytest.raises(ValueError, match="must not overlap"):
        store.put_mappings([mapping(signal_id, a, aliases=aliases + [{"entity_id": a, "from": DAY, "until": mid}])])

    path = tmp_path / "history.csv"
    path.write_text(f"entity_id,state,last_changed\n{a},on,{BEGIN}\n{a},on,{DAY}\n{b},off,{DAY}\n{a},on,{mid}\n")
    import_csv(store, SOURCE, BEGIN, END, [(BEGIN, path)], zone=ZONE, signal_ids=[signal_id])
    assert [(row["entity_id"], row["state"]) for row in store.events(BEGIN, END)] == [
        (a, "on"), (b, "off"), (a, "on"),
    ]
    assert [row["prior_at"] for row in store.coverage(BEGIN, END)] == [None, None, None]


def test_calendar_page_has_real_duration_around_dst():
    days = list(_days(instant("2026-03-28T23:00:00Z"), instant("2026-03-30T22:00:00Z"), ZONE))
    assert [(right - left).total_seconds() for left, right in days] == [23 * 3600, 24 * 3600]


def test_rest_history_uses_documented_get_filters_and_omits_presence_flags(monkeypatch):
    captured = []
    client = HistoryClient("http://127.0.0.1:8123", "fixture-token")
    monkeypatch.setattr(client, "_get", lambda url: captured.append(url) or b"[]")
    assert client.history(instant(BEGIN), instant(DAY), ["switch.pump", "sensor.temp"]) == b"[]"
    url = urlsplit(captured[0])
    assert unquote(url.path) == "/api/history/period/" + utc_text(BEGIN)
    assert parse_qs(url.query) == {"filter_entity_id": ["switch.pump,sensor.temp"],
                                 "end_time": [utc_text(DAY)], "significant_changes_only": ["0"]}


def test_home_assistant_clients_reject_credential_redirects():
    async def verify():
        forwarded = []

        async def target(request):
            forwarded.append(request)
            return web.Response()

        receiver = web.Application()
        receiver.router.add_get("/foreign", target)
        async with TestServer(receiver) as remote:
            reads = []

            async def redirect(request):
                reads.append((request.path, request.headers.get("Authorization")))
                raise web.HTTPFound(remote.make_url("/foreign"))

            origin = web.Application()
            origin.router.add_get("/api/{endpoint}", redirect)
            async with TestServer(origin) as server:
                client = HistoryClient(str(server.make_url("/")), "fixture-token")
                with pytest.raises(ValueError, match="redirected"):
                    await asyncio.to_thread(client.config)
                with pytest.raises(ValueError, match="redirected"):
                    await client.registries()
                assert reads == [("/api/config", "Bearer fixture-token"), ("/api/websocket", None)]
                assert forwarded == []

    asyncio.run(verify())


def test_real_home_assistant_history_and_inventory(tmp_path, monkeypatch):
    async def verify():
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        monkeypatch.setattr(ha_demo, "PORT", port)
        folder = tmp_path / "ha"
        folder.mkdir()
        settings = ha_demo.prepare(folder, serve=True)
        hass = HomeAssistant(str(folder))
        try:
            await ha_demo.setup_core(hass, settings, serve=True)
            await ha_demo.setup_simulation(hass)
            # Current test states are produced by an isolated Recorder.
            entity = "binary_sensor.recorder_observe_window"
            attrs = {"device_class": "window", "label": "first"}
            prior = datetime.now(timezone.utc)
            start = prior + timedelta(seconds=2)
            updated = start + timedelta(seconds=1)
            end = start + timedelta(seconds=2)
            # Place the first value before the REST overlap and keep the
            # state change exactly at the logical import boundary.
            hass.states.async_set(entity, "on", attrs, timestamp=prior.timestamp())
            hass.states.async_set(entity, "off", attrs, timestamp=start.timestamp())
            hass.states.async_set(entity, "off", dict(attrs, label="attribute-only"),
                                  timestamp=updated.timestamp())
            await get_instance(hass).async_block_till_done()
            user = await hass.auth.async_create_user("Synthetic Reader", group_ids=[GROUP_ID_ADMIN])
            url = f"http://127.0.0.1:{port}"
            token = await hass.auth.async_create_refresh_token(user, client_id=url)
            client = HistoryClient(url, hass.auth.async_create_access_token(token))
            store = ObserveStore(tmp_path / "observe.sqlite3")
            store.put_mappings([mapping("window", entity)])
            inventory = await asyncio.to_thread(discover, store, client, SOURCE, origin="synthetic")
            assert inventory["registry_devices"] >= 1
            assert entity in {c["entity_id"] for c in inventory["candidates"]}
            assert set(inventory["sha256"]) == {"config", "states", "entity", "device"}

            # Move only the request clocks past the explicit Recorder timestamps.
            class ClosedWindowClock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return (end + timedelta(seconds=2)).astimezone(tz)

            with monkeypatch.context() as clock:
                date_util = Mock(wraps=history.dt_util)
                date_util.utcnow.side_effect = lambda: ClosedWindowClock.now(timezone.utc)
                clock.setattr(history, "dt_util", date_util)
                clock.setattr(observe_import, "datetime", ClosedWindowClock)
                result = await asyncio.to_thread(import_rest, store, client, SOURCE, start, end,
                                                 zone=ZONE, origin="synthetic", sample=False)
            assert result == {"written": 1, "skipped": 0}
            events = store.events(utc_text(start), utc_text(end), origin="synthetic")
            assert [(e["state"], e["boundary"], e["prior"]) for e in events] == [
                ("on", True, True), ("off", False, False), ("off", False, False),
            ]
            assert events[1]["event_at"] == utc_text(start)
            assert events[2]["event_at"] == utc_text(updated)
            assert events[1]["last_changed_utc"] == events[2]["last_changed_utc"]
            assert events[2]["attributes"]["label"] == "attribute-only"
            raw_entries = json.loads(store.raw_input(events[0]["source_sha256"][0]))[0]
            assert {"entity_id", "state", "attributes", "last_changed", "last_updated"} <= set(raw_entries[0])
        finally:
            await hass.async_stop(force=True)

    asyncio.run(verify())
