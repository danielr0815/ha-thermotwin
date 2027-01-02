"""Finite causal store, separately observed energy and experimental SHADOW only."""

from copy import deepcopy
from dataclasses import replace
from math import exp

import pytest

from custom_components.thermotwin import room_mpc_network as net, room_physics_observer as obs
from custom_components.thermotwin import room_physics_opt as opt
from custom_components.thermotwin.room_hydronics import Feedback
from test_room_hydronics import HOUR, MIN, NOW, PUMP, ROOM, VALVE, _span
from test_room_mpc_network import fixture
from test_room_physics_opt import _params


def capture(spans, *, feedback=None, extra=None):
    config = dict(pump=PUMP, circuits={"a": dict(valve=VALVE, flow_lph=100), **(extra or {})})
    zone = dict(indoor=ROOM, area_m2=10, paths={"a": dict(fraction=.8)})
    return obs.capture(config, zone, spans, NOW, NOW + 30*MIN, feedback, dict(outdoor=3.))


def test_exact_duty_and_exclusive_spread_with_no_future_or_inferred_credit():
    spans = {PUMP: [_span(-800, -30, 0, None), _span(-30, 60, 100, "%")],
             VALVE: [_span(-800, -15, .25, None), _span(-15, 60, 1, None)],
             ROOM: [_span(-800, 0, 20.), _span(0, 30, 21.), _span(30, 60, 30.)]}
    feedback = {"a": Feedback(intervals=[(NOW - 20*MIN, NOW + 7.5*MIN, 18.)])}
    sample = capture(spans, feedback=feedback)
    estimate = obs.reconstruct(sample["history"], 21., _params())
    assert estimate["status"] == "estimated" and estimate["hours"] == pytest.approx(12)
    assert estimate["input_wh_m2"] == pytest.approx(1.163 * 100 * .8 / 10 * (12 * (.25*15 + 22.5) + 18*22.5) / 60)
    assert estimate["measured_minutes"] == pytest.approx(22.5)
    assert estimate["floor_wh_m2"] > 0 > estimate["mass_wh_m2"]
    assert sample == capture(spans | {ROOM: spans[ROOM][:-1]}, feedback=feedback)
    # A missing flow on any sibling breaks credit for an active shared valve.
    assert capture(spans, extra={"sibling": dict(valve=VALVE, flow_lph=None)}) is None
    assert capture(spans | {ROOM: [replace(_span(-60, 60, 19.), measurement_at=NOW+MIN)]}) is None
    assert capture(spans | {VALVE: [_span(-60, 20, 1, None)]}) is None
    spans[ROOM] = [_span(-800, -30, 20.), replace(_span(-30, 0, 20.), origin="estimated"),
                   _span(0, 30, 19.)]
    partial = obs.reconstruct(capture(spans)["history"], 19., _params())
    assert partial["status"] == "partial" and partial["hours"] == .5


def test_conditioning_conserves_single_deposit_and_responds_to_air_independently():
    p = _params()
    history = [(1., 19., 60., False), (.5, 20., 0., False)]
    estimate = obs.reconstruct(history, 21., p)
    hot = 19 + 10 * (1-exp(-6/25))
    assert estimate["floor_c"] == pytest.approx(20 + (hot-20) * exp(-.5 * 6/25))
    assert estimate["mass_c"] == pytest.approx(20 - exp(-.5 * 4/180))
    assert estimate["floor_wh_m2"] == pytest.approx(25 * (estimate["floor_c"]-21))
    assert estimate["mass_wh_m2"] == pytest.approx(180 * (estimate["mass_c"]-21))
    assert obs.reconstruct(history, 19., p)["floor_c"] == estimate["floor_c"]
    assert obs.reconstruct(history, 19., p | dict(mass_exchange=0.))["mass_wh_m2"] == 0
    assert obs.reconstruct(history, 19., p | dict(floor_exchange=0.)) is None
    assert obs.reconstruct(history, 19., p | dict(floor_capacity=float("inf"))) is None
    for bad in ([], [(1., 19., float("nan"), False)], [(12., 20., 1000., False)], history*9):
        assert obs.reconstruct(bad, 19., p) is None


def test_replacement_does_not_add_old_heat_again_or_alter_original_reference():
    p = _params()
    estimate = obs.reconstruct([(1., 19., 100., True)], 19., p)
    frame = dict(outdoor=5., hall=20., neighbor=None, opened=0.)
    old = [19.] + [22.] * net.END
    base = obs.baseline(estimate, frame, p, old)
    delta = net.response([(0., 60., 40., 40.)], p, frame=frame)
    state = (19., estimate["floor_c"], estimate["mass_c"])
    for minute in range(1, 361):
        state = opt.step(state, 40. if minute <= 60 else 0., frame, p, minutes=1)
        assert base[minute]+delta[minute] == pytest.approx(state[0], abs=1e-10)
    assert base[720:] == old[720:] and old[1] == 22.


def test_observation_survives_no_pulse_and_never_mutates_plan_or_forecast():
    data = fixture()
    snapshot = dict(indoor=19., window="closed", observer=dict(
        history=[(2., 19., 80., False)], frame=dict(outdoor=5., opened=0.)))
    snapshots = {"a": snapshot}
    before = deepcopy((data, snapshots))
    estimates = {}
    trial = net.compare(*data, float, snapshots=snapshots, storage=estimates)["a"]
    assert estimates["a"] == trial["storage"] and estimates["a"]["applied"]
    assert abs(estimates["a"]["correction_off_k"]) > .01
    assert (data, snapshots) == before
    snapshot["window"] = "recovery"
    assert not net.compare(*data, float, snapshots=snapshots)["a"]["storage"]["applied"]
    data[2]["pulses"] = []
    estimates.clear()
    assert net.compare(*data, float, snapshots=snapshots, storage=estimates) == {}
    assert estimates["a"]["floor_wh_m2"] > 0 and not estimates["a"]["applied"]
    data[3]["zones"]["a"]["trial"]["reasons"] = ["missing_hydraulics"]
    estimates.clear()
    assert not net.compare(*data, float, snapshots=snapshots, storage=estimates) and not estimates


def test_trial_flows_apply_to_history_without_changing_configuration():
    from custom_components.thermotwin.room_forecast import _observer_profile
    cfg = dict(circuits={"a": dict(valve=VALVE, flow_lph=100), "b": dict(flow_lph=55)})
    survey = dict(hydraulics=dict(circuits={"a": dict(trial_lph=150)}))
    candidate = _observer_profile(cfg, survey)
    assert candidate["circuits"]["a"] == dict(valve=VALVE, flow_lph=150)
    assert candidate["circuits"]["b"]["flow_lph"] == 55
    assert cfg["circuits"]["a"]["flow_lph"] == 100
