"""Replanning from measured evidence, independent of previously displayed alternatives."""

from copy import deepcopy
from datetime import datetime
from math import log

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.room_rolling import rolling_plan
from custom_components.thermotwin.room_shadow import response_hours
from test_room_thermal import MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile


def _profile(rolling=True):
    return _scheduled_profile() | {"shadow_joint": dict(rolling=rolling)}


def _refresh(store, bindings):
    _activate(store, bindings, _profile())
    for key, value in ((ROOM, 20), (PUMP, 40), (VALVE, 100), (WIN, "off")):
        event(store, bindings[key], NOW, value)


def test_rolling_is_boolean_opt_in_and_does_not_change_forecast_revision_or_journal(journal):
    store, bindings = journal
    for invalid in [None, 0, 1, "true", {}]:
        with pytest.raises(ValueError):
            rf.validate_profile(_profile(invalid))
    _activate(store, bindings, _profile(False))
    old = rf.report(store, NOW, weather_archive=object())
    assert "shadow_rolling" not in old
    _activate(store, bindings, _profile())
    before = _database_contents(store)
    new = rf.report(store, NOW)
    assert new["current"] == old["current"] and new["shadow_joint"] is None
    assert new["shadow_rolling"]["pump_running"]
    assert new["shadow_rolling"]["zones"][ZONE]["elapsed_delta_k"] == [0] * 48
    assert _database_contents(store) == before


def test_elapsed_overlap_stops_at_observation_and_never_credits_an_old_plan(journal):
    store, bindings = journal
    _refresh(store, bindings)
    event(store, bindings[VALVE], NOW + 15 * MIN, 0)
    event(store, bindings[VALVE], NOW + 25 * MIN, 50)
    for minute in [11, 22, 30, 30]:
        now = NOW + minute * MIN
        plan = rf.report(store, now)["shadow_rolling"]
        row = plan["zones"][ZONE]
        assert row["active_groups"] == ([] if minute == 22 else ["loop"])
        assert row["slab_wh_m2"] > 0
        assert datetime.fromisoformat(plan["next_start"]) == NOW + (15 if minute == 11 else 30) * MIN
        assert all(datetime.fromisoformat(p["start"]) >= now for p in plan["intervals"])
        for h in range(1, 49):
            expected = .8 * response_hours(0, min(minute, 15) / 60, h)
            expected += .4 * response_hours(25 / 60, minute / 60, h)
            assert row["elapsed_delta_k"][h - 1] == pytest.approx(expected)
            assert row["baseline_c"][h - 1] == pytest.approx(20 + min(h, 24) / 10 + expected)


def test_current_window_suspends_only_affected_zone_and_recovers_after_closure(journal):
    store, bindings = journal
    _refresh(store, bindings)
    event(store, bindings[WIN], NOW + MIN, "on")
    event(store, bindings[ROOM], NOW + 3 * MIN, 18)
    event(store, bindings[WIN], NOW + 8 * MIN, "off")
    plan = rf.report(store, NOW + 6 * MIN)["shadow_rolling"]
    row = plan["zones"][ZONE]
    assert row["window"] == row["ventilation"] == "open"
    assert row["active_groups"] == ["loop"] and not row["next_groups"]
    assert plan["pump_minutes"] == plan["independent_minutes"] == 0
    recovered = rf.report(store, NOW + 9 * MIN)["shadow_rolling"]["zones"][ZONE]
    assert recovered["window"] == "recovery" and recovered["minutes"] > 0
    assert recovered["baseline_c"][1] - recovered["elapsed_delta_k"][1] == pytest.approx(19.2)


@pytest.mark.parametrize("key", [PUMP, VALVE, WIN, ROOM])
def test_rolling_blocks_missing_evidence_and_unobserved_intermediate_segments(journal, key):
    store, bindings = journal
    _refresh(store, bindings)
    value = {PUMP: 40, VALVE: 100, WIN: "off", ROOM: 20}[key]
    event(store, bindings[key], NOW + MIN, "unavailable")
    open_gap = rf.report(store, NOW + 2 * MIN)
    assert open_gap["shadow_rolling"] is None
    assert "shadow_gaps" not in open_gap

    event(store, bindings[key], NOW + 3 * MIN, value)
    recovered = rf.report(store, NOW + 5 * MIN)
    assert recovered["shadow_rolling"] is not None
    assert recovered["shadow_gaps"] == dict(count=1, uncertain=0, max_seconds=120.0)

    event(store, bindings[key], NOW + 9 * MIN, "unavailable")
    event(store, bindings[key], NOW + 40 * MIN, value)
    long_gap = rf.report(store, NOW + 42 * MIN)
    assert long_gap["shadow_gaps"] == recovered["shadow_gaps"]
    # A fresh room reading suffices during the ongoing hour. Commands and
    # window states also need a continuous history through that hour.
    assert (long_gap["shadow_rolling"] is not None) == (key == ROOM)


def test_sparse_weather_combines_only_known_hours_with_existing_slab_response(journal, monkeypatch):
    store, bindings = journal
    raw = _profile()
    for model in raw["zones"][ZONE]["shadow"]["baseline"].values():
        model.update(outside_10k=.6, slab_own=.2)
    _activate(store, bindings, raw)
    no_weather = rf.report(store, NOW)["shadow_rolling"]
    archive = object()

    def forecast(source, mappings, hour, now):
        assert source is archive and mappings and hour == now == NOW
        return {1: -10, 3: 4}

    monkeypatch.setattr(rf, "hourly_weather", forecast)
    result = rf.report(store, NOW, weather_archive=archive)["shadow_rolling"]
    row = result["zones"][ZONE]
    assert result["weather_hours"] == 2 and no_weather["weather_hours"] == 0
    assert result["missing_weather_hours"] == [2, *range(4, 25)]
    assert row["weather_delta_24_k"] == pytest.approx(-.06 * 6 / 24)
    floor = row["slab_wh_m2"] * log(2) / 4 / 50
    for h in [1, 2, 3, 24, 48]:
        b = 20 + min(h, 24) / 10 - 1.2 + .2 * floor
        assert no_weather["zones"][ZONE]["baseline_c"][h - 1] == pytest.approx(b)
        assert row["baseline_c"][h - 1] == pytest.approx(b + .06 * (-10 if h < 3 else -6) / min(24, h))


def test_parallel_replan_honors_contact_forecast_and_shared_limits_together():
    raw = _profile()
    for key in ["second", "third"]:
        raw["zones"][key] = zone = deepcopy(raw["zones"][ZONE])
        zone["shadow"]["groups"][key] = zone["shadow"]["groups"].pop("loop")
        zone["paths"] = {key: {"meters": 25, "own": True}}
        raw["circuits"][key] = {"valve": "number." + key, "length_m": 30}
    raw["shadow_joint"]["max_groups"] = 1
    config = rf.validate_profile(raw)
    sample = dict(features={"intercept": 1}, air=18, outside=0, pump=True, active=[], elapsed=[],
                  vent=dict(status="unknown"), slab=10, window="closed", dip=0)
    expected = dict(status="expected", threshold_at=NOW.isoformat(), duration_min=30, drop_k=2, recovery_k=1)
    states = {ZONE: sample | dict(window="open", vent=dict(status="open")),
              "second": sample | dict(vent=expected), "third": sample}
    args = dict(config=config, snapshots=states, hour=NOW, now=NOW, weather={})
    result = rolling_plan(**args)
    assert result["parallel_minutes"] == 0 and result["zones"][ZONE]["minutes"] == 0
    assert result["zones"]["third"]["next_groups"] == ["third"]
    assert result["zones"]["second"]["minutes"] > 0
    assert all(datetime.fromisoformat(p["start"]) >= NOW + 30 * MIN for p in result["intervals"]
               if "second" in p["groups"])
    del states["second"]
    assert rolling_plan(**args) is None


def test_opening_across_hour_boundary_has_no_second_dip(journal):
    store, bindings = journal
    raw = _profile()
    for model in raw["zones"][ZONE]["shadow"]["baseline"].values():
        model.clear()
        model["window_loss"] = 1.
    _activate(store, bindings, raw)
    event(store, bindings[WIN], NOW - 10 * MIN, "on")
    event(store, bindings[WIN], NOW + 10 * MIN, "off")
    for e, value in ((ROOM, 18), (VALVE, 0), (PUMP, 0)):
        event(store, bindings[e], NOW, value)
    for minute, status in ((5, "open"), (20, "recovery")):
        row = rf.report(store, NOW + minute * MIN)["shadow_rolling"]["zones"][ZONE]
        assert row["window"] == status
        assert row["baseline_c"][0] == pytest.approx(18)


def test_overflow_in_elapsed_contributions_blocks_only_comparison():
    from sys import float_info

    raw = _profile()
    zone = raw["zones"][ZONE]
    raw["circuits"]["other"] = dict(valve="number.other", length_m=30)
    zone["paths"]["other"] = dict(meters=25, own=True)
    zone["shadow"]["groups"] = {
        group: dict(gain_k_per_h=float_info.max, training_days=2) for group in ("loop", "other")
    }
    state = dict(features={"intercept": 1}, air=18, outside=0, pump=True, active=["loop", "other"],
                 elapsed=[(k, 0, 59 / 60, 1) for k in ("loop", "other")], dip=0)
    assert rolling_plan(config=rf.validate_profile(raw), snapshots={ZONE: state},
                        hour=NOW, now=NOW + 59 * MIN, weather={}) is None
