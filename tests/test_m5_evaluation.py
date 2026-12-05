"""Regression tests for the M5 evidence and point-in-time comparison contract."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from custom_components.thermotwin.learning_data import (
    LearningBlock,
    LearningManifest,
    LearningProfile,
    LearningSample,
    evidence_id,
)
from custom_components.thermotwin.learning_evaluation import evaluate_candidate, fit_candidate
from custom_components.thermotwin.learning_evaluation_replay import (
    assessment_windows,
    causal_states,
    thermal_predictions,
)
from custom_components.thermotwin.model_identification import ParameterPrior
from custom_components.thermotwin.model_observer import ForecastPlanStep, ModelObservation, WeatherInput
from custom_components.thermotwin.thermal_model import ThermalControls, ThermalDisturbances, default_model

_BASE = datetime(2026, 2, 1, tzinfo=UTC)
_HOUR = timedelta(hours=1)
_MODEL = default_model({
    "rooms": [{"id": "room", "temperature_sensor": "sensor.room"}],
    "circuits": [{"id": "loop", "room_id": "room", "valve_group": "valve"}],
})
_PROFILE = LearningProfile(("room",), issue_step_h=24)
_OFF = ThermalControls()
_ON = ThermalControls(True, {"loop": .65})
_INPUTS = ThermalDisturbances(outdoor_c=6, supply_c=35)


def _sample(at, temperature=21, *, controls=_OFF, **kwargs):
    return LearningSample(ModelObservation(at, air_c={"room": temperature}), controls, _INPUTS, **kwargs)


def _block(role, start=0, hours=27):
    at = _BASE + _HOUR * start
    events = tuple(_sample(at + _HOUR * index) for index in range(hours))
    return LearningBlock(role, events[0].at, events[-1].at, events)


def test_manifest_and_sample_snapshot_are_immutable():
    air = {"room": 21}
    flows = {"loop": .65}
    row = LearningSample(ModelObservation(_BASE, air_c=air), ThermalControls(True, flows), _INPUTS)
    training = LearningBlock("training", _BASE, _BASE + _HOUR, (row,))
    manifest = LearningManifest(_PROFILE, training, _block("selection", 50), _block("end", 100), _block("reference", 150))
    old_id = manifest.manifest_id
    air["room"] = 30
    flows["loop"] = 0
    assert row.observation.air_c["room"] == 21
    assert row.controls.effective_flow["loop"] == .65
    with pytest.raises(TypeError, match="immutable"):
        row.controls.effective_flow["loop"] = .1
    assert manifest.manifest_id == old_id
    assert manifest.manifest_id == evidence_id("manifest", manifest.as_dict())
    with pytest.raises(ValueError, match="disjoint"):
        replace(manifest, reference=_block("reference", 110))
    with pytest.raises(ValueError, match="chronologically"):
        replace(manifest, selection=_block("selection", 150))


def test_future_plan_and_weather_cannot_change_an_issued_prediction():
    baseline = _block("end")
    future_plan = replace(
        baseline.samples[0], plan=(ForecastPlanStep(_BASE, _ON),),
        plan_issued_at=_BASE + _HOUR, plan_received_at=_BASE + _HOUR, plan_expires_at=_BASE + 12 * _HOUR,
        weather=(WeatherInput(_BASE, _BASE + _HOUR, 30, "forecast", _BASE),),
    )
    delayed = replace(baseline, samples=(future_plan, *baseline.samples[1:]))
    issued_plan = replace(future_plan, plan_issued_at=_BASE, plan_received_at=_BASE)
    known = replace(baseline, samples=(issued_plan, *baseline.samples[1:]))

    def predict(block):
        windows, _, _ = assessment_windows(_MODEL, _PROFILE, block)
        states = causal_states(_MODEL, _PROFILE, block, windows)
        return thermal_predictions(_MODEL, states[_BASE], windows[0])

    assert delayed.block_id != baseline.block_id
    assert predict(delayed) == predict(baseline)
    assert predict(known)[6]["room"] > predict(baseline)[6]["room"] + 1


def test_late_target_does_not_update_an_earlier_forecast_state():
    baseline = _block("end")
    due = _BASE + _HOUR
    valid = baseline.samples[1]
    on_time = replace(valid, observation=ModelObservation(due, air_c={"room": 32}))
    late_at = due + timedelta(minutes=5)
    late = replace(valid, observation=ModelObservation(late_at, air_c={"room": 32}, measured_at=due,
                                                       available_at=late_at))
    blank = replace(valid, observation=ModelObservation(due))
    revised = replace(baseline, samples=(baseline.samples[0], blank, late, *baseline.samples[2:]))
    on_time_block = replace(baseline, samples=(baseline.samples[0], on_time, *baseline.samples[2:]))
    for block, expected in ((baseline, 21), (revised, 32), (on_time_block, 32)):
        windows, _, _ = assessment_windows(_MODEL, _PROFILE, block)
        states = causal_states(_MODEL, _PROFILE, block, windows)
        targets = {target.horizon_h: target.actual_c for target in windows[0].targets}
        assert targets[1] == expected
        assert states[_BASE].air_c["room"] == 21
        assert thermal_predictions(_MODEL, states[_BASE], windows[0])[1]["room"] < 21


def test_summer_cannot_reidentify_heating_and_good_evidence_is_sealed():
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100), _block("reference", 150))
    manifest = LearningManifest(_PROFILE, training, selection, end, reference)
    fit = fit_candidate(_MODEL, _PROFILE, training, selection, manifest=manifest,
                        priors={"heat": ParameterPrior(1.3, .2, 2.5, "retained_measurement", True)})
    evidence = fit.as_dict()
    assert not evidence["eligible"]
    assert evidence["multipliers"]["heat"] == 1.3
    assert evidence["parameter_groups"]["heat"]["source_status"] == "configured_fixed"
    assert evidence["parameter_groups"]["heat"]["prior"]["source"] == "retained_measurement"
    assert "training_no_heating_excitation" in evidence["reasons"]
    assert evidence_id("candidate", {k: v for k, v in evidence.items() if k != "candidate_id"}) == fit.candidate_id
    report = evaluate_candidate(fit, _MODEL, _PROFILE, end)
    assert not report["passed"]
    assert "fit_ineligible" in report["reasons"]
    assert report["independent_24h_blocks"] == 1
    assert evidence_id("evaluation", {k: v for k, v in report.items() if k != "evaluation_id"}) == report["evaluation_id"]
    assert report["metrics"]["rooms"]["room"]["24"]["candidate"]["independent_blocks"] == 1
    assert report["metrics"]["rooms"]["room"]["24"]["persistence"]["mae_k"] == 0
    replaced_end = replace(end, samples=(*end.samples[:-1], _sample(end.end, 24)))
    with pytest.raises(ValueError, match="frozen block"):
        evaluate_candidate(fit, _MODEL, _PROFILE, replaced_end)


def test_ventilation_stratum_and_coverage_are_model_independent():
    block = _block("end", hours=31)
    ventilated = replace(block.samples[1], disturbances=replace(_INPUTS, window_open={"room": True}))
    changed = replace(block, samples=(block.samples[0], ventilated, *block.samples[2:]))
    windows, _, _ = assessment_windows(_MODEL, _PROFILE, changed)
    assert {target.stratum for target in windows[0].targets if target.horizon_h > 1} == {"ventilation"}
    assert not any(target.excited for target in windows[0].targets)
    missing = replace(changed, samples=(changed.samples[0], *changed.samples[2:]))
    windows, excluded, _ = assessment_windows(_MODEL, _PROFILE, missing)
    assert excluded["insufficient_window_coverage"] >= 1
    assert excluded["target_temperature_missing"] >= 1
    assert len({target.coverage for target in windows[0].targets}) == 1


def test_overlapping_24_hour_forecasts_share_one_independent_block():
    profile = replace(_PROFILE, issue_step_h=6)
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100, hours=43), _block("reference", 150))
    manifest = LearningManifest(profile, training, selection, end, reference)
    fit = fit_candidate(_MODEL, profile, training, selection, manifest=manifest)
    report = evaluate_candidate(fit, _MODEL, profile, end)
    horizon = report["metrics"]["regular_rooms"]["room"]["24"]
    assert {values["samples"] for values in horizon.values()} == {4}
    assert {values["independent_blocks"] for values in horizon.values()} == {1}
    accepted = report["metrics"]["qualification_rooms"]["room"]["24"]
    assert {values["samples"] for values in accepted.values()} == {1}
    assert report["independent_24h_blocks"] == 1


def test_cancelled_fit_and_evaluation_do_not_publish_evidence():
    from threading import Event

    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100), _block("reference", 150))
    manifest = LearningManifest(_PROFILE, training, selection, end, reference)
    cancel = Event()
    cancel.set()
    with pytest.raises(ValueError, match="learning_job_cancelled"):
        fit_candidate(_MODEL, _PROFILE, training, selection, manifest=manifest, cancel=cancel)
    fit = fit_candidate(_MODEL, _PROFILE, training, selection, manifest=manifest)
    with pytest.raises(ValueError, match="learning_job_cancelled"):
        evaluate_candidate(fit, _MODEL, _PROFILE, end, cancel=cancel)


def test_later_revision_cannot_retract_an_already_issued_origin():
    original = _block("end")
    timestamp = _BASE + timedelta(minutes=5)
    revision = LearningSample(ModelObservation(timestamp, air_c={"room": 30}, measured_at=_BASE,
                                               available_at=timestamp), _OFF, _INPUTS)
    revised = replace(original, samples=(original.samples[0], revision, *original.samples[1:]))
    issued, exclusions, _ = assessment_windows(_MODEL, _PROFILE, revised)
    assert not exclusions
    assert len(issued[0].targets) == 4
    assert issued[0].initial_air_c == {"room": 21}
    state = causal_states(_MODEL, _PROFILE, revised, issued)[_BASE]
    assert state.air_c == {"room": 21}


def test_temperature_and_actuator_gaps_must_overlap_to_count_as_covered():
    original = _block("end")
    events = list(original.samples)
    for index in (4, 9):
        events[index] = replace(events[index], disturbances=ThermalDisturbances(supply_c=35))
    for index in (12, 14):
        events[index] = replace(events[index], observation=ModelObservation(events[index].at))
    revised = replace(original, samples=tuple(events))
    windows, exclusions, _ = assessment_windows(_MODEL, _PROFILE, revised)
    assert exclusions["insufficient_window_coverage"] >= 1
    assert 24 not in {target.horizon_h for target in windows[0].targets}


def test_candidate_equal_to_the_active_kernel_cannot_qualify_by_tying():
    profile = replace(_PROFILE, issue_step_h=6)
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100, hours=55), _block("reference", 170))
    on_off = tuple(replace(sample, controls=_OFF if index % 2 else _ON) for index, sample in enumerate(end.samples))
    end = replace(end, samples=on_off)
    manifest = LearningManifest(profile, training, selection, end, reference)
    fit = fit_candidate(_MODEL, profile, training, selection, manifest=manifest)
    report = evaluate_candidate(fit, fit.model, profile, end)
    assert report["active_improvement_k"] == 0
    assert "no_material_active_improvement" in report["reasons"]
    assert report["metrics"]["supplemental_horizons"]["0.5"]["status"] == "unknown_no_punctual_targets"
    assert report["metrics"]["supplemental_horizons"]["12"]["status"] == "available"
    assert "p90_absolute_error_k" in report["metrics"]["rooms"]["room"]["24"]["candidate"]


def test_supplementary_half_hour_is_available_when_punctual_target_is_recorded():
    original = _block("end")
    moment = _BASE + timedelta(minutes=30)
    observed = replace(_sample(moment), observation=ModelObservation(moment, air_c={"room": 21},
                      floor_c={"room": 23}))
    initial = replace(original.samples[0], observation=ModelObservation(_BASE, air_c={"room": 21},
                      floor_c={"room": 23}))
    block = replace(original, samples=(initial, observed, *original.samples[1:]))
    windows, _, _ = assessment_windows(_MODEL, _PROFILE, block, (.5, 1, 3, 6, 12, 24))
    half_hour = next(target for target in windows[0].targets if target.horizon_h == .5)
    assert half_hour.regime == "afterheat"
    assert half_hour.coverage == 1


def test_regression_in_one_critical_room_cannot_be_hidden_by_the_other(monkeypatch):
    from custom_components.thermotwin import learning_evaluation

    model = default_model({"rooms": [{"id": "room", "temperature_sensor": "sensor.room"},
                                     {"id": "neighbor", "temperature_sensor": "sensor.neighbor"}], "circuits": []})
    profile = replace(_PROFILE, critical_zones=("room", "neighbor"), issue_step_h=6,
                      minimum_calendar_days=2, minimum_usable_days=1)
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100, hours=55), _block("reference", 170))
    end = replace(end, samples=tuple(
        replace(row, observation=ModelObservation(row.at, air_c={"room": 21, "neighbor": 21}))
        for row in end.samples
    ))
    manifest = LearningManifest(profile, training, selection, end, reference)
    fit = fit_candidate(model, profile, training, selection, manifest=manifest)

    def comparison(_candidate, _active, _baseline, _profile, _block, windows, *, cancel=None):
        rows = []
        for window in windows:
            for target in window.targets:
                target = replace(target, excited=True)
                poor_room = target.room == "neighbor"
                rows.append((window.at, target, {"candidate": .2 if poor_room else .01,
                                                 "active": .1 if poor_room else .8,
                                                 "persistence": .6, "inertial": .7}))
        return rows, []

    monkeypatch.setattr(learning_evaluation, "comparable_predictions", comparison)
    report = evaluate_candidate(fit, model, profile, end)
    assert report["relative_baseline_improvement"] > .8
    assert report["active_improvement_k"] > .3
    assert not report["passed"]
    assert {reason for reason in report["reasons"] if reason.startswith("active_regression")} == {
        f"active_regression:neighbor:{horizon}" for horizon in (1, 3, 6, 24)
    }


def test_heating_that_begins_at_the_target_does_not_excite_an_earlier_forecast():
    block = _block("end")
    right_edge = replace(block.samples[1], controls=_ON)
    revised = replace(block, samples=(block.samples[0], right_edge, *block.samples[2:]))
    windows, _, _ = assessment_windows(_MODEL, _PROFILE, revised)
    one_hour = next(target for target in windows[0].targets if target.horizon_h == 1)
    three_hours = next(target for target in windows[0].targets if target.horizon_h == 3)
    assert not one_hour.heating
    assert not one_hour.excited
    assert one_hour.cooling
    assert three_hours.heating and three_hours.cooling


def test_simpler_fit_requires_equivalence_and_passes_only_with_other_quality_gates(monkeypatch):
    from custom_components.thermotwin import learning_evaluation

    profile = replace(_PROFILE, issue_step_h=6, minimum_calendar_days=2, minimum_usable_days=1)
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100, hours=55), _block("reference", 170))
    end = replace(end, samples=tuple(replace(sample, controls=_OFF if index % 2 else _ON)
                                    for index, sample in enumerate(end.samples)))
    manifest = LearningManifest(profile, training, selection, end, reference)
    fit = fit_candidate(_MODEL, profile, training, selection, manifest=manifest)
    # Isolate the assessment gate from fitting, with a sealed eligible evidence fixture.
    evidence = {k: v for k, v in fit.as_dict().items() if k != "candidate_id"}
    evidence.update(eligible=True, reasons=[], learned_parameter_count=1, learned_parameter_groups=["heat"])
    fit = learning_evaluation.CandidateFit(fit.model, learning_evaluation._fit_evidence(evidence))
    offset = .009

    def comparison(_candidate, _active, _baseline, _profile, _block, windows, *, cancel=None):
        return [(window.at, target, {"candidate": .2 + offset, "active": .2, "persistence": .6, "inertial": .7})
                for window in windows for target in window.targets], []

    monkeypatch.setattr(learning_evaluation, "comparable_predictions", comparison)
    result = evaluate_candidate(fit, _MODEL, profile, end, active_complexity=2)
    assert result["passed"], result["reasons"]
    assert result["active_comparison"]["decision"] == "equivalent_with_fewer_learned_parameters"
    for count in (None, 1, 0):
        result = evaluate_candidate(fit, _MODEL, profile, end, active_complexity=count)
        assert not result["passed"]
        assert "no_material_active_improvement" in result["reasons"]

    offset = .011
    result = evaluate_candidate(fit, _MODEL, profile, end, active_complexity=2)
    assert not result["passed"]
    assert result["reasons"] == ["no_material_active_improvement"]

    offset = -.011
    result = evaluate_candidate(fit, _MODEL, profile, end, active_complexity=1)
    assert result["passed"], result["reasons"]
    assert result["active_comparison"]["decision"] == "material_improvement"


def test_retained_last_approved_factor_still_counts_as_site_learned():
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50), _block("end", 100), _block("reference", 150))
    manifest = LearningManifest(_PROFILE, training, selection, end, reference)
    priors = {"heat": ParameterPrior(1.3, .2, 2.5, "last_approved"),
              "loss": ParameterPrior(1, .2, 2.5, "user_fixed", True)}
    fit = fit_candidate(_MODEL, _PROFILE, training, selection, manifest=manifest, priors=priors,
                        previously_learned_parameters=("heat",))
    evidence = fit.as_dict()
    assert evidence["parameter_groups"]["heat"]["source_status"] == "frozen_prior"
    assert evidence["multipliers"]["heat"] == 1.3
    assert evidence["learned_parameter_count"] == 1
    assert evidence["learned_parameter_groups"] == ["heat"]
    uncertain = fit_candidate(_MODEL, _PROFILE, training, selection, manifest=manifest, priors=priors)
    assert uncertain.as_dict()["learned_parameter_count"] is None
    assert uncertain.as_dict()["learned_parameter_groups"] is None


def test_selection_reduces_one_excited_learned_factor_and_freezes_the_result(monkeypatch):
    from custom_components.thermotwin import learning_evaluation

    profile = replace(_PROFILE, issue_step_h=6)
    training = _block("training", hours=31)
    selection, end, reference = (_block("selection", 50, hours=73), _block("end", 150), _block("reference", 200))
    selection = replace(selection, samples=tuple(replace(sample, controls=_OFF if index % 2 else _ON)
                                                 for index, sample in enumerate(selection.samples)))
    manifest = LearningManifest(profile, training, selection, end, reference)
    values = {"heat": .99, "loss": 1.2}
    groups = {key: {"class": "identifiable", "source_status": "training_fitted",
                    "candidate": value, "prior": ParameterPrior(1, .2, 2.5, "last_approved").as_dict()}
              for key, value in values.items()}
    monkeypatch.setattr(learning_evaluation, "fit_parameters",
                        lambda *args, **kwargs: (values, groups, {"tau_h": 36, "gain": 1}, {}, [], [], {}))
    checked = []

    def compare(candidate, _active, _baseline, _profile, block, windows, *, cancel=None):
        checked.append((block.role, candidate.heat_multiplier, candidate.loss_multiplier))
        error = .201 if candidate.heat_multiplier == 1 else .27 if candidate.loss_multiplier == 1 else .2
        return [(window.at, target, {"candidate": error, "active": error, "persistence": .6, "inertial": .7})
                for window in windows for target in window.targets], []

    monkeypatch.setattr(learning_evaluation, "comparable_predictions", compare)
    fit = fit_candidate(_MODEL, profile, training, selection, manifest=manifest,
                        previously_learned_parameters=("heat", "loss"))
    result = fit.as_dict()
    assert result["eligible"]
    assert result["multipliers"] == {"heat": 1, "loss": 1.2}
    assert result["learned_parameter_groups"] == ["loss"]
    assert result["parameter_groups"]["heat"]["source_status"] == "structural_base_after_selection"
    assert result["selection_simplification"]["selected_group"] == "heat"
    assert [attempt["accepted"] for attempt in result["selection_simplification"]["attempts"]] == [True, False]
    assert [row[0] for row in checked] == ["selection", "selection", "selection"]
    assert result["calibration_k"]["room"]["24"] == .201
