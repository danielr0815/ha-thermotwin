"""Verify the bounded, identity-checked Recorder view used by passive forecasts."""

import asyncio
import json
import logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.components.recorder import history, statistics
from homeassistant.components.recorder.db_schema import (
    METADATA_ID_LAST_UPDATED_INDEX_TS, StateAttributes, States, StatesMeta,
)
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.tasks import SynchronizeTask
from homeassistant.config_entries import ConfigEntries
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE, async_initialize_recorder
from homeassistant.setup import async_setup_component
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from custom_components.thermotwin import recorder_history as source

ANCHOR = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)
ROOM = "sensor.study"
PUMP = "number.pump"
OUTDOOR = "sensor.outdoor"
PROFILE = source.room_forecast.validate_profile({
    "schema_version": 2, "pump": PUMP, "outdoor": OUTDOOR,
    "circuits": {"study": {"valve": "number.study_valve", "length_m": 10}},
    "zones": {"study": {"name": "Study", "indoor": ROOM, "windows": ["binary_sensor.window"],
                        "paths": {"study": {"meters": 10, "own": True}}, "area_m2": 10,
                        "height_m": 2.5, "models": {"1": {"intercept": 0}, "3": {"intercept": 0}}}},
}) | {"signal_ids": {ROOM: "room-id", PUMP: "pump-id", OUTDOOR: "outdoor-id"}}


def binding(entity, signal, kind, **overrides):
    return {
        "entity_id": entity, "registry_id": entity + "-registry", "signal_id": signal,
        "kind": kind, "live": True, "enabled": True, "source": "ha-local", "origin": "observed",
    } | overrides


def registered(entity, **overrides):
    return SimpleNamespace(**({
        "id": entity + "-registry", "created_at": ANCHOR - 48 * HOUR, "disabled": False,
        "config_entry_id": "unrelated",
    } | overrides))


def state(entity, at, value, unit=None):
    return SimpleNamespace(entity_id=entity, last_updated=at, state=value,
                           attributes={"unit_of_measurement": unit, "private": "do not retain"})


def temperature_meta(entity):
    return {
        "statistic_id": entity, "source": "recorder", "name": None, "has_sum": False,
        "mean_type": StatisticMeanType.ARITHMETIC, "unit_class": "temperature",
        "unit_of_measurement": "°F",
    }


def bucket(at, value):
    return {"start": at.timestamp(), "end": (at + HOUR).timestamp(), "mean": value}


def test_reads_scoped_events_and_only_completed_temperature_means():
    start = ANCHOR - 24 * HOUR
    prior = start - timedelta(seconds=7)
    created = start + HOUR
    targets = (
        source._Target("room", ROOM, "room-reg", start - HOUR, True),
        source._Target("pump", PUMP, "pump-reg", created, False),
    )
    raw = {
        ROOM: [
            state(ROOM, start, "unavailable"),
            state(ROOM, ANCHOR, "700", "°F"),
            state(PUMP, start + HOUR, "unexpected"),
        ],
        PUMP: [state(PUMP, start, "foreign"), state(PUMP, created, "40", "%")],
        "sensor.foreign": [state("sensor.foreign", start, "private")],
    }
    meta = {ROOM: (1, temperature_meta(ROOM))}
    means = {ROOM: [bucket(start - HOUR, 5), bucket(start, 19.5), bucket(ANCHOR - HOUR, 20),
                    bucket(ANCHOR, 90), bucket(start + HOUR, float("nan"))]}
    with (
        patch.object(history, "get_significant_states", return_value=raw) as raw_api,
        patch.object(source, "_read_predecessors", return_value={ROOM: [(prior, "68", "°F")]}),
        patch.object(statistics, "get_metadata", return_value=meta) as meta_api,
        patch.object(statistics, "statistics_during_period", return_value=means) as stats_api,
    ):
        result, complete = source._read(None, targets, ANCHOR)
    assert complete
    raw_api.assert_called_once_with(
        None, start - timedelta(microseconds=1), ANCHOR, entity_ids=[PUMP, ROOM],
        include_start_time_state=False, significant_changes_only=False,
    )
    meta_api.assert_called_once_with(None, statistic_ids={ROOM})
    stats_api.assert_called_once_with(None, start, ANCHOR, {ROOM}, "hour", {"temperature": "°C"}, {"mean"})
    assert result == {
        "room": {"events": [(prior, "68", "°F"), (start, "unavailable", None)],
                 "means": {start: 19.5, ANCHOR - HOUR: 20.0}},
        "pump": {"events": [(created, "40", "%")], "means": {}},
    }


def test_recorder_proof_and_predecessors_use_bounded_composite_index_reads():
    engine = create_engine("sqlite://")
    try:
        for table in (StatesMeta, StateAttributes, States):
            table.__table__.create(engine)
        edge = ANCHOR.timestamp()
        with engine.begin() as db:
            db.execute(StatesMeta.__table__.insert(), [
                {"metadata_id": 1, "entity_id": ROOM},
                {"metadata_id": 2, "entity_id": PUMP},
            ])
            db.execute(States.__table__.insert(), [
                {"metadata_id": entity, "last_updated_ts": edge - offset, "state": "old"}
                for entity in (1, 2) for offset in range(20, 3020)
            ] + [
                {"metadata_id": 1, "last_updated_ts": edge - 1, "state": "20"},
                {"metadata_id": 1, "last_updated_ts": edge - 1, "state": "21"},
                {"metadata_id": 2, "last_updated_ts": edge, "state": "after-boundary"},
            ])

        plans = []
        work = []

        @event.listens_for(engine, "before_cursor_execute")
        def explain(connection, _cursor, statement, params, _context, _many):
            db = connection.connection.driver_connection
            plans.append([row[3] for row in db.execute("EXPLAIN QUERY PLAN " + statement, params)])
            blocks = 0

            def progress():
                nonlocal blocks
                blocks += 1
                return int(blocks > 100)

            work.append(lambda: blocks)
            # A full scan of the seeded history would exceed 1,000 SQLite instructions.
            db.set_progress_handler(progress, 10)

        # Include all fetches, not only SQLite's initial step on cursor.execute.
        @event.listens_for(engine, "checkin")
        def clear_limit(db, _record):
            if db is not None:
                db.set_progress_handler(None, 0)

        class Hass:
            data = {DATA_INSTANCE: SimpleNamespace(get_session=lambda: Session(engine))}

        hass = Hass()
        targets = (
            source._Target("room", ROOM, "room-reg", ANCHOR - HOUR, True),
            source._Target("pump", PUMP, "pump-reg", ANCHOR - timedelta(seconds=10), False),
        )
        assert source._read_proof(hass.data[DATA_INSTANCE], targets, ANCHOR) == {ROOM}
        prior = ANCHOR - timedelta(seconds=1)
        result = source._read_predecessors(hass, targets, ANCHOR)
        assert result.keys() == {ROOM}
        assert sorted(result[ROOM]) == [(prior, "20", None), (prior, "21", None)]
        assert len(plans) == 2  # One query per operation across both entity IDs.
        assert all(any(METADATA_ID_LAST_UPDATED_INDEX_TS in step and "SEARCH states" in step
                       for step in plan) for plan in plans)
        assert all(0 < steps() <= 100 for steps in work)
    finally:
        engine.dispose()


@pytest.mark.parametrize("unsupported", [
    {"source": "external"},
    {"mean_type": StatisticMeanType.NONE},
    {"mean_type": StatisticMeanType.CIRCULAR},
    {"unit_class": "energy"},
    {"unit_of_measurement": "%"},
])
def test_unsuitable_statistics_and_private_errors_are_ignored(caplog, unsupported):
    targets = (source._Target("room", ROOM, "room-reg", ANCHOR - 2 * HOUR, True),)
    with (
        patch.object(history, "get_significant_states", side_effect=ValueError("private value")),
        patch.object(statistics, "get_metadata", return_value={ROOM: (0, temperature_meta(ROOM) | unsupported)}),
        patch.object(statistics, "statistics_during_period") as stats_api,
        caplog.at_level("DEBUG"),
    ):
        assert source._read(None, targets, ANCHOR) == ({}, False)
    stats_api.assert_not_called()
    assert "private value" not in caplog.text


def test_cache_exact_cutoff_and_registry_change_during_query():
    async def exercise():
        calls = []
        entries = {ROOM: registered(ROOM), PUMP: registered(PUMP), OUTDOOR: registered(OUTDOOR)}
        bindings = {
            "room-id": binding(ROOM, "room-id", "room_temperature"),
            "pump-id": binding(PUMP, "pump-id", "pump_command", registry_id="old-id"),
            "outdoor-id": binding(OUTDOOR, "outdoor-id", "outdoor_temperature"),
            "secret-id": binding("sensor.secret", "secret-id", "room_temperature"),
        }
        ready = asyncio.get_running_loop().create_future()
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=lambda entity: entity != OUTDOOR,
        )
        hass = SimpleNamespace(data={DATA_INSTANCE: recorder})
        adapter = source.RecorderHistory(hass, "thermotwin")
        value = {"room-id": {"events": [], "means": {ANCHOR - HOUR: 20.0}}}

        def submit(_function, _hass, targets, end, _seed, _overlap):
            calls.append((targets, end))
            future = asyncio.get_running_loop().create_future()
            future.set_result((value, True))
            return future

        recorder.async_add_executor_job = submit
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=entries.get)):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == {}
            ready.set_result(True)
            assert await adapter.async_read(PROFILE | {"schema_version": 1}, bindings, ANCHOR) == {}
            assert not calls
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == value
            assert await adapter.async_read(PROFILE, bindings, ANCHOR + timedelta(seconds=5)) == value
            assert len(calls) == 1
            targets, end = calls[0]
            assert end == ANCHOR and [t.entity_id for t in targets] == [ROOM]

            def swap(*args):
                future = submit(*args)
                entries[ROOM] = registered(ROOM, id="replacement")
                return future

            recorder.async_add_executor_job = swap
            exact = ANCHOR + timedelta(seconds=6)
            assert await adapter.async_read(PROFILE, bindings, exact, exact=True) == {}
            assert len(calls) == 2 and calls[-1][1] == exact

    asyncio.run(exercise())


def test_query_timeout_does_not_queue_another_query(monkeypatch):
    async def exercise():
        hass = SimpleNamespace(data={})
        adapter = source.RecorderHistory(hass, "thermotwin")
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        pending = loop.create_future()
        submit = Mock(return_value=pending)
        hass.data[DATA_INSTANCE] = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=lambda _: registered(ROOM))):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == {}
            assert not pending.cancelled()
            assert await adapter.async_read(PROFILE, bindings, ANCHOR + HOUR) == {}
            submit.assert_called_once()
            pending.set_exception(RuntimeError())
            await asyncio.sleep(0)

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


def test_archived_query_recovers_one_timed_out_job_and_rejects_replaced_identity(monkeypatch):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        pending = loop.create_future()
        submit = Mock(return_value=pending)
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        bindings = {
            "room-id": binding(ROOM, "room-id", "room_temperature"),
            "pump-id": binding(PUMP, "pump-id", "pump_command"),
        }
        entries = {ROOM: registered(ROOM), PUMP: registered(PUMP)}
        start, end = ANCHOR - 40 * HOUR, ANCHOR - 39 * HOUR
        result = {"room-id": {"events": [(start, "21", "°C")], "means": {}}}
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=entries.get)):
            request = lambda: adapter.async_read_settlement(bindings, bindings, start, end)
            assert await request() is None
            assert adapter.settlement_pending and not pending.cancelled()
            assert await request() is None
            submit.assert_called_once()
            assert [target.entity_id for target in submit.call_args.args[2]] == [ROOM]
            pending.set_result(result)
            assert await request() == result
            assert not adapter.settlement_pending

            pending = loop.create_future()
            submit.return_value = pending
            assert await request() is None
            entries[ROOM] = registered(ROOM, id="new-owner")
            pending.set_result(result)
            assert await request() == {}
            assert submit.call_count == 2

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


def test_archived_query_discards_partial_raw_data_when_predecessor_read_fails():
    start = ANCHOR - HOUR
    target = source._Target("room-id", ROOM, "room-reg", start - HOUR, True)
    with (
        patch.object(history, "get_significant_states", return_value={ROOM: [state(ROOM, start, "21", "°C")]}),
        patch.object(source, "_read_predecessors", side_effect=RuntimeError),
    ):
        assert source._read_settlement(None, (target,), start, ANCHOR) is None


def test_exact_issuance_can_wait_for_a_timed_out_query_without_resubmitting(monkeypatch):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        pending = loop.create_future()
        submit = Mock(return_value=pending)
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        result = {"room-id": {"events": [(ANCHOR - HOUR, "21", "°C")], "means": {}}}
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=lambda _: registered(ROOM))):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == {}
            assert adapter.status == "timeout"
            loop.call_soon(pending.set_result, (result, True))
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True, wait_pending=True) == result
            assert adapter.status == "ready"
            submit.assert_called_once()

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


def test_late_history_refreshes_only_the_tail_before_a_new_exact_cutoff(monkeypatch):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        pending = loop.create_future()
        new_end = ANCHOR + timedelta(minutes=3)
        old_start = ANCHOR - 24 * HOUR
        refresh = ANCHOR - timedelta(minutes=2)
        fresh = new_end - timedelta(seconds=2)
        calls = []

        def submit(function, hass, targets, end, seed, overlap):
            calls.append((end, seed, overlap))
            if len(calls) == 1:
                return pending
            future = loop.create_future()
            future.set_result(function(hass, targets, end, seed, overlap))
            return future

        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        with (
            patch.object(er, "async_get", return_value=SimpleNamespace(async_get=lambda _: registered(ROOM))),
            patch.object(history, "get_significant_states", return_value={
                ROOM: [state(ROOM, refresh, "unavailable"), state(ROOM, fresh, "24", "°C")],
            }) as raw_api,
            patch.object(source, "_read_predecessors") as prior_api,
            patch.object(source, "_read_means") as means_api,
        ):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == {}
            assert adapter.status == "timeout"
            assert await adapter.async_read(PROFILE, bindings, new_end, exact=True) == {}
            assert adapter.status == "loading"
            assert len(calls) == 1
            pending.set_result(({"room-id": {"events": [
                (old_start, "18", "°C"), (old_start + timedelta(minutes=1), "19", "°C"),
                (old_start + timedelta(minutes=1), "68", "°F"),
                (old_start + HOUR, "20", "°C"), (refresh, "23", "°C"),
            ], "means": {old_start: 18.0}}}, True))
            assert await adapter.async_read(PROFILE, bindings, new_end, exact=True) == {
                "room-id": {"events": [
                    (old_start + timedelta(minutes=1), "19", "°C"),
                    (old_start + timedelta(minutes=1), "68", "°F"),
                    (old_start + HOUR, "20", "°C"),
                    (refresh, "unavailable", None), (fresh, "24", "°C"),
                ], "means": {}},
            }
            assert adapter.status == "ready"
            assert len(calls) == 2 and calls[-1][1].query.end == ANCHOR
            raw_api.assert_called_once_with(
                adapter.hass, refresh - timedelta(microseconds=1), new_end, entity_ids=[ROOM],
                include_start_time_state=False, significant_changes_only=False,
            )
            means_api.assert_called_once()
            prior_api.assert_not_called()

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


@pytest.mark.parametrize("change", ["invalidate", "revision", "recorder", "filter", "registry"])
def test_late_history_cannot_restore_an_obsolete_snapshot(monkeypatch, change):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        pending = loop.create_future()
        current = loop.create_future()
        current.set_result(({}, True))
        submit = Mock(side_effect=[pending, current])
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        hass = SimpleNamespace(data={DATA_INSTANCE: recorder})
        adapter = source.RecorderHistory(hass, "thermotwin")
        entries = {ROOM: registered(ROOM)}
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=entries.get)):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == {}
            if change == "invalidate":
                adapter.invalidate_snapshot()
            elif change == "revision":
                bindings["room-id"]["config_version"] = 2
            elif change == "recorder":
                hass.data[DATA_INSTANCE] = SimpleNamespace(**vars(recorder))
            elif change == "filter":
                recorder.entity_filter = lambda _: False
            else:
                entries[ROOM] = registered(ROOM, id="replacement")
            pending.set_result(({"room-id": {"events": [(ANCHOR - HOUR, "99", "°C")], "means": {}}}, True))
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == {}
            if change in {"filter", "registry"}:
                submit.assert_called_once()
                assert adapter.status == "unavailable"
            else:
                assert submit.call_count == 2 and submit.call_args.args[-2] is None
                assert adapter.status == "ready"

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


@pytest.mark.parametrize("change", ["filter", "recorder"])
@pytest.mark.parametrize("observed_by", ["probe", "read", "live"])
def test_observed_scope_change_disqualifies_late_history_and_proof_after_return(monkeypatch, change, observed_by):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        old_history, old_proof, current_history, current_proof = (loop.create_future() for _ in range(4))
        old_rows = {"room-id": {"events": [(ANCHOR - HOUR, "99", "°C")], "means": {}}}
        current_rows = {"room-id": {"events": [(ANCHOR - HOUR, "21", "°C")], "means": {}}}
        current_history.set_result((current_rows, True))
        current_proof.set_result({PUMP})
        submit = Mock(side_effect=[old_history, old_proof, current_history, current_proof])
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, recording=True, entity_filter=None,
            exclude_event_types=set(), async_add_executor_job=submit,
        )
        hass = SimpleNamespace(data={DATA_INSTANCE: recorder})
        adapter = source.RecorderHistory(hass, "thermotwin")
        entries = {entity: registered(entity) for entity in (ROOM, PUMP)}
        bindings = {
            "room-id": binding(ROOM, "room-id", "room_temperature"),
            "pump-id": binding(PUMP, "pump-id", "pump_command"),
        }
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=entries.get)):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == {}
            await adapter.async_probe(bindings, ANCHOR)
            if change == "filter":
                recorder.entity_filter = lambda entity: entity != ROOM
            else:
                hass.data[DATA_INSTANCE] = SimpleNamespace(**vars(recorder))

            if observed_by == "probe":
                await adapter.async_probe(bindings, ANCHOR)
            elif observed_by == "read":
                assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == {}
                assert adapter.status == "loading"
            else:
                assert not adapter.supports_live(bindings["room-id"])
            assert submit.call_count == 2
            assert not old_history.done() and not old_proof.done()

            recorder.entity_filter = None
            hass.data[DATA_INSTANCE] = recorder
            old_history.set_result((old_rows, True))
            old_proof.set_result({ROOM, PUMP})
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == current_rows
            assert adapter.status == "ready"
            await adapter.async_probe(bindings, ANCHOR)
            assert not adapter.supports_live(bindings["room-id"])
            assert adapter.supports_live(bindings["pump-id"])
            assert [call.args[0] for call in submit.call_args_list] == [
                source._read, source._read_proof, source._read, source._read_proof,
            ]

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    asyncio.run(exercise())


@pytest.mark.parametrize("observed_by", ["probe", "read", "live"])
def test_observed_scope_change_drops_cached_evidence_and_preserves_profile_independence(observed_by):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        old_rows = {"room-id": {"events": [(ANCHOR - HOUR, "99", "°C")], "means": {}}}
        current_rows = {"room-id": {"events": [(ANCHOR - HOUR, "21", "°C")], "means": {}}}
        raw_count = 0

        def submit(function, *_args):
            nonlocal raw_count
            future = loop.create_future()
            if function is source._read:
                rows = {}
                if any(target.signal_id == "room-id" for target in _args[1]):
                    raw_count += 1
                    rows = old_rows if raw_count <= 3 else current_rows
                future.set_result((rows, True))
            else:
                future.set_result({ROOM, PUMP} if recorder.entity_filter is None else {PUMP})
            return future

        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, recording=True, entity_filter=None,
            exclude_event_types=set(), async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        entries = {entity: registered(entity) for entity in (ROOM, PUMP)}
        bindings = {
            "room-id": binding(ROOM, "room-id", "room_temperature"),
            "pump-id": binding(PUMP, "pump-id", "pump_command"),
        }
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=entries.get)):
            await adapter.async_probe(bindings, ANCHOR)
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == old_rows
            for profile in (PROFILE | {"signal_ids": {ROOM: "room-id"}}, PROFILE):
                assert await adapter.async_read(profile, bindings, ANCHOR, exact=True) == old_rows
                assert adapter.supports_live(bindings["room-id"])
                assert adapter.supports_live(bindings["pump-id"])
            recorder.entity_filter = lambda entity: entity != ROOM
            if observed_by == "probe":
                await adapter.async_probe(bindings, ANCHOR)
            elif observed_by == "read":
                await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True)
            else:
                assert not adapter.supports_live(bindings["room-id"])

            recorder.entity_filter = None
            assert not adapter.supports_live(bindings["room-id"])
            assert await adapter.async_read(PROFILE, bindings, ANCHOR, exact=True) == current_rows

    asyncio.run(exercise())


def test_tail_failure_cannot_return_prior_history_for_a_new_cutoff():
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        history_rows = {"room-id": {"events": [(ANCHOR - HOUR, "22", "°C")], "means": {}}}
        initial, failed, recovered = (loop.create_future() for _ in range(3))
        initial.set_result((history_rows, True))
        failed.set_exception(RuntimeError())
        recovered.set_result(({}, True))
        submit = Mock(side_effect=[initial, failed, recovered])
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, entity_filter=None, async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=lambda _: registered(ROOM))):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == history_rows
            assert await adapter.async_read(PROFILE, bindings, ANCHOR + timedelta(minutes=2)) == {}
            assert adapter.status == "error"
            assert await adapter.async_read(PROFILE, bindings, ANCHOR + timedelta(minutes=3)) == {}
            assert adapter.status == "ready"
        assert [call.args[-2] is not None for call in submit.call_args_list] == [False, True, True]

    asyncio.run(exercise())


def test_late_storage_proof_is_independent_and_its_lease_expires(monkeypatch):
    async def exercise():
        loop = asyncio.get_running_loop()
        ready = loop.create_future()
        ready.set_result(True)
        proof, raw = loop.create_future(), loop.create_future()
        submit = Mock(side_effect=[raw, proof])
        recorder = SimpleNamespace(
            async_db_ready=ready, enabled=True, recording=True, entity_filter=None,
            exclude_event_types=set(), async_add_executor_job=submit,
        )
        adapter = source.RecorderHistory(SimpleNamespace(data={DATA_INSTANCE: recorder}), "thermotwin")
        bindings = {"room-id": binding(ROOM, "room-id", "room_temperature")}
        bound = bindings["room-id"]
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=lambda _: registered(ROOM))):
            assert await adapter.async_read(PROFILE, bindings, ANCHOR) == {}
            await adapter.async_probe(bindings, ANCHOR)
            assert not raw.done() and not proof.done()
            assert [call.args[0] for call in submit.call_args_list] == [source._read, source._read_proof]
            assert not adapter.supports_live(bound)
            proof.set_result({ROOM})
            await adapter.async_probe(bindings, ANCHOR + timedelta(minutes=1))
            assert submit.call_count == 2
            assert adapter.supports_live(bound)
            monkeypatch.setattr(source, "monotonic", lambda: 10 + source._PROOF_LEASE.total_seconds() + 1)
            assert not adapter.supports_live(bound)
            monkeypatch.setattr(source, "monotonic", lambda: 10)
            assert adapter.supports_live(bound)
            recorder.recording = False
            assert not adapter.supports_live(bound)
            recorder.recording = True
            assert not adapter.supports_live(bound | {"config_version": 2})
            assert not adapter.supports_live(bound)
            raw.set_result(({}, True))

    monkeypatch.setattr(source, "_QUERY_TIMEOUT", 0.01)
    monkeypatch.setattr(source, "monotonic", lambda: 10)
    asyncio.run(exercise())


def test_queries_real_recorder_in_isolated_home_assistant(tmp_path, caplog):
    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        hass.config.skip_pip = True
        hass.config_entries = ConfigEntries(hass, {})
        loader.async_setup(hass)
        try:
            await loader.async_get_custom_components(hass)
            assert await async_load_base_functionality(hass)
            assert await async_setup_component(hass, "homeassistant", {})
            async_initialize_recorder(hass)
            assert await asyncio.wait_for(async_setup_component(hass, "recorder", {"recorder": {}}), timeout=5)
            await hass.async_start()
            registry = er.async_get(hass)
            entry = registry.async_get_or_create("sensor", "test", "study", suggested_object_id="study")
            assert entry.entity_id == ROOM
            outdoor = registry.async_get_or_create("sensor", "test", "outdoor", suggested_object_id="outdoor")
            assert outdoor.entity_id == OUTDOOR
            hass.states.async_set(OUTDOOR, "99", {"unit_of_measurement": "°C"})
            old_at = hass.states.get(OUTDOOR).last_updated
            hass.states.async_set(ROOM, "20", {"unit_of_measurement": "°C"})
            hass.states.async_set(ROOM, "20", {"unit_of_measurement": "°F"})
            true_prior = hass.states.get(ROOM).last_updated
            identity_change = datetime.now(timezone.utc)
            assert old_at < identity_change
            await asyncio.wait_for(hass.data[DATA_INSTANCE].async_block_till_done(), timeout=5)

            adapter = source.RecorderHistory(hass, "thermotwin")
            bindings = {
                "room-id": binding(ROOM, "room-id", "room_temperature", registry_id=entry.id),
                "outdoor-id": binding(OUTDOOR, "outdoor-id", "outdoor_temperature", registry_id=outdoor.id,
                                      aliases=[{"until": identity_change}]),
            }
            cutoff = datetime.now(timezone.utc)
            await adapter.async_probe(bindings, cutoff)
            assert adapter.supports_live(bindings["room-id"])
            assert not adapter.supports_live(bindings["outdoor-id"])
            assert not adapter.supports_live(bindings["room-id"] | {"registry_id": "replacement"})
            assert not adapter.supports_live(bindings["room-id"] | {"kind": "weather_forecast"})
            assert not adapter.supports_live(bindings["room-id"])
            await adapter.async_probe(bindings, cutoff)
            assert adapter.supports_live(bindings["room-id"])

            result = await adapter.async_read(PROFILE, bindings, cutoff, exact=True)
            assert [(value, unit) for _, value, unit in result["room-id"]["events"]] == [
                ("20", "°C"), ("20", "°F"),
            ]
            assert "outdoor-id" not in result
            assert await adapter.async_read(None, bindings, cutoff) == {}
            assert adapter.supports_live(bindings["room-id"])

            recorder = hass.data[DATA_INSTANCE]
            with patch.object(recorder, "exclude_event_types", {EVENT_STATE_CHANGED}):
                assert not adapter.supports_live(bindings["room-id"])
                await adapter.async_probe(bindings, cutoff)
            assert not adapter.supports_live(bindings["room-id"])

            # Place the window after both signals' last Recorder rows. Both
            # identity limits predate the window, but only ROOM owns its predecessor.
            result = await adapter.async_read(
                PROFILE, bindings, cutoff + timedelta(hours=24, seconds=1), exact=True,
            )
            assert result == {"room-id": {"events": [(true_prior, "20", "°F")], "means": {}}}

            # Seed real HA hourly statistics through Recorder. Use a cutoff
            # after registry creation so the identity owns the complete bucket.
            hour = cutoff.replace(minute=0, second=0, microsecond=0) + HOUR
            statistics.async_import_statistics(hass, temperature_meta(ROOM), [
                {"start": hour, "mean": 68.0},
                {"start": hour + HOUR, "mean": 77.0},
            ])
            # Wait for the import task even if it is already off the queue.
            imported = asyncio.get_running_loop().create_future()
            hass.data[DATA_INSTANCE].queue_task(SynchronizeTask(imported))
            await asyncio.wait_for(imported, timeout=5)

            caplog.clear()
            with caplog.at_level(logging.DEBUG):
                result = await adapter.async_read(PROFILE, bindings, hour + HOUR, exact=True)
            assert result["room-id"]["means"] == {hour: pytest.approx(20.0)}
            assert not [record for record in caplog.records if record.levelno >= logging.ERROR]
            assert "Recorder hourly statistics unavailable" not in caplog.text
        finally:
            if hass.is_running:
                await hass.async_stop()

    asyncio.run(exercise())


def test_presence_excludes_restored_states_in_predecessor_and_history():
    engine = create_engine("sqlite://")
    entity = "sensor.household_state"
    start = ANCHOR - HOUR
    target = source._Target("occupancy", entity, "reg", start - HOUR, False, presence=True)
    try:
        for table in (StatesMeta, StateAttributes, States):
            table.__table__.create(engine)
        with engine.begin() as db:
            db.execute(StatesMeta.__table__.insert(), {"metadata_id": 1, "entity_id": entity})
            db.execute(StateAttributes.__table__.insert(), {
                "attributes_id": 1, "hash": 1, "shared_attrs": '{"restored":true}',
            })
            db.execute(States.__table__.insert(), {
                "metadata_id": 1, "attributes_id": 1, "last_updated_ts": start.timestamp() - 3, "state": "visit",
            })

        class Hass:
            data = {DATA_INSTANCE: SimpleNamespace(get_session=lambda: Session(engine))}

        hass = Hass()
        restored = state(entity, start, "home")
        restored.attributes["restored"] = True
        fresh = state(entity, start + timedelta(seconds=2), "vacation")
        rows = {}
        with patch.object(history, "get_significant_states", return_value={entity: [restored, fresh]}):
            assert source._read_events(hass, [target], start, ANCHOR, rows)
        assert rows["occupancy"]["events"] == [
            (start - timedelta(seconds=3), "unknown", None), (start, "unknown", None),
            (start + timedelta(seconds=2), "vacation", None),
        ]
    finally:
        engine.dispose()


@pytest.mark.parametrize("flag", ["restored", "assumed_state", "optimistic"])
def test_archived_temperature_breaks_unmeasured_states_in_predecessor_and_history(flag):
    engine = create_engine("sqlite://")
    start = ANCHOR - HOUR
    target = source._Target("room-id", ROOM, "reg", start - HOUR, True, measured_room=True)
    try:
        for table in (StatesMeta, StateAttributes, States):
            table.__table__.create(engine)
        with engine.begin() as db:
            db.execute(StatesMeta.__table__.insert(), {"metadata_id": 1, "entity_id": ROOM})
            db.execute(StateAttributes.__table__.insert(), {
                "attributes_id": 1, "hash": 1, "shared_attrs": json.dumps({flag: True, "unit_of_measurement": "°C"}),
            })
            db.execute(States.__table__.insert(), {
                "metadata_id": 1, "attributes_id": 1, "last_updated_ts": start.timestamp() - 3, "state": "22",
            })

        class Hass:
            data = {DATA_INSTANCE: SimpleNamespace(get_session=lambda: Session(engine))}

        hass = Hass()
        unmeasured = state(ROOM, start, "24", "°C")
        unmeasured.attributes[flag] = True
        fresh = state(ROOM, start + HOUR / 2, "21", "°C")
        with patch.object(history, "get_significant_states", return_value={ROOM: [unmeasured, fresh]}):
            result = source._read_settlement(hass, [target], start, ANCHOR)
        assert result["room-id"]["events"] == [
            (start - timedelta(seconds=3), "unknown", "°C"), (start, "unknown", "°C"),
            (start + HOUR / 2, "21", "°C"),
        ]
    finally:
        engine.dispose()
