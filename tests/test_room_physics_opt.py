"""Conservation, causal scenario boundaries and chronological optimization."""
from copy import deepcopy
import json

import pytest

from custom_components.thermotwin import room_physics_fit as rc, room_physics_opt as opt
from custom_components.thermotwin import room_physics_opt_search as search
from test_room_physics_storage import _balance


def _params():
    return dict(room_capacity=40., mass_capacity=180., floor_capacity=25.,
                floor_exchange=6., mass_exchange=4., area_m2=10.,
                hall=3., neighbor=1., exterior=1.5, window=6.,
                background=1., solar=.1, electric=.15, continuation=.6,
                dynamic=True, warm_start=True)


def _series():
    # Independent first-order reservoir and two-path test room.
    source, _ = _balance()
    n = 24 * 20
    loads = source.measured[:n]
    return rc._Series(source.frames[:n], loads, loads[:], list(range(1, n + 1)),
                      [int(i >= 24 * 12) + int(i >= 24 * 16) for i in range(n)], source.starts[:n])


@pytest.mark.parametrize("disable", [None, "mass_exchange", "floor_exchange"])
def test_energy_matches_external_watt_hours_even_during_simultaneous_exchange(disable):
    p = _params()
    if disable:
        p[disable] = 0.
    start = (20., 25., 19.)
    frame = dict(outdoor=7., hall=21., neighbor=19., opened=.4,
                 power=dict(pv=1000., oven=100., load=130.))
    air, slab, wall = opt.step(start, 35., frame, p)
    delta = 40 * (air - 20) + 25 * (slab - 25) + 180 * (wall - 19)
    incoming = 35 + 1 + .1 * 40 + .15 * 13  # capped PV, appliance not counted twice
    losses = (1.5 + .4 * 6) * (air - 7) + 3 * (air - 21) + air - 19
    assert delta * p["area_m2"] == pytest.approx((incoming - losses) * p["area_m2"])
    assert 180 * (wall - 19) == pytest.approx(p["mass_exchange"] * (air - wall))
    if not disable:
        assert 25 * (slab - 25) == pytest.approx(35 + 6 * (air - slab))


def test_observed_future_is_only_used_by_reconstruction_and_no_gap_is_filled():
    d, p = _series(), _params()
    i = 13
    air, floor, _ = opt.initial_state(d, i, p)
    assert floor > air == d.frames[i]["indoor"]
    cold = dict(p, warm_start=False)
    assert opt.initial_state(d, i, cold) == (air,) * 3
    before = opt.forecast(d, i, 24, p)
    assert before != opt.forecast(d, i, 24, dict(p, dynamic=False))
    replay = opt.reconstruct(d, i, 24, p)
    for j in range(i + 1, i + 25):
        d.frames[j].update(indoor=55., outdoor=32., hall=30., opened=1., end_open=1.)
        d.measured[j] = d.nominal[j] = 80.
    assert opt.forecast(d, i, 24, p) == before
    assert opt.reconstruct(d, i, 24, p) != replay
    d.frames[i]["end_open"] = 1.
    assert opt.forecast(d, i, 24, p)[0] < before[0]
    d.run[i + 24] = 17
    with pytest.raises(ValueError):
        opt.reconstruct(d, i, 24, p)
    d.run[i] = 11
    with pytest.raises(ValueError):
        opt.forecast(d, i, 24, p)


def test_weighted_search_has_distinct_starts_complete_sweeps_and_held_out_test():
    data = _series()
    before = deepcopy(data)
    params, evidence, reasons = opt.fit(data, area_m2=14.)
    assert not reasons and data == before
    assert params["area_m2"] == 14. and params["electric"] == params["solar"] == params["neighbor"] == 0.
    rounds = evidence["rounds"]
    assert len(rounds) >= 6 and all(len(r["starts"]) == 3 for r in rounds)
    assert len({s["training_mae_k"] for s in rounds[0]["starts"]}) > 1
    assert all(0 <= r["improvement_k"] < .005 for r in rounds[-5:])
    assert min(s["selection_mae_k"] for r in rounds for s in r["starts"]) == evidence["selection_mae_k"]
    assert set(evidence["ablation"]) == {"floor", "building", "hall", "neighbor", "exterior",
                                         "window", "solar", "electric", "background", "continuation",
                                         "warm_start", "dynamic", "observer"}
    for row in evidence["ablation"].values():
        assert row["delta_k"] == pytest.approx(row["mae_k"] - evidence["selection_mae_k"])
    assert set(evidence["selection_weights"].values()) == {.1}
    json.dumps([params, evidence], allow_nan=False)
    for i, phase in enumerate(data.phases):
        if phase == 2:
            data.frames[i] = None
            data.run[i] = 0
            data.measured[i] = data.nominal[i] = None
    assert opt.fit(data, area_m2=14.) == (params, evidence, reasons)


def test_missing_cells_are_explicit_and_never_redistribute_across_phases_or_horizons():
    weights = search._weights([10] * 9 + [0])
    assert weights[-1] == 0 and sum(weights[:5]) == pytest.approx(.5)
    assert all(weights[i] + weights[i + 5] == pytest.approx(.2) for i in range(5))
    assert search._weights([1] * 7 + [0] * 3) is None
    assert search._weights([1] * 4 + [0] + [1] * 4 + [0]) is None
    data = _series()
    for i, phase in enumerate(data.phases):
        if phase == 1:
            data.measured[i] = data.nominal[i] = float(i % 18 == 0)
    _, evidence, _ = opt.fit(data)
    assert evidence["selection_counts"]["tail_24h"] == 0
    assert evidence["selection_cells"]["tail_24h"] is None
    assert evidence["selection_weights"]["tail_24h"] == 0


def test_cancellation_and_insufficient_excitation_or_selection():
    data = _series()
    with pytest.raises(ValueError):
        opt.fit(data, area_m2=0)
    with pytest.raises(InterruptedError):
        opt.fit(data, cancelled=lambda: True)
    data.phases = [2 if phase else 0 for phase in data.phases]
    assert opt.fit(data)[2] == ["insufficient_selection"]
    data.measured = [0.] * len(data.measured)
    assert opt.fit(data)[2] == ["insufficient_training"]


def test_observer_uses_only_recent_closed_balances_and_limits_initial_power():
    d, p = _series(), _params()
    i = 23
    observed = dict(p, observer=1.)
    for j in range(i - 11, i + 1):
        d.frames[j].update(indoor=20. + j, hall=None, outdoor=20.)
        d.measured[j] = 0.
    air, slab, wall = opt.initial_state(d, i, p)
    state = opt.initial_state(d, i, observed)
    assert state[:2] == (air, slab)
    assert state[2] - wall == pytest.approx(1.5)
    stronger = dict(p, mass_exchange=20.)
    mass = opt.initial_state(d, i, stronger)[2]
    shift = opt.initial_state(d, i, dict(stronger, observer=1.))[2] - mass
    assert shift * 20 * 180 / 200 == pytest.approx(8.)
    d.frames[i-2]["opened"] = .1
    assert opt.initial_state(d, i, observed) == opt.initial_state(d, i, p)
    for j in range(i - 11, i + 1):
        d.frames[j].update(indoor=20. + .005 * (-1) ** j, outdoor=20., opened=0.)
    quiet = dict(p, background=0.)
    assert opt.initial_state(d, i, dict(quiet, observer=1.)) == opt.initial_state(d, i, quiet)
