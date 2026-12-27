"""Profile validation and passive report integration for the joint SHADOW plan."""

from copy import deepcopy
from datetime import timedelta, timezone
from math import nextafter
from sys import float_info
from types import SimpleNamespace

import pytest

from custom_components.thermotwin import room_forecast as rf
from test_room_thermal import MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile


def test_joint_limits_normalize_without_new_signal_bindings():
    raw = _scheduled_profile()
    original = rf.validate_profile(raw)
    assert "shadow_joint" not in original
    for limits, expected in (
        ({}, dict(max_flow_lph=None, max_groups=None)),
        (dict(max_flow_lph=None, max_groups=None), dict(max_flow_lph=None, max_groups=None)),
        (dict(max_flow_lph=1, max_groups=1), dict(max_flow_lph=1.0, max_groups=1)),
        (dict(max_flow_lph=float_info.max, max_groups=32), dict(max_flow_lph=float_info.max, max_groups=32)),
        (dict(max_flow_lph=nextafter(0, 1)), dict(max_flow_lph=nextafter(0, 1), max_groups=None)),
    ):
        normalized = rf.validate_profile(raw | {"shadow_joint": limits})
        assert normalized == original | {"shadow_joint": expected}
        assert type(normalized["shadow_joint"]["max_flow_lph"]) is type(expected["max_flow_lph"])
        assert rf.validate_profile(normalized) == normalized
        assert rf.required_entities(normalized) == rf.required_entities(original)


@pytest.mark.parametrize("limits", [
    None, True, [], {"extra": 1},
    {"max_flow_lph": False}, {"max_flow_lph": True}, {"max_flow_lph": "1"},
    {"max_flow_lph": -1}, {"max_flow_lph": 0.0}, {"max_flow_lph": -0.0}, {"max_flow_lph": float("inf")},
    {"max_flow_lph": float("-inf")}, {"max_flow_lph": float("nan")}, {"max_flow_lph": 10**400},
    {"max_groups": True}, {"max_groups": False}, {"max_groups": "1"}, {"max_groups": 1.0},
    {"max_groups": -1}, {"max_groups": 0}, {"max_groups": 33},
])
def test_joint_rejects_invalid_limit_values(limits):
    with pytest.raises(ValueError):
        rf.validate_profile(_scheduled_profile() | {"shadow_joint": limits})


def test_joint_requires_schedules_and_exclusive_valve_ownership():
    raw = _scheduled_profile() | {"shadow_joint": {}}
    raw["zones"]["other"] = other = deepcopy(raw["zones"][ZONE])
    raw["circuits"]["other"] = {"valve": VALVE, "length_m": 30}
    other["paths"] = {"other": {"meters": 25, "own": True}}
    groups = other["shadow"]["groups"]
    groups["other"] = groups.pop("loop")

    with pytest.raises(ValueError, match="valves owned by multiple zones"):
        rf.validate_profile(raw)
    raw["circuits"]["other"]["valve"] = "number.other_valve"
    other["paths"]["shared"] = {"meters": 30, "own": False}
    assert rf.validate_profile(raw)["zones"]["other"]["paths"]["shared"]["own"] is False

    del other["shadow"]["schedule"]
    with pytest.raises(ValueError, match="schedule in every zone"):
        rf.validate_profile(raw)
    del other["shadow"]
    with pytest.raises(ValueError, match="schedule in every zone"):
        rf.validate_profile(raw)


def test_joint_is_opt_in_report_only_without_extra_reads_or_journal_changes(journal, monkeypatch):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    now = (NOW + 2 * MIN).astimezone(timezone(timedelta(hours=5, minutes=45)))
    raw = _scheduled_profile()
    calls, reads = [], []
    report_inputs = store.report_inputs
    calculate_plan = rf.joint_plan

    def track_inputs(*args, **kwargs):
        reads.append((args, kwargs))
        return report_inputs(*args, **kwargs)

    def track_plan(**options):
        plan = calculate_plan(**options)
        calls.append((options, plan))
        return plan

    monkeypatch.setattr(store, "report_inputs", track_inputs)
    monkeypatch.setattr(rf, "joint_plan", track_plan)
    _activate(store, bindings, raw)
    base_rows = rf._issue(store, store.room_forecast_profile(), bindings.values(), NOW)
    assert base_rows
    rf.tick(store, bindings.values(), NOW, lambda: NOW)
    reads.clear()
    base = rf.report(store, now)
    assert "shadow_joint" not in base
    assert calls == []
    (base_read,) = reads

    for limits in ({}, {"max_flow_lph": 40, "max_groups": 2}):
        _activate(store, bindings, raw | {"shadow_joint": limits})
        config = store.room_forecast_profile()
        assert rf._issue(store, config, bindings.values(), NOW) == base_rows
        rf.tick(store, bindings.values(), NOW, lambda: NOW)
        assert calls == []
        database = _database_contents(store)
        reads.clear()
        result = rf.report(store, now)
        assert reads == [base_read]
        assert result["rows"] == base["rows"]
        assert result["current"] == base["current"]
        options, plan = calls.pop()
        assert options == dict(config=config, current=result["current"], hour=NOW, now=NOW + 2 * MIN)
        assert plan["anchor"] == rf.utc_text(NOW)
        assert result["shadow_joint"] == plan
        assert _database_contents(store) == database


def test_joint_stays_empty_when_a_zone_plan_is_missing(journal, monkeypatch):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    event(store, bindings[WIN], NOW + MIN, "on")
    _activate(store, bindings, _scheduled_profile() | {"shadow_joint": {}})

    def unexpected_plan(**options):
        pytest.fail("A missing zone plan must prevent the joint plan")

    monkeypatch.setattr(rf, "joint_plan", unexpected_plan)
    result = rf.report(store, NOW + 2 * MIN)
    assert result["current"][ZONE]["shadow_plan"] is None
    assert result["shadow_joint"] is None


@pytest.mark.parametrize("start,stop,now", [
    (NOW - MIN, None, NOW),
    (NOW - MIN, NOW, NOW + 2 * MIN),
    (NOW, None, NOW + 2 * MIN),
    (NOW, NOW + MIN, NOW + 2 * MIN),
    (NOW + MIN, NOW + 2 * MIN, NOW + 3 * MIN),
])
def test_joint_blocks_pump_activity_even_with_idle_zone_plans(journal, monkeypatch, start, stop, now):
    store, bindings = journal
    event(store, bindings[VALVE], NOW - 3 * MIN, 0)
    event(store, bindings[PUMP], NOW - 2 * MIN, 0)
    event(store, bindings[ROOM], NOW - MIN, 20)
    _activate(store, bindings, _scheduled_profile() | {"shadow_joint": {}})
    event(store, bindings[PUMP], start, 100)
    if stop is not None:
        event(store, bindings[PUMP], stop, 0)

    def unexpected_plan(**options):
        pytest.fail("Pump activity must prevent the joint plan even with idle zone plans")

    monkeypatch.setattr(rf, "joint_plan", unexpected_plan)
    result = rf.report(store, now)
    assert result["current"][ZONE]["shadow_plan"] is not None
    assert result["shadow_joint"] is None


@pytest.mark.parametrize("interruption", ["gap", "unknown", "none"])
def test_joint_requires_continuous_known_pump_idle_from_hour_boundary(interruption):
    def span(start, end, value=0, unit="%"):
        return SimpleNamespace(start=start, end=end, value=value, unit=unit)

    current = {ZONE: {"shadow_plan": {"intervals": []}}}
    config = {"pump": PUMP}
    # Explicit unknown units must behave like absent coverage.
    chunks = [span(NOW - MIN, NOW + MIN), span(NOW + 2 * MIN, NOW + 3 * MIN)]
    if interruption != "gap":
        unit = "%" if interruption == "none" else "unexpected"
        chunks.insert(1, span(NOW + MIN, NOW + 2 * MIN, unit=unit))
    assert rf._joint_ready(config, current, {PUMP: chunks}, NOW, NOW + 3 * MIN) == (interruption == "none")
    assert not rf._joint_ready(config, current, {PUMP: [span(NOW, NOW + MIN)]}, NOW, NOW + MIN)
    assert not rf._joint_ready(config, current, {}, NOW, NOW)
    assert rf._joint_ready(config, current, {PUMP: [span(NOW - MIN, NOW)]}, NOW, NOW)
