"""Chronological qualification and causal use of thermal opening episodes."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from math import expm1, log1p

import pytest

from custom_components.thermotwin import room_air_exchange as air
from custom_components.thermotwin.room_habits import Episode


START = datetime(2026, 1, 1, tzinfo=UTC)


def history(pattern, days=12):
    """Repeat balanced observations, with disjoint fitting and later days."""
    return [
        Episode(
            start=START + timedelta(days=d, hours=i),
            duration=10, outdoor=0., contrast_k=20., drop_k=drop,
            rate=-log1p(-drop / 20) / 10, peers=peers, order=(),
            exchange=None, half=None, wind_m_s=wind, panes=panes,
        )
        for d in range(days)
        for i, (drop, peers, wind, panes) in enumerate(pattern)
    ]


def paired():
    return history([(.3, (), None, 1), (.8, ("north",), None, 1), (1.4, ("south",), None, 1)])


def test_draft_fit_is_frozen_and_distinguishes_pair_and_joint_exposure():
    data = paired()
    fit = air.learn(reversed(data))
    assert fit.variant == "draft"
    assert fit.episodes == 24 and fit.validation_episodes == 6
    assert fit.validation_mae_k < fit.reference_mae_k
    assert fit.pair_episodes == {"north": 8, "south": 8}
    assert fit.shared_episodes == 16 and fit.wind_episodes == 0
    solo = air.predict(fit, 20, 0, 10)
    north = air.predict(fit, 20, 0, 10, peers=["north"])
    south = air.predict(fit, 20, 0, 10, peers=["south"])
    both = air.predict(fit, 20, 0, 10, peers=["north", "south"])
    assert 0 < solo < north < both < south < 20
    assert solo < air.predict(fit, 20, 0, 10, peers={"south": .5}) < south
    assert air.predict(fit, 20, 0, 10, peers={"south": 0.}) == solo
    assert air.predict(fit, 20, 0, 10, peers=["north", "north"]) == north
    # Validation labels may affect permission but cannot refit the curve.
    changed = data[:-1] + [replace(data[-1], drop_k=1.35)]
    again = air.learn(changed)
    assert again.curve == fit.curve and again.validation_mae_k != fit.validation_mae_k


def test_elapsed_age_is_causal_and_does_not_restart_the_opening():
    fit = air.learn(paired())
    assert 1 > air.full_probability(3) > .5 > air.full_probability(60) > 0
    with pytest.raises(ValueError):
        air.full_probability(-1)
    first = air.predict(fit, 20, 0, 10)
    later = air.predict(fit, 20 - first, 0, 10, age_minutes=10)
    assert 0 < later < first
    # Continuity requires passing both the initial deficit and the original
    # boundary. Re-evaluating the aperture after ten minutes can change Gv.
    rate = fit.curve.rate * air.factor(fit, (), None, None) * air.balance.opening(0, 0.)
    continued = air.balance.advance(first, 20, 10, rate, fit.curve.half)
    assert continued == pytest.approx(air.predict(fit, 20, 0, 20))
    assert air.predict(fit, 20, 0, 0) == 0
    assert air.predict(fit, 20, 0, 5, age_minutes=40) is None
    assert air.predict(fit, 20, 0, 10, wind_m_s=float("nan")) == first


def test_stable_wind_and_extra_panes_must_win_on_later_days():
    windy = history([(.4, (), 1., 1), (1.5, (), 9., 1)])
    fit = air.learn(windy)
    assert fit.variant == "draft_wind" and fit.wind_episodes == 16
    assert air.predict(fit, 20, 0, 10, wind_m_s=9) > air.predict(fit, 20, 0, 10, wind_m_s=1)
    for missing in (None, float("nan"), -1, 1e5):
        assert air.predict(fit, 20, 0, 10, wind_m_s=missing) is None
    assert air.learn(windy[:-4] + [replace(e, wind_m_s=None) for e in windy[-4:]]) is None
    panes = air.learn(history([(.4, (), None, 1), (1.6, (), None, 2)]))
    assert air.predict(panes, 20, 0, 10, panes=2) > air.predict(panes, 20, 0, 10, panes=1)


def test_sparse_or_unknown_observations_and_failed_confirmation_keep_the_reference():
    data = paired()
    assert air.learn([]) is None and air.learn(data[:10]) is None
    assert air.learn([replace(e, group_known=False) for e in data]) is None
    assert air.learn([replace(e, drop_k=None) for e in data]) is None
    assert air.learn([replace(e, drop_k=float("inf")) for e in data]) is None
    assert air.learn([replace(e, contrast_k=0) for e in data]) is None
    assert air.learn(history([(.5, (), None, 1)] * 3)) is None
    # The association disappears after selection.
    assert air.learn(data[:-6] + [replace(e, drop_k=.8) for e in data[-6:]]) is None
    # A single large gain on otherwise unchanged validation pairs is insufficient.
    old = data[:-6]
    checks = data[-6:]
    neutral = replace(checks[1], drop_k=.8)
    one = [replace(neutral, start=e.start) for e in checks[:-1]] + checks[-1:]
    assert air.learn(old + one) is None
    for args in (dict(peers=None), dict(peers={"north": -1}), dict(age_minutes=-1)):
        assert air.predict(air.learn(data), 20, 0, 10, **args) is None
    assert air.predict(None, 20, 0, 10) is None
    assert air.predict(air.learn(data), 20, 19, 10) is None


def test_duration_curve_can_win_without_contacts_or_weather_effects():
    data = []
    for e in history([(.5, (), None, 1)] * 3):
        minutes = (6, 10, 15)[e.start.hour]
        # Independent saturating synthetic temperature response.
        drop = 1.5 * -expm1(-minutes / 12)
        data.append(replace(e, duration=minutes, drop_k=drop, rate=-log1p(-drop / 20) / minutes))
    fit = air.learn(data)
    assert fit.variant == "duration"
    assert air.predict(fit, 20, 0, 15) > air.predict(fit, 20, 0, 6)
