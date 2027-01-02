"""Private-data-free checks of the passive air and survey integration."""

from dataclasses import replace
from threading import Event
from types import SimpleNamespace

import pytest

from custom_components.thermotwin import room_air_recovery as recovery, room_air_wind as wind
from custom_components.thermotwin import room_physics_live, room_habits_live, room_habits as habits
from test_installation_history import START, ROOM, HOUR, WINDOW, OUTDOOR, survey  # noqa: F401
from test_room_habits import CONFIG, NOW, START_DAY, MIN, DAY, synthetic, sample, view
from test_room_physics_fit import _history


def test_observed_wind_is_optional_and_identity_bound(survey):
    rig = survey
    rig.raw(OUTDOOR, START, "sunny", wind_speed=18, wind_speed_unit="km/h")
    rig.raw(OUTDOOR, START + 15 * MIN, "unavailable", wind_speed=19, wind_speed_unit="m/s")
    rig.raw(OUTDOOR, START + 30 * MIN, "cloudy", wind_speed=19, wind_speed_unit="m/s", restored=True)
    weather = rig.bindings[OUTDOOR] | dict(kind="weather_forecast")
    scope = rig.history.scope(rig.profile, [weather], START, airing=True)
    assert [t.alias for t in scope.targets] == [wind.WIND]
    assert not rig.history.scope(rig.profile, [weather], START).targets
    data = room_habits_live._block(rig.recorder, scope, START, START + HOUR)
    assert data[wind.WIND] == [sample(START, START + 15 * MIN, 5, "m/s")]
    assert not rig.history.scope(rig.profile, [weather, weather], START, airing=True).targets
    assert not rig.history.scope(rig.profile, [weather | dict(registry_id="changed")], START, airing=True).targets
    state = SimpleNamespace(state="cloudy", attributes=dict(wind_speed=0, wind_speed_unit="m/s"), last_updated=START)
    rig.hass.states = {OUTDOOR: state}
    assert wind.current(rig.hass, scope, START)[1] == 0
    assert wind.current(rig.hass, scope, START + 3 * HOUR) is None
    for v in (None, -1, True, float("inf")):
        assert wind.speed("sunny", dict(wind_speed=v, wind_speed_unit="km/h")) is None


def test_cooling_requires_a_new_measurement_and_keeps_real_zero():
    spans = synthetic()
    spans[wind.WIND] = [sample(START_DAY, NOW, 3, "m/s")]
    spans["temp"] = [sample(START_DAY, NOW, 20, "°C")]
    event = habits.collect(CONFIG, spans, START_DAY, NOW, "UTC")["a"][1][0]
    assert event.drop_k is None and event.wind_m_s == 3 and event.panes == 1
    t = event.start + MIN
    spans["temp"] = [sample(START_DAY, t, 20, "°C"), sample(t, NOW, 20, "°C")]
    event = habits.collect(CONFIG, spans, START_DAY, NOW, "UTC")["a"][1][0]
    assert event.drop_k == 0 and not event.recovery


def test_two_mode_recovery_is_conditional_and_rejects_marginal_evidence():
    actual = recovery.Recovery(5, 180, .5)
    assert actual.residual(20) * actual.residual(10, 20) == pytest.approx(actual.residual(30))
    events = [habits.Episode(START_DAY + i * DAY, 10, (), 0, None, .01, 30, (), drop_k=1,
                             recovery=tuple((t, actual.residual(t)) for t in (5, 30, 60, 120)))
              for i in range(9)]
    assert recovery.learn(events)[0] == actual
    assert recovery.learn(events[:5]) is None
    late = [replace(e, start=e.start + 1399 * MIN, learned_until=e.start + 1439 * MIN,
                    recovery=e.recovery[:2]) for e in events[:6]]
    assert recovery.learn(late)
    late[3] = replace(late[3], learned_until=late[3].learned_until + 30 * MIN)
    assert recovery.learn(late) is None
    for series in (((5, 1.),), ((5, 1.5), (60, 1.4)), ((5, .2), (10, .1))):
        assert recovery.learn([replace(e, recovery=series, half=None) for e in events]) is None
    assert recovery.learn([replace(e, recovery=((30, .5),)) for e in events]) is None
    examples = habits.collect(CONFIG, synthetic(), START_DAY, NOW, "UTC")
    early = habits.train(examples, START_DAY + 431 * MIN)
    assert not early["a"]["completed"][0].recovery


def test_open_window_replenishment_does_not_duplicate_the_observed_drop():
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    row = view(model, spans, NOW + 425 * MIN, temp=18)
    assert 0 < row["drop_k"] < 18 * (1 - .9 ** .5)
    assert row["forecast"][0][1] == 18


def test_statistics_cannot_repair_raw_gaps_or_replace_commands(survey):
    rig = survey
    rig.profile = rig.profile | {"_passive_path_power": True}
    rig.raw(ROOM, START, "unavailable", "°C")
    rig.stats(ROOM, [(START, 68)])
    rig.stats(WINDOW, [(START, 1)])
    result = rig.block()
    raw, coarse = result["hours"][0], result["hours_statistics"][0]
    assert ROOM not in raw["values"] and coarse["values"][ROOM] == pytest.approx(20)
    assert WINDOW not in coarse["values"] and coarse["zones"]["study"] is None


def test_statistical_fit_stays_separate_from_primary_trial():
    profile, hours = _history()
    raw = [dict(h, zones={"lab": None}) for h in hours]
    result = room_physics_live.evaluate(profile, raw, Event(), statistics=hours)
    lab = result["zones"]["lab"]
    assert lab["statistics_trial"].get("params") and not lab["trial"].get("params")
    with pytest.raises(ValueError, match="Mismatched"):
        room_physics_live.evaluate(profile, raw, Event(), statistics=hours[:-1])


def test_qualified_curve_uses_current_peers_and_never_tomorrows_wind():
    from test_room_air_exchange import paired
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    fit = habits.room_air_exchange.learn(paired())
    model["a"].update(air_exchange=fit, wind=(NOW + DAY, 6., 3600))
    now = NOW + 425 * MIN
    row = view(model, spans, now, temp=18)
    assert row["air_exchange"]["wind_m_s"] is None
    assert row["air_exchange"]["panes"] == 1
    # Heat already in the room can offset the ventilation loss.
    assert row["air_balance"]["exchange_per_min"] > 0
    assert row["forecast"][0][1] == 18
    spans["b"] = [sample(NOW, NOW + DAY, 0)]
    model["a"]["wind"] = (now - MIN, 3., 3600)
    model["a"]["recovery_modes"] = recovery.Recovery(5, 90, .5), .1, .2, 6
    solo = view(model, spans, now, temp=18)
    assert solo["air_exchange"]["wind_m_s"] == 3
    assert solo["air_balance"]["exchange_per_min"] < row["air_balance"]["exchange_per_min"]
    assert solo["recovery_modes"]["fast_min"] == 5
    assert model["a"]["recovery_modes"][0].residual(solo["recovery_min"]) == pytest.approx(.1, abs=.0001)
    from test_room_air_exchange import history
    windy = habits.room_air_exchange.learn(history([(.4, (), 1., 1), (1.5, (), 9., 1)]))
    closed = NOW + 390 * MIN
    model["a"].update(air_exchange=windy, wind=(closed + MIN, 9., 3600))
    assert "air_exchange" not in view(model, spans, closed)
    model["a"]["wind"] = (closed, 9., 3600)
    assert view(model, spans, closed)["air_exchange"]["wind_m_s"] == 9


def test_long_scenario_does_not_change_models_or_cross_outdoor_boundary():
    from test_room_air_exchange import paired
    fit = replace(habits.room_air_exchange.learn(paired()), durations=(120.,) * 8)
    air = habits.room_air_exchange
    loss = air.predict(fit, 20, 0, 120)
    assert air.predict(fit, 20, 0, 40) is None
    conductance = fit.curve.rate * air.factor(fit, (), None, 1) * habits.balance.opening(0, 0.)
    curve = [habits.balance.advance(0., 20, i, conductance, fit.curve.half) for i in range(121)]
    assert curve[0] == 0 and curve[-1] == loss
    assert all(a <= b for a, b in zip(curve, curve[1:]))
    spans = synthetic()
    now = NOW + 425 * MIN
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    model["a"]["air_exchange"] = fit
    base = [[habits.utc_text(now + n * MIN), value] for n, value in [(0, 20), (5, .01), (10, 20)]]
    result = habits.predict(model, CONFIG, spans, now, "a", base, "UTC")
    assert result["forecast"][1][1] == pytest.approx(0.)
    assert result["forecast"][2][1] >= 19.99
