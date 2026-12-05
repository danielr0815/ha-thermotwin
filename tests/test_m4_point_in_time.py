"""Late history imports cannot rewrite the weather, ventilation or hydraulic evidence of an issue."""
from datetime import UTC, datetime, timedelta

from custom_components.thermotwin.model_observer import ThermalObserver
from custom_components.thermotwin.model_observer_replay import replay_observer
from custom_components.thermotwin.observe_store import ObserveStore
from custom_components.thermotwin.thermal_model import default_model

START = datetime(2026, 1, 1, tzinfo=UTC)
SOURCE = "virtual_history"


def bind(store, key, kind, **metadata):
    store.put_mappings([dict(source=SOURCE, signal_id=key, entity_id="sensor." + key, kind=kind, **metadata)])


def record(store, key, at, value, *, received=None):
    store.append_event(dict(source=SOURCE, origin="synthetic", signal_id=key, entity_id="sensor." + key,
                            event_at=at.isoformat(), received_at=(received or at).isoformat(),
                            state=value, unit="°C" if type(value) is int else None, source_kind="ha_rest"))


def replay(store, warmup=0):
    model = default_model({"rooms": [{"id": "r"}], "circuits": [{"id": "v", "room_id": "r", "valve_group": "g"}]})
    observer = ThermalObserver(model, source=SOURCE, origin="synthetic")
    return replay_observer(observer, store, START, START + timedelta(seconds=61), source=SOURCE,
                           origin="synthetic", forecast_interval_seconds=60, warmup_seconds=warmup)


def test_late_coverage_and_late_preroll_events_preserve_earlier_forecasts(tmp_path):
    store = ObserveStore(tmp_path / "journal")
    bind(store, "air", "room_temperature", room_id="r")
    bind(store, "window", "window_contact", room_id="r")
    bind(store, "outside", "outdoor_temperature", max_age_seconds=7200)
    record(store, "air", START, 20)
    record(store, "outside", START - timedelta(minutes=70), 4)
    left = START - timedelta(minutes=4)
    record(store, "window", left, "on")
    before = replay(store, 3600)
    late = START + timedelta(hours=3)
    record(store, "outside", START - timedelta(minutes=68), 7, received=late)
    store.record_block("import", {"source": SOURCE, "received_at": late.isoformat()},
                       b"late coverage", coverage=[dict(source=SOURCE, signal_id="window", origin="synthetic",
                         entity_id="sensor.window", config_version=1, source_kind="ha_rest", start=left.isoformat(),
                         end=(START + timedelta(seconds=60)).isoformat(), complete=True)])
    after = replay(store, 3600)
    assert before.forecasts and [x.as_dict() for x in before.forecasts] == [x.as_dict() for x in after.forecasts]


def test_unqualified_electrical_channel_does_not_establish_mechanical_flow(tmp_path):
    store = ObserveStore(tmp_path / "journal")
    bind(store, "air", "room_temperature", room_id="r")
    bind(store, "pump", "pump_feedback", confirmed=False, value_type="binary")
    bind(store, "valve", "valve_feedback", circuit_id="v", confirmed=True, value_type="binary")
    record(store, "air", START, 20)
    record(store, "pump", START, "on")
    record(store, "valve", START, "on")
    result = replay(store)
    assert result.forecasts
    assert all(f.regimes["r"] != "heating" for f in result.forecasts)
    assert all(not f.plan["effective_flow"] and not f.plan["pump_on"] for f in result.forecasts)
    assert {"mechanical_valve_position_unknown", "unqualified_pump_feedback"} <= {
        d["code"].removeprefix("missing_or_ambiguous_") for d in result.estimates[0].diagnoses
    }
