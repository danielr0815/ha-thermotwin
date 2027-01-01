"""Independent discrete room balance and temporal contracts for passive fitting."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from math import exp, sin
from random import Random

import pytest

from custom_components.thermotwin import room_forecast, room_physics_fit as physics, room_thermal


def _history(days=20):
    raw = dict(schema_version=2, pump="number.pump", outdoor="sensor.outdoor",
               circuits={"p": dict(length_m=50, flow_lph=80, valve="number.valve")},
               zones={"lab": dict(name="Lab", indoor="sensor.air", windows=["binary_sensor.window"],
                                  area_m2=25, height_m=2.4, paths={"p": dict(own=True, meters=50)},
                                  models={"1": {"intercept": 0.1}, "3": {"intercept": 0}})})
    profile = room_forecast.validate_profile(raw)
    zone = profile["zones"]["lab"]
    first = datetime(2026, 1, 1, tzinfo=UTC)
    random = Random(213)
    indoor, outdoor, release = 20., 5., 0.
    hours = []
    previous = 0.
    for i in range(24 * days):
        duty = float(random.random() < 0.32)
        settled = bool(previous and duty)
        spread = 10 if settled else 12
        watts = 1.163 * 80 * duty * spread
        # Infinite-memory reservoir, independent of the fit's truncated kernel.
        release += (watts / 25 - release) * (1 - exp(-1 / 2))
        indoor += (outdoor - indoor) * (1 - exp(-1 / 80)) + release / 100 + 0.04
        outdoor = 5 + 6 * sin(i / 35)
        frame = room_thermal.frame(zone, {"p": (watts, settled, duty)}, indoor=indoor,
                                   outdoor=outdoor, neighbor=None, hall=None, opened=0, end_open=0)
        hours.append(dict(start=(first + timedelta(hours=i)).isoformat(), duties={"p": duty}, zones={"lab": frame}))
        previous = duty
    return profile, hours


def _fit(profile, hours, **kwargs):
    result = physics.fit(profile, hours, **kwargs)
    json.dumps(result, allow_nan=False)
    return result["zones"]["lab"]


def test_identifies_effective_rc_and_delayed_heat_and_pairs_errors():
    profile, hours = _history()
    before = deepcopy((profile, hours))
    report = _fit(profile, hours)
    assert before == (profile, hours)
    assert report["status"] == "tested" and not report["reasons"]
    assert report["stable_return_hours"] > 0
    assert report["split"]["test_start"] == "2026-01-17T00:00:00Z"
    assert report["train"] == 12 * 24 - 12
    params = report["params"]
    assert params["cooling_tau_h"] == pytest.approx(80, rel=0.02)
    assert params["delay_tau_h"] == 2 and report["evidence"]["delay_identified"]
    assert params["heating_gain_k_per_wh_m2"] == pytest.approx(0.01, rel=0.02)
    assert params["effective_capacity_wh_m2_k"] == pytest.approx(100, rel=0.02)
    assert params["effective_conductance_w_m2_k"] == pytest.approx(1.25, rel=0.02)
    assert params["full_gain_k_per_h"] == pytest.approx(1.163 * 80 * 12 / 25 / 100, rel=0.02)
    assert list(report["metrics"]) == ["1", "3", "6", "12", "24"]
    for h, row in report["metrics"].items():
        assert row["test"] == 4 * 24 + 1 - int(h)
        assert row["test"] == row["heating"]["test"] + row["inactive"]["test"]
        assert row["mae_k"] < row["persistence_mae_k"]
        if h != "1":
            assert row["previous_mae_k"] is None
    for active, label in ((True, "heating"), (False, "inactive")):
        errors = [hours[i-1]["zones"]["lab"]["indoor"] + 0.1 - hours[i]["zones"]["lab"]["indoor"]
                  for i in range(16 * 24, 20 * 24) if bool(hours[i]["duties"]["p"]) == active]
        score = report["metrics"]["1"][label]
        assert score["test"] == len(errors) > 0
        assert score["previous_mae_k"] == pytest.approx(sum(map(abs, errors)) / len(errors))
        assert score["previous_bias_k"] == pytest.approx(sum(errors) / len(errors))


def test_future_temperatures_never_enter_a_scenario_and_test_does_not_change_fit():
    profile, hours = _history()
    baseline = _fit(profile, hours)
    # The final frame is only a target. Its weather and observed return heat
    # must not enter even the forecast made just one hour earlier.
    hours[-1]["zones"]["lab"].update(outdoor=77., own=4., stable=4.)
    assert _fit(profile, hours) == baseline
    hours[-1]["duties"]["p"] = 1 - hours[-1]["duties"]["p"]
    alternate = _fit(profile, hours)
    for h, row in alternate["metrics"].items():
        # Observed commands label retrospective subsets but cannot change forecasts.
        assert row["mae_k"] == baseline["metrics"][h]["mae_k"]
    for i, hour in enumerate(hours[16*24:]):
        hour["zones"]["lab"]["indoor"] += (-1)**i * 3
    changed = _fit(profile, hours)
    assert changed["params"] == baseline["params"] and changed["evidence"] == baseline["evidence"]
    assert changed["metrics"]["3"]["mae_k"] > baseline["metrics"]["3"]["mae_k"]
    limited = _fit(profile, hours, test_after="2026-01-19T13:00:00Z")
    assert limited["split"]["test_start"] == "2026-01-20T00:00:00Z"
    assert limited["status"] == "insufficient" and "test_24h" in limited["reasons"]


def test_unknown_active_shared_valve_is_not_an_off_command_or_nominal_heat():
    profile, hours = _history()
    zone = profile["zones"]["lab"]
    for key, flow in (("x", 25), ("y", None)):
        profile["circuits"][key] = dict(valve="number.shared", flow_lph=flow, shared=True)
        zone["paths"][key] = dict(fraction=1, own=True)
    for hour in hours:
        hour["duties"].update(x=0., y=0.)
    assert physics.load_w_m2(profile, zone, dict(p=0., x=1., y=1.)) is None
    assert physics.load_w_m2(profile, zone, dict(p=1., x=0., y=0.)) == pytest.approx(1.163 * 80 * 12 / 25)
    assert physics.load_w_m2(profile, zone, dict(p=0., x=0., y=1.)) is None
    assert physics.load_w_m2(profile, zone, dict(p=1.)) is None
    report = _fit(profile, hours)
    assert report["params"]["supported_paths"] == ["p"]
    hours[-48]["duties"].update(x=1., y=1.)
    blocked = _fit(profile, hours)
    assert blocked["metrics"]["1"]["test"] == report["metrics"]["1"]["test"] - 13
    del hours[-48]
    assert _fit(profile, hours)["metrics"] == blocked["metrics"]
    profile["circuits"]["p"]["flow_lph"] = None
    assert "missing_hydraulics" in _fit(profile, hours)["reasons"]
    assert physics.load_w_m2(profile, dict(zone, area_m2=None), {}) is None


def test_scenario_conserves_delayed_pulse_and_rejects_bad_inputs():
    params = dict(cooling_tau_h=70, delay_tau_h=4, heating_gain_k_per_wh_m2=0.01, background_k_per_h=0.)
    pulse = physics.predict(params, 20, 20, [50.] + [0.] * 24)
    assert pulse[0] < pulse[6] < pulse[12] and pulse[12] > pulse[-1]
    assert physics.predict(params, pulse[0], 20, [0.] * 24, past_w_m2=[50.]) == pytest.approx(pulse[1:])
    assert physics.predict(params, 20, 5, [0.] * 24)[-1] == pytest.approx(5 + 15 * exp(-24 / 70))
    with pytest.raises(ValueError):
        physics.predict(params, 20, 5, [float("nan")])
    with pytest.raises(ValueError):
        physics.predict(dict(params, cooling_tau_h=0), 20, 5, [10.])


def test_empty_unexcited_flat_or_incomplete_histories_and_cancellation():
    profile, hours = _history()
    empty = _fit(profile, [])
    assert empty["params"] is None and empty["metrics"]["1"]["mae_k"] is None
    assert "insufficient_training" in empty["reasons"]
    with pytest.raises(InterruptedError):
        _fit(profile, hours, cancelled=lambda: True)
    with pytest.raises(ValueError):
        _fit(profile, [hours[0], hours[0]])
    for hour in hours:
        frame = hour["zones"]["lab"]
        frame["outdoor"] = frame["indoor"] - 10
    assert "insufficient_independent_variation" in _fit(profile, hours)["reasons"]
    for hour in hours:
        hour["zones"]["lab"]["indoor"] = 20.
        hour["duties"]["p"] = 0.
    fixed = _fit(profile, hours)
    assert "few_heating_days" in fixed["reasons"] and "no_temperature_variation" in fixed["reasons"]
    for hour in hours:
        hour["duties"]["p"] = 1.
    assert "insufficient_idle_hours" in _fit(profile, hours)["reasons"]


def test_incumbent_is_scored_on_the_same_scenarios_for_every_metric_and_horizon():
    profile, hours = _history()
    params = _fit(profile, hours)["params"]
    result = _fit(profile, hours, incumbent={"lab": params})
    for score in result["metrics"].values():
        for group in (score, score["heating"], score["inactive"]):
            for name in ("mae_k", "bias_k", "p90_k"):
                assert group["previous_" + name] == group[name]


def test_open_windows_exclude_both_transitions_and_gaps_can_exhaust_selection():
    profile, hours = _history()
    hours[42]["zones"]["lab"].update(opened=0.1, end_open=1.)
    assert _fit(profile, hours)["train"] == 12 * 24 - 14
    for i in range(12 * 24, 16 * 24, 6):
        hours[i]["zones"]["lab"] = None
    limited = _fit(profile, hours)
    assert limited["params"] is None and "insufficient_selection" in limited["reasons"]


def test_prior_cannot_invent_heat_response_or_hide_reversed_cooling():
    profile, hours = _history()
    indoor = 20.
    for hour in hours:
        frame = hour["zones"]["lab"]
        frame["indoor"] = indoor
        indoor += 0.02 * (frame["outdoor"] - indoor) + 0.08
    no_heat = _fit(profile, hours)
    assert no_heat["params"] is None and "uncertain_heat_response" in no_heat["reasons"]
    for hour in hours:
        frame = hour["zones"]["lab"]
        frame["outdoor"] = 2 * frame["indoor"] - frame["outdoor"]
    reversed_loss = _fit(profile, hours)
    assert reversed_loss["params"] is None and "outside_physical_bounds" in reversed_loss["reasons"]
