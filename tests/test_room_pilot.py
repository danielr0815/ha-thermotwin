"""One real passive planning pass on a synthetic journal, then fault probes."""

from copy import deepcopy
from datetime import timedelta
import json

import pytest

from custom_components.thermotwin import room_forecast, room_pilot
from custom_components.thermotwin.room_joint_plan import _pump
from test_room_thermal import MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile

LIMITS = dict(minimum_flow_lph=50., maximum_flow_lph=180., maximum_groups=2,
              minimum_run_s=240, minimum_pause_s=120, opening_s=120, closing_s=120,
              watchdog_s=10, stop_s=15)
AT = NOW + MIN


def _report(journal, *, level="rolling", shared=False):
    store, bindings = journal
    raw = _scheduled_profile()
    if shared:
        raw["circuits"]["shared"]["flow_lph"] = 30
        raw["zones"][ZONE]["paths"]["shared"] = dict(meters=30, own=True)
    else:
        del raw["circuits"]["shared"]
    raw["zones"][ZONE]["paths"]["loop"]["meters"] = 60
    if level != "temporary":
        raw["shadow_joint"] = dict(rolling=level != "joint", max_flow_lph=180., max_groups=2)
    if level == "stable":
        raw["shadow_joint"]["stability"] = dict(minimum_run_minutes=15, minimum_pause_minutes=15,
                                               opening_minutes=3, closing_minutes=4, switch_tolerance_k=.1)
    for entity, value in [(PUMP, 0), (VALVE, 0), (ROOM, 20), (WIN, "off"), (raw["outdoor"], 0),
                          (raw["supply"], 36), (raw["circuits"]["loop"]["return_sensor"], 28)]:
        event(store, bindings[entity], NOW - 2 * MIN, value)
    _activate(store, bindings, raw)
    return room_forecast.report(store, AT, pilot_limits=LIMITS)


def _preview(report, limits=LIMITS, *, selected=None, now=AT, evidence=None):
    item = room_pilot.preview(report, [ZONE] if selected is None else selected, limits, now=now, evidence=evidence)
    assert item["scope"] == "synthetic" and not item["minimum_14_days"] and not item["site_takeover_authorized"]
    assert item["site_blockers"] and (item["status"] == "blocked") == (item["simulation"] is None)
    json.dumps(item, allow_nan=False)
    return item


def _blocked(result):
    assert result["status"] == "blocked"
    return {entry["code"] for entry in result["blockers"]}


@pytest.mark.parametrize("level", ["rolling", "stable", "joint", "temporary"])
def test_full_synthetic_plan_rehearses_exact_first_hour_abort_and_outage_without_writes(journal, level):
    report = _report(journal, level=level)
    before, saved = _database_contents(journal[0]), deepcopy(report)
    result = _preview(report)
    assert result["status"] == "simulated" and not result["blockers"], result["blockers"]
    assert result["source"] == "shadow_" + ("rolling" if level == "temporary" else level)
    assert result["start"] == room_forecast.utc_text(NOW + 15 * MIN)
    assert result["end"] == room_forecast.utc_text(NOW + 75 * MIN)
    assert report == saved and _database_contents(journal[0]) == before
    run = result["simulation"]
    opening, closing = (180, 240) if level == "stable" else (120, 120)
    assert run["stopped"] and run["starts"] == 1 and run["pump_seconds"] == 3600 - opening - 15
    assert run["minimum_flow_lph"] == run["maximum_flow_lph"] == 90
    assert run["legacy_rejected"] and run["premature_start_rejected"]
    assert [r["kind"] for r in run["events"]] == [
        "opening", "running", "electrical_off", "hydraulic_stop", "closed"]
    assert [r["at_s"] for r in run["events"]] == [0, opening, 3585, 3600, 3600 + closing]
    for key, delay in (("abort", 0), ("watchdog", 10)):
        trial = run[key]
        assert trial["running_at_s"] < trial["failure_at_s"]
        assert trial["electrical_off_at_s"] == trial["failure_at_s"] + delay
        assert trial["hydraulic_still_at_s"] == trial["electrical_off_at_s"] + 15
        assert trial["closed_at_s"] == trial["hydraulic_still_at_s"] + closing
        assert trial["flow_path_preserved"] and trial["stopped"] and trial["restart_blocked"]
    assert {"supply_limits", "floor_limits", "legacy_writer", "model_validation", "outage",
            "bindings", "fit_missing", "gain_missing"} <= {r["code"] for r in result["site_blockers"]}


def test_only_current_strongest_plan_is_eligible_even_if_a_weaker_plan_is_present(journal):
    report = _report(journal, level="stable")
    assert report["shadow_rolling"] and report["shadow_joint"]
    assert "plan_missing" in _blocked(_preview(report | {"shadow_stable": None}))
    assert "plan_stale" in _blocked(_preview(report, now=AT + timedelta(seconds=1)))
    assert "history_gap" in _blocked(_preview(report | {"shadow_gaps": {"count": 1}}))
    for field, value, code in [("pump_running", True, "pump_busy"), ("pump_minutes", 1, "plan_invalid")]:
        plan = report["shadow_stable"] | {field: value}
        assert code in _blocked(_preview(report | {"shadow_stable": plan}))
    report["shadow_stable"]["stability"]["pump_run_interrupted"] = True
    assert "interrupted_run" in _blocked(_preview(report))


def test_real_shared_valve_is_counted_once_but_duplicates_across_zones_are_blocked(journal):
    report = _report(journal, shared=True)
    simulation = _preview(report)["simulation"]
    assert simulation["maximum_flow_lph"] == 120
    assert simulation["events"][0]["groups"] == ["loop"]
    # A legacy per-zone model is capable of naming a second representative
    # on the very same valve. A temporary common plan must reject it.
    profile = report["profile"]
    del profile["shadow_joint"]
    zone = profile["zones"][ZONE]
    peer = profile["zones"]["other"] = deepcopy(zone)
    del peer["paths"]["loop"], zone["paths"]["shared"]
    peer["shadow"]["groups"] = {"shared": zone["shadow"]["groups"]["loop"]}
    report["current"]["other"] = deepcopy(report["current"][ZONE])
    plan = report["shadow_rolling"]
    plan["zones"]["other"] = deepcopy(plan["zones"][ZONE])
    plan["group_flow_lph"]["shared"] = 120
    assert "unassigned_path" in _blocked(_preview(report, selected=[ZONE, "other"]))


def test_unselected_room_or_unmapped_branch_never_disappears_from_pump_scope(journal):
    report = _report(journal)
    config, plan = report["profile"], report["shadow_rolling"]
    config["circuits"]["extra"] = dict(valve="number.extra", length_m=60, flow_lph=None)
    denied = _blocked(_preview(report))
    assert {"flow_missing", "unassigned_path"} <= denied
    config["circuits"]["extra"]["flow_lph"] = 60.
    peer = config["zones"]["other"] = deepcopy(config["zones"][ZONE])
    peer["indoor"] = "sensor.other"
    peer["paths"] = {"extra": peer["paths"]["loop"]}
    peer["shadow"]["groups"] = {"extra": peer["shadow"]["groups"]["loop"]}
    report["current"]["other"] = deepcopy(report["current"][ZONE])
    plan["zones"]["other"] = deepcopy(plan["zones"][ZONE])
    plan["group_flow_lph"]["extra"] = 60.
    slots = [set()] + [{"extra", "loop"}] * 4 + [set()] * 91
    _reschedule(plan, slots)
    result = _preview(report)
    assert "other_zone_demand" in _blocked(result)
    assert result["other_zones"] == ["other"]
    assert {"code": "other_zone", "zone": "other"} in result["site_blockers"]
    assert "too_many_groups" in _blocked(_preview(report, LIMITS | {"maximum_groups": 1}, selected=[ZONE, "other"]))
    peer["neighbor"] = config["zones"][ZONE]["indoor"]
    assert "linked_zone" in _blocked(_preview(report))


def _reschedule(plan, slots):
    plan.update(_pump(slots, NOW, plan["group_flow_lph"]))
    for z, row in plan["zones"].items():
        group = "loop" if z == ZONE else "extra"
        row["minutes"] = 15 * sum(group in slot for slot in slots)
        row["next_groups"] = [group] if group in slots[1] else []


def test_timing_flow_and_interlocks_are_derived_from_current_intervals(journal):
    report = _report(journal)
    plan = report["shadow_rolling"]
    for change, code in [
        ({"minimum_flow_lph": 100}, "flow_low"), ({"maximum_flow_lph": 80}, "flow_high"),
        ({"minimum_run_s": 3500}, "run_too_short"), ({"watchdog_s": 3500}, "watchdog_window"),
    ]:
        assert code in _blocked(_preview(report, LIMITS | change))
    _reschedule(plan, [set(), {"loop"}, set(), {"loop"}] + [set()] * 92)
    assert _preview(report)["simulation"]["starts"] == 2
    assert "pause_too_short" in _blocked(_preview(report, LIMITS | {"minimum_pause_s": 1200}))
    assert "pause_too_short" in _blocked(_preview(report, LIMITS | {"closing_s": 901}))
    _reschedule(plan, [set()] * 5 + [{"loop"}] + [set()] * 90)
    assert "no_demand" in _blocked(_preview(report))


def test_injected_permissions_invalid_intervals_and_bad_sensor_state_fail_closed(journal):
    report = _report(journal)
    for limits in [None, {}, LIMITS | {"confirmed": True}, LIMITS | {"minimum_run_s": False},
                   LIMITS | {"stop_s": 0}, LIMITS | {"maximum_flow_lph": float("inf")},
                   LIMITS | {"minimum_flow_lph": 181}, LIMITS | {"opening_s": 0.1}]:
        with pytest.raises(ValueError):
            room_pilot.validate_limits(limits)
        assert "invalid_limits" in _blocked(_preview(report, limits))
    for selection in [[], ["unknown"], [ZONE, ZONE]]:
        assert "invalid_selection" in _blocked(_preview(report, selected=selection))
    assert "profile_missing" in _blocked(_preview({"configured": False}))
    evidence = dict(confirmed=True, site_takeover_authorized=True, zones={ZONE: {"status": "tested"}})
    assert "fit_missing" in {r["code"] for r in _preview(report, evidence=evidence)["site_blockers"]}
    for mutation in [dict(start=AT.isoformat()), dict(flow_lph=900.), dict(groups=["bogus"]),
                     dict(groups=["loop", "loop"]), dict(end=NOW.isoformat())]:
        broken = deepcopy(report)
        broken["shadow_rolling"]["intervals"][0].update(mutation)
        assert "plan_invalid" in _blocked(_preview(broken))
    report["current"][ZONE]["mode"] = "ventilating"
    assert "room_unavailable" in _blocked(_preview(report))


def test_forecast_update_keeps_the_separately_proven_valve_response(journal):
    report = _report(journal)
    zone = report["profile"]["zones"][ZONE]
    metrics = {h: dict(train=160, train_days=10, selection=50, selection_days=3, test=48, test_days=3,
                       mae_k=0.2, p90_k=0.4, persistence_mae_k=0.3) for h in ("1", "3", "6", "12", "24")}
    forecast = dict(status="tested", models=zone["models"], reasons=[], groups={}, metrics=metrics,
                    split=dict(selection_start="2026-01-11T00:00Z", test_start="2026-01-14T00:00Z",
                               end="2026-01-18T00:00Z"))
    shadow = {k: zone["shadow"][k] for k in ("baseline", "groups")}
    gain_fit = dict(forecast, models={"1": {"intercept": 1.5}}, shadow=shadow, shadow_reasons=[],
                    shadow_metrics=metrics, groups={"loop": dict(shadow["groups"]["loop"], reason=None,
                                                               independent_rms_h=.2, test_days=3, sensitivity_k_per_h=.1)})
    evidence = dict(zones={ZONE: forecast}, gains={ZONE: gain_fit})
    site = {row["code"] for row in _preview(report, evidence=evidence)["site_blockers"]}
    assert "model_validation" in site and "fit_missing" not in site and "gain_missing" not in site
    gain_fit["groups"]["loop"]["independent_rms_h"] = .01
    assert "gain_missing" in {r["code"] for r in _preview(report, evidence=evidence)["site_blockers"]}
