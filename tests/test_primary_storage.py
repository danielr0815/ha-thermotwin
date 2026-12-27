"""Verify write routing and snapshot correctness with Home Assistant Recorder."""

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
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
            recorder_config = {"recorder": {"exclude": {"entities": [OUTDOOR]}}}
            assert await asyncio.wait_for(async_setup_component(hass, "recorder", recorder_config), timeout=5)
            await hass.async_start()
            recorder = hass.data[DATA_INSTANCE]
            registry = er.async_get(hass)
            anchor = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + HOUR
            current = anchor - 5 * MINUTE

            class Clock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return current.astimezone(tz) if tz else current.replace(tzinfo=None)

            monkeypatch.setattr(observe_live, "datetime", Clock)
            observer = observe_live.LiveObserver(hass, "primary", observe_only=True)
            await observer.async_start()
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
                domain, name = entity.split(".")
                assert registry.async_get_or_create(domain, "test", name, suggested_object_id=name).entity_id == entity
                set_state(entity, *values[entity])
                await observer.async_bind({"entity_id": entity, "kind": kind, "max_age_seconds": 900})
            await asyncio.wait_for(recorder.async_block_till_done(), timeout=5)
            ids = {binding["entity_id"]: key for key, binding in observer.bindings.items()}
            room_signals = [ids[ROOM], ids[PUMP], ids[VALVE], ids[WINDOW]]

            def journal_counts(signal_ids):
                db = observer.store
                start, end = anchor - HOUR, anchor + 2 * HOUR
                return len(db.events(start, end, signal_ids=signal_ids)), len(db.coverage(start, end, signal_ids=signal_ids))

            current += timedelta(seconds=1)
            with patch.object(type(hass.services), "async_call") as service:
                configured = await observer.async_room_forecast(change=True, profile=PROFILE)
                assert configured["storage"] == {"recorder_signals": 4, "journal_signals": 2}
                await observer.async_flush()
                original = journal_counts(room_signals)
                assert original[0] == 4 and original[1] >= 4
                fallback_original = journal_counts([ids[OUTDOOR], ids[EXTRA]])

                for step in range(0, 60, 5):
                    current = anchor + step * MINUTE
                    set_state(ROOM, *values[ROOM])  # Same value and attributes, no Recorder state row.
                    set_state(OUTDOOR, str(6 + step), "°C")  # Filtered by Recorder.
                    set_state(EXTRA, str(201 + step), "W")  # Outside the forecast profile.
                    if step == 10:
                        set_state(WINDOW, "on", None)
                    await observer.async_flush(end=current)
                assert journal_counts(room_signals) == original
                fallback_after = journal_counts([ids[OUTDOOR], ids[EXTRA]])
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
                verdict = observer.store.room_forecast_rows(utc_text(anchor))[0]
                assert verdict["settled"] and verdict["actual"] == pytest.approx(21)
                assert verdict["actual_opened"] is True

                current += MINUTE
                recorder.set_enable(False)
                set_state(ROOM, "unavailable", "°C")
                current += MINUTE
                fallback = await observer.async_room_forecast()
                assert fallback["storage"] == {"recorder_signals": 0, "journal_signals": 6}
                assert journal_counts(room_signals)[0] > original[0]
                assert any(event["availability"] == "unavailable" for event in observer.store.events(
                    end, current, signal_ids=[ids[ROOM]], include_prior=False,
                ))
                recorder.set_enable(True)
                set_state(ROOM, "22", "°C")
                await asyncio.wait_for(recorder.async_block_till_done(), timeout=5)
                current += MINUTE
                with patch.object(recorder_history, "_read_predecessors", side_effect=RuntimeError):
                    await observer._checkpoint(current)
                assert not observer._recorder_signals

                current += MINUTE
                await observer._checkpoint(current)
                assert observer._recorder_signals == set(room_signals)
                await observer.async_flush()
                before_recovered = journal_counts(room_signals)
                current += MINUTE
                set_state(ROOM, "22.1", "°C")
                current += MINUTE
                await observer.async_flush()
                assert journal_counts(room_signals) == before_recovered
                service.assert_not_called()
        finally:
            if observer:
                await observer.async_stop()
            if hass.is_running:
                await hass.async_stop()

    asyncio.run(exercise())
