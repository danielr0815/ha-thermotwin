"""Only proven overlaps support a shared thermal observation in the passive plan."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime
from math import log

import pytest

from custom_components.thermotwin import room_airing as ra, room_forecast as rf
from custom_components.thermotwin.room_rolling import projection
from custom_components.thermotwin.room_stability import _slots, stable_plan
from test_room_hydronics import _span
from test_room_reserve import OPTIONS, manual_case
from test_room_stability import START
from test_room_thermal import HOUR, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents
from test_stable_profile import _profile

PEER = "binary_sensor.second_window"
OTHER = "sensor.second_room"
VALVE_B = "number.second_valve"


def _two():
    cfg = _profile(OPTIONS | {"manual_ventilation": True})
    cfg["circuits"].pop("shared")
    cfg["circuits"]["second"] = dict(valve=VALVE_B, length_m=60, flow_lph=80)
    room = deepcopy(cfg["zones"][ZONE])
    room.update(indoor=OTHER, windows=[PEER], paths={"second": {"own": True, "meters": 54}})
    room["shadow"]["groups"] = {"second": room["shadow"]["groups"]["loop"]}
    cfg["zones"]["other"] = room
    cfg["shadow_joint"]["shared_ventilation"] = True
    return cfg


def test_option_requires_manual_recovery_and_separate_zones():
    raw = _two()
    validated = rf.validate_profile(raw)
    assert rf.validate_profile(validated) == validated
    for value in (1, 0, "yes", None, {}):
        bad = _two()
        bad["shadow_joint"]["shared_ventilation"] = value
        with pytest.raises(ValueError):
            rf.validate_profile(bad)
    for reason in ("manual", "zones", "alias"):
        bad = _two()
        if reason == "manual":
            bad["shadow_joint"]["stability"]["manual_ventilation"] = False
        elif reason == "zones":
            del bad["zones"]["other"]
        else:
            bad["zones"]["other"]["windows"].append(WIN)
        with pytest.raises(ValueError, match="Shared airing"):
            rf.validate_profile(bad)
    del raw["shadow_joint"]["shared_ventilation"]
    assert rf.required_entities(validated) == rf.required_entities(rf.validate_profile(raw))


def _contacts(start, end):
    return [_span(-180, start, 0, None), _span(start, end, 1, None), _span(end, 120, 0, None)]


def _sample(spans, *, closed=-10, second=False):
    cfg = _two()
    if second:
        cfg["zones"][ZONE]["windows"].append("extra")
    state = dict(last_window_closed_at=NOW + closed * MIN if closed is not None else None,
                 window="open" if closed is None else "recovery", vent_indoor_c=19., dip=-1.)
    ra.observe(cfg, {ZONE: state}, spans, NOW, NOW)
    return state


def test_direct_overlaps_count_minutes_only_once_and_stop_at_local_close():
    spans = {WIN: _contacts(-35, -20), "extra": _contacts(-25, -10), PEER: _contacts(-30, 5)}
    row = _sample(spans, second=True)["shared_ventilation"]
    assert row["zones"] == 2 and row["overlap_minutes"] == 20
    assert datetime.fromisoformat(row["closed_at"]) == NOW - 10 * MIN
    assert datetime.fromisoformat(row["opened_at"]) == NOW - 35 * MIN
    assert row["status"] == "recovery" and row["residual_k"] is None
    assert ra._overlap([(NOW - 20 * MIN, NOW, "a"), (NOW - 10 * MIN, NOW, "b")],
                       NOW - HOUR, NOW) == (2, 20)
    for peer in (_contacts(-10, 5), _contacts(-60, -35), _contacts(1, 12)):
        assert "shared_ventilation" not in _sample(spans | {PEER: peer}, second=True)


def test_gap_reopening_and_expiry_cannot_lend_an_earlier_shared_episode():
    spans = {WIN: _contacts(-90, -60), PEER: _contacts(-80, -70)}
    assert _sample(spans, closed=-60)["shared_ventilation"]["overlap_minutes"] == 10
    assert "shared_ventilation" not in _sample(
        spans | {WIN: _contacts(-90, -60.01)}, closed=-60.01)
    again = spans[WIN][:2] + [_span(-60, -25, 0, None)] + _contacts(-25, -10)[1:]
    assert "shared_ventilation" not in _sample(spans | {WIN: again})
    for gap in ([], [_span(-60, -59, 0, None, "missing")]):
        broken = spans[WIN][:2] + gap + [_span(-59, 0, 0, None)]
        assert "shared_ventilation" not in _sample(spans | {WIN: broken}, closed=-60)
    unknown = [replace(s, origin="simulated") for s in spans[PEER]]
    assert "shared_ventilation" not in _sample(spans | {PEER: unknown}, closed=-60)


def test_recovery_replaces_the_old_dip_once_with_no_extra_floor_or_presence_credit():
    spans = {WIN: _contacts(-30, -10), PEER: _contacts(-27, -7),
             ROOM: [_span(-60, -23, 21.), _span(-23, -10, 18.), _span(-10, 20, 19.)]}
    state = _sample(spans)
    assert state["shared_ventilation"]["residual_k"] == 2
    state.update(features={"intercept": 1.}, air=21., outside=5., elapsed=[], slab_delta_k=[.3] * 48,
                 presence={"delta_k": {k: .1 for k in ("1", "3", "6", "12", "24")}})
    model = _two()["zones"][ZONE]["shadow"]
    before = deepcopy(state)
    details = {}
    forecast, _, _ = projection(model, state, {}, details=details)
    assert before == state
    # Mean of 21 - 2*2^(-t) over the first hour, plus two independent terms.
    assert forecast[0] == pytest.approx(21 - 1 / log(2) + .4)
    assert forecast[1] == pytest.approx((21.2 - .5 + 21 - .5 / log(2)) / 2 + .4)
    assert details["shared_ventilation"]["delta_k"][2:] == [0.] * 46
    assert forecast[2] == pytest.approx(21.3 - .25 + .4)
    for samples in (spans[ROOM][1:], [_span(-50, 0, 21.)],
                    [_span(-50, -20, 21.), _span(-20, 0, 19., quality="recorder_held")]):
        neutral = _sample(spans | {ROOM: samples})
        assert ra.adjustment(neutral, [21.] * 24) == [0.] * 48


def test_elapsed_hour_integrates_observations_and_open_window_gets_no_rebound():
    cfg = _two()
    spans = {WIN: _contacts(5, 50), PEER: _contacts(15, 32),
             ROOM: [_span(-20, 10, 21.), _span(10, 30, 19.), _span(30, 90, 25.)]}
    state = dict(last_window_closed_at=None, window="open", vent_indoor_c=19., dip=-1.)
    ra.observe(cfg, {ZONE: state}, spans, NOW, NOW + 30 * MIN)
    assert state["shared_ventilation"]["overlap_minutes"] == 15
    delta = ra.adjustment(state, [22.] * 24)
    assert delta[0] + 21 == pytest.approx((10 * 21 + 50 * 19) / 60)
    assert delta[1:] == [0.] * 47
    assert ra._elapsed(spans[ROOM][1:], NOW, NOW + 30 * MIN) is None


def test_forecast_scenario_needs_common_intersection_and_respects_occupancy():
    def expected(minutes):
        return dict(window="closed", vent=dict(status="expected", duration_min=15, drop_k=1,
                    recovery_k=.4, threshold_at=(START + minutes * MIN).isoformat()))

    states = {"c": expected(100), "b": expected(95), "a": expected(85)}
    sources = {k: {"co2": "sensor." + k} for k in states}
    previous = deepcopy(states)
    groups = ra.scenarios(states, sources, START)
    assert states == previous and groups.keys() == {"a", "b"}
    assert groups["a"] == groups["b"] and groups["a"]["zones"] == 2
    assert ra.scenarios(states, sources | {"b": sources["a"]}, START) == {}
    pair = {"a": expected(0), "b": expected(10)}
    assert ra.scenarios(pair, sources, START) == {}
    for status in ("due", "unknown", "below"):
        states["b"]["vent"]["status"] = status
        assert ra.scenarios(states, sources, START) == {}
    states["b"] = expected(95) | {"presence": {"status": "available", "occupancy": "vacation"}}
    assert ra.scenarios(states, sources, START) == {"b": {"status": "away"}}
    states["b"]["presence"]["status"] = "conflict"
    assert ra.scenarios(states, sources, START) == groups


def test_joint_preview_only_moves_reserve_and_preserves_protected_quarters():
    args = manual_case()
    a, b = args["snapshots"].values()
    b["vent"] = a["vent"] | {"threshold_at": (START + MIN * 98).isoformat()}
    old = stable_plan(**args)
    args["config"]["shadow_joint"]["shared_ventilation"] = True
    source = deepcopy(args)
    plan = stable_plan(**args)
    assert args == source
    reserve = plan["zones"]["b"]["floor_reserve"]
    assert reserve["manual_scenario"]["zones"] == 2
    assert datetime.fromisoformat(reserve["opening"]) == START + 90 * MIN
    assert not any("recovery" in r for r in plan["zones"].values())
    assert _slots(plan, START)[:5] == _slots(old, START)[:5]
    b["presence"] = {"status": "available", "occupancy": "vacation"}
    quiet = stable_plan(**args)["zones"]["b"]["floor_reserve"]
    assert quiet["manual_scenario"]["status"] == "away" and quiet["opening"] is None


def test_report_preserves_the_journal_and_assigns_each_zone_its_own_deadline(journal):
    store, bindings = journal
    for old, new in ((WIN, PEER), (VALVE, VALVE_B), (ROOM, OTHER)):
        bindings[new] = dict(bindings[old], signal_id="pin-" + new, entity_id=new)
    store.put_mappings(bindings.values())
    cfg = _two()
    _activate(store, bindings, cfg)
    for entity, value in ((ROOM, 20), (WIN, "off"), (VALVE, 70), (PUMP, 100)):
        event(store, bindings[entity], NOW, value)
    event(store, bindings[WIN], NOW + 2 * MIN, "on")
    event(store, bindings[WIN], NOW + 14 * MIN, "off")
    event(store, bindings[ROOM], NOW + 10 * MIN, 18.)
    history = {bindings[e]["signal_id"]: {"events": [(NOW - age * HOUR, val, unit)
               for age in range(13, -1, -1)]}
               for e, val, unit in [(OTHER, "20", "°C"), (VALVE_B, "0", "%"), (PEER, "off", None)]}
    # All measurements for the second zone come from the historical reader.
    for e, t, value, unit in [(OTHER, 10, "18", "°C"), (PEER, 8, "on", None), (PEER, 18, "off", None)]:
        history[bindings[e]["signal_id"]]["events"].append((NOW + t * MIN, value, unit))
    previous = _database_contents(store)
    during = rf.report(store, NOW + MIN * 16, history=history)["shadow_stable"]
    assert during["zones"]["other"]["minutes"] == 0
    assert during["zones"]["other"]["shared_ventilation"]["status"] == "open"
    assert during["zones"][ZONE]["shared_ventilation"]["status"] == "recovery"
    result = rf.report(store, NOW + 24 * MIN, history=history)
    assert previous == _database_contents(store)
    disabled = deepcopy(cfg)
    del disabled["shadow_joint"]["shared_ventilation"]
    _activate(store, bindings, disabled)
    prior = rf.report(store, NOW + 24 * MIN, history=history)
    for key in ("current", "rows", "shadow_joint"):
        assert result[key] == prior[key]
    for key, minute in ((ZONE, 14), ("other", 18)):
        row = result["shadow_stable"]["zones"][key]
        assert datetime.fromisoformat(row["recovery"]["deadline"]) == NOW + (60 + minute) * MIN
        for plan in ("shadow_rolling", "shadow_stable"):
            output = result[plan]["zones"][key]
            shared = output["shared_ventilation"]
            assert shared["overlap_minutes"] == 6 and shared["residual_k"] == 2
            original = prior[plan]["zones"][key]
            assert "shared_ventilation" not in original and any(shared["delta_k"])
            assert output["baseline_c"] == pytest.approx(
                [old + d for old, d in zip(original["baseline_c"], shared["delta_k"], strict=True)])


def test_almost_complete_hour_excludes_already_measured_heat_weather_and_activity():
    model = _two()["zones"][ZONE]["shadow"]
    for row in model["baseline"].values():
        row["outside_10k"] = 1.
    elapsed = 1 - .001 / 3600
    state = dict(air=20., features={"intercept": 1., "outside_10k": 0.}, outside=5.,
                 elapsed=[("loop", 0., elapsed, 1.)], dip=0., vent_indoor_c=20.,
                 shared_ventilation=dict(residual_k=0., status="recovery"),
                 airing_elapsed=(elapsed, 20 * elapsed),
                 presence={"delta_k": {h: .4 for h in model["baseline"]}})
    details = {}
    predicted = projection(model, state, {1: 10.}, details=details)[0]
    assert predicted[0] == pytest.approx(20., abs=1e-6)
    assert details["shared_ventilation"]["replaced_heat_k"] > 0
    state["airing_elapsed"] = elapsed, None
    assert projection(model, state, {1: 10.})[0][0] > 20.9


def test_storage_diagnostic_matches_the_actual_contrast_after_reanchoring():
    from custom_components.thermotwin.room_recovery import _point_baseline
    from custom_components.thermotwin.room_reserve import _storage_effect

    model = _two()["zones"][ZONE]["shadow"]
    model["baseline"] = {h: {"floor_cross": .5} for h in model["baseline"]}
    state = dict(air=20., features={"floor_cross": 1.}, outside=2., elapsed=[], dip=0.,
                 shared_ventilation=dict(residual_k=1., status="recovery"), vent_indoor_c=20.)
    for measured in (5., None):
        state["airing_elapsed"] = .25, measured
        without = state | {"features": {"floor_cross": 0.}}
        for due in (.4, 1.25, 1.9, 3.):
            a, b = [_point_baseline(projection(model, inputs, {})[0], 20., .25, due)
                    for inputs in (state, without)]
            reported = _storage_effect(model, state, START, START + 15 * MIN, due)
            assert reported == pytest.approx(a - b)
