"""Passive assessment of the physical model and its evidence boundaries."""

from dataclasses import replace
from datetime import timedelta

import pytest

from custom_components.thermotwin.anticipation import AnticipationSettings, learn_ventilation
from custom_components.thermotwin.learning_evaluation_fit import fit_parameters
from custom_components.thermotwin.model_identification import screen_thermal_scenarios, thermal_operating_range
from custom_components.thermotwin.planning_state import ensure_state
from custom_components.thermotwin.room_thermal import slab_balance, storage_features
from custom_components.thermotwin.simulation import Simulation
from custom_components.thermotwin.thermal_model import ThermalControls
from tests.test_m5_evaluation import _MODEL, _PROFILE, _block
from tests.test_m6_anticipation import ORIGIN, _bins


def test_slab_energy_and_mass_proxy_do_not_create_heat():
    cold = dict(own=0, cross=0, indoor=20, duty=0, opened=0)
    pulse = dict(cold, own=1, duty=1)
    first = slab_balance([pulse], "own")
    after = slab_balance([cold, pulse], "own")
    assert first["input_wh_m2"] == 50
    assert first["pipe_wh_m2"] == pytest.approx(25 / 0.6931471805599453)
    assert after["output_w_m2"] > first["output_w_m2"] > 0
    assert slab_balance([None, pulse], "own") == after
    assert slab_balance([cold] * 12 + [pulse], "own")["output_w_m2"] == 0
    for age in range(12):
        state = slab_balance([cold] * age + [pulse], "own")
        assert min(state.values()) >= 0
        assert state["pipe_wh_m2"] + state["slab_wh_m2"] + state["released_wh_m2"] == pytest.approx(50)
    assert storage_features([pulse])["heating_tail"] == 0
    memory = storage_features([cold, dict(cold, indoor=15, opened=1), dict(pulse, indoor=21)])
    assert memory["slab_own"] == memory["heating_tail"] > 0
    assert memory["mass_gap"] == 1 and memory["slab_cross"] == 0


def test_multistart_is_reproducible_bounded_regularized_and_freezes_unexcited_heat():
    training = _block("training", hours=75)
    training = replace(training, samples=tuple(
        replace(row, disturbances=replace(row.disturbances, outdoor_c=(i // 12) % 3 * 5))
        for i, row in enumerate(training.samples)
    ))
    profile = replace(_PROFILE, issue_step_h=6)
    result = fit_parameters(_MODEL, profile, training, None)
    assert result == fit_parameters(_MODEL, profile, training, None)
    values, groups, _, _, trials, _, _ = result
    assert len({trial["start"]["loss"] for trial in trials}) == 3
    assert all(.2 <= trial["result"]["loss"] <= 2.5 for trial in trials)
    assert values["heat"] == 1 and groups["heat"]["source_status"] == "frozen_prior"
    assert values["loss"] < 1 and groups["loss"]["source_status"] == "training_fitted"
    strong = fit_parameters(_MODEL, replace(profile, prior_regularization=500), training, None)
    assert abs(strong[0]["loss"] - 1) < abs(values["loss"] - 1)


def test_passive_scenarios_exclude_unseen_patterns_and_weather():
    row = _block("training").samples[0]
    on = ThermalControls(True, {"loop": .5})
    ranges = thermal_operating_range([row, replace(row, controls=on)])
    weather = row.disturbances
    report = screen_thermal_scenarios(ranges, [
        (on, weather), (on, replace(weather, outdoor_c=weather.outdoor_c - 1)),
        (ThermalControls(True, {"other": .5}), weather), (on, replace(weather, supply_c=None)),
    ])
    assert not report["qualified_plan"] and report["comparable_indices"] == [0]
    checks = report["assessments"]
    assert [entry["issues"] for entry in checks] == [[], ["outdoor_c"], ["unseen_group_combination"], ["supply_c"]]
    assert all(item["parameter_uncertainty_multiplier"] > checks[0]["parameter_uncertainty_multiplier"]
               for item in checks[1:])

    with pytest.raises(TypeError):
        replace(weather, natural_circulation={"loop": .5})
    pair = ThermalControls(True, {"loop": .2, "second": .3})
    envelope = thermal_operating_range([row, replace(row, controls=on), replace(row, controls=pair)])
    comparison = screen_thermal_scenarios(envelope, [
        (ThermalControls(True, {"loop": .2}), weather), (ThermalControls(True, {"loop": .3, "second": .2}), weather),
        (pair, weather), (row.controls, weather),
    ])
    assert comparison["comparable_indices"] == [2, 3]
    assert "pattern_total" in comparison["assessments"][0]["issues"]
    assert comparison["assessments"][1]["issues"] == ["flow_share:loop", "flow_share:second"]


def test_likely_ventilation_does_not_create_window_or_setback(monkeypatch):
    sim = Simulation("UTC")
    assist = ensure_state(sim).assistance
    assist.configure({"air": {"rules": {"co2": {"minimum_s": 0}}}})
    forecast = learn_ventilation(_bins(), ORIGIN + timedelta(days=35), {"co2_ppm": 1900},
                                 AnticipationSettings(window_s=3600, active_enabled=True))
    assert forecast.active and forecast.probability > .6
    monkeypatch.setattr(assist, "_get_forecast", lambda sim: replace(forecast, at=sim._now))
    original = sim._targets()
    assist.event({"event_id": "high", "at": sim._now, "room": "main", "kind": "co2",
                  "value": 1900, "unit": "ppm", "origin": "synthetic"})
    assist.observe(sim, refresh_air=True)
    report = assist.report(sim)
    assert report["ventilation_forecast"]["probability"] == forecast.probability
    assert report["air"]["main"]["observed_window_mode"] == "closed"
    assert not report["recommendations"][0].get("resident_response")
    assert not assist.episodes and sim._targets() == original
    assert assist.forecast_for_planner(sim) is None
