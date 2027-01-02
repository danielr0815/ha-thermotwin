"""Hydraulic evidence and independent conservation checks."""
from copy import deepcopy
import json
from math import exp, pi

import pytest

from custom_components.thermotwin.room_hydraulics import DistributedPipe, calibrate, survey, volume_l
from custom_components.thermotwin.thermal_water import PipeSensor


def observations(n=3, **kwargs):
    return [dict(trial="one", ts=i, solo=True, stable_s=600, knx_vl_age_s=120, knx_rl_age_s=0,
                 power_w=1163., knx_vl_fbh_c=35, knx_rl_c=25, primary_lph=50,
                 supply_c=45, return_c=25) | kwargs for i in range(n)]


def test_indirect_balance_equal_trial_weight_and_scenarios():
    points = observations(7) + [point | {"ts": i + 10} for i, point in enumerate(
        observations(trial="two", power_w=2 * 1163., primary_lph=None))]
    original = deepcopy(points)
    report = calibrate(points, route_m=50, inner_mm=12)
    assert report["n"] == 10 and report["status"] == "indirect" and not report["identified"]
    assert report["flow_lph"] == pytest.approx(150)
    assert report["low_lph"] == pytest.approx((1163 - 50) / (1.163 * 11))
    assert report["high_lph"] == pytest.approx((2326 + 50) / (1.163 * 9))
    assert report["trials"][0]["balance_lph"] == 100
    assert report["trials"][1]["balance_lph"] is None
    assert report["transport_minutes"] == pytest.approx(60 * pi * .006**2 * 50 * 1000 / 150)
    assert points == original and calibrate(reversed(points))["flow_lph"] == report["flow_lph"]
    json.dumps(report, allow_nan=False)


@pytest.mark.parametrize("change", [
    {"knx_vl_age_s": 120.01}, {"knx_rl_age_s": -1}, {"knx_rl_c": 34}, {"knx_vl_fbh_c": 70},
    {"stable_s": 599.9}, {"power_w": None}, {"power_w": float("inf")}, {"power_w": True},
    {"solo": 1}, {"solo": False}, {"return_c": float("nan")}, {"supply_c": 20}, {"primary_lph": 0},
])
def test_bad_points_are_not_flow_evidence(change):
    report = calibrate(observations(**change))
    assert report["n"] == 0 and report["status"] == "insufficient" and report["flow_lph"] is None


def test_repeated_timestamp_stage_mismatch_and_unconfirmed_trial():
    for invalid in ({"trial": ""}, {"ts": False}, {"ts": 123}, {"pressure_stage": 2}, {"pressure_stage": True}):
        with pytest.raises(ValueError):
            calibrate(observations(**invalid))
    with pytest.raises(ValueError):
        calibrate([], pressure_stage=True)
    with pytest.raises(ValueError):
        calibrate([None])
    for stage in (2, 3):
        assert calibrate(observations(), pressure_stage=stage)["status"] == "uncalibrated_stage"
    assert calibrate(observations(2))["flow_lph"] is None
    for changes in ({"primary_lph": 101}, {"supply_c": 31}, {"return_c": 29}):
        result = calibrate(observations(**changes))
        assert result["status"] == "contradiction" and result["flow_lph"] is None
    result = calibrate(observations())
    assert result["transport_minutes"] is None and "single_trial" in result["limitations"]


def test_survey_preserves_original_and_never_uses_another_stage():
    path = dict(length_m=50, shared=True, flow_by_stage_lph={"1": 80, "2": None}, flow_lph=80)
    profile = dict(circuits={"a": path}, pressure_stage=2)
    original = deepcopy(profile)
    result = survey(profile)["circuits"]["a"]
    assert result["status"] == "uncalibrated_stage" and result["flow_lph"] is None
    assert "shared_valve" in result["limitations"] and profile == original
    profile.update(physics={"inner_mm": 12}, pressure_stage=1)
    result = survey(profile)["circuits"]["a"]
    assert result["flow_lph"] == 80 and result["transport_minutes"] > 0
    assert "unspecified_stage" in survey({"circuits": {"a": path}})["circuits"]["a"]["limitations"]


def pipe(**kwargs):
    return DistributedPipe(**(dict(route_m=80, inner_mm=12, pipe_w_mk=0, initial_c=20,
                                   sensor=PipeSensor(), initial_reading_c=20) | kwargs))


def test_distributed_delay_and_heat_balance_at_variable_flow():
    model = pipe(pipe_w_mk=2)
    for seconds, flow in [(5, 120), (300, 120), (300, 80), (900, 0)]:
        result = model.step(seconds=seconds, flow_lph=flow, supply_c=40, boundary_c=18, ambient_c=22)
        assert result["input_wh"] == pytest.approx(result["stored_wh"] + result["transferred_wh"], abs=1e-8)
        if seconds == 5:
            assert model.water[0] > 22 and result["return_c"] < 20.01
        if not flow:
            assert result["input_wh"] == 0 and result["stored_wh"] < 0
    assert volume_l(80, 12) == pytest.approx(4 * volume_l(80, 6))


def test_clamp_offset_coupling_and_lag_are_not_water_temperatures():
    sensor = PipeSensor(response_s=30, ambient_fraction=.25, offset_k=-1)
    model = pipe(sensor=sensor, initial_c=40)
    result = model.step(seconds=30, flow_lph=0, supply_c=10, boundary_c=40, ambient_c=20)
    assert result["return_c"] == pytest.approx(40)
    assert result["reading_c"] == pytest.approx(34 + (20 - 34) * exp(-1))
    for invalid in ({"inner_mm": 0}, {"cells": 1}, {"pipe_w_mk": -1}):
        with pytest.raises(ValueError):
            pipe(**invalid)
    with pytest.raises(ValueError):
        model.step(seconds=30, flow_lph=-1, supply_c=10, boundary_c=40, ambient_c=20)


def _start():
    steps = [(40, 10, 20 + .1 * i, 0) for i in range(90)]
    return ((23, 100), dict(value=20, offset_s=300), 120, steps)


def test_transport_search_keeps_later_measurements_out_of_selection():
    from custom_components.thermotwin.room_hydraulics import search_transport

    series = _start()
    balance = dict(pressure_stage=1, status="configured", flow_lph=90)
    result = search_transport(series, route_m=50, balance=balance)
    assert result["variants"] == 48 and result["status"] == "tested" and not result["identified"]
    assert result["best"]["q"] == 90 and result["near_n"] > 0
    assert "profiles" not in result and "curve" not in result
    series[-1][50:] = [(40, 10, 50, 0)] * 40
    changed = search_transport(series, route_m=50, balance=balance)
    assert result["best"]["mae_25_45"] < changed["best"]["mae_25_45"]
    assert result["best"] | {"mae_25_45": changed["best"]["mae_25_45"]} == changed["best"]
    json.dumps(result, allow_nan=False)


def test_transport_detailed_search_is_bounded_and_rejects_missing_evidence():
    from custom_components.thermotwin.room_hydraulics import search_transport

    balance = calibrate(observations())
    with pytest.raises(InterruptedError):
        search_transport(_start(), route_m=50, balance=balance, cancelled=lambda: True)
    assert search_transport(_start(), route_m=50, balance=balance | {"pressure_stage": 2})["best"] is None
    series = _start()
    for change in [(40, 301, 25, 0), (40, 20, float("nan"), 0), (40, 20, None, 0)]:
        series[-1][50:] = [change] * 40
        assert search_transport(series, route_m=50, balance=balance)["status"] == "insufficient"
    series = _start()
    series[-1].pop()
    assert search_transport(series, route_m=50, balance=balance)["status"] == "insufficient"
    series = _start()
    series[-1][0] = (None, None, 23, 0)
    series[-1][10] = (40, 180, None, 0)
    report = search_transport(series, route_m=50, balance=balance | {"low_lph": 100., "high_lph": 100.},
                              detailed=True)
    assert report["status"] == "tested" and len(report["curve"]) == 90
    assert report["best"]["n_fit"] == 49 and "stale_initial_or_supply" in report["limitations"]
    assert report["variants"] == len(report["profiles"]) == 160
    assert min(p["mae_0_25"] for p in report["profiles"]) == report["best"]["mae_0_25"]
