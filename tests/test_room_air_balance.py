"""One physical temperature balance, irrespective of how parameters are known."""
from math import exp, log

import pytest

from custom_components.thermotwin import room_air_balance as balance, room_habits as habits
from test_room_habits import CONFIG, NOW, MIN, DAY, synthetic, sample, view


def test_heat_balance_has_one_solution_and_recovers_the_exchange_parameter():
    modes = balance.Recovery(12., 90., .4)
    for elapsed in (1, 15, 30, 31, 120):
        loss = balance.project(modes, 0, 20, .013, elapsed)
        assert balance.identify(modes, loss / 20, elapsed) == pytest.approx(.013)
        assert balance.project(modes, 0, 20, 0, elapsed) == 0
        assert balance.project(modes, 0, 20, .013, elapsed, 15) < loss
        assert 0 < loss < balance.project(modes, 0, 20, .023, elapsed) < 20
    # Integrated loss to outside minus heat replenished by room surfaces.
    rate = .013 + log(2) / 12
    steady = .013 * 20 / rate
    integral = 30 * steady + (2 - steady) * (1 - exp(-30 * rate)) / rate
    assert balance.advance(2, 20, 30, .013, 12) - 2 == pytest.approx(
        .013 * (30 * 20 - integral) - log(2) / 12 * integral)
    assert balance.integrated_contrast(balance.uniform(12), 2, 20, .013, 30) == pytest.approx(600 - integral)
    assert balance.capacity_ratio([], modes) is None
    assert balance.identify(modes, 0, 5) == 0
    with pytest.raises(ValueError):
        balance.identify(modes, .1, 0)
    with pytest.raises(ValueError):
        balance.project(modes, 0, 20, -.01, 1)


def test_opening_is_a_latent_state_informed_by_fresh_co2_and_air():
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    t = NOW + 420 * MIN
    spans["temp"] = [sample(NOW, t + MIN, 20, "°C"), sample(t + MIN, NOW + DAY, 19.8, "°C")]
    spans["gas"] = [sample(NOW, t + MIN, 1500, "ppm"), sample(t + MIN, NOW + DAY, 700, "ppm")]
    observed = view(model, spans, t + 5 * MIN, temp=19.8)["air_balance"]
    assert observed["co2_evidence"] and observed["temperature_evidence"]
    spans["gas"] = []
    absent = view(model, spans, t + 5 * MIN, temp=19.8)["air_balance"]
    assert not absent["co2_evidence"] and absent["temperature_evidence"]
    assert 0 < absent["opening_estimate"] < observed["opening_estimate"] <= 1
    assert balance.opening(1, 0) > balance.opening(90, 0)
    assert balance.opening(90, .1, .2, 2.) > balance.opening(90, 0)


def test_wind_changes_integrated_heat_and_temperature_through_the_same_conductance():
    from test_room_air_exchange import history
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    model["a"]["air_exchange"] = habits.room_air_exchange.learn(history([(.4, (), 1., 1), (1.5, (), 9., 1)]))
    now = NOW + 390 * MIN
    model["a"]["wind"] = (now, 1., 3600)
    calm = view(model, spans, now)
    model["a"]["wind"] = (now, 9., 3600)
    windy = view(model, spans, now)
    assert 0 < calm["loss_wh"] < windy["loss_wh"]
    assert 0 < calm["drop_k"] < windy["drop_k"]
    spans["out"] = [sample(NOW, NOW + DAY, 19.5, "°C")]
    assert "air_exchange" not in view(model, spans, now)
    model["a"]["capacity_ratio"] = None
    assert "loss_wh" not in view(model, spans, now)
