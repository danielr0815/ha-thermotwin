"""Verify Recorder precedence, real CO₂ reports, and measured target outcomes."""

from datetime import timedelta

import pytest

from test_recorder_merge import ANCHOR, CONFIG, HOUR, MINUTE, ROOM, START, WINDOW, ZONE
from test_recorder_merge import _event, forecast, rf
from custom_components.thermotwin.recorder_merge import RecorderEvidence


def test_recorder_wins_over_a_live_carry_and_an_identical_report_refreshes_it(forecast):
    store, bindings, history = forecast
    binding = bindings[ROOM]
    hour = ANCHOR - HOUR
    binding.update(
        config_version=2, effective_from=rf.utc_text(hour), max_age_seconds=(20 * MINUTE).total_seconds(),
    )
    store.put_mappings([binding])
    _event(store, binding, hour, 19, "°C")
    _event(store, binding, ANCHOR - 5 * MINUTE, 21, "°C")
    history[binding["signal_id"]]["events"] = [
        (hour, "20", "°C"),
        (hour + 10 * MINUTE, "21", "°C"),
    ]

    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    spans = rf._spans(store, selected.values(), START, ANCHOR, history=history, evidence=RecorderEvidence())
    assert [(s.start, s.end, s.value, s.quality) for s in spans[ROOM]] == [
        (hour, hour + 10 * MINUTE, 20, "recorder_raw"),
        (hour + 10 * MINUTE, hour + 30 * MINUTE, 21, "recorder_raw"),
        (hour + 30 * MINUTE, ANCHOR - 5 * MINUTE, 21, "recorder_held"),
        (ANCHOR - 5 * MINUTE, ANCHOR, 21, "held"),
    ]
    assert rf._reading(spans, ROOM, ANCHOR) == 21


def test_recorder_co2_forms_a_trend_without_a_live_journal(forecast):
    store, bindings, history = forecast
    air = bindings[CONFIG["zones"][ZONE]["co2"]]
    signal = air["signal_id"]
    air.update(config_version=2, effective_from=rf.utc_text(START), max_age_seconds=None)
    store.put_mappings([air])
    fresh = ANCHOR - 4 * MINUTE
    history[signal] = {"events": [
        (ANCHOR - 22 * MINUTE, "950", "ppm"),
        (ANCHOR - 13 * MINUTE, "1100", "ppm"),
        (fresh, "1300", "ppm"),
        (fresh, "1300", "ppm"),
        (ANCHOR, "4000", "ppm"),
    ], "means": {}}
    current = rf.report(store, ANCHOR, history=history)["current"][ZONE]
    assert current["ppm"] == 1300
    assert current["ventilation"]["1"]["status"] == "expected"

    history[signal]["events"].append((fresh - MINUTE, "unknown", "ppm"))
    current = rf.report(store, ANCHOR, history=history)["current"][ZONE]
    assert current["ppm"] == 1300
    assert current["ventilation"]["1"]["status"] == "unknown"


@pytest.mark.parametrize(("evidence", "actual"), [
    ("raw", 24), ("fresh_live_tail", 25), ("held", None), ("mean", None),
    ("recorder_outage", None), ("live_outage", None), ("replacement", None),
])
def test_target_accepts_only_fresh_observations_of_the_issued_signal(forecast, evidence, actual):
    store, bindings, history = forecast
    room, window = bindings[ROOM], bindings[WINDOW]
    signal = room["signal_id"]
    end = ANCHOR + HOUR
    rf.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR, history=history)
    history[signal] = {"events": [(ANCHOR, "24", "°C")], "means": {}}
    history[window["signal_id"]]["events"].append((ANCHOR + 30 * MINUTE, "on", None))
    if evidence == "fresh_live_tail":
        _event(store, room, ANCHOR + 30 * MINUTE, 26, "°C", end=end)
    elif evidence == "held":
        history[signal]["events"] = [(ANCHOR - 30 * MINUTE, "24", "°C")]
    elif evidence == "mean":
        history[signal] = {"events": [], "means": {ANCHOR: 24}}
    elif evidence == "recorder_outage":
        history[signal]["events"].append((ANCHOR + 30 * MINUTE, "unavailable", "°C"))
        _event(store, room, ANCHOR, 24, "°C", end=end)
    elif evidence == "live_outage":
        _event(store, room, ANCHOR, "unavailable", "°C", end=end)
    elif evidence == "replacement":
        replacement = dict(room, entity_id="sensor.new_room", signal_id="new-room")
        store.put_mappings([replacement])
        bindings[replacement["entity_id"]] = replacement
        profile = store.room_forecast_profile()
        profile["zones"][ZONE]["indoor"] = replacement["entity_id"]
        profile["signal_ids"] = (profile["signal_ids"] | {replacement["entity_id"]: replacement["signal_id"]})
        profile["signal_ids"].pop(ROOM)
        store.put_room_forecast_profile(profile)
        history[replacement["signal_id"]] = history.pop(signal)

    rf.tick(store, bindings.values(), end, lambda: end + 3 * MINUTE, history=history)
    target = rf.report(store, end)["rows"][0]
    assert target["settled"] and target["actual"] == actual
    assert target["actual_opened"] is None


def test_old_recorder_state_does_not_cross_a_signal_policy_boundary(forecast):
    store, bindings, history = forecast
    binding = bindings[ROOM]
    change = ANCHOR - 30 * MINUTE
    updated = dict(binding, config_version=2, effective_from=rf.utc_text(change))
    store.put_mappings([updated])
    bindings[ROOM] = updated
    history[updated["signal_id"]]["events"] = [(change - MINUTE, "23", "°C")]

    current = rf.report(store, ANCHOR, history=history)["current"][ZONE]
    assert current["indoor"] is None
    history[updated["signal_id"]]["events"].append((change, "24", "°C"))
    assert rf.report(store, ANCHOR, history=history)["current"][ZONE]["indoor"] == 24


@pytest.mark.parametrize(("live_minutes", "actual"), [(60, 24), (30, None)])
def test_target_reads_historical_live_binding_after_deactivation(forecast, live_minutes, actual):
    store, bindings, history = forecast
    binding = bindings[ROOM]
    signal = binding["signal_id"]
    end = ANCHOR + HOUR
    rf.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR, history=history)
    _event(store, binding, ANCHOR, 24, "°C", end=ANCHOR + live_minutes * MINUTE)
    disabled = dict(binding, enabled=False, config_version=2,
                    effective_from=rf.utc_text(end + timedelta(seconds=5)))
    store.put_mappings([disabled])
    bindings[ROOM] = disabled
    # A cached Recorder entry cannot attest to a currently ineligible binding.
    history[signal] = {"events": [(ANCHOR, "28", "°C")], "means": {}}

    rf.tick(store, bindings.values(), end, lambda: end + timedelta(seconds=30), history=history)
    target = rf.report(store, end)["rows"][0]
    assert target["settled"] and target["actual"] == actual


def test_backup_can_seed_a_passive_forecast_but_never_settle_it(forecast, monkeypatch):
    from copy import deepcopy

    store, bindings, history = forecast
    profile = deepcopy(CONFIG)
    zone = profile["zones"][ZONE]
    zone["indoor_backup"] = ROOM
    with pytest.raises(ValueError, match="backup temperature"):
        rf.validate_profile(profile)
    backup = zone["indoor_backup"] = "sensor.wall"
    duplicate = deepcopy(profile)
    duplicate["zones"]["other"] = dict(zone, indoor_backup="sensor.other_wall",
                                       paths={"loop": dict(meters=1, own=True)})
    with pytest.raises(ValueError, match="primary with backup"):
        rf.validate_profile(duplicate)
    binding = bindings[backup] = dict(bindings[ROOM], entity_id=backup, signal_id="bound-wall",
                                      max_age_seconds=600)
    store.put_mappings([binding])
    config = rf.bind_profile(rf.validate_profile(profile), bindings.values())
    store.put_room_forecast_profile(config)
    primary = bindings[ROOM]["signal_id"]
    history[primary]["events"] = [(ANCHOR - HOUR, "unavailable", None)]
    history["bound-wall"] = {"events": [(ANCHOR - MINUTE, "21", "°C")], "means": {}}

    def current(**options):
        return rf.report(store, ANCHOR, history=history, **options)["current"][ZONE]

    from custom_components.thermotwin import room_sensor_physics
    monkeypatch.setattr(room_sensor_physics, "estimate", lambda *args: dict(status="applied", correction_k=-.25))
    state = current(include_timeline=True)
    assert state["indoor_source"]["response"] == dict(status="comparison", correction_k=-.25, candidate_c=20.75)
    assert state["indoor"] == 21 and state["indoor_source"]["entity_id"] == backup
    assert "indoor_backup" in state["quality"] and state["indoor_source"]["uncertain"]
    assert not any(v is not None for _, v in state["timeline"]["measured"])
    assert current(allow_indoor_backup=False)["indoor"] is None
    rf.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR, history=history)
    rows = store.room_forecast_rows(rf.utc_text(START))
    assert rows and all(row["persistence"] == 21 and row["signal_id"] == primary and "indoor_backup" in row["quality"] for row in rows)
    history["bound-wall"]["events"] += [(ANCHOR + i * MINUTE, "22", "°C") for i in range(0, 60, 5)]
    rf.tick(store, bindings.values(), ANCHOR + HOUR, lambda: ANCHOR + HOUR, history=history)
    assert all(row["actual"] is None for row in store.room_forecast_rows(rf.utc_text(START)))
    history["bound-wall"]["events"] = [(ANCHOR - 11 * MINUTE, "21", "°C")]
    assert current()["indoor_source"]["source"] == "missing"
    history[primary]["events"].append((ANCHOR - MINUTE, "20", "°C"))
    assert current()["indoor"] == 20
