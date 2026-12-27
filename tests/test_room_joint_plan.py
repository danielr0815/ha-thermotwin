"""Joint pump accounting, flow limits and delayed temperature effects."""
from datetime import datetime, timedelta, timezone

import pytest

from custom_components.thermotwin.room_heat_plan import heat_plan
from custom_components.thermotwin.room_joint_plan import joint_plan
from custom_components.thermotwin.room_shadow import HORIZONS, response_hours

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
QUARTER = timedelta(minutes=15)


def band(hour=0, nominal=20, maximum=22):
    return dict(hour=hour, minimum_c=nominal - 1, nominal_c=nominal, maximum_c=maximum, grace_hours=0)


def snapshot(*, second_flow=60, periods=None, bases=(19, 19), gains=(.5, .5), air=None, now=START):
    circuits = {
        "a": dict(valve="v1", flow_lph=40), "share": dict(valve="v1", flow_lph=second_flow),
        "b": dict(valve="v2", flow_lph=80),
    }
    config = dict(zones={}, circuits=circuits, shadow_joint={})
    current = {}
    for key, base, gain in zip(("a", "b"), bases, gains):
        groups = {key: dict(gain_k_per_h=gain)}
        sched = dict(timezone="UTC", periods=periods or [band()])
        config["zones"][key] = dict(shadow=dict(schedule=sched, groups=groups))
        vent = air or dict(status="unknown")
        plan = heat_plan(schedule=sched, baseline=dict.fromkeys(HORIZONS, base),
                         groups=groups, hour=START, now=now, ventilation=vent)
        current[key] = dict(shadow_plan=plan, ventilation={"3": vent})
    return dict(hour=START, now=now, config=config, current=current)


def test_one_pump_two_groups_three_branches():
    opts = snapshot()
    opts["config"]["shadow_joint"] = dict(max_flow_lph=180)
    plan = joint_plan(**opts)
    assert plan["group_flow_lph"] == {"a": 100, "b": 80}
    assert plan["peak_lph"] == 180
    assert plan["pump_minutes"] == plan["parallel_minutes"] == plan["zones"]["a"]["minutes"] > 0
    assert plan["volume_l"] == pytest.approx(180 * plan["pump_minutes"] / 60)
    assert all(r["groups"] == ["a", "b"] for r in plan["intervals"])
    assert plan["independent_minutes"] == plan["pump_minutes"]
    assert joint_plan(**snapshot(bases=(23, 23)))["volume_l"] == 0


@pytest.mark.parametrize("limits", [dict(max_groups=1), dict(max_flow_lph=179.99)])
def test_shared_limits_and_starts_across_group_changes(limits):
    opts = snapshot()
    opts["config"]["shadow_joint"] = limits
    plan = joint_plan(**opts)
    assert plan["parallel_minutes"] == 0
    assert plan["pump_minutes"] == sum(z["minutes"] for z in plan["zones"].values())
    assert plan["starts"] < len(plan["intervals"])
    assert plan["starts"] == 1 + sum(prev["end"] != cur["start"]
                                     for prev, cur in zip(plan["intervals"], plan["intervals"][1:]))
    assert plan["peak_lph"] == 100
    assert all(z["minutes"] > 0 for z in plan["zones"].values())


def test_unknown_branch_not_treated_as_zero_or_given_a_default():
    opts = snapshot(second_flow=None)
    plan = joint_plan(**opts)
    assert plan["group_flow_lph"]["a"] is None
    assert plan["volume_l"] is plan["peak_lph"] is None
    assert any(r["flow_lph"] is None for r in plan["intervals"])
    opts["config"]["shadow_joint"] = dict(max_flow_lph=500)
    bounded = joint_plan(**opts)
    assert bounded["blocked_groups"] == ["a"]
    assert bounded["zones"]["a"]["minutes"] == 0
    assert bounded["zones"]["a"]["nominal_gap_kh"] == 24
    assert bounded["peak_lph"] == 80 and bounded["volume_l"] > 0


def test_second_day_upper_limit_prevents_late_pulses():
    opts = snapshot(periods=[band(6, 17, 18), band(7, 20)], bases=(18, 18))
    result = joint_plan(**opts)
    # The independent solver only sees the first occurrence of the 06:00 cap.
    assert result["independent_minutes"] > 0 and result["pump_minutes"] == 0
    assert all(z["min_gap_kh"] > 0 and z["peak_tail_k"] == 0 for z in result["zones"].values())
    hot = joint_plan(**snapshot(bases=(23, 23)))
    assert hot["zones"]["a"]["tail_excess_k"] == 1 and not hot["intervals"]


def test_full_tail_matches_interval_integral_and_respects_opening():
    air = dict(status="expected", threshold_at=(START + 3 * QUARTER).isoformat(),
               duration_min=25, drop_k=1, recovery_k=.3)
    plan = joint_plan(**snapshot(now=START + timedelta(minutes=2), air=air))
    assert plan["intervals"]
    expected = [0.] * 48
    for part in plan["intervals"]:
        first, end = [(datetime.fromisoformat(part[k]) - START) / QUARTER for k in ("start", "end")]
        assert 1 <= first < end <= 96 and (end <= 3 or first >= 5)
        if "a" in part["groups"]:
            for h in range(1, 49):
                expected[h - 1] += .5 * response_hours(first / 4, end / 4, h)
    a = plan["zones"]["a"]
    assert a["delta_k"] == pytest.approx(expected, abs=1e-10)
    assert expected[-1] > 0
    assert a["peak_tail_k"] == pytest.approx(max(expected[24:]))
    peak_hour = expected.index(max(expected[24:]), 24) + 1
    assert datetime.fromisoformat(a["peak_tail_at"]) == START + timedelta(hours=peak_hour)
    assert max(expected) <= 3


def test_bundling_improves_union_without_increasing_gaps_or_starts():
    opts = snapshot(bases=(18, 18), gains=(.43, .52), periods=[band(0, 18), band(10, 20), band(19, 18)])
    before = joint_plan(bundle=False, **opts)
    after = joint_plan(**opts)
    assert after["pump_minutes"] < before["pump_minutes"]
    assert after["starts"] <= before["starts"]
    for key, zone in after["zones"].items():
        old = before["zones"][key]
        assert zone["minutes"] == old["minutes"]
        assert zone["min_gap_kh"] <= old["min_gap_kh"]
        assert zone["nominal_gap_kh"] <= old["nominal_gap_kh"]
    opts["config"]["zones"] = dict(reversed(opts["config"]["zones"].items()))
    assert joint_plan(**opts) == after


def test_joint_requires_one_common_time_reference():
    opts = snapshot()
    assert joint_plan(**(opts | dict(now=START + timedelta(hours=1)))) is None
    opts["current"]["b"]["shadow_plan"]["anchor"] = "2026-01-02T00:00:00Z"
    assert joint_plan(**opts) is None
    del opts["current"]["b"]
    assert joint_plan(**opts) is None
