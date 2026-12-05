"""Regression evidence for the offline pilot report and its site prerequisites."""

from copy import deepcopy
from datetime import datetime, timedelta

import pytest

from scripts.pilot_report import comfort_summary, evaluate_site, simulate


def test_synthetic_pilot_uses_virtual_electrical_evidence_and_real_snapshot_gaps():
    result = simulate()
    assert result == simulate()
    assert result["scope"] == "simulation"
    assert result["site_takeover_authorized"] is False
    assert result["energy_savings"] == "not_demonstrated"
    handover = result["handover"]
    assert handover["legacy_active_blocked"]
    assert handover["legacy_controller_inactive_at_s"] == 0
    assert handover["passed_in_simulation"]
    assert handover["qualified_endpoints"] == ["pump", "valve:valve_main", "valve:valve_neighbor"]
    assert handover["watchdog"] == {
        "scope": "virtual", "at": 900, "deadline": 930,
        "cut_out": True, "off_confirmed": True, "passed": True,
    }
    interlock = result["interlock"]
    assert interlock["off_requested_at_s"] - interlock["received_at_s"] <= 2
    assert interlock["electrical_off_confirmed"]
    assert interlock["after_restart_pump_on"] is False
    assert interlock["state"] == interlock["after_restart_state"] == "FAULT"
    assert result["room_comfort"]["main"]["missing_s"] == 240
    assert result["room_comfort"]["neighbor"]["coverage"] == 1
    assert result["room_comfort"]["neighbor"]["overheat_kh"] > 0


def test_comfort_integration_excludes_missing_and_overlong_intervals():
    start = "2026-01-01T00:00:00Z"
    end = "2026-01-01T06:00:00Z"

    def record(hour, air):
        return {"at": f"2026-01-01T{hour:02}:00:00Z", "rooms": {
            "room": {"air_c": air, "lower_c": 20, "upper_c": 22}
        }}

    result = comfort_summary(
        {"start": start, "end": end, "max_gap_s": 3600}, ["room", "entirely-missing"],
        [record(0, 19), record(1, 23), record(2, 20), record(3, None), record(5, 19)],
    )
    assert result["room"] == {
        "observed_s": 7200, "missing_s": 14400, "coverage": 0.333333,
        "below_s": 3600, "above_s": 3600, "underheat_kh": 1, "overheat_kh": 1,
    }
    assert result["entirely-missing"]["underheat_kh"] is None
    assert result["entirely-missing"]["coverage"] == 0


def site_input():
    start, end = "2026-01-02T00:00:00Z", "2026-01-16T00:00:00Z"
    prior = "2026-01-01T00:00:00Z"
    reading = {"air_c": 20, "lower_c": 19, "upper_c": 21}
    note = {"at": prior, "evidence": "manual test evidence", "confirmed": True}
    return {
        "period": {"start": start, "end": end, "max_gap_s": 3600, "minimum_room_coverage": 0.9},
        "rooms": ["pilot-room"],
        "samples": [
            {"at": (datetime.fromisoformat(start) + timedelta(hours=hour)).isoformat(),
             "rooms": {"pilot-room": reading}} for hour in range(14 * 24 + 1)
        ],
        "handover": {
            "legacy_off": note.copy(), "expected_endpoints": ["pump", "valve-a", "valve-b"],
            "bindings": [{"endpoint": endpoint, "channel": f"channel-{index}", **note}
                         for index, endpoint in enumerate(["pump", "valve-a", "valve-b"])],
            "outage": {
                **note, "timeout_s": 30, "pump_was_running": True, "flow_path_preserved": True,
                "electrical_off_at": "2026-01-01T00:00:20Z", "hydraulic_still_at": "2026-01-01T00:00:30Z",
            },
        },
        "evidence": {key: f"reference {key}" for key in
                     ("software", "hardware", "model", "resident_instruction", "disturbances_reviewed")},
        "monitoring": {"limit_log_complete": True, "limit_violations": []},
    }


@pytest.mark.parametrize("missing", ["legacy_off", "bindings", "outage"])
def test_any_missing_set07_evidence_blocks_handover_documentation(missing):
    data = site_input()
    data["handover"].pop(missing)
    report = evaluate_site(data)
    assert report["handover"]["set07_documented"] is False
    assert report["pilot_documentation_complete"] is False
    assert report["site_takeover_authorized"] is False


def test_partial_bindings_failed_outage_and_limit_attribution_are_blockers():
    data = site_input()
    baseline = evaluate_site(data)
    assert baseline["handover"]["set07_documented"]
    assert baseline["pilot_documentation_complete"]
    assert baseline["site_takeover_authorized"] is False
    uncovered = deepcopy(data)
    uncovered["samples"] = uncovered["samples"][:2]
    assert not evaluate_site(uncovered)["pilot_prerequisites"]["room_coverage_meets_pilot_target"]
    incomplete = deepcopy(data)
    incomplete["handover"]["bindings"].pop()
    assert not evaluate_site(incomplete)["handover"]["checks"]["whole_pump_group_bindings_confirmed"]
    overlap = deepcopy(data)
    overlap["handover"]["bindings"][2]["channel"] = overlap["handover"]["bindings"][1]["channel"]
    assert not evaluate_site(overlap)["handover"]["checks"]["whole_pump_group_bindings_confirmed"]
    late = deepcopy(data)
    late["handover"]["outage"]["hydraulic_still_at"] = "2026-01-01T00:00:31Z"
    assert not evaluate_site(late)["handover"]["checks"]["independent_outage_test_passed"]
    data["monitoring"]["limit_violations"] = [{
        "at": data["period"]["start"], "limit": "example limit",
        "evidence": "measurement reference", "software_caused": None,
    }]
    report = evaluate_site(data)
    assert not report["pilot_prerequisites"]["no_software_caused_plant_limit_violation"]
    assert not report["pilot_documentation_complete"]
    assert report["energy_savings"] == "not_demonstrated"
