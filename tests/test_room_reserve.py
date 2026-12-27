"""One-hour memory and conditional heat reserve stay inside passive SHADOW limits."""

from copy import deepcopy
from datetime import timedelta

import pytest

from custom_components.thermotwin.room_forecast import report, validate_profile
from custom_components.thermotwin.room_shadow import HORIZONS, instantaneous_response
from custom_components.thermotwin.room_stability import _slots, stable_plan
from test_room_stability import START, QUARTER, case, history
from test_room_thermal import MIN, NOW, ROOM, journal
from test_shadow import _activate, event
from test_shadow_schedule import _database_contents
from test_stable_profile import STABILITY, _profile


OPTIONS = STABILITY | dict(ventilation_recovery_minutes=60, anticipate_ventilation=True, stabilize_hour=True)


def test_hour_and_reserve_are_independent_explicit_options(journal):
    for settings in (STABILITY, STABILITY | {"stabilize_hour": True},
                     OPTIONS | {"stabilize_hour": False}, OPTIONS):
        cfg = validate_profile(_profile(settings))
        assert cfg["shadow_joint"]["stability"] == settings
        assert validate_profile(cfg) == cfg
    for changes in ({"anticipate_ventilation": True}, {"anticipate_ventilation": 1},
                    {"stabilize_hour": None}, {"stabilize_hour": "true"}):
        with pytest.raises(ValueError):
            validate_profile(_profile(STABILITY | changes))
    store, bindings = journal
    _activate(store, bindings, _profile(OPTIONS))
    event(store, bindings[ROOM], NOW, 20)
    old = _database_contents(store)
    first = report(store, NOW + MIN)["shadow_stable"]
    assert first["stability"]["hour_comparison"]["previous_slots"] == [None] * 4
    second = report(store, NOW + 2 * MIN, previous_stable=first)["shadow_stable"]
    assert second["stability"]["hour_comparison"]["compared"] == 4
    assert all("floor_reserve" in z for z in second["zones"].values())
    assert old == _database_contents(store)


def test_fourth_quarter_is_compared_across_hour_boundary_without_replaying_heat():
    opts = dict(stabilize_hour=True, minimum_run_minutes=15, bases=(20.5, 20.5))
    earlier = stable_plan(**case({4: "a", 7: "a"}, now=START + 3 * QUARTER, **opts))
    previous = deepcopy(earlier)
    t = START + 4 * QUARTER
    args = case({0: "a", 4: "a"}, now=t, hour=t, **opts)
    result = stable_plan(**args, previous=earlier)
    comparison = result["stability"]["hour_comparison"]
    assert comparison == dict(compared=4, before_changes=1, pump_changes=0, group_changes=0,
                              previous_slots=[True, False, False, True], pump_slots=[True, False, False, True])
    assert result["zones"]["a"]["elapsed_delta_k"] == [0] * 48 and earlier == previous
    assert result["stability"]["reference_valve_starts"] == 2
    for foreign in (earlier | {"calculated_at": (t - QUARTER - timedelta(seconds=1)).isoformat()},
                    earlier | {"stability": {"revision": "other"}}):
        current = stable_plan(**args, previous=foreign)["stability"]["hour_comparison"]
        assert current["compared"] == 0 and current["previous_slots"] == [None] * 4
        assert current["pump_slots"] == [True, False, False, False]


def test_prior_pump_request_never_overrides_contact_pause_or_absent_demand():
    params = dict(stabilize_hour=True, minimum_pause_minutes=30, bases=(20.5, 20.5))
    prior = stable_plan(**case({1: "a", 2: "a"}, **params))
    for mode in ("window", "pause", "empty"):
        cfg = case({5: "a"} if mode != "empty" else {}, **params)
        if mode == "window":
            cfg["snapshots"]["a"]["window"] = "open"
        if mode == "pause":
            for state in cfg["snapshots"].values():
                state["pump_history"] = history(1, 0)
        info = stable_plan(**cfg, previous=prior)["stability"]["hour_comparison"]
        assert info["previous_slots"] == [False, True, True, False]
        assert info["pump_changes"] <= info["before_changes"] and not info["pump_slots"][1]
        if mode != "pause":
            assert not any(info["pump_slots"])


    # A mandatory continuation is restored by the solver at every rebuild.
    # It must never be copied into an additional start for the previous plan.
    prior = stable_plan(**case({3: "a"}, **params))
    args = case({}, pump=history(17), a=history(17), **params)
    result = stable_plan(**args, previous=prior)
    assert result["pump_minutes"] == 15
    assert _slots(result, START)[0] == {"a"}


def airing(base=19.2, *, lead=60, **kwargs):
    args = case({12: "a", 13: "a"}, anticipate_ventilation=True, ventilation_recovery_minutes=60,
                switch_tolerance_k=.1, bases=(base, 20.), **kwargs)
    for k, s in args["snapshots"].items():
        s.update(vent_indoor_c=base if k == "a" else 20., slab=20., features={"floor_cross": .2},
                 last_window_closed_at=None, vent_dip_k=None)
        args["config"]["zones"][k]["shadow"]["baseline"] = {h: {"floor_cross": .5} for h in HORIZONS}
    args["snapshots"]["a"].update(
        window="recovery", last_window_closed_at=START - timedelta(minutes=55),
        vent=dict(status="expected", threshold_at=(START + timedelta(minutes=lead)).isoformat(),
                  duration_min=15, drop_k=.9, recovery_k=.3, probability=None))
    return args


def test_upcoming_airing_can_advance_demand_during_an_observed_recovery():
    args = airing()
    untouched = deepcopy(args)
    plan = stable_plan(**args)
    assert args == untouched
    zone = plan["zones"]["a"]
    reserve = zone["floor_reserve"]
    assert zone["recovery"]["status"] == "observed" and zone["recovery"]["gap_k"] == 0
    assert reserve["deadline"] == "2026-01-01T02:15:00Z"
    assert reserve["gap_final_k"] == pytest.approx(reserve["gap_after_k"])
    assert reserve["status"] == "expected" and reserve["probability"] is None
    assert reserve["stored_wh_m2"] == 20. and reserve["stored_effect_k"] == pytest.approx(.1)
    assert reserve["gap_before_k"] == pytest.approx(.4)
    assert 0 < reserve["gap_after_k"] < reserve["gap_before_k"]
    assert reserve["preheat_minutes"] == zone["minutes"] == 30
    assert not _slots(plan, START)[4]
    del args["config"]["shadow_joint"]["stability"]["anticipate_ventilation"]
    old = stable_plan(**args)
    assert _slots(old, START)[12] == {"a"} and "floor_reserve" not in old["zones"]["a"]
    assert zone["baseline_c"] == old["zones"]["a"]["baseline_c"]
    assert old["pump_minutes"] == plan["pump_minutes"]


def test_existing_warmth_limits_advance_and_forecast_is_not_a_ceiling_credit():
    warm = stable_plan(**airing(19.8))["zones"]["a"]["floor_reserve"]
    assert warm["gap_before_k"] == warm["gap_after_k"] == warm["preheat_minutes"] == 0
    brief = stable_plan(**airing(lead=25))["zones"]["a"]["floor_reserve"]
    assert brief["preheat_minutes"] == 0
    limited = airing()
    limited["reference"]["zones"]["a"]["baseline_c"][30] = 22.
    plan = stable_plan(**limited)
    assert not plan["intervals"] and plan["zones"]["a"]["floor_reserve"]["preheat_minutes"] == 0


def test_missing_forecast_inputs_do_not_manufacture_a_reserve():
    for condition, state in (("due", "due"), ("open", "open"), ("unknown", "insufficient_data"),
                             ("below", "none"), ("expected", "insufficient_data")):
        args = airing()
        args["snapshots"]["a"]["vent"].update(status=condition, duration_min=None)
        if condition == "open":
            args["snapshots"]["a"]["window"] = "open"
        plan = stable_plan(**args)
        result = plan["zones"]["a"]["floor_reserve"]
        assert result["status"] == state and result["gap_after_k"] is None
        assert result["preheat_minutes"] == 0
        assert "hour_comparison" not in plan["stability"]


def manual_case(lead=90, base=18.):
    args = airing(lead=lead, base=base, manual_ventilation=True, stabilize_hour=True)
    state = args["snapshots"]["a"]
    state.update(window="closed", last_window_closed_at=None)
    return args


def test_manual_threshold_is_not_a_contact_or_a_heating_pause():
    for item in (1, "true", True):
        with pytest.raises(ValueError):
            validate_profile(_profile(STABILITY | {"manual_ventilation": item}))
    options = OPTIONS | dict(manual_ventilation=True)
    assert validate_profile(_profile(options))["shadow_joint"]["stability"] == options
    prior = stable_plan(**manual_case())
    for status, lead in (("below", 0), ("expected", 15), ("expected", 83), ("expected", 177),
                         ("due", 0), ("unknown", 0)):
        args = manual_case(lead)
        args["snapshots"]["a"]["vent"]["status"] = status
        result = stable_plan(**args, previous=prior)
        row = result["zones"]["a"]
        assert "recovery" not in row
        assert _slots(result, START)[:4] == _slots(prior, START)[:4]
        assert "a" in _slots(result, START)[0]
        if status != "expected":
            assert row["floor_reserve"]["deadline"] is None
        prior = result
    args = manual_case()
    args["snapshots"]["a"].update(window="open", vent={"status": "open"})
    opened = stable_plan(**args, previous=prior)
    assert opened["zones"]["a"]["minutes"] == 0
    assert opened["zones"]["a"]["recovery"]["status"] == "open"
    closed = manual_case()
    closed["snapshots"]["a"].update(last_window_closed_at=START - timedelta(minutes=5), window="recovery")
    row = stable_plan(**closed, previous=opened)["zones"]["a"]
    assert row["recovery"]["deadline"] == "2026-01-01T00:55:00Z"
    assert row["floor_reserve"]["deadline"] == "2026-01-01T02:45:00Z"


def test_manual_airing_never_creates_heat_or_credits_slots_during_the_airing():
    args = manual_case(lead=15, base=20.1)
    args["snapshots"]["a"]["vent"].update(drop_k=2., recovery_k=0.)
    plan = stable_plan(**args)
    assert plan["zones"]["a"]["floor_reserve"]["gap_before_k"] > 0
    assert plan["pump_minutes"] == 0
    args = manual_case(lead=15)
    args["snapshots"]["a"]["vent"].update(duration_min=15)
    plan = stable_plan(**args)
    assert "a" in _slots(plan, START)[1]
    row = plan["zones"]["a"]["floor_reserve"]
    # Second block overlaps the assumed opening, so credit only blocks 0 and 2–5.
    expected = .5 * sum((.9 if q == 0 else 1.) * instantaneous_response(q / 4, (q + 1) / 4, 1.5)
                        for q in (0, 2, 3, 4, 5))
    assert row["gap_before_k"] - row["gap_final_k"] == pytest.approx(expected)


def test_manual_hint_can_only_move_later_heat_outside_both_comparison_windows():
    args = manual_case(lead=170, base=20.)
    args["reference"]["zones"]["a"]["baseline_c"][9:24] = [19.3] * 15
    args["snapshots"]["a"]["vent"].update(drop_k=2., recovery_k=0.)
    plain = deepcopy(args)
    plain["snapshots"]["a"]["vent"] = {"status": "below"}
    expected, dry = stable_plan(**args), stable_plan(**plain)
    a, b = (_slots(p, START) for p in (expected, dry))
    assert a[:5] == b[:5] and a[5:11] != b[5:11]
    assert expected["starts"] <= dry["starts"]
    assert expected["pump_minutes"] == dry["pump_minutes"]
    assert expected["zones"]["a"]["minutes"] == dry["zones"]["a"]["minutes"]
    assert expected["zones"]["a"]["floor_reserve"]["preheat_minutes"] > 0
    # A shift outside the visible hour must not return as a false memory.
    plain["now"] += QUARTER
    assert stable_plan(**plain, previous=expected) == stable_plan(**plain, previous=dry)


def test_manual_off_grid_opening_does_not_credit_an_overlapping_bridge():
    args = manual_case(lead=2)
    args["now"] += timedelta(minutes=1)
    for state in args["snapshots"].values():
        state["pump_history"] = history(30)
    args["snapshots"]["a"]["valves"]["a"] = history(30)
    row = stable_plan(**args)["zones"]["a"]
    assert row["bridge_delta_k"][0] > row["elapsed_delta_k"][0] > 0
    assert row["baseline_c"][0] == pytest.approx(18 + row["bridge_delta_k"][0] + row["elapsed_delta_k"][0])
    # Forecast deadline 01:17. Only the first minute is observed, with the
    # midpoint approximation interpolating between the first two hours.
    fraction = 77 / 60 - .5
    heat = (1 - fraction) * row["elapsed_delta_k"][0] + fraction * row["elapsed_delta_k"][1]
    assert row["floor_reserve"]["gap_before_k"] == pytest.approx(1.6 - heat)
