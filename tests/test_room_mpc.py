"""Counterexamples for the passive shared-pump MPC, independent of HA."""

from copy import deepcopy
import json

import pytest

from custom_components.thermotwin.room_mpc import _objective, grid_for, solve
from custom_components.thermotwin.room_mpc_physics import END, normalize, replay
from custom_components.thermotwin.room_mpc_score import Reference
from custom_components.thermotwin.room_shadow import instantaneous_response


def inputs(keys="a"):
    zones = {k: dict(base=[19.] * (END + 1), loss=[0.] * (END + 1),
                     bands=[(0, 19., 20., 21.)], blocked=False) for k in keys}
    groups = {k: dict(zone=k, gains={k: .5}, flow_lph=100., spread_k=12.,
                      on=False, age_min=60., position=0.) for k in keys}
    stability = dict(minimum_run_minutes=15, minimum_pause_minutes=15, opening_minutes=3, closing_minutes=6)
    return dict(zones=zones, groups=groups, limits=dict(stability=stability), pump=dict(on=False, age_min=60.))


def test_grid_events_and_time_weighted_error():
    grid = sorted(grid_for("adaptive"))
    assert len(grid) == 175
    for start, stop, step in ((0, 60, 1), (60, 180, 5), (180, 360, 10),
                              (360, 720, 15), (720, 1440, 30), (1440, END, 60)):
        assert [t for t in grid if start <= t < stop] == list(range(start, stop, step))
    args = inputs()
    room = args["zones"]["a"]
    room.update(blocked=True, events=[328.25, 333.9], bands=[(0, None, None, 25), (782.25, 20., 21., 25), (796.5, None, None, 25)])
    result = solve(**args)
    assert result["status"] == "blocked" and result["minute_verified"]
    assert {328.25, 333.9, 782.25, 796.5} <= set(result["grid"])
    assert result["score"]["min_gap_kh"] == pytest.approx(14.25 / 60)
    assert result["score"]["nominal_error_k2h"] == pytest.approx(4 * 14.25 / 60)


def test_stroke_reversal_shared_pump_and_fixed_stage_energy():
    args = inputs("ab")
    args["groups"]["a"].update(position=.5, gains={"a": .5, "b": .1})
    args["groups"]["b"].update(flow_lph=80., spread_k=8.)
    seq = normalize([(0, 15, "a"), (15, 30, "b")])
    result = replay(seq, **args)
    assert result.pump_intervals == [dict(start=0, end=30, percent=100)]
    assert {1.5, 15, 18, 21} <= result.edges
    a, b = result.pulses
    assert a["effective_minutes"] == pytest.approx(15 - .375 + 3)
    assert b["effective_minutes"] == pytest.approx(15 - 1.5)
    assert result.energy_wh == pytest.approx(1.163 * (100 * 12 * 17.625 + 80 * 8 * 13.5) / 60)
    assert (15, 21, .1, 0.) in result.heat["b"]
    # Pump off in the gap. A prior closing valve loses its last half stroke
    # without transferring heat, then contributes only until it is shut.
    result = replay(((3, 18, "b"),), **args)
    assert not result.residual_minutes
    result = replay(((1, 16, "b"),), **args)
    assert result.residual_minutes == pytest.approx({"a": 1 / 3})
    assert result.energy_wh == pytest.approx(result.pulses[0]["wh"] + 1.163 * 100 * 12 / 180)


def test_hydraulic_limits_locks_dwell_and_unknown_energy():
    args = inputs("ab")
    seq = ((0, 15, "a"), (15, 30, "b"))
    for constraint in (dict(max_groups=1), dict(max_flow_lph=199.99)):
        assert replay(seq, **(args | dict(limits=args["limits"] | constraint))) is None
    args["groups"]["a"]["flow_lph"] = None
    assert replay(seq, **args).energy_wh is None
    args["limits"]["max_flow_lph"] = 200
    assert replay(seq, **args) is None
    args["groups"]["a"].update(flow_lph=100., spread_k=None)
    assert replay(seq, **args).pulses[0]["wh"] is None
    assert replay(((0, 14, "a"),), **args) is None
    assert replay(((0, 15, "a"), (29, 45, "b")), **args) is None  # pump pause
    assert replay(((0, 15, "a"), (0, 45, "b"), (29, 44, "a")), **args) is None  # valve pause
    assert replay(((0, 15, "a"), (0, 45, "b"), (30, 45, "a")), **args)
    args["zones"]["a"]["blocked"] = True
    args["groups"]["a"]["position"] = .5
    assert replay(((1, 16, "b"),), **args) is None
    assert replay(((3, 18, "b"),), **args)
    args["groups"]["b"]["gains"]["a"] = .1
    assert replay(((3, 18, "b"),), **args) is None


def test_continuous_response_peak_and_terminal_afterheat():
    room = inputs()["zones"]["a"]
    ref = Reference(room)
    heat = [(0, 60, 1., 1.)]
    coarse = ref.score(heat, grid_for("adaptive"))
    fine = ref.score(heat, grid_for("minute"), export=True)
    assert coarse["peak_at"] == pytest.approx(fine["peak_at"])
    assert 60 < fine["peak_at"] < END and fine["peak_at"] not in grid_for("adaptive")
    for minute in (0, 1, 15, 60, 90, 660, END):
        assert fine["dry"][minute] == pytest.approx(19 + instantaneous_response(0, 1, minute / 60))
    room["bands"] = [(0, 18, 19.5, fine["peak_c"] - 1e-8)]
    assert Reference(room).score(heat, grid_for("adaptive"))["added_excess_k"] > 0
    room["bands"] = [(0, 18, 19, 19.2)]
    tail = Reference(room).score([(END - 60, END, 1., 1.)], grid_for("adaptive"))
    assert tail["max_excess_k"] == 0 and tail["added_excess_k"] > .3 and tail["tail_peak_at"] > END


def test_dry_ceiling_for_coupled_room_and_minute_recheck():
    args = inputs("ab")
    del args["groups"]["b"]
    args["groups"]["a"]["gains"]["b"] = .5
    other = args["zones"]["b"]
    other.update(loss=[2.] * (END + 1), bands=[(0, None, None, 21.), (1703.5, None, None, 19.),
                                             (1703.75, None, None, 21.)])
    result = solve(**args)
    assert result["pulses"] and result["pulses"][0]["start"] < 1703.5
    assert result["minute_verified"] and result["minute_checks"] > 1
    b = result["zones"]["b"]
    assert b["dry"][1703] > 19 and b["air"][1703] == pytest.approx(b["dry"][1703] - 2)
    assert b["max_excess_k"] > 0 and b["added_excess_k"] == 0
    # In the same room a direct pulse does consume the remaining headroom.
    ref = Reference(other)
    transit = [(0, 60, .5, .5)]
    direct = [(0, 30, .1, .1)]
    grid = grid_for("minute") | ref.events
    assert ref.score(transit, grid, direct=[])["added_excess_k"] == 0
    assert ref.score(transit + direct, grid, direct=direct)["added_excess_k"] > 0
    for z, row in result["zones"].items():
        assert len(row["dry"]) == len(row["air"]) == END + 1
        assert max(row["dry"]) <= 21 and row["added_excess_k"] < 1e-9
        seq = tuple((p["start"], p["end"], p["group"]) for p in result["pulses"])
        thermal = replay(seq, **args).heat[z]
        ref = Reference(args["zones"][z])
        fine = ref.score(thermal, grid_for("minute") | ref.events, export=True)
        assert row["dry"] == pytest.approx(fine["dry"])


    # A mandatory final minute and subsequent closing stroke in the transit
    # room are not discretionary heat. They cannot veto the other zone.
    args = inputs("ab")
    args["groups"]["a"]["gains"]["b"] = .4
    args["zones"]["a"]["bands"] = [(0, 20, 20.5, 22)]
    args["zones"]["b"]["bands"] = [(0, 19, 19, 19.01)]
    args["pump"].update(on=True, age_min=14)
    args["groups"]["b"].update(on=True, age_min=14, position=1.)
    result = solve(**args)
    assert result["minute_verified"] and result["zones"]["a"]["min_gap_kh"] < 48
    assert [(p["start"], p["end"]) for p in result["pulses"] if p["group"] == "b"] == [(0, 1)]
    assert result["zones"]["b"]["max_excess_k"] > 0


def test_search_replays_previous_refines_and_preserves_input():
    args = inputs()
    previous = [(17, 91, "a"), (448, 511, "a"), (1117, 1266, "a")]
    saved = deepcopy((args, previous))
    result = solve(**args, previous=previous)
    assert (args, previous) == saved
    assert result["status"] == "ok" and result["complete"] and result["minute_verified"]
    assert result["candidates"] > 10 and len(result["pulses"]) >= 2
    row = result["zones"]["a"]
    assert row["earliest"] <= result["pulses"][0]["start"] <= row["latest"]
    assert result["score"]["nominal_error_k2h"] < 48
    trace = replay(normalize(previous), **args)
    warm = Reference(args["zones"]["a"]).score(trace.heat["a"], grid_for("minute"))
    assert result["score"]["nominal_error_k2h"] <= warm["nominal_error_k2h"]
    assert all(p["end"] - p["start"] >= 15 for p in result["pulses"])
    json.dumps(result, allow_nan=False)


def test_budget_initial_dwell_and_infeasible_lock():
    args = inputs()
    args["groups"]["a"].update(on=True, age_min=4.5, position=1.)
    args["pump"].update(on=True, age_min=2.)
    result = solve(**args, budget_s=0)
    assert result["status"] == "limited" and not result["complete"]
    assert result["minute_verified"] and result["limited_reason"] == "budget"
    assert result["pulses"][0]["end"] == 13
    assert {10.5, 13} <= set(result["grid"])
    args["zones"]["a"]["blocked"] = True
    result = solve(**args)
    assert result["status"] == "infeasible" and not result["minute_verified"]
    assert not result["pulses"] and not result["pump_intervals"]


def test_priority_and_reference_modes():
    args = inputs()
    cheap = replay(((0, 15, "a"),), **args)
    late = replay(((30, 45, "a"),), **args)
    costly = replay(((0, 60, "a"),), **args)

    def rank(trace, gap=0, error=0, excess=0):
        return _objective(trace, {"a": dict(min_gap_kh=gap, nominal_error_k2h=error, added_excess_k=excess)})

    assert rank(cheap, excess=.0001) is None
    assert rank(costly, error=100) < rank(cheap, gap=.0001)
    assert rank(costly) < rank(cheap, error=.001)
    assert rank(late) < rank(cheap) < rank(costly)
    args["zones"]["a"]["blocked"] = True
    for mode, intervals in (("quarter", 192), ("minute", 2880), ("adaptive", 174)):
        result = solve(**args, mode=mode)
        assert result["base_intervals"] == intervals
        assert result["score"]["nominal_error_k2h"] == pytest.approx(48.)


def test_compaction_replays_joint_strokes_and_preserves_each_zone():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs("ab")
    args["zones"]["a"]["bands"] = [(0, 19.1, 19.5, 21.), (300, None, None, 21.)]
    sequence = ((0, 30, "a"), (60, 90, "a"))
    search = _Search(**args, mode="adaptive", budget_s=5.)
    origin = search._evaluate(sequence, minute=True)
    search._accept(origin)
    search._compact()
    best = search.best
    assert best.sequence == ((0, 58, "a"),)
    assert best.trace.switches == 4 < origin.trace.switches == 8
    assert best.trace.energy_wh < origin.trace.energy_wh
    for z in args["zones"]:
        for metric in ("min_gap_kh", "nominal_error_k2h", "max_excess_k"):
            assert best.results[z][metric] <= origin.results[z][metric]

    # The same replacement would warm a transit zone above its nominal.
    args["groups"]["a"]["gains"]["b"] = .1
    args["zones"]["b"]["bands"] = [(0, 18., 19., 21.), (60, None, None, 21.)]
    search = _Search(**args, mode="adaptive", budget_s=5.)
    origin = search._evaluate(sequence, minute=True)
    search._accept(origin)
    search._compact()
    assert search.best.results["b"]["nominal_error_k2h"] <= origin.results["b"]["nominal_error_k2h"]


def test_compaction_retimes_only_known_energy_inside_open_horizon():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs()
    args["zones"]["a"]["bands"] = [(0, 19.1, 19.5, 21.), (300, None, None, 21.)]
    sequence = ((30, 75, "a"),)
    for flow, horizon in ((100., 180), (None, 180), (100., 60)):
        args["groups"]["a"]["flow_lph"] = flow
        search = _Search(**args, mode="adaptive", budget_s=5.)
        origin = search._evaluate(sequence, minute=True)
        search._accept(origin)
        search.horizon = horizon
        search.fixed = search._suffix(sequence)
        search._compact()
        if flow is None or horizon == 60:
            assert search.best is origin
        else:
            assert search.best.sequence == ((15, 59, "a"),)
            assert search.best.trace.energy_wh < origin.trace.energy_wh
            assert search.best.trace.switches == origin.trace.switches


def test_synchronous_compaction_avoids_short_shared_pump_pause():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs("abcde")
    args["limits"]["stability"].update(minimum_run_minutes=30, minimum_pause_minutes=30)
    for zone in args["zones"].values():
        zone["bands"] = [(0, 19.1, 19.5, 21.), (300, None, None, 21.)]
    sequence = normalize([(start, start+30, key) for key in args["groups"] for start in (0, 60)])
    single = normalize([(0, 58, "a")] + [p for p in sequence if p[2] != "a"])
    assert replay(single, **args) is None
    search = _Search(**args, mode="adaptive", budget_s=5.)
    origin = search._evaluate(sequence, minute=True)
    search._accept(origin)
    search._compact()
    best = search.best
    assert best.sequence == tuple((0, 58, key) for key in args["groups"])
    assert best.trace.switches == 12 < origin.trace.switches == 24
    assert best.trace.energy_wh / origin.trace.energy_wh == pytest.approx(56.5 / 57)
    for zone in args["zones"]:
        assert best.results[zone]["nominal_error_k2h"] < origin.results[zone]["nominal_error_k2h"]
        assert best.results[zone]["min_gap_kh"] < origin.results[zone]["min_gap_kh"]
        assert best.results[zone]["max_excess_k"] == 0


def test_followup_pulse_preserves_first_minimum_and_next_night():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs()
    args["zones"]["a"]["bands"] = [
        (0, 17, 18, 21), (360, 19.25, 19.4, 20.2), (720, 19.8, 21, 23), (1440, 17, 18, 19.85),
    ]
    search = _Search(**args, mode="adaptive", budget_s=5)
    search._fit_before_limit()
    first, second = search.best.sequence
    row = search.best.results["a"]
    assert first[1] + search.pause <= second[0] < 720
    assert 19.25 <= row["air"][360] < 19.26
    assert 19.8 <= row["air"][720] < 19.81
    assert max(row["dry"][1440:]) <= 19.85
    assert search._evaluate((first,), minute=True).results["a"]["air"][720] < 19.8


def test_deadline_after_previous_transition_respects_later_cap():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs()
    args["groups"]["a"]["gains"]["a"] = .8
    for high in (19.15, 19.6):
        args["zones"]["a"]["bands"] = [(0, 19, 20, 23), (395, 19.6, 20, 23), (1235, 17, 18, high)]
        search = _Search(**args, mode="adaptive", budget_s=5)
        search._fit_before_limit()
        row = search.best.results["a"]
        assert row["morning_targets"] == [(395, 19.6)]
        assert max(row["dry"][1235:]) <= high
        assert (row["morning_shortfall_k"] > 0) == (high == 19.15)
        assert row["air"][395] > 19.18
        assert search._evaluate(((0, 395, "a"),), minute=True) is None


def test_same_heat_earlier_reduces_late_residual():
    args = inputs()
    ref = Reference(args["zones"]["a"])
    values = []
    for start in (120, 300):
        trace = replay(((start, start + 60, "a"),), **args)
        row = ref.score(trace.heat["a"], set(range(2881)), export=True)
        values.append((trace.energy_wh, row["air"][480], row["air"][1320]))
    early, late = values
    assert early[0] == late[0]
    assert early[1] > late[1]
    assert early[2] < late[2]


def test_already_met_future_minimum_does_not_delay_current_heating():
    args = inputs()
    args["zones"]["a"].update(
        base=[18 + min(2.1, max(0, i - 720) * 2.1 / 360) for i in range(2881)],
        bands=[(0, 19, 20, 23), (1080, 20, 21, 23)],
    )
    plan = solve(**args)
    assert plan["pulses"][0]["start"] < 720
    assert plan["score"]["min_gap_kh"] < 6
    assert plan["zones"]["a"]["air"][1080] > 20
    assert plan["score"]["max_excess_k"] == 0
