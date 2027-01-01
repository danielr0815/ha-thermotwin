"""Validation and passive report integration of the optional SHADOW schedule."""

import sqlite3

import pytest

from custom_components.thermotwin import room_forecast as rf
from test_room_thermal import CONFIG, HOUR, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate, _profile, _state


def _period(hour, **changes):
    return dict(hour=hour, minimum_c=19, nominal_c=22, maximum_c=26, grace_hours=0) | changes


def _scheduled_profile(**changes):
    raw = _profile()
    raw["zones"][ZONE]["shadow"]["schedule"] = dict(
        timezone="Europe/Berlin", periods=[_period(7, grace_hours=2), _period(22, grace_hours=8)],
    ) | changes
    return raw


def test_shadow_schedule_normalizes_and_preserves_a_daily_comfort_band():
    for raw in (
        _scheduled_profile(),
        _scheduled_profile(periods=[_period(21, maximum_c=None)]),
        _scheduled_profile(timezone="Etc/GMT+2", periods=[_period(17, grace_hours=23, minimum_c=5, maximum_c=35)]),
        _scheduled_profile(timezone="UTC", periods=[_period(h, minimum_c=22, maximum_c=22) for h in range(24)]),
    ):
        config = rf.validate_profile(raw)
        assert rf.validate_profile(config) == config
        assert config["zones"][ZONE]["shadow"]["schedule"] == raw["zones"][ZONE]["shadow"]["schedule"]
        assert rf.required_entities(config) == rf.required_entities(rf.validate_profile(_profile()))


@pytest.mark.parametrize("changes", [
    {"timezone": False}, {"timezone": ""}, {"timezone": "No/Such_Zone"}, {"timezone": " Europe/Berlin"},
    {"timezone": "/usr/share/zoneinfo/Europe/Berlin"}, {"timezone": "Europe/../UTC"},
    {"timezone": "./UTC"}, {"timezone": "UTC/"}, {"timezone": "Europe//Berlin"},
    {"timezone": "Europe\\Berlin"}, {"timezone": "UTC\x00"}, {"timezone": "localtime"},
    {"timezone": "posixrules"}, {"timezone": "posix/Europe/Berlin"}, {"timezone": "right/Europe/Berlin"},
    {"periods": []}, {"periods": False}, {"periods": (_period(7),)}, {"periods": [_period(7)] * 25},
    {"periods": [_period(22), _period(7)]}, {"periods": [_period(7), _period(7)]},
    {"periods": [_period(24)]}, {"periods": [_period(-1)]}, {"periods": [_period(True)]},
    {"periods": [_period(7.0)]}, {"periods": [_period("7")]}, {"periods": [_period(7, grace_hours=True)]},
    {"periods": [_period(7, grace_hours=-1)]}, {"periods": [_period(7, grace_hours=24)]},
    {"periods": [_period(7, grace_hours=0.5)]}, {"periods": [_period(7, grace_hours=15), _period(22)]},
    {"periods": [_period(7), _period(22, grace_hours=9)]}, {"periods": [_period(7, minimum_c=True)]},
    {"periods": [_period(7, nominal_c="22")]}, {"periods": [_period(7, nominal_c=float("nan"))]},
    {"periods": [_period(7, maximum_c=float("inf"))]}, {"periods": [_period(7, minimum_c=-float("inf"))]},
    {"periods": [_period(7, minimum_c=4.9)]}, {"periods": [_period(7, maximum_c=35.1)]},
    {"periods": [_period(7, minimum_c=23)]}, {"periods": [_period(7, maximum_c=21)]},
    {"periods": [_period(7, days=[1, 2])]}, {"periods": [{"hour": 7}]}, {"periods": [None]},
    {"enabled": True},
])
def test_shadow_schedule_rejects_invalid_timezones_and_periods(changes):
    with pytest.raises(ValueError):
        rf.validate_profile(_scheduled_profile(**changes))


@pytest.mark.parametrize("schedule", [None, False, [], {}, {"timezone": "UTC"}, {"periods": [_period(7)]}])
def test_shadow_schedule_requires_an_explicit_complete_object(schedule):
    raw = _profile()
    raw["zones"][ZONE]["shadow"]["schedule"] = schedule
    with pytest.raises(ValueError):
        rf.validate_profile(raw)


def _database_contents(store):
    with sqlite3.connect(store.path) as db:
        return tuple(db.iterdump())


def test_shadow_schedule_is_opt_in_and_only_computed_during_report(journal, monkeypatch):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    now = NOW + 2 * MIN
    calls = []
    calculate = rf.heat_plan

    def track(**options):
        plan = calculate(**options)
        calls.append((options, plan))
        return plan

    monkeypatch.setattr(rf, "heat_plan", track)
    _activate(store, bindings, CONFIG)
    assert "shadow_plan" not in _state(store, now)
    _activate(store, bindings, _profile())
    current = _state(store, now)
    assert "shadow_plan" not in current and current["shadow"]
    base_rows = rf._issue(store, store.room_forecast_profile(), bindings.values(), NOW)
    assert base_rows

    raw = _scheduled_profile()
    _activate(store, bindings, raw)
    config = store.room_forecast_profile()
    assert rf._issue(store, config, bindings.values(), NOW) == base_rows
    rf.tick(store, bindings.values(), NOW, lambda: NOW)
    assert calls == []
    database = _database_contents(store)
    result = rf.report(store, now)
    assert result["rows"] and all("shadow_plan" not in row for row in result["rows"])
    (options, plan), = calls
    assert options == dict(
        schedule=raw["zones"][ZONE]["shadow"]["schedule"], groups=raw["zones"][ZONE]["shadow"]["groups"],
        baseline=current["shadow"]["baseline_c"], hour=NOW, now=now, ventilation=current["ventilation"]["3"],
    )
    assert plan is not None
    assert result["current"][ZONE] == current | {"shadow_plan": plan}
    assert _database_contents(store) == database


@pytest.mark.parametrize("entity,value,when", [
    (WIN, "on", NOW + MIN), (WIN, "unavailable", NOW + MIN), (PUMP, 100, NOW + MIN),
    (VALVE, "unavailable", NOW - 10 * HOUR + MIN),
])
def test_shadow_schedule_stays_empty_when_impulse_scenarios_are_blocked(journal, monkeypatch, entity, value, when):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    event(store, bindings[entity], when, value)
    _activate(store, bindings, _scheduled_profile())

    def unexpected_plan(**options):
        pytest.fail("A blocked SHADOW baseline must prevent the plan calculation")

    monkeypatch.setattr(rf, "heat_plan", unexpected_plan)
    current = _state(store, NOW + 2 * MIN)
    assert current["shadow"] is None and current["shadow_plan"] is None
