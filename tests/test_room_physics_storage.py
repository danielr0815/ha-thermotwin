"""Conservation, thermal excitation and causal input scenarios."""
from datetime import datetime, timedelta, UTC
from math import exp, sin
from types import SimpleNamespace

import pytest

from custom_components.thermotwin import room_physics_fit as fit, room_physics_storage as stores


def _balance():
    # Independent reference room with two exchange paths. Start a four-hour
    # input every other day, leaving the following day entirely passive.
    frames, doses, starts = [], [], []
    air, stored = 20., 0.
    for i in range(24 * 75):
        starts.append(datetime(2025, 1, 1, tzinfo=UTC) + timedelta(hours=i))
        outdoor = 9 + 6 * sin(i / 70)
        hall = 19 + 1.5 * sin(i / 17)
        dose = 35. if 10 <= i % 48 < 14 else 0.
        doses.append(dose)
        if i:
            prev = frames[-1]
            stored += dose
            release = stored * (1 - exp(-0.5))
            stored -= release
            air += (0.004 * (prev["outdoor"] - air) + 0.016 * (prev["hall"] - air)
                    + 0.02 + 0.01 * release)
        frames.append(dict(indoor=air, outdoor=outdoor, hall=hall, neighbor=None, opened=0, end_open=0))
    return SimpleNamespace(frames=frames, measured=doses, starts=starts), list(range(13, len(frames)))


def test_separate_exchange_and_gain_from_idle_and_reheating():
    data, indices = _balance()
    models = stores.idle_models(data, indices, None)
    loss = next(m for m in models if m["interior_source"] == "hall")
    assert loss["interior_fraction"] == pytest.approx(.8, abs=.002)
    assert 1 - exp(-1 / loss["cooling_tau_h"]) == pytest.approx(.02, abs=.0001)
    assert loss["background_k_per_h"] == pytest.approx(.02, abs=.001)
    params, evidence = stores.heat_response(data, indices, loss, 2., None)
    assert params["heating_gain_k_per_wh_m2"] == pytest.approx(.01, rel=.01)
    assert evidence["active_days"] > 20
    assert 0 < stores.continuation(data, indices) < 1
    assert stores.recurrent_load(data, indices) > 0
    data.measured[:] = [0.] * len(data.measured)
    assert stores.heat_response(data, indices, loss, 2., None) is None
    assert not stores.continuation(data, indices) and not stores.recurrent_load(data, indices)
    with pytest.raises(InterruptedError):
        stores.idle_models(data, indices, lambda: True)


def test_stored_energy_is_released_once_and_only_running_heat_continues():
    data, indices = _balance()
    loss = next(m for m in stores.idle_models(data, indices, None) if m["interior_source"])
    params, _ = stores.heat_response(data, indices, loss, 2., None)
    pulse = [40.] + [0.] * 30
    stored = released = 0.
    for i, watts in enumerate(pulse):
        stored, increment = stores.floor_step(stored, watts, 2.)
        released += increment
        assert stored == pytest.approx(40 * exp(-(i+1) / 2))
        assert released + stored == pytest.approx(40.)
    assert stores.stored_heat(pulse, 2.) == stored
    off, running = dict(params, continuation=0.), dict(params, continuation=.6)
    assert fit._scenario(data, 13, 6, running)[-1] > fit._scenario(data, 13, 6, off)[-1]
    assert fit._scenario(data, 14, 6, running) == fit._scenario(data, 14, 6, off)
    assert fit._scenario(data, 14, 6, running)[0] > data.frames[14]["indoor"]
    with pytest.raises(ValueError):
        fit.predict(params, 20., 4., [0.], interior_c=float("nan"))


def test_unobservable_internal_boundary_and_recent_airing():
    data, indices = _balance()
    before = stores.idle_models(data, indices, None)
    for f in data.frames:
        f["hall"] = f["outdoor"]
    data.frames[32]["opened"] = 1.
    after = stores.idle_models(data, indices, None)
    assert len(after) == 1 and after[0]["interior_source"] is None
    assert after[0]["loss_hours"] < before[0]["loss_hours"]
    assert not stores.idle_models(data, indices[:70], None)
    assert not stores.continuation(data, [i for i in indices if data.measured[i]])


def test_reference_must_have_five_observed_idle_days():
    data, _ = _balance()
    data.measured[:] = [0.] * len(data.measured)
    indices = list(range(24, 121))
    assert any(m["interior_source"] for m in stores.idle_models(data, indices, None))
    data.frames[119]["hall"] = None
    assert [m["interior_source"] for m in stores.idle_models(data, indices, None)] == [None]


def test_continuous_heat_preserves_trailing_mean_scenario():
    from test_room_physics_fit import _history

    profile, hours = _history()
    air, stored, outside = 20., 0., 5.
    for i, row in enumerate(hours):
        duty = .30 + .12 * sin(i / 30) if i >= 36 else 0.
        row["duties"]["p"] = duty
        load = 1.163 * 80 * 12 * duty / 25
        stored += (load - stored) * (1 - exp(-.5))
        air += (outside - air) * (1 - exp(-1 / 80)) + stored / 100 + .04
        outside = 5 + 6 * sin(i / 35)
        row["zones"]["lab"].update(indoor=air, outdoor=outside, own=load / 50, duty=duty)
    result = fit.fit(profile, hours)["zones"]["lab"]
    assert result["params"]["trailing_mean"]
    assert result["metrics"]["24"]["mae_k"] < .5
