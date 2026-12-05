"""M6 manual ventilation assistance and risk-budget evidence."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest

from custom_components.thermotwin.anticipation import (
    AnticipationSettings, Opening, VentilationBin, learn_ventilation,
)
from custom_components.thermotwin.anticipation_air import AirAssist, AirSettings, absolute_humidity
from custom_components.thermotwin.anticipation_budget import ventilation_budget
from custom_components.thermotwin.anticipation_runtime import PlanningAssistance
from custom_components.thermotwin.energy import THERMAL_PROXY_UNIT
from custom_components.thermotwin.planning_state import ensure_state
from custom_components.thermotwin.simulation import Simulation
from custom_components.thermotwin.thermal_air import RoomLink
from custom_components.thermotwin.thermal_model import (
    EnergyCalibration, FloorThermal, RoomThermal, ThermalDisturbances, ThermalModel,
)

ORIGIN = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_m6_air_hysteresis_dwell_humidity_and_independent_channels():
    assist = AirAssist()
    channels = {
        "co2_ppm": 1250, "relative_humidity_pct": 70, "temperature_c": 24,
        "outdoor_relative_humidity_pct": 90, "outdoor_temperature_c": 4,
        "pm25_ug_m3": 70, "voc_index": 180, "voc_device_id": "vendor-one",
    }
    start = assist.update(ORIGIN, "main", channels)
    assert start["channels"]["co2"]["status"] == "pending" and not start["recommendations"]
    assert start["channels"]["humidity"]["outdoor_benefit"] is True
    assert start["channels"]["humidity"]["indoor_absolute_g_m3"] == pytest.approx(15.19, abs=0.1)
    assert absolute_humidity(4, 90) == pytest.approx(5.72, abs=0.1)
    assert start["channels"]["pm25"]["outdoor_benefit"] is None
    assert start["channels"]["voc"]["device_id"] == "vendor-one"
    assist.update(ORIGIN + timedelta(seconds=90), "main", channels | {"co2_ppm": 1050})
    ripe = assist.update(ORIGIN + timedelta(seconds=120), "main", channels | {
        "co2_ppm": 1250, "voc_index": 340, "voc_device_id": "vendor-two",
    })
    hints = {item["reason"]: item for item in ripe["recommendations"]}
    assert hints["humidity_above_target"]["action"] == "consider_short_ventilation"
    assert hints["pm25_above_target"]["action"] == "check_particle_sources_and_outdoor_air"
    assert "co2_above_target" not in hints
    assert ripe["channels"]["voc"]["value"] == 340
    assert ripe["channels"]["voc"]["device_id"] == "vendor-two"
    held = assist.update(ORIGIN + timedelta(seconds=240), "main", channels)
    assert held["channels"]["co2"]["status"] == "active"
    next_reading = channels | {"co2_ppm": 1050, "relative_humidity_pct": None, "temperature_c": None}
    missing = assist.update(ORIGIN + timedelta(seconds=241), "main", next_reading)
    assert missing["channels"]["co2"]["status"] == "active"
    assert missing["channels"]["humidity"]["status"] == "unavailable"
    assert missing["channels"]["temperature"]["status"] == "unavailable"
    assert missing["channels"]["pm25"]["status"] == "active"
    reached = assist.update(ORIGIN + timedelta(seconds=242), "main", next_reading | {"co2_ppm": 899})
    assert reached["channels"]["co2"]["status"] == "normal"


def test_m6_air_notification_cooldown_quiet_critical_feedback_and_end_of_short():
    assist = AirAssist(AirSettings.from_dict({
        "notification_channel": "virtual_notify", "quiet_hours": ["22:00", "07:00"],
        "rules": {"co2": {"minimum_s": 0}},
    }))
    day_start = ORIGIN + timedelta(hours=7)
    assert not assist.update(day_start - timedelta(seconds=1), "main", {"co2_ppm": 1400})["recommendations"]
    first = assist.update(day_start, "main", {"co2_ppm": 1400})["recommendations"][0]
    assert first["notification_channel"] == "virtual_notify" and first["room"] == "main"
    ack = assist.acknowledge(day_start + timedelta(seconds=1), "main", first["id"], "reported_open")
    assert ack["resident_response"] == "reported_open"
    assert not assist.update(day_start + timedelta(seconds=1799), "main", {"co2_ppm": 1450})["recommendations"]
    assert assist.update(day_start + timedelta(seconds=1800), "main", {"co2_ppm": 1450})["recommendations"]
    assert assist.update(day_start + timedelta(seconds=1801), "main", {"co2_ppm": 2600})["recommendations"][0]["critical"]
    assert not assist.update(day_start + timedelta(seconds=1802), "main", {"co2_ppm": 2600})["recommendations"]
    assert assist.update(ORIGIN + timedelta(hours=22), "neighbor", {"co2_ppm": 2600})["recommendations"][0]["critical"]
    end = ORIGIN + timedelta(days=1, hours=8)
    short = assist.update(end, "main", {"co2_ppm": 1350}, window_mode="short",
                          window_episode="confirmed", short_until=end)
    assert short["recommendations"][0]["action"] == "consider_closing_windows"
    assert short["recommendations"][0]["reason"] == "short_ventilation_limit"
    assert short["observed_window_mode"] == "short"
    assert not assist.update(end + timedelta(seconds=1), "main", {}, window_mode="long",
                             window_episode="confirmed", short_until=end)["recommendations"]
    assert AirAssist.restore(json.loads(json.dumps(assist.snapshot()))).snapshot() == assist.snapshot()


def _bins(days=35, stride=3600, *, drift=False):
    for index in range(days * 86400 // stride):
        at = ORIGIN + timedelta(seconds=index * stride)
        triggered = index * 71 % 313 < 14
        recent_drift = drift and at >= ORIGIN + timedelta(days=days - 3)
        opening = not triggered if recent_drift else triggered
        yield VentilationBin(at, (Opening("main", 300, 120), Opening("neighbor", 240, 135)) if opening else (),
                             {"co2_ppm": 1900 if triggered else 550})


def test_m6_qualifies_chronologically_and_does_not_count_advice_or_disjoint_history():
    settings = AnticipationSettings(window_s=3600, active_enabled=True)
    at = ORIGIN + timedelta(days=35)
    result = learn_ventilation(_bins(), at, {"co2_ppm": 1900}, settings)
    assert result.active and result.probability > 0.6
    assert result.duration_s == 300
    assert result.duration_quantiles_s == {"p10": 300, "p50": 300, "p90": 300}
    assert [opening.room for opening in result.scenarios[0][1]] == ["main", "neighbor"]
    for phase in ("validation", "test"):
        scores = result.metrics[phase]
        assert scores["candidate"]["brier"] < scores["baseline"]["brier"]
        assert scores["candidate"]["duration_mae_s"] == 0
        assert scores["candidate"]["calibration"]
    disabled = learn_ventilation(_bins(), at, {}, replace(settings, learning_enabled=False))
    assert disabled.status == "learning_disabled" and disabled.probability is None
    passive = learn_ventilation(_bins(), at, {"co2_ppm": 1900}, replace(settings, active_enabled=False))
    assert passive.status == "active_disabled" and passive.probability == result.probability
    small = learn_ventilation(_bins(27), ORIGIN + timedelta(days=27), {"co2_ppm": 1900}, settings)
    assert not small.active and small.probability is not None
    future = VentilationBin(at - timedelta(seconds=1800), (Opening("main", 7200),), {"co2_ppm": 3000})
    causal = learn_ventilation([*_bins(), future], at, {"co2_ppm": 1900}, settings)
    assert causal.to_dict() == result.to_dict()
    unhelpful = [VentilationBin(row.at, (), {"co2_ppm": 1900}) for row in _bins()]
    no_windows = learn_ventilation(unhelpful, at, {"co2_ppm": 1900}, settings)
    assert no_windows.episode_count == 0 and not no_windows.active


def test_m6_missing_channels_and_drift_reduce_active_forecast_to_zero():
    settings = AnticipationSettings(window_s=3600, active_enabled=True)
    at = ORIGIN + timedelta(days=35)
    missing = learn_ventilation(_bins(), at, {}, settings)
    assert missing.status == "current_features_unavailable" and missing.confidence == 0
    away = learn_ventilation(_bins(), at, {"co2_ppm": 1900}, settings, routine_known=False)
    assert away.status == "routine_unknown" and away.confidence == 0
    stale = learn_ventilation(_bins(34), at, {"co2_ppm": 1900}, settings)
    assert stale.status == "incomplete_contact_coverage" and not stale.active
    drift = learn_ventilation(_bins(drift=True), at, {"co2_ppm": 1900}, settings)
    assert drift.status in {"routine_drift", "candidate_not_qualified"} and drift.confidence == 0


def test_m6_joint_graph_budget_single_loss_and_calibrated_units():
    settings = AnticipationSettings(window_s=3600, active_enabled=True)
    at = ORIGIN + timedelta(days=35)
    forecast = learn_ventilation(_bins(), at, {"co2_ppm": 1900}, settings)
    model = ThermalModel(
        (RoomThermal("main"), RoomThermal("neighbor")), (FloorThermal("a", "main"), FloorThermal("b", "neighbor")),
        links=(RoomLink("main", "neighbor", "open", "connected", thermal_conductance_w_k=15),),
    )
    state = model.initial_state({"main": 21, "neighbor": 19}, {"main": 23, "neighbor": 22})
    inputs = ThermalDisturbances(outdoor_c=6)
    args = forecast, settings, model, state, inputs
    budget = ventilation_budget(*args, model_qualified=True)
    assert budget.unit == THERMAL_PROXY_UNIT
    assert budget.joint_scenarios[0]["rooms"] == ["main", "neighbor"]
    assert budget.conditional_loss == pytest.approx(budget.joint_scenarios[0]["conditional_loss"])
    assert budget.budget > 0
    assert budget.budget == pytest.approx(0.2 * budget.confidence * budget.probability * budget.conditional_loss)
    assert ventilation_budget(*args, short_active=True, model_qualified=True).budget == 0
    assert ventilation_budget(*args).budget == 0
    calibrated = replace(model, energy_anchor="calibrated graph",
                         energy_calibration=EnergyCalibration("calibrated graph", "space_thermal_balance", 3600))
    calibrated_state = calibrated.initial_state({"main": 21, "neighbor": 19}, {"main": 23, "neighbor": 22})
    energy = ventilation_budget(forecast, settings, calibrated, calibrated_state, inputs, model_qualified=True)
    assert energy.unit == "kWh" and energy.source == "calibrated graph"
    assert energy.conditional_loss * 3_600_000 == pytest.approx(
        budget.conditional_loss * max(floor.capacity_j_k for floor in model.floors)
    )
    assert budget.opening_at == at + timedelta(minutes=2)
    assert [row["offset_s"] for row in budget.joint_scenarios[0]["openings"]] == [0, 15]
    for advance_s in (60, 180):
        later = replace(forecast, at=at + timedelta(seconds=advance_s))
        revised = ventilation_budget(later, settings, model, state, inputs, model_qualified=True)
        if advance_s == 60:
            assert revised.opening_at == budget.opening_at
            assert revised.starts_at == at + timedelta(minutes=1)
            assert [row["offset_s"] for row in revised.joint_scenarios[0]["openings"]] == [0, 15]
        else:
            assert revised is None


def test_m6_runtime_uses_debounced_observed_openings_and_round_trips():
    sim = Simulation("UTC")
    state = ensure_state(sim)
    assist = state.assistance
    assist.configure({"air": {"rules": {"co2": {"minimum_s": 0}}}, "anticipation": {"window_s": 300}})
    assist.observe(sim, refresh_air=True)
    assist.event({"event_id": "co2-1", "at": sim._now, "room": "main", "kind": "co2",
                  "value": 1500, "unit": "ppm", "origin": "synthetic"})
    assist.observe(sim, refresh_air=True)
    hint = assist.report(sim)["recommendations"][0]
    event = {"event_id": "resident-1", "at": sim._now, "room": "main", "kind": "resident_response",
             "value": {"recommendation_id": hint["id"], "response": "reported_open"}, "unit": "response",
             "origin": "synthetic"}
    assist.event(event)
    assert assist.report(sim)["air"]["main"]["observed_window_mode"] == "closed"
    assert not assist.episodes
    sim.set_window(True)
    assist.observe(sim)
    sim.step(7)
    sim.set_window(False)
    assist.observe(sim)
    sim.step(40)
    assert not assist.episodes
    sim.set_window(True)
    assist.observe(sim)
    sim.step(10)
    assert assist.episodes["main"][1] == 47
    sim.step(5)
    sim.set_window(False)
    assist.observe(sim)
    sim.step(248)
    assert assist.history[-1][1][-1].openings == (Opening("main", 15, 47),)
    assert assist.report(sim)["ventilation_forecast"]["episode_count"] == 1
    assert assist.forecast_for_planner(sim) is None
    fork = deepcopy(assist)
    assert fork.history is assist.history
    assert fork.pending is not assist.pending
    data = json.loads(json.dumps(assist.export(), allow_nan=False))
    restored = PlanningAssistance.restore(data)
    assert json.loads(json.dumps(restored.export(), allow_nan=False)) == data
    assert not restored.episodes
    assert restored.report(sim)["recommendations"][0]["resident_response"] == "reported_open"
    with pytest.raises(ValueError, match="normalized synthetic"):
        restored.event(event | {"origin": "live"})


def test_m6_virtual_pump_runtime_integrates_real_flanks_between_minute_samples():
    sim = Simulation("UTC")
    assist = ensure_state(sim).assistance
    expected = 0
    for second in range(73):
        if second == 17:
            sim._actuators.stop(sim._seconds, "fixture_stop_flank")
            assist.observe(sim)
        expected += bool(sim._actuators.pump_on)
        sim.step(1)
    assert expected == 17
    pump = assist.report(sim)["energy"]["pump"]
    assert pump["unit"] == "s" and pump["origin"] == "synthetic" and pump["value"] == expected
