"""Pure SHADOW recovery curves use only the current measured residual and age."""

from dataclasses import FrozenInstanceError, replace
from math import inf, log, nan

import pytest

from custom_components.thermotwin.room_rewarming import Rewarming, integral, remaining

CURVE = Rewarming(10, 0.25, 30, 15, 90)


def test_phases_and_closed_form_area():
    assert remaining(1, 0, 0, CURVE) == 1
    assert remaining(1, 0, 5, CURVE) == 1.125
    assert remaining(1, 0, 10, CURVE) == 1.25
    assert remaining(1, 0, 25, CURVE) == pytest.approx(0.625)
    assert remaining(1, 0, 40, CURVE) == pytest.approx(0.3125)
    assert remaining(1, 0, 130, CURVE) == pytest.approx(0.15625)
    area = 11.25 + (1.25 * 15 * 0.75 + 0.3125 * 90 * 0.5) / log(2)
    assert integral(1, 0, 0, 130, CURVE) == pytest.approx(area)
    assert integral(1, 0, 12, 12, CURVE) == 0


@pytest.mark.parametrize("gap", [0.0, 0.01, 1.0, 3.0, 10.0])
@pytest.mark.parametrize("age", [0, 2.5, 10, 22, 40, 60, 120])
def test_repeated_forecast_does_not_restart_cooling_or_apply_age_twice(gap, age):
    latest = remaining(gap, 0, age, CURVE)
    for ahead in (0, 3, 10, 15, 30, 60, 90, 120):
        value = remaining(latest, age, ahead, CURVE)
        assert value == pytest.approx(remaining(gap, 0, age + ahead, CURVE))
        assert 0 <= value <= min(gap * 1.25, gap + 0.5) + 1e-12
        assert integral(latest, age, 0, ahead, CURVE) == pytest.approx(
            integral(gap, 0, age, age + ahead, CURVE)
        )


def test_reanchor_on_actual_reading_with_no_previous_or_future_sample():
    assert remaining(3.0, 5, 5, CURVE) == 3.25
    assert remaining(0.8, 10, 15, CURVE) == pytest.approx(0.4)
    assert remaining(0.8, 39, 1, CURVE) == pytest.approx(0.8 * 2 ** (-1 / 15))
    assert remaining(0.8, 41, 90, CURVE) == pytest.approx(0.4)
    assert remaining(0, 1, 7, CURVE) == 0
    assert remaining(0.8, 100000, 90, CURVE) == pytest.approx(0.4)


@pytest.mark.parametrize("age,profile", [(1, None), (None, CURVE), (-1, CURVE), (nan, CURVE),
                                         (inf, CURVE), (False, CURVE), (0, {}), ("5", CURVE)])
def test_unusable_age_or_missing_profile_keeps_hourly_half_life(age, profile):
    assert remaining(2, age, 60, profile) == pytest.approx(1)
    assert integral(2, age, 15, 60, profile) == pytest.approx(120 * (2 ** -0.25 - 0.5) / log(2))


def test_measured_part_of_a_calendar_hour_is_never_integrated_again():
    # The forecast begins 25 minutes into the current hour, with a 7 minute old closing.
    first = integral(1.7, 7, 0, 35, CURVE)
    second = integral(1.7, 7, 35, 95, CURVE)
    assert first + second == pytest.approx(integral(1.7, 7, 0, 95, CURVE))
    assert first == pytest.approx(sum(
        remaining(1.7, 7, (i + 0.5) / 100, CURVE) / 100 for i in range(3500)
    ), abs=1e-6)


@pytest.mark.parametrize("field,value", [
    ("cooling_minutes", 0), ("cooling_minutes", 31), ("extra_fraction", -0.01),
    ("extra_fraction", 0.51), ("extra_fraction", True), ("fast_minutes", 121),
    ("fast_minutes", "20"), ("fast_half_minutes", 4), ("fast_half_minutes", 90),
    ("slow_half_minutes", 481), ("slow_half_minutes", nan), ("slow_half_minutes", inf),
])
def test_invalid_profiles_cannot_be_frozen(field, value):
    with pytest.raises(ValueError):
        replace(CURVE, **{field: value})


def test_profiles_are_immutable():
    with pytest.raises(FrozenInstanceError):
        CURVE.fast_minutes = 2


@pytest.mark.parametrize("bad", [-1, True, None, nan, inf, "3"])
def test_bad_physical_values_are_rejected(bad):
    with pytest.raises(ValueError):
        remaining(bad, 0, 3, CURVE)
    with pytest.raises(ValueError):
        integral(bad, 0, 0, 3, CURVE)
    with pytest.raises(ValueError):
        remaining(1, 0, bad, CURVE)
    with pytest.raises(ValueError):
        integral(1, 0, bad, 3, CURVE)
    with pytest.raises(ValueError):
        integral(1, 0, 3, bad, CURVE)
    with pytest.raises(ValueError):
        integral(1, 0, 3, 2, CURVE)


def test_optional_shared_rewarming_profile_is_strict_and_passive():
    from dataclasses import asdict

    from custom_components.thermotwin import room_forecast as rf
    from test_room_airing import _two

    source = _two()
    existing = rf.validate_profile(source)
    raw = asdict(CURVE)
    source["shadow_joint"]["shared_rewarming"] = raw
    validated = rf.validate_profile(source)
    assert validated["shadow_joint"] == existing["shadow_joint"] | {"shared_rewarming": raw}
    assert rf.validate_profile(validated) == validated
    assert rf.required_entities(validated) == rf.required_entities(existing)
    raw["fast_minutes"] = 20
    assert validated["shadow_joint"]["shared_rewarming"] == asdict(CURVE)
    for invalid in (None, {}, [], True, raw | {"event_end": 5}, raw | {"cooling_minutes": False},
                    raw | {"extra_fraction": nan}, raw | {"slow_half_minutes": 5},
                    {k: v for k, v in raw.items() if k != "fast_minutes"}):
        source["shadow_joint"]["shared_rewarming"] = invalid
        with pytest.raises(ValueError):
            rf.validate_profile(source)
    source["shadow_joint"]["shared_rewarming"] = raw
    source["shadow_joint"]["shared_ventilation"] = False
    with pytest.raises(ValueError, match="requires shared airing"):
        rf.validate_profile(source)
    del source["shadow_joint"]["shared_ventilation"]
    with pytest.raises(ValueError, match="requires shared airing"):
        rf.validate_profile(source)


def test_shared_rewarming_changes_only_future_recovery():
    from dataclasses import asdict

    from custom_components.thermotwin import room_airing as ra
    from test_room_airing import MIN, NOW, PEER, ROOM, WIN, ZONE, _contacts, _span, _two

    cfg = _two()
    spans = {WIN: _contacts(5, 23), PEER: _contacts(9, 20),
             ROOM: [_span(-20, 10, 21.), _span(10, 30, 19.), _span(30, 90, 25.)]}

    def snapshot(when, closed):
        state = dict(last_window_closed_at=NOW + closed * MIN if closed else None,
                     window="recovery" if closed else "open", vent_indoor_c=19., dip=-1.)
        ra.observe(cfg, {ZONE: state}, spans, NOW, NOW + when * MIN)
        return state

    old = snapshot(30, 23)
    old_open = snapshot(16, None)
    cfg["shadow_joint"]["shared_rewarming"] = asdict(CURVE)
    assert snapshot(16, None) == old_open
    new = snapshot(30, 23)
    assert new.pop("airing_rewarming") == (7, CURVE)
    assert new == old
    new = snapshot(30, 23)
    base = [22.] * 24
    existing = ra.adjustment(old, base)
    delta = ra.adjustment(new, base)
    assert delta[0] + 21 == pytest.approx((10 * 21 + 20 * 19 + 30 * 21 - integral(2, 7, 0, 30, CURVE)) / 60)
    for index, (left, right, weight) in enumerate(((0, 30, 1), (30, 90, 0.5))):
        assert delta[index] - existing[index] == pytest.approx(
            weight * (integral(2, 7, left, right) - integral(2, 7, left, right, CURVE)) / 60
        )
    assert delta[2:] == existing[2:] == [0.] * 46
    # A second opening or an invalid measurement removes the evidence.
    spans[WIN] = _contacts(5, 15)[:2] + [_span(15, 20, 0, None)] + _contacts(20, 23)[1:]
    assert "shared_ventilation" not in snapshot(30, 23)
    spans[WIN] = _contacts(5, 23)
    spans[ROOM] = []
    missing = snapshot(30, 23)
    assert "airing_rewarming" not in missing and ra.adjustment(missing, base) == [0.] * 48
