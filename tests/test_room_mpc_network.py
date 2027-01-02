"""Experimental, local stop search against unaltered SHADOW pulse sequences."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from custom_components.thermotwin import room_mpc_network as net, room_physics_opt as opt
from custom_components.thermotwin.observe_live import LiveObserver
from test_room_mpc import inputs
from test_room_physics_opt import _params


def fixture():
    args = inputs()
    args["groups"]["a"]["estimated_spread"] = True
    profile = dict(circuits={"a": dict(valve="a", flow_lph=100)},
                   zones={"a": dict(area_m2=10, paths={"a": dict(fraction=1)})})
    trial = dict(params=_params(), status="outside")
    survey = dict(hydraulics=dict(circuits={}), zones={"a": dict(trial=trial)})
    plan = dict(status="ok", minute_verified=True, pulses=[dict(start=0, end=45, group="a")])
    return profile, args, plan, survey


def test_response_conserves_fractional_stroke_and_cancels_history():
    p = _params()
    delta = net.response([(.25, 1.75, 0., 80.)], p)
    a = b = (19., 25., 21.)
    frame = dict(outdoor=-5., hall=20., neighbor=20., power=dict(pv=300))
    for t, watts in enumerate([15., 45.] + [0.]*180, 1):
        a = opt.step(a, watts, frame, p, minutes=1)
        b = opt.step(b, 0., frame, p, minutes=1)
        assert delta[t] == pytest.approx(a[0]-b[0], abs=1e-10)
    assert max(delta) > delta[2] > 0
    with pytest.raises(ValueError):
        opt.step(a, 1., frame, p, minutes=0)


def test_stop_search_changes_only_comparison_and_respects_block():
    data = fixture()
    before = deepcopy(data)
    row = net.compare(*data, float)["a"]
    assert row["experimental"] and row["validation"] == "outside"
    assert row["checked"] == 9 and row["end"] != row["reference_end"]
    assert row["peak_c"] > row["off_c"] > 19 and row["peak_at"] <= row["through"]
    assert data == before
    assert not net.compare(*data, float, budget_s=0)
    data[1]["limits"]["max_flow_lph"] = 120
    data[3]["hydraulics"]["circuits"]["a"] = dict(trial_lph=150)
    assert not net.compare(*data, float)
    data[3]["hydraulics"]["circuits"].clear()
    data[1]["zones"]["a"]["blocked"] = True
    assert not net.compare(*data, float)


def test_calibrated_densities_keep_shared_valve_paths_and_missing_evidence():
    profile, args, plan, survey = fixture()
    profile["circuits"]["b"] = dict(valve="a", flow_lph=60.)
    profile["zones"]["a"]["paths"]["b"] = dict(fraction=.2)
    groups = net._groups(profile, args, "a", {"a": dict(trial_lph=110.)})
    assert groups["a"]["gains"]["a"] == pytest.approx(1.163 * 122 * 12 / 10)
    profile["circuits"]["b"]["flow_lph"] = None
    assert not net.compare(profile, args, plan, survey, float)
    del profile["zones"]["a"]["paths"]["b"]
    assert not net.compare(profile, args, plan, survey, float)


def test_survey_never_reaches_pilot_or_different_profile():
    profile = dict(zones={"a": dict(shadow={})}, schema_version=2, shadow_joint=dict(stability={}))
    observer = SimpleNamespace(pilot_mode=True, hass=SimpleNamespace(config_entries=None),
                               _mpc=None, _night_caps={}, installation=SimpleNamespace(
        _active=profile, physics=SimpleNamespace(view=lambda: dict(result={"id": 1}))))
    assert not LiveObserver._mpc_options(observer, profile)
    observer.pilot_mode = False
    assert LiveObserver._mpc_options(observer, profile)["mpc_context"]["survey"] == {"id": 1}
    assert LiveObserver._mpc_options(observer, profile | dict(pump="other"))["mpc_context"]["survey"] is None


def test_unmeasured_parallel_branch_is_never_counted_as_a_single_pipe():
    profile, args, plan, survey = fixture()
    args["groups"]["b"] = args["groups"]["a"] | dict(flow_lph=None)
    profile["circuits"]["b"] = dict(valve="b", flow_lph=None)
    profile["zones"]["a"]["paths"]["b"] = dict(fraction=1)
    plan["pulses"].append(dict(start=120, end=165, group="b"))
    assert net.compare(profile, args, plan, survey, float)["a"]["hybrid"]
    plan["pulses"].pop(0)
    assert not net.compare(profile, args, plan, survey, float)


def test_primary_input_is_separate_from_hydraulic_fitting():
    from custom_components.thermotwin import room_calibration as cal
    from test_room_calibration import _change, _profile
    from test_room_hydraulics_supply import run

    profile = _profile()
    points = [p | dict(knx_vl_age_s=1, knx_rl_age_s=2, knx_vl_fbh_c=38, knx_rl_c=26)
              for i in range(1, 5) for p in run(i)]
    data = _change(cal.empty(), profile, "balance", points)
    zones = {k: dict(split=dict(selection_start=None)) for k in profile["zones"]}
    report = cal.survey(profile, data["inputs"], zones)
    assert report["primary_supply"]["offset_k"] == 3
    assert not report["primary_supply"]["applied"]
    assert report["circuits"]["p"]["excluded"] == len(points)
    profile["circuits"]["other"] = dict(profile["circuits"]["p"], valve="number.other")
    first = _change(cal.empty(), profile, "balance", points)
    duplicate = _change(first, profile, "balance", [p | dict(solo=False) for p in points], "other")
    assert cal.survey(profile, duplicate["inputs"], zones)["primary_supply"] == report["primary_supply"]
