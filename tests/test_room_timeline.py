"""Minute-resolved weekly goals, temporary exceptions and passive plans."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json

import pytest

from custom_components.thermotwin import comfort, room_forecast
from custom_components.thermotwin.room_heat_plan import heat_plan
from custom_components.thermotwin.room_joint_plan import joint_plan
from custom_components.thermotwin.room_shadow import HORIZONS, instantaneous_response
from custom_components.thermotwin.room_stability import stable_plan
from test_room_joint_plan import START, snapshot
from test_room_stability import case
from test_room_thermal import MIN, NOW, ROOM, ZONE, event, journal
from test_shadow import PUMP, _activate, _profile
from test_shadow_schedule import _database_contents


def point(clock, nominal=18, *, low=1, high=6, grace=0, days=tuple(range(1, 8))):
    return dict(id="p" + clock.replace(":", ""), local_time=clock, weekdays=list(days),
                nominal_c=nominal, minimum_offset_k=low, maximum_offset_k=high, grace_minutes=grace)


def state(*points, tz="UTC"):
    raw = _profile()
    original = comfort.initial(raw, tz)
    config = deepcopy(original["config"])
    config["zones"][ZONE]["points"] = list(points)
    return comfort.change(original, "save", config, START)


def schedule(program):
    return dict(timezone=program["timezone"], periods=comfort.WeeklyPeriods(program, ZONE))


def plan(program, gain=1., *, hour=START, now=None, base=18., indoor=None, ventilation=None):
    return heat_plan(schedule=schedule(program), baseline=dict.fromkeys(HORIZONS, base),
                     groups={"a": dict(gain_k_per_h=gain)}, hour=hour, now=now or hour, indoor=indoor,
                     ventilation=ventilation or {"status": "unknown"})


def joint(program, *, gain=1., base=18., bundle=True):
    opts = snapshot(bases=(base, base), gains=(gain, gain))
    opts["config"]["zones"]["a"]["shadow"]["schedule"] = schedule(program)
    opts["current"]["a"]["shadow_plan"] = plan(program, gain, base=base)
    return joint_plan(**opts, bundle=bundle)


def test_short_band_grace_and_duration_weighted_deficits_without_new_measurements():
    program = state(point("00:00"), point("08:07", 20, grace=11), point("08:31"))
    idle = plan(program, 0)
    assert idle["timeline_method"] == "interpolated" and len(idle["rows"]) == 24
    assert {row["nominal_c"] for row in idle["rows"]} == {18}
    early, due = idle["timeline"][1:3]
    assert early["start"] == "2026-01-01T08:07:00Z"
    assert early["end"] == due["start"] == "2026-01-01T08:18:00Z"
    assert due["end"] == "2026-01-01T08:31:00Z"
    assert early["min_gap_k"] == 1 and not early["nominal_due"] and not early["nominal_gap_k"]
    assert due["nominal_due"] and due["nominal_gap_k"] == 2
    blocked = joint(program, gain=0)["zones"]["a"]
    assert blocked["min_gap_kh"] == pytest.approx(24 / 60)
    assert blocked["nominal_gap_kh"] == pytest.approx(26 / 60)
    active = plan(program)
    assert datetime.fromisoformat(active["intervals"][0]["start"]) < START + 487 * MIN
    assert active["timeline"][1]["min_gap_k"] == 0
    before, after = (joint(program, bundle=b)["zones"]["a"] for b in (False, True))
    assert after["min_gap_kh"] <= before["min_gap_kh"] < blocked["min_gap_kh"]
    assert after["nominal_gap_kh"] <= before["nominal_gap_kh"]
    assert len(after["delta_k"]) == 48
    json.dumps(after, allow_nan=False)


def test_off_grid_start_interpolates_from_the_reading_to_the_next_future_midpoint():
    program = state(point("00:00", 19, low=0), point("00:51", 20, low=0))
    result = plan(program, gain=0, now=START + 45 * MIN, base=20., indoor=18.)
    first, second = result["timeline"][:2]
    assert first["start"] == "2026-01-01T00:45:00Z"
    assert first["min_gap_k"] == 1
    assert second["min_gap_k"] == pytest.approx(2 * (1 - 6 / 45))


def test_manual_override_ends_exclusively_and_supersedes_intermediate_weekly_deadlines():
    program = state(point("00:00"), point("00:12", 19, grace=4), point("00:28", 20))
    start = START + 10 * MIN + timedelta(seconds=3)
    end = start + 7 * MIN
    changed = comfort.change(program, "override", dict(zone=ZONE, nominal_c=22, minimum_offset_k=1,
                                                       maximum_offset_k=2, end=end.isoformat()), start)
    result = plan(changed, 0, now=start)
    first, second = result["timeline"][:2]
    assert first["source"] == "manual" and first["nominal_c"] == 22
    assert first["start"] == "2026-01-01T00:10:03Z"
    assert first["end"] == second["start"] == "2026-01-01T00:17:03Z"
    assert first["min_gap_kh"] == pytest.approx(3 * 7 / 60)
    assert second["nominal_due"] and second["source"] == "weekly" and second["nominal_c"] == 19
    assert plan(changed, now=end)["timeline"][0]["source"] == "weekly"


def test_one_minute_preset_cannot_receive_heat_from_later_quarters():
    program = state(point("00:00"))
    config = deepcopy(program["config"])
    config["zones"][ZONE]["presets"] = [dict(
        id="event", name="Event", mode="delta", delta_k=2, nominal_c=20, minimum_offset_k=1,
        maximum_offset_k=1, duration_minutes=1, end_time=None,
    )]
    program = comfort.change(program, "save", config, START)
    active = comfort.change(program, "start", dict(zone=ZONE, preset="event"), START + 3 * MIN, signal=True)
    result = plan(active, now=START + 3 * MIN)
    assert result["intervals"] == []
    first = result["timeline"][0]
    assert first["source"] == "signal" and first["min_gap_k"] == 1
    assert first["nominal_gap_kh"] == pytest.approx(2 / 60)


def test_two_minute_maximum_restricts_current_day_and_the_joint_thermal_tail():
    cap = point("10:08", 18, high=0)
    request = point("07:01", 20)
    end = point("09:43")
    program = state(point("00:00"), request, end, cap, point("10:10"))
    assert plan(program)["intervals"] == []
    assert joint(program)["zones"]["a"]["minutes"] == 0
    tail = state(point("00:00"), request, end, cap | {"weekdays": [5]}, point("10:10"))
    assert plan(tail)["intervals"]
    limited = joint(tail)["zones"]["a"]
    assert limited["minutes"] == 0 and limited["peak_tail_k"] == 0
    assert joint(tail, base=19.)["zones"]["a"]["tail_excess_k"] == 1


@pytest.mark.parametrize("date,expected", [
    ("2026-03-29", [("01:00", "01:10")]),
    ("2026-10-25", [("00:35", "00:45"), ("01:35", "01:45")]),
])
def test_civil_transitions_and_grace_use_distinct_elapsed_instants(date, expected):
    program = state(point("00:00"), point("02:35", 21, grace=10), point("03:20"), tz="Europe/Berlin")
    hour = datetime.fromisoformat(date).replace(tzinfo=UTC)
    rows = plan(program, 0, hour=hour)["timeline"]
    assert [(r["start"][11:16], r["end"][11:16]) for r in rows if not r["nominal_due"]] == expected


def test_stable_travel_uses_only_elapsed_stroke_at_a_deadline_and_retains_attained_minimum():
    program = state(point("00:00"), point("00:03", 18.00001, low=0), point("00:07"))
    args = case({0: "a"}, bases=(18., 20.), minimum_run_minutes=15, opening_minutes=3)
    args["config"]["zones"]["a"]["shadow"]["schedule"] = schedule(program)
    previous = stable_plan(**(args | {"reference": case({}, bases=(18., 20.))["reference"]}))
    result = stable_plan(**args, previous=previous)
    assert result["zones"]["a"]["minutes"] == 15
    assert result["zones"]["a"]["timeline"][1]["min_gap_k"] == 0
    assert result["stability"]["revised"]
    # A deadline in the opening ramp must not receive the full quarter's aperture.
    early = state(point("00:00"), point("00:01", 19, low=0), point("00:02"))
    args["config"]["zones"]["a"]["shadow"]["schedule"] = schedule(early)
    row = stable_plan(**args)["zones"]["a"]["timeline"][1]
    assert row["min_gap_k"] == pytest.approx(1 - .5 * instantaneous_response(0, .25, 1 / 60) / 6)


def test_ventilation_relief_and_interpolation_never_grant_extra_ceiling():
    program = state(point("00:00", 19, high=0), point("00:08", 19, low=0, high=0))
    air = dict(status="expected", threshold_at=(START + 4 * MIN).isoformat(),
               duration_min=12, drop_k=2, recovery_k=1)
    result = plan(program, base=19., indoor=20., ventilation=air)
    assert not result["intervals"]
    assert result["timeline"][1]["min_gap_k"] > 1
    args = case({}, bases=(19., 20.), ventilation_recovery_minutes=20)
    for s in args["snapshots"].values():
        s.update(vent_indoor_c=19., vent_dip_k=None, last_window_closed_at=None)
    args["snapshots"]["a"]["vent"] = air
    args["config"]["zones"]["a"]["shadow"]["schedule"] = schedule(program)
    summary = stable_plan(**args)["zones"]["a"]
    assert summary["recovery"]["deadline"] == "2026-01-01T00:36:00Z"
    assert summary["minutes"] == 0 and summary["timeline"][1]["min_gap_k"] < 2


def test_pilot_limits_are_ephemeral_and_require_a_response_and_weekly_program(journal):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    options = dict(maximum_groups=1, maximum_flow_lph=None)
    profile = _profile()
    program = state(point("00:00", 21), point("13:05", 22))
    _activate(store, bindings, profile)
    assert "shadow_rolling" not in room_forecast.report(store, NOW + MIN, pilot_limits=options)
    before = _database_contents(store)
    report = room_forecast.report(store, NOW + MIN, comfort_state=program, pilot_limits=options)
    assert report["shadow_rolling"]["max_groups"] == 1
    assert report["shadow_rolling"]["zones"][ZONE]["timeline"]
    assert "shadow_joint" not in report["profile"] and _database_contents(store) == before
    del profile["zones"][ZONE]["shadow"]
    _activate(store, bindings, profile)
    without = room_forecast.report(store, NOW + MIN, comfort_state=program, pilot_limits=options)
    assert "shadow_rolling" not in without and "shadow_plan" not in without["current"][ZONE]
