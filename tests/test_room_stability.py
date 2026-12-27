"""Physical and temporal checks of the passive dwell-constrained comparison."""

from copy import deepcopy
from datetime import timedelta

import pytest

from custom_components.thermotwin.room_joint_plan import _pump
from custom_components.thermotwin.room_shadow import response_hours
from custom_components.thermotwin.room_stability import _observed, _slots, _stroke, stable_plan
from test_room_joint_plan import QUARTER, START, snapshot

OFF = [(43200, 0.)]
SETTINGS = dict(minimum_run_minutes=30, minimum_pause_minutes=15, opening_minutes=3,
                closing_minutes=3, switch_tolerance_k=.05)


def history(minutes, value=1):
    return [(43200 - minutes * 60, 1 - value), (minutes * 60, value)]


def case(request, *, now=START, hour=START, pump=OFF, a=OFF, b=OFF, bases=(19., 19.), **settings):
    cfg = snapshot()["config"]
    cfg["shadow_joint"] = dict(rolling=True, max_flow_lph=None, max_groups=None, stability=SETTINGS | settings)
    states, rows = {}, {}
    for key, command, base in zip("ab", (a, b), bases):
        states[key] = dict(pump_history=pump, valves={key: command}, window="closed", vent=dict(status="unknown"))
        rows[key] = dict(baseline_c=[base] * 48, elapsed_delta_k=[0.] * 48)
    slots = [set(request.get(q, "")) for q in range(96)]
    refs = {"a": 100., "b": 80.}
    ref = _pump(slots, hour, refs) | dict(group_flow_lph=refs, zones=rows, calculated_at=now.isoformat())
    return dict(config=cfg, snapshots=states, reference=ref, hour=hour, now=now)


def test_common_valve_travel_reverses_and_includes_only_pumped_overlap():
    pos, aperture = _stroke(0., 1., 90, SETTINGS)
    assert (pos, aperture) == pytest.approx((.5, .25))
    assert _stroke(pos, 0., 180, SETTINGS) == pytest.approx((0., .125))
    position, pulses = _observed(history(3), history(2), 180, SETTINGS)
    assert position == 1.
    assert pulses[0] == pytest.approx((1 / 60, 3 / 60, 2 / 3))
    assert _observed(history(10), OFF, 600, SETTINGS) == (1., [])


def test_observed_travel_replaces_command_heat_instead_of_adding_to_it():
    args = case({}, now=START + QUARTER, pump=history(15), a=history(15))
    row = args["reference"]["zones"]["a"]
    raw = [.5 * response_hours(0, .25, h) for h in range(1, 49)]
    row.update(elapsed_delta_k=raw, baseline_c=[19 + v for v in raw])
    stable = stable_plan(**args)["zones"]["a"]
    assert stable["elapsed_delta_k"] == pytest.approx([.9 * v for v in raw])
    assert stable["baseline_c"] == pytest.approx([19 + .9 * v for v in raw])
    assert stable["minutes"] == 15


def test_minimum_runs_pause_and_last_block_are_checked_for_each_valve_and_pump():
    args = case({0: "a", 3: "b", 4: "ab", 95: "a"}, minimum_pause_minutes=30)
    s = stable_plan(**args)
    assert _slots(s, START)[:6] == [set("a"), set("a"), set(), set(), set("ab"), set("ab")]
    assert not _slots(s, START)[95]
    assert (s["starts"], s["pump_minutes"], s["parallel_minutes"]) == (2, 60, 30)
    assert s["stability"]["valve_starts"] == 3
    for changes in (dict(a=history(14, 0)), dict(pump=history(14, 0))):
        assert not _slots(stable_plan(**case({0: "a"}, **changes)), START)[0]
    assert _slots(stable_plan(**case({0: "a"}, a=history(15, 0), pump=history(15, 0))), START)[0]


def test_continuation_counts_elapsed_runtime_but_contact_and_ceiling_override_it():
    args = case({}, pump=history(17), a=history(12))
    s = stable_plan(**args)
    assert s["pump_minutes"] == 30
    assert s["stability"]["unmet_run_groups"] == []
    assert not s["stability"]["pump_run_interrupted"]
    for flag in ("window", "ceiling", "expected"):
        bad = deepcopy(args)
        if flag == "window":
            bad["snapshots"]["a"]["window"] = "open"
        elif flag == "ceiling":
            bad["reference"]["zones"]["a"]["baseline_c"][34] = 22.
        else:
            bad["snapshots"]["a"]["vent"] = dict(status="expected", threshold_at=START.isoformat(),
                                                  duration_min=10, drop_k=1, recovery_k=.5)
        denied = stable_plan(**bad)
        assert not denied["intervals"]
        assert denied["stability"]["unmet_run_groups"] == ["a"]
        assert denied["stability"]["pump_run_interrupted"]


def test_closing_group_requires_flow_headroom_and_transfers_heat_only_if_pump_continues():
    opts = case({0: "a", 1: "b"}, minimum_run_minutes=15, closing_minutes=6)
    opts["config"]["shadow_joint"]["max_flow_lph"] = 180.
    s = stable_plan(**opts)
    assert s["starts"] == 1
    assert s["zones"]["a"]["effective_minutes"] == pytest.approx(13.5 + 3.)
    assert s["zones"]["b"]["effective_minutes"] == pytest.approx(13.5)
    assert s["zones"]["a"]["delta_k"][5] == pytest.approx(
        .5 * (.9 * response_hours(0, .25, 6) + .2 * response_hours(.25, .5, 6)))
    for limit in (dict(max_flow_lph=179.99), dict(max_groups=1)):
        capped = deepcopy(opts)
        capped["config"]["shadow_joint"].update(limit)
        limited = stable_plan(**capped)
        assert limited["zones"]["b"]["minutes"] == 0
        assert limited["zones"]["a"]["effective_minutes"] == pytest.approx(13.5)
    opts["reference"]["group_flow_lph"]["a"] = None
    assert stable_plan(**opts)["zones"]["a"]["minutes"] == 0


def test_prior_comparison_tracks_absolute_quarter_and_invalidates_changed_or_stale_profile():
    earlier = case({4: "a"}, now=START + 3 * QUARTER, minimum_run_minutes=15)
    prior = stable_plan(**earlier)
    t = START + 4 * QUARTER
    opts = case({1: "a"}, hour=t, now=t, minimum_run_minutes=15)
    saved = deepcopy(prior)
    s = stable_plan(**opts, previous=prior)
    assert s["stability"]["previous_used"] and s["stability"]["previous_groups"] == ["a"]
    assert s["zones"]["a"]["next_groups"] == ["a"] and not s["stability"]["revised"]
    assert prior == saved
    for wrong in (t + QUARTER, t - QUARTER - timedelta(microseconds=1)):
        assert not stable_plan(**opts, previous=prior | {"calculated_at": wrong.isoformat()})["stability"]["previous_used"]
    opts["config"]["signal_ids"] = {"sensor.example": "replacement"}
    assert not stable_plan(**opts, previous=prior)["stability"]["previous_used"]


def test_stability_tolerance_preserves_met_minima_and_never_credits_an_unexecuted_plan():
    def compare(base, tolerance):
        opts = case({0: "a"}, bases=(base, 19), minimum_run_minutes=15, switch_tolerance_k=tolerance)
        idle = stable_plan(**case({}, minimum_run_minutes=15, switch_tolerance_k=tolerance))
        return stable_plan(**opts, previous=idle)

    held = compare(19.2, .1)
    assert not held["intervals"] and held["zones"]["a"]["delta_k"] == [0] * 48
    assert compare(19.2, 0)["stability"]["revised"]
    assert compare(18.999, .1)["stability"]["revised"]
    previous = stable_plan(**case({0: "a"}))
    empty = stable_plan(**case({}), previous=previous)
    assert empty["stability"]["revised"] and empty["pump_minutes"] == 0
    assert stable_plan(**(case({}) | {"reference": None}), previous=previous) is None


def test_unfinished_valve_is_reported_even_when_the_pump_must_stay_off():
    s = stable_plan(**case({}, a=history(4), pump=history(2, 0)))
    assert not s["intervals"]
    assert s["stability"]["unmet_run_groups"] == ["a"]
    assert not s["stability"]["pump_run_interrupted"]


def test_hold_to_next_boundary_advances_dwell_travel_and_heat_without_counting_a_plan_block():
    now = START + timedelta(minutes=1)
    args = case({}, now=now, pump=history(20), a=history(20))
    s = stable_plan(**args)
    assert s["stability"]["bridge_minutes"] == 14
    assert not s["stability"]["unmet_run_groups"] and not s["intervals"]
    row = s["zones"]["a"]
    for i in range(48):
        assert row["bridge_delta_k"][i] == pytest.approx(.5 * response_hours(1 / 60, .25, i + 1))
        assert row["elapsed_delta_k"][i] == pytest.approx(.5 * response_hours(0, 1 / 60, i + 1))
    # With one minute of valve travel so far, the next block already starts fully open.
    s = stable_plan(**case({1: "a"}, now=now, pump=history(1), a=history(1)))
    assert s["zones"]["a"]["effective_minutes"] == pytest.approx(15)
    assert s["pump_minutes"] == 15


@pytest.mark.parametrize("requested,b,pump", [
    ({}, history(5), history(5)),
    ({0: "b", 1: "b"}, OFF, history(5)),
    ({0: "ab", 1: "b"}, OFF, history(5)),
    ({0: "b", 1: "b"}, OFF, history(20, 0)),
])
def test_longer_pump_commitment_can_cover_a_shorter_thermally_limited_valve(requested, b, pump):
    args = case(requested, a=history(20), b=b, pump=pump, bases=(21.9, 19.))
    s = stable_plan(**args)
    assert s["stability"]["unmet_run_groups"] == []
    assert _slots(s, START)[:2] == [set("ab"), set("b")]
    assert max(s["zones"]["a"]["delta_k"]) <= .1


def test_independent_transit_valve_must_be_proven_closed_before_planning():
    opts = case({0: "a"})
    assert stable_plan(**opts)["pump_minutes"] == 30  # A second path on the same valve.
    opts["config"]["circuits"]["transit"] = dict(valve="separate", flow_lph=80)
    for seconds in (None, 0, 179.99, 180):
        for state in opts["snapshots"].values():
            state["other_closed_seconds"] = seconds
        s = stable_plan(**opts)
        assert bool(s) == (seconds == 180)


def _after_airing(*, indoor=18., before=18.5, minutes=60, since=10, now=START + QUARTER, **kw):
    args = case({}, now=now, bases=(indoor, 20.), ventilation_recovery_minutes=minutes, **kw)
    for z, row in args["snapshots"].items():
        row.update(vent_indoor_c=indoor if z == "a" else 20., vent_dip_k=None, last_window_closed_at=None)
    args["snapshots"]["a"].update(window="recovery", last_window_closed_at=now - timedelta(minutes=since),
                                  vent_dip_k=before - indoor if before is not None else None)
    return args


def test_recovery_retains_old_minimum_gap_and_checks_exact_deadline():
    args = _after_airing()
    original = deepcopy(args)
    plan = stable_plan(**args)
    assert args == original
    assert plan["stability"]["reference_valve_starts"] == 0
    row = plan["zones"]["a"]
    check = row["recovery"]
    assert check["status"] == "observed"
    assert check["deadline"] == "2026-01-01T01:05:00Z"
    assert check["allowed_kh"] == pytest.approx(.5)
    assert row["min_gap_kh"] == pytest.approx(sum(max(0., 1 - v) for v in row["delta_k"][:24]) - .5)
    assert 0 < check["gap_k"] < 1 and row["next_groups"] == ["a"]
    assert "recovery" not in plan["zones"]["b"]
    for since, before in ((15, 20.), (10, None)):
        row = stable_plan(**_after_airing(since=since, before=before))["zones"]["a"]
        assert row["recovery"]["allowed_kh"] == 0
    due = stable_plan(**_after_airing(since=60))["zones"]["a"]["recovery"]
    assert due["gap_k"] == pytest.approx(1.)
    # Only three minutes of a fifteen-minute opening have elapsed at the deadline.
    partial = stable_plan(**_after_airing(indoor=18.99995, before=19., since=57, opening_minutes=15))
    assert 0.000028 < partial["zones"]["a"]["recovery"]["gap_k"] < .00005
    assert "recovery" not in stable_plan(**_after_airing(since=61))["zones"]["a"]


def test_recovery_respects_pump_pause_windows_and_unknown_ventilation_duration():
    args = _after_airing(pump=history(1, 0), minimum_pause_minutes=60)
    row = stable_plan(**args)["zones"]["a"]
    assert row["next_groups"] == [] and row["recovery"]["gap_k"] == pytest.approx(1.)
    state = args["snapshots"]["a"]
    state["window"] = "open"
    row = stable_plan(**args)["zones"]["a"]
    assert row["minutes"] == 0
    assert row["recovery"] == dict(status="open", deadline=None, gap_k=None, allowed_kh=0)
    state.update(last_window_closed_at=None, window="closed", vent=dict(
        status="expected", threshold_at=START.isoformat(), duration_min=None, drop_k=1., recovery_k=.2))
    check = stable_plan(**args)["zones"]["a"]["recovery"]
    assert check == dict(status="unknown", deadline=None, gap_k=None, allowed_kh=0)


def test_predicted_close_relaxes_only_the_dip_and_never_uses_cooling_for_ceiling():
    args = _after_airing(indoor=19., before=19., now=START)
    state = args["snapshots"]["a"]
    state.update(window="closed", last_window_closed_at=None, vent=dict(
        status="due", threshold_at=START.isoformat(), duration_min=30, drop_k=2., recovery_k=.5))
    args["config"]["zones"]["a"]["shadow"]["schedule"]["periods"][0]["maximum_c"] = 19.
    plan = stable_plan(**args)
    row = plan["zones"]["a"]
    check = row["recovery"]
    assert check["status"] == "expected" and check["deadline"] == "2026-01-01T01:30:00Z"
    assert check["gap_k"] == pytest.approx(1.5)
    assert check["allowed_kh"] == pytest.approx(1.4375)
    assert row["minutes"] == 0 and not plan["intervals"]
    assert row["min_gap_kh"] > 0


def test_point_response_matches_hourly_model_and_excludes_late_heating():
    from custom_components.thermotwin.room_shadow import instantaneous_response

    assert instantaneous_response(1., 1.25, 1.) == instantaneous_response(1., 1., 2.) == 0
    for end in (1, 2, 24):
        avg = sum(instantaneous_response(.25, .75, end - 1 + (i + .5) / 1000)
                  for i in range(1000)) / 1000
        assert avg == pytest.approx(response_hours(.25, .75, end), abs=1.e-8)
