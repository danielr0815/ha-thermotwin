"""Verify write routing and snapshot correctness with Home Assistant Recorder."""

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from functools import partial
from unittest.mock import patch

import pytest

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.components.recorder import history
from homeassistant.components.recorder.tasks import SynchronizeTask
from homeassistant.config_entries import ConfigEntries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE, async_initialize_recorder
from homeassistant.setup import async_setup_component

from custom_components.thermotwin import observe_live, observe_live_buffer, recorder_history, room_forecast
from custom_components.thermotwin.observe_store import ObserveStore, utc_text

ROOM = "sensor.study"
OUTDOOR = "sensor.outdoor"
PUMP = "number.pump"
VALVE = "number.study_valve"
WINDOW = "binary_sensor.window"
EXTRA = "sensor.extra_power"
HOUR = timedelta(hours=1)
MINUTE = timedelta(minutes=1)
T0 = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
PROFILE = {
    "schema_version": 2, "pump": PUMP, "outdoor": OUTDOOR,
    "circuits": {"study": {"valve": VALVE, "length_m": 10}},
    "zones": {"study": {"name": "Study", "indoor": ROOM, "windows": [WINDOW],
                        "paths": {"study": {"meters": 10, "own": True}}, "area_m2": 10,
                        "height_m": 2.5, "models": {"1": {"intercept": 0}, "3": {"intercept": 0}}}},
}


@asynccontextmanager
async def recorder_observer(tmp_path, *, exclude=()):
    hass = HomeAssistant(str(tmp_path))
    hass.config.skip_pip = True
    hass.config_entries = ConfigEntries(hass, {})
    loader.async_setup(hass)
    observer = None
    try:
        await loader.async_get_custom_components(hass)
        assert await async_load_base_functionality(hass)
        assert await async_setup_component(hass, "homeassistant", {})
        async_initialize_recorder(hass)
        config = {"recorder": {"exclude": {"entities": list(exclude)}}}
        assert await asyncio.wait_for(async_setup_component(hass, "recorder", config), timeout=5)
        await hass.async_start()
        observer = observe_live.LiveObserver(hass, "primary", observe_only=True)
        await observer.async_start()
        yield hass, observer, hass.data[DATA_INSTANCE]
    finally:
        try:
            if observer:
                await observer.async_stop()
        finally:
            if hass.is_running:
                await hass.async_stop()


def register_entity(hass, entity):
    domain, name = entity.split(".")
    registry = er.async_get(hass)
    assert registry.async_get_or_create(domain, "test", name, suggested_object_id=name).entity_id == entity


async def commit_recorder(recorder):
    committed = asyncio.get_running_loop().create_future()
    recorder.queue_task(SynchronizeTask(committed))
    await asyncio.wait_for(committed, timeout=5)


def journal_counts(observer, start, end, *, signal_ids=None):
    db = observer.store
    return (
        len(db.events(start, end, signal_ids=signal_ids, include_prior=False)),
        len(db.coverage(start, end, signal_ids=signal_ids)),
    )


def mapping(signal, entity=ROOM):
    return {
        "source": "ha-local", "signal_id": signal, "entity_id": entity, "origin": "observed",
        "config_version": 1, "kind": "room_temperature", "value_type": "continuous",
    }


def sample(binding, at, value="21", **updates):
    return {
        **{key: binding[key] for key in ("source", "signal_id", "entity_id", "origin", "config_version")},
        "event_at": utc_text(at), "received_at": utc_text(at), "measurement_at": utc_text(at),
        "source_kind": "ha_live", "state": value,
        "attributes": {"unit_of_measurement": "°C", "irrelevant": "unused"},
        "raw": {"context": "unused"},
    } | updates


def coverage(binding, start, end):
    return {
        **{key: binding[key] for key in ("source", "signal_id", "entity_id", "origin", "config_version")},
        "start": utc_text(start), "end": utc_text(end), "source_kind": "ha_live", "complete": True,
    }


@pytest.mark.parametrize("per_signal_limit", [5, 6])
def test_buffer_limits_keep_quiet_signal_and_do_not_bridge_evicted_states(tmp_path, monkeypatch, per_signal_limit):
    monkeypatch.setattr(observe_live_buffer, "_MAX_EVENTS", 6)
    monkeypatch.setattr(observe_live_buffer, "_MAX_SIGNAL_EVENTS", per_signal_limit)
    quiet = mapping("quiet", OUTDOOR)
    busy = mapping("busy")
    db = ObserveStore(tmp_path / "observe.sqlite3")
    db.put_mappings([quiet, busy])
    live = observe_live_buffer.LiveBuffer()
    view = observe_live_buffer.LiveReportStore(db, live)
    live.append(sample(quiet, T0), quiet)
    live.put_coverage(coverage(quiet, T0, T0 + HOUR))
    for step in range(10):
        live.append(sample(busy, T0 + step * MINUTE, str(step)), busy)
        live.put_coverage(coverage(busy, T0 + step * MINUTE, T0 + (step + 1) * MINUTE))

    _, events, rows = view.report_inputs(T0, T0 + HOUR, source="ha-local")
    assert [event["state"] for event in events if event["signal_id"] == "busy"] == list("56789")
    assert [event["state"] for event in events if event["signal_id"] == "quiet"] == ["21"]
    assert all(event["unit"] == "°C" and event["attributes"] == {} and "raw" not in event for event in events)
    assert min(row["start"] for row in rows if row["signal_id"] == "busy") > utc_text(T0 + 4 * MINUTE)
    assert db.events(T0, T0 + HOUR) == []
    assert db.coverage(T0, T0 + HOUR) == []

    # A quiet signal can retain its actual predecessor beyond the sample window,
    # provided that the subscription remained continuous.
    live.put_coverage(coverage(quiet, T0 + HOUR, T0 + 16 * HOUR))
    live.prune(T0 + 15 * HOUR)
    _, events, rows = view.report_inputs(T0 + HOUR, T0 + 16 * HOUR, signal_ids=["quiet"], point_in_time=True)
    assert len(events) == 1 and events[0]["prior"] and events[0]["measurement_at"] == utc_text(T0)
    assert rows[0]["prior_at"] == utc_text(T0)
    assert rows[0]["start"] == utc_text(T0 + HOUR)


def test_real_recorder_avoids_duplicate_writes_and_preserves_live_settlement(tmp_path, monkeypatch):
    async def exercise():
        anchor = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + 2 * HOUR
        current = anchor - 5 * MINUTE

        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return current.astimezone(tz) if tz else current.replace(tzinfo=None)

        monkeypatch.setattr(observe_live, "datetime", Clock)
        async with recorder_observer(tmp_path, exclude=[OUTDOOR]) as (hass, observer, recorder):
            values = {
                ROOM: ("21", "°C"), OUTDOOR: ("5", "°C"), PUMP: ("70", "%"),
                VALVE: ("50", "%"), WINDOW: ("off", None), EXTRA: ("200", "W"),
            }

            def set_state(entity, value, unit):
                attrs = {"additional": "large attribute" * 100}
                if unit is not None:
                    attrs["unit_of_measurement"] = unit
                hass.states.async_set(entity, value, attrs, timestamp=current.timestamp())

            for entity, kind in (room_forecast.required_entities(room_forecast.validate_profile(PROFILE))
                                 | {EXTRA: "power"}).items():
                register_entity(hass, entity)
                if entity == EXTRA:
                    await commit_recorder(recorder)
                    recorder.set_enable(False)
                set_state(entity, *values[entity])
                await observer.async_bind({"entity_id": entity, "kind": kind, "max_age_seconds": 900})
                if entity == EXTRA:
                    await commit_recorder(recorder)
                    recorder.set_enable(True)
            await commit_recorder(recorder)
            ids = {binding["entity_id"]: key for key, binding in observer.bindings.items()}
            recorded_signals = [ids[ROOM], ids[PUMP], ids[VALVE], ids[WINDOW], ids[EXTRA]]

            def counts(signal_ids):
                return journal_counts(observer, anchor - HOUR, anchor + 2 * HOUR, signal_ids=signal_ids)

            current += timedelta(seconds=1)
            await observer._checkpoint(current)
            with patch.object(type(hass.services), "async_call") as service:
                configured = await observer.async_room_forecast(change=True, profile=PROFILE)
                assert configured["storage"] == {"recorder_signals": 4, "journal_signals": 2}
                current += timedelta(seconds=1)
                set_state(EXTRA, "200.5", "W")
                await commit_recorder(recorder)
                current += timedelta(seconds=1)
                assert (await observer.async_room_forecast())["storage"] == configured["storage"]
                await observer._checkpoint(current)
                configured = await observer.async_room_forecast()
                assert configured["storage"] == {"recorder_signals": 5, "journal_signals": 1}
                await observer.async_flush()
                original = counts(recorded_signals)
                assert original[0] == 6 and original[1] >= 5
                fallback_original = counts([ids[OUTDOOR]])

                for step in range(0, 60, 5):
                    current = anchor + step * MINUTE
                    set_state(ROOM, *values[ROOM])  # Same value and attributes, no Recorder state row.
                    set_state(OUTDOOR, str(6 + step), "°C")  # Filtered by Recorder.
                    set_state(EXTRA, str(201 + step), "W")  # Outside the forecast profile.
                    if step == 10:
                        set_state(WINDOW, "on", None)
                    await observer.async_flush(end=current)
                assert counts(recorded_signals) == original
                fallback_after = counts([ids[OUTDOOR]])
                assert fallback_after[0] > fallback_original[0] and fallback_after[1] > fallback_original[1]
                end = anchor + HOUR
                current = end
                await observer.async_flush(end=end)
                _, events, _ = observer.report_store.report_inputs(anchor, end, signal_ids=[ids[ROOM]])
                assert len(events) == 13  # Enrollment boundary and twelve timestamped reports.
                assert all(event["unit"] == "°C" for event in events)
                assert sum(event["event_role"] == "report" for event in events) == 12
                assert all(event["attributes"] == {} and "raw" not in event for event in events)
                quality = await observer.async_report()
                assert quality["quality"][ids[ROOM]]["usable_seconds"] == pytest.approx(3600)

                issued = {
                    "zone": "study", "name": "Study", "horizon": 1, "anchor": utc_text(anchor),
                    "target_start": utc_text(anchor), "target_end": utc_text(end), "predicted": 20,
                    "measured_entity": ROOM, "signal_id": ids[ROOM], "ventilation": {},
                    "window_ids": [ids[WINDOW]], "window_states": {ids[WINDOW]: 0}, "windows_complete": True,
                }
                await hass.async_add_executor_job(observer.store.save_room_forecast_tick, [issued], [], utc_text(anchor))
                await observer._room_forecast_hour(end)
                pending = observer.store.room_forecast_rows(utc_text(anchor))[0]
                assert not pending["settled"] and pending["actual"] is None
                await commit_recorder(recorder)
                current = end + 2 * MINUTE
                await observer._checkpoint(current)
                verdict = observer.store.room_forecast_rows(utc_text(anchor))[0]
                assert verdict["settled"] and verdict["actual"] == pytest.approx(21)
                assert verdict["actual_opened"] is True

                current += MINUTE
                recorder.set_enable(False)
                set_state(ROOM, "unavailable", "°C")
                set_state(EXTRA, "unavailable", "W")
                current += MINUTE
                fallback = await observer.async_room_forecast()
                assert fallback["storage"] == {"recorder_signals": 0, "journal_signals": 6}
                assert counts(recorded_signals)[0] > original[0]
                unavailable = {
                    event["signal_id"] for event in observer.store.events(
                        end, current, signal_ids=[ids[ROOM], ids[EXTRA]], include_prior=False,
                    ) if event["availability"] == "unavailable"
                }
                assert unavailable == {ids[ROOM], ids[EXTRA]}
                await commit_recorder(recorder)
                recorder.set_enable(True)
                set_state(ROOM, "22", "°C")
                set_state(EXTRA, "263", "W")
                await commit_recorder(recorder)
                current += MINUTE
                with patch.object(recorder_history, "_read_proof", side_effect=RuntimeError):
                    await observer._checkpoint(current)
                assert not observer._recorder_signals

                current += MINUTE
                await observer._checkpoint(current)
                assert observer._recorder_signals == set(recorded_signals)
                await observer.async_flush()
                before_recovered = counts(recorded_signals)
                current += MINUTE
                set_state(ROOM, "22.1", "°C")
                set_state(EXTRA, "264", "W")
                current += MINUTE
                await observer.async_flush()
                assert counts(recorded_signals) == before_recovered
                service.assert_not_called()

    asyncio.run(exercise())


def test_real_recorder_routes_59_measurements_across_profile_changes(tmp_path, monkeypatch):
    profile = PROFILE | {
        "circuits": PROFILE["circuits"] | {
            "annex": {"valve": "number.annex_valve", "length_m": 10},
        },
        "zones": {
            f"room_{index}": PROFILE["zones"]["study"] | {
                "name": f"Room {index}",
                "indoor": f"sensor.room_{index}",
                "windows": [f"binary_sensor.window_{index}_{contact}" for contact in range(3)],
                "paths": {"study" if index < 6 else "annex": {"meters": 1, "own": True}},
            }
            for index in range(12)
        },
    }
    legacy = {
        "schema_version": 1, "pump": PUMP, "outdoor": OUTDOOR,
        "zones": {
            "room_0": {
                "name": "Room 0", "indoor": "sensor.room_0", "neighbor": "sensor.room_1",
                "windows": ["binary_sensor.window_0_0"], "valves": {VALVE: 1}, "models": {"1": {"offset": 0}},
            },
        },
    }
    required = room_forecast.required_entities(room_forecast.validate_profile(profile))
    extra = {
        EXTRA: "power", "sensor.other_power": "power", "sensor.co2": "co2",
        "sensor.supply": "supply_temperature", "sensor.return": "return_temperature",
        "sensor.pump_feedback": "pump_feedback", "sensor.valve_feedback": "valve_feedback",
    }
    measurements = required | extra
    ready = {"recorder_signals": 59, "journal_signals": 0}
    assert len(required) == 52 and len(measurements) == 59

    async def exercise():
        current = datetime.now(timezone.utc) + HOUR

        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return current.astimezone(tz) if tz else current.replace(tzinfo=None)

        monkeypatch.setattr(observe_live, "datetime", Clock)
        async with recorder_observer(tmp_path) as (hass, observer, recorder):
            start = current

            def set_measurements(step):
                for entity, kind in measurements.items():
                    if kind == "window_contact":
                        value = "on" if step % 2 else "off"
                        attributes = {}
                    else:
                        value = str(20 + step)
                        units = {"co2": "ppm", "power": "W"}
                        unit = units.get(kind, "°C" if kind.endswith("_temperature") else "%")
                        attributes = {"unit_of_measurement": unit}
                    hass.states.async_set(entity, value, attributes, timestamp=current.timestamp())

            for entity in measurements:
                register_entity(hass, entity)
            set_measurements(0)
            for entity, kind in measurements.items():
                await observer.async_bind({"entity_id": entity, "kind": kind})
            await commit_recorder(recorder)

            current += timedelta(seconds=1)
            with patch.object(recorder_history, "_read_proof", wraps=recorder_history._read_proof) as proof:
                result = await observer.async_room_forecast()
                assert result["profile"] is None
                assert result["storage"] == {"recorder_signals": 0, "journal_signals": 59}
                proof.assert_not_called()
                await observer._checkpoint(current)
                proof.assert_called_once()
            journal_before = journal_counts(observer, start, start + HOUR)
            assert journal_before == (59, 59)
            changes_start = current + MINUTE
            storage = await observer.async_room_forecast()
            assert storage["profile"] is None and storage["storage"] == ready

            for step in (1, 2):
                current += MINUTE
                set_measurements(step)
                await observer.async_flush()

            with patch.object(recorder_history, "_read", wraps=recorder_history._read) as model_read:
                stored_legacy = await observer.async_room_forecast(change=True, profile=legacy)
                assert stored_legacy["profile"]["schema_version"] == 1
                assert stored_legacy["storage"] == ready
                model_read.assert_not_called()

                for step in (3, 4):
                    current += MINUTE
                    set_measurements(step)
                    await observer.async_flush()

                stored_v2 = await observer.async_room_forecast(change=True, profile=profile)
                assert stored_v2["profile"]["schema_version"] == 2
                assert stored_v2["storage"] == ready
                model_read.assert_called_once()
                assert {target.entity_id for target in model_read.call_args.args[1]} == set(required)
                assert (await observer.async_room_forecast())["storage"] == ready
                model_read.assert_called_once()

            current += MINUTE
            with patch.object(recorder_history, "_read", side_effect=RuntimeError) as failed_model_read:
                assert (await observer.async_room_forecast())["storage"] == ready
                failed_model_read.assert_called_once()
            for step in (5, 6):
                current += MINUTE
                set_measurements(step)
                await observer.async_flush()

            current += MINUTE
            removed = await observer.async_room_forecast(change=True, profile=None)
            assert removed["profile"] is None and removed["storage"] == ready
            assert journal_counts(observer, start, start + HOUR) == journal_before
            assert journal_counts(observer, changes_start, current) == (0, 0)

            await commit_recorder(recorder)
            read_history = partial(
                history.get_significant_states, hass, changes_start - timedelta(microseconds=1), current,
                entity_ids=list(measurements), include_start_time_state=False, significant_changes_only=False,
            )
            records = await asyncio.wait_for(recorder.async_add_executor_job(read_history), timeout=5)
            assert set(records) == set(measurements)
            for entity, kind in measurements.items():
                expected = ["on", "off"] * 3 if kind == "window_contact" else [str(20 + i) for i in range(1, 7)]
                assert [state.state for state in records[entity]] == expected

            _, events, coverage_rows = observer.report_store.report_inputs(changes_start, current)
            assert {event["entity_id"] for event in events} == set(measurements)
            assert {row["entity_id"] for row in coverage_rows} == set(measurements)

    asyncio.run(exercise())
