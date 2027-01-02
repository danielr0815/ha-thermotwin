"""Check the passive four-node comparison independently from plan scoring."""

from copy import deepcopy

import pytest

from custom_components.thermotwin import room_physics_air_response as model, room_physics_opt as opt
from test_room_physics_opt import _params


def test_fast_air_conserves_energy_and_recovers_after_closing():
    p = _params()
    frame = dict(outdoor=3., hall=20., neighbor=20.)
    response = model.AirResponse(5., 2., 10.)
    initial = (20., 24., 20.)
    open_end, shut = model.project(initial, frame, p, response, [
        model.Interval(4., 40., True), model.Interval(5., 0., False)])
    received = 40 + p["background"] + (p["hall"]+p["neighbor"]) * (20-open_end.core)
    lost = p["exterior"] * (open_end.core-3) + 5 * (open_end.air-3)
    stored = (2 * (open_end.air-20) + 38 * (open_end.core-20)
              + 25 * (open_end.floor-24) + 180 * (open_end.mass-20))
    assert stored == pytest.approx((received-lost) * 4/60)
    assert open_end.air < shut.air < 20.


def test_reference_matches_room_physics_and_rejects_bad_inputs():
    p = _params()
    frame = dict(outdoor=5., hall=21., neighbor=None, opened=1., power=dict(pv=100.))
    start = (19., 20., 21.)
    response = model.AirResponse(p["window"])
    expected = opt.step(start, 35., frame, p, minutes=2.5)
    result = model.project(start, frame, p, response, [model.Interval(2.5, 35., True)])
    assert result[0][:3] == pytest.approx(expected, abs=1e-10)
    with pytest.raises(ValueError):
        model.AirResponse(1., 5., 0.)
    with pytest.raises(ValueError):
        model.project(start, frame, p, model.AirResponse(1., 40., 5.), [])
    with pytest.raises(ValueError):
        model.Interval(10., -1., False)
    with pytest.raises(ValueError):
        model.recent_air([])


def test_forecast_contact_scenarios_mix_once_and_keep_history_immutable():
    p = _params()
    frame = dict(outdoor=5., hall=None, neighbor=None)
    history = [(.5, 21., 60., False), (.5, 19., 0., False)]
    before = deepcopy((history, frame, p))
    slow = model.recent_air(history)
    assert 19 < slow < 21
    settings = model.AirResponse(3., 4., 8., .5)
    a, b = [model.project((19., 21., 20.), frame, p, settings, [model.Interval(20., 50., flag)],
                          slow_air=slow) for flag in (False, True)]
    assert a[0].air > b[0].air
    assert model.mix_air(a, b, .25) == pytest.approx([.75*a[0].air+.25*b[0].air])
    assert (history, frame, p) == before
    for other, weight in (([], .5), (b, -1.)):
        with pytest.raises(ValueError):
            model.mix_air(a, other, weight)


def test_parallel_opening_and_flush_require_an_open_window():
    params = _params()
    response = model.AirResponse(2., 4., 8., flush_gain=3., parallel_gain=1.)
    def air(active, overlap, age):
        span = model.Interval(7., 0., active, overlap)
        return model.project((20.,)*3, dict(outdoor=3.), params, response, [span],
                             open_age_minutes=age)[0].air
    assert air(False, 1., 0.) == air(False, 0., 60.)
    assert air(True, 1., 0.) < air(True, 0., 0.) < air(True, 0., 60.)
