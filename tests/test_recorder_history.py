"""Verify the bounded, identity-checked Recorder view used by passive forecasts."""

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.components.recorder import history, statistics
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.tasks import SynchronizeTask
from homeassistant.config_entries import ConfigEntries
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE, async_initialize_recorder
from homeassistant.setup import async_setup_component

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
        result = source._read(None, targets, ANCHOR)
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
        assert source._read(None, targets, ANCHOR) == {}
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

        def submit(_function, _hass, targets, end):
            calls.append((targets, end))
            future = asyncio.get_running_loop().create_future()
            future.set_result(value)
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
