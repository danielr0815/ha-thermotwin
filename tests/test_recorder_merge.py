"""Verify that optional Recorder evidence affects only Schema 2 forecast inputs."""
import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.observe_store import ObserveStore
from custom_components.thermotwin.recorder_merge import RecorderEvidence

ANCHOR = datetime(2026, 3, 10, 12, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)
MINUTE = timedelta(minutes=1)
START = ANCHOR - 13 * HOUR
EXAMPLES = Path(__file__).parents[1] / "examples"
LEGACY = json.loads((EXAMPLES / "room_forecast_profile.json").read_text())
CONFIG = json.loads((EXAMPLES / "room_forecast_v2.json").read_text())
ZONE = "example_zone"
ROOM = CONFIG["zones"][ZONE]["indoor"]
OUTDOOR = CONFIG["outdoor"]
PUMP = CONFIG["pump"]
WINDOW = CONFIG["zones"][ZONE]["windows"][0]
VALVE = CONFIG["circuits"]["loop"]["valve"]


@pytest.fixture
def forecast(tmp_path):
    profile = rf.validate_profile(CONFIG | {"legacy": LEGACY})
    store = ObserveStore(tmp_path / "forecast.db")
    store.initialize_room_forecasts()
    bindings = {
        entity: dict(entity_id=entity, signal_id=f"bound-{entity}", kind=kind, source="ha-local",
                     origin="observed", enabled=True, max_age_seconds=HOUR.total_seconds(),
                     value_type="binary" if kind == "window_contact" else "continuous")
        for entity, kind in rf.required_entities(profile).items()
    }
    store.put_mappings(bindings.values())
    store.put_room_forecast_profile(rf.bind_profile(profile, bindings.values()))
    history = {
        bindings[entity]["signal_id"]: {"events": [(START - MINUTE, state, unit)], "means": {}}
        for entity, state, unit in [
            (ROOM, "20", "°C"), (OUTDOOR, "32", "°F"), (PUMP, "100", "%"),
            (VALVE, "100", "%"), (WINDOW, "off", None),
        ]
    }
    return store, bindings, history


def _event(store, binding, time, state, unit, *, end=ANCHOR):
    store.put_coverage([
        binding | {"start": time, "end": end, "source_kind": "ha_live", "complete": True},
    ])
    store.append_event({
        **{key: binding[key] for key in ("entity_id", "signal_id", "source", "origin")},
        "event_at": rf.utc_text(time), "received_at": rf.utc_text(time),
        "state": state, "unit": unit, "source_kind": "ha_live",
    })


def _issue(store, bindings, history):
    rf.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR, history=history)
    return rf.report(store, ANCHOR, history=history)


def test_recorder_recovers_unchanged_values_and_ignores_future_events(forecast):
    store, bindings, history = forecast
    history[bindings[ROOM]["signal_id"]]["events"].extend([
        (ANCHOR, "77", "°C"), (ANCHOR + MINUTE, "99", "°C"),
    ])
    assert rf.report(store, ANCHOR)["current"][ZONE]["indoor"] is None
    result = _issue(store, bindings, history)
    current = result["current"][ZONE]
    assert current["indoor"] is None
    assert current["gaps"] == []
    assert len(result["rows"]) == 2
    for row in result["rows"]:
        assert row["persistence"] == 20
        assert row["predicted"] != 20
        assert "recorder_raw" in row["quality"]
        assert "recorder_held" in row["quality"]
        assert row["outside_source"] == "primary"
        assert "reduced" not in row["quality"]
        assert row["comparison"] is None

    # These states become usable as measured outcomes in the later completed
    # target hour, while window outcomes still require live evidence.
    rf.tick(store, bindings.values(), ANCHOR + HOUR, lambda: ANCHOR + HOUR, history=history)
    first = rf.report(store, ANCHOR + HOUR, history=history)["rows"][0]
    assert first["settled"] and first["actual"] == pytest.approx((77 + 59 * 99) / 60)
    assert first["actual_opened"] is None


def test_journal_overlay_does_not_duplicate_or_revive_conflicting_recorder_hold(forecast):
    store, bindings, history = forecast
    binding = bindings[ROOM]
    hour = ANCHOR - HOUR
    _event(store, binding, hour + 30 * MINUTE, 24, "°C", end=hour + 45 * MINUTE)
    history[binding["signal_id"]]["events"].extend([
        (hour + 40 * MINUTE, "24", "°C"), (hour + 45 * MINUTE, "26", "°C"),
    ])
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert rf._temperature(spans, ROOM, hour) == pytest.approx((20 * 30 + 24 * 15 + 26 * 15) / 60)
    assert all(prev.end <= following.start for prev, following in zip(spans[ROOM], spans[ROOM][1:]))
    assert rf._reading(spans, ROOM, ANCHOR) == 26

    history[binding["signal_id"]]["events"] = history[binding["signal_id"]]["events"][:1]
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert rf._temperature(spans, ROOM, hour) is None
    assert rf._reading(spans, ROOM, ANCHOR) is None


@pytest.mark.parametrize("source", ["recorder", "recorder_overlay", "journal"])
def test_an_explicit_contact_outage_requires_reduced_persistence(forecast, source):
    store, bindings, history = forecast
    time = ANCHOR - 30 * MINUTE
    window = bindings[WINDOW]
    if source == "recorder_overlay":
        _event(store, window, START, "off", None)
    if source.startswith("recorder"):
        history[window["signal_id"]]["events"].append((time, "unavailable", None))
    else:
        _event(store, window, time, "unknown", None)
    profile = store.room_forecast_profile()
    assert rf._issue(store, profile, bindings.values(), ANCHOR, history=history) == []
    history[bindings[ROOM]["signal_id"]]["events"].append((ANCHOR - MINUTE, "20", "°C"))
    result = _issue(store, bindings, history)
    current = result["current"][ZONE]
    assert current["gaps"] == [
        {"entity_id": WINDOW, "start": rf.utc_text(ANCHOR - HOUR), "reason": "explicit_outage"},
    ]
    assert current["mode"] == "unknown"
    assert "reduced" in current["quality"]
    assert len(result["rows"]) == 2
    assert all(row["predicted"] == row["persistence"] == 20 and "reduced" in row["quality"]
               for row in result["rows"])


def test_whole_temperature_means_are_estimates_and_never_fill_explicit_outages(forecast):
    store, bindings, history = forecast
    hour = ANCHOR - HOUR
    binding = bindings[ROOM]
    history[binding["signal_id"]] = {
        "events": [(hour + 30 * MINUTE, "20", "°C")],
        "means": {hour: 19, hour - HOUR: 18, hour - 2 * HOUR: 17,
                  hour + MINUTE: 75, ANCHOR: 80, ANCHOR + HOUR: 90},
    }
    rows = rf._issue(store, store.room_forecast_profile(), bindings.values(), ANCHOR, history=history)
    assert len(rows) == 2
    assert all(row["persistence"] == 19 and "recorder_mean" in row["quality"]
               and "reduced" not in row["quality"] for row in rows)
    current = rf.report(store, ANCHOR + MINUTE, history=history)["current"][ZONE]
    assert current["indoor"] == 20
    assert "recorder_mean" in current["quality"]
    assert not any(g["start"] == rf.utc_text(hour) for g in current["gaps"])

    # An explicit outage can't be repaired by an aggregate, even when it
    # covers the complete clock hour. No actual room reading is available.
    bad = deepcopy(history)
    bad[binding["signal_id"]]["events"] = [(hour, "unavailable", None)]
    assert rf._issue(store, store.room_forecast_profile(), bindings.values(), ANCHOR, history=bad) == []
    current = rf.report(store, ANCHOR, history=bad)["current"][ZONE]
    assert current["indoor"] is None
    assert {"entity_id": ROOM, "start": rf.utc_text(hour), "reason": "explicit_outage"} in current["gaps"]


def test_recorder_never_substitutes_unbound_signal_or_changes_schema_one(forecast):
    store, bindings, history = forecast
    binding = bindings[ROOM]
    history["replacement"] = history.pop(binding["signal_id"])
    runtime = [dict(b, enabled=False) if b == binding else b for b in bindings.values()]
    runtime.append(dict(binding, signal_id="replacement"))
    assert rf._issue(store, store.room_forecast_profile(), runtime, ANCHOR, history=history) == []
    legacy = rf.bind_profile(rf.validate_profile(LEGACY), bindings.values())
    history[binding["signal_id"]] = history["replacement"]
    assert rf._issue(store, legacy, bindings.values(), ANCHOR, history=history) == []


def test_recorder_recovery_never_revives_the_pre_outage_journal_hold(forecast):
    store, bindings, history = forecast
    room = bindings[ROOM]
    hour = ANCHOR - HOUR
    _event(store, room, hour, 22, "°C")
    history[room["signal_id"]]["events"].extend([
        (hour + 10 * MINUTE, "unavailable", None), (hour + 40 * MINUTE, "25", "°C"),
    ])
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert rf._reading(spans, ROOM, hour + 5 * MINUTE) == 22
    assert rf._reading(spans, ROOM, hour + 30 * MINUTE) is None
    assert rf._reading(spans, ROOM, ANCHOR) == 25


def test_a_mean_for_unused_fallback_does_not_change_forecast_quality(forecast):
    store, bindings, history = forecast
    outside = bindings[CONFIG["fallback_outdoor"]]
    history[outside["signal_id"]] = {"events": [], "means": {ANCHOR - HOUR: 90}}
    result = _issue(store, bindings, history)
    assert all("recorder_mean" not in row["quality"] for row in result["rows"])


def test_recorder_cannot_extend_co2_sample_into_a_ventilation_trend(forecast):
    store, bindings, history = forecast
    air = bindings[CONFIG["zones"][ZONE]["co2"]]
    at = ANCHOR - 20 * MINUTE
    _event(store, air, at, 1200, "ppm", end=at + MINUTE)
    history[air["signal_id"]] = {"events": [(ANCHOR - 5 * MINUTE, "1400", "ppm")], "means": {}}
    current = rf.report(store, ANCHOR, history=history)["current"][ZONE]
    assert current["ppm"] == 1400
    assert current["ventilation"]["1"]["status"] == "unknown"


@pytest.mark.parametrize("outage", [False, True])
def test_recorder_restores_contact_during_a_journal_capture_gap(forecast, outage):
    store, bindings, history = forecast
    window = bindings[WINDOW]
    start = ANCHOR - 3 * HOUR
    stopped = start + 30 * MINUTE
    recovered = start + 40 * MINUTE
    restarted = start + 2 * HOUR
    _event(store, window, start, "off", None, end=stopped)
    if outage:
        _event(store, window, start + 20 * MINUTE, "unknown", None, end=stopped)
    _event(store, window, restarted, "on", None)
    history[window["signal_id"]]["events"].append((recovered, "on", None))
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert rf._window_at(spans, WINDOW, stopped + MINUTE) == (None if outage else 0)
    assert rf._window_at(spans, WINDOW, recovered + MINUTE) == 1
    assert rf._window_at(spans, WINDOW, restarted + MINUTE) == 1


def test_recorder_contact_cannot_supply_the_live_opening_baseline(forecast):
    store, bindings, history = forecast
    result = _issue(store, bindings, history)
    assert len(result["rows"]) == 2
    window = bindings[WINDOW]
    _event(store, window, ANCHOR, "on", None, end=ANCHOR + 3 * HOUR)
    rf.tick(store, bindings.values(), ANCHOR + HOUR, lambda: ANCHOR + HOUR + 3 * MINUTE, history=history)
    first = rf.report(store, ANCHOR + HOUR)["rows"][0]
    assert first["settled"] and first["actual_opened"] is None

    _event(store, window, ANCHOR + HOUR + MINUTE, "off", None, end=ANCHOR + 3 * HOUR)
    _event(store, window, ANCHOR + 2 * HOUR, "on", None, end=ANCHOR + 3 * HOUR)
    rf.tick(store, bindings.values(), ANCHOR + 3 * HOUR, lambda: ANCHOR + 3 * HOUR + 3 * MINUTE, history=history)
    third = rf.report(store, ANCHOR + 3 * HOUR)["rows"][1]
    assert third["horizon"] == 3 and third["settled"] and third["actual_opened"] is True


def test_recorder_power_cannot_contribute_after_its_maximum_age(forecast):
    store, bindings, history = forecast
    source = CONFIG["power"]["pv"][0]
    observed = ANCHOR - 2 * HOUR
    history[bindings[source]["signal_id"]] = {"events": [(observed, "2", "kW")], "means": {}}
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert rf._mean(spans, source, observed, "W") == 2000
    assert rf._mean(spans, source, ANCHOR - HOUR, "W") is None


@pytest.mark.parametrize("opens", [False, True])
def test_missing_contact_prevents_negative_outcome_but_allows_proven_opening(forecast, opens):
    store, bindings, _ = forecast
    second = "binary_sensor.second_window"
    binding = dict(bindings[WINDOW], entity_id=second, signal_id=f"bound-{second}")
    store.put_mappings([binding])
    profile = deepcopy(CONFIG)
    profile["zones"][ZONE]["windows"].append(second)
    store.put_room_forecast_profile(rf.bind_profile(rf.validate_profile(profile), [*bindings.values(), binding]))
    disabled = dict(binding, enabled=False, config_version=2, effective_from=rf.utc_text(ANCHOR - HOUR))
    store.put_mappings([disabled])
    bindings[second] = disabled
    _event(store, bindings[WINDOW], START, "off", None, end=ANCHOR + HOUR)
    _event(store, bindings[ROOM], ANCHOR - MINUTE, 20, "°C")

    result = _issue(store, bindings, {})
    assert len(result["rows"]) == 2
    assert {"missing_contact", "reduced"} <= set(result["rows"][0]["quality"])
    if opens:
        _event(store, bindings[WINDOW], ANCHOR + 30 * MINUTE, "on", None, end=ANCHOR + HOUR)
    rf.tick(store, bindings.values(), ANCHOR + HOUR, lambda: ANCHOR + HOUR + 3 * MINUTE, history={})
    row = rf.report(store, ANCHOR + HOUR)["rows"][0]
    assert row["settled"] and row["actual_opened"] is (True if opens else None)
