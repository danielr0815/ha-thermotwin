"""Generate an offline site-pilot draft or evaluate explicitly supplied site data."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path

from custom_components.thermotwin.actuation_adapter import valve_endpoint
from custom_components.thermotwin.simulation import Simulation

MIN_PILOT_DAYS = 14
METER_RESULT = "not_demonstrated"


def _timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Provide offset-aware timestamps")
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("Provide offset-aware timestamps")
    return instant.astimezone(timezone.utc)


def _seconds(left: datetime, right: datetime) -> float:
    return (right - left).total_seconds()


def _reading(value):
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) != {"air_c", "lower_c", "upper_c"}:
        raise ValueError("A room observation needs air_c, lower_c and upper_c")
    air, lower, upper = (value[key] for key in ("air_c", "lower_c", "upper_c"))
    if any(type(number) not in (int, float) or not isfinite(number)
           for number in (lower, upper)) or lower > upper:
        raise ValueError("Comfort bounds must be finite and ordered")
    if air is None:
        return None
    if type(air) not in (int, float) or not isfinite(air):
        raise ValueError("Room temperature must be finite or missing")
    return air, lower, upper


def comfort_summary(period: dict, rooms: list[str], samples: list[dict]) -> dict:
    """Integrate observed intervals with explicit gaps and two-sided comfort targets."""
    start, end = (_timestamp(period[key]) for key in ("start", "end"))
    max_gap = period["max_gap_s"]
    duration = _seconds(start, end)
    if duration <= 0 or type(max_gap) is not int or max_gap <= 0:
        raise ValueError("Provide an ordered pilot period and a positive maximum sample gap")
    if not rooms or any(not isinstance(room, str) or not room.strip() for room in rooms):
        raise ValueError("Provide an explicit list of pilot rooms")
    if len(set(rooms)) != len(rooms):
        raise ValueError("Pilot rooms must be unique")
    totals = {room: {"observed_s": 0.0, "below_s": 0.0, "above_s": 0.0,
                    "underheat_kh": 0.0, "overheat_kh": 0.0} for room in rooms}
    previous_at, previous_rooms = None, {}
    for sample in samples:
        at = _timestamp(sample["at"])
        readings = sample["rooms"]
        if not start <= at <= end or previous_at is not None and at <= previous_at:
            raise ValueError("Pilot samples must be strictly ordered within the period")
        if not isinstance(readings, dict) or readings.keys() - totals.keys():
            raise ValueError("Sample names an unlisted pilot room")
        current_rooms = {room: _reading(readings.get(room)) for room in rooms}
        if previous_at is not None:
            elapsed = _seconds(previous_at, at)
            if elapsed <= max_gap:
                for room, row in totals.items():
                    value = previous_rooms[room]
                    if value is None or current_rooms[room] is None:
                        continue
                    air, lower, upper = value
                    row["observed_s"] += elapsed
                    if air < lower:
                        row["below_s"] += elapsed
                        row["underheat_kh"] += (lower - air) * elapsed / 3600
                    elif air > upper:
                        row["above_s"] += elapsed
                        row["overheat_kh"] += (air - upper) * elapsed / 3600
        previous_at, previous_rooms = at, current_rooms
    for row in totals.values():
        observed = row["observed_s"]
        row["missing_s"] = round(duration - observed, 6)
        row["coverage"] = round(observed / duration, 6)
        for key in ("below_s", "above_s", "underheat_kh", "overheat_kh"):
            row[key] = round(row[key], 6) if observed else None
    return totals


def _confirmed(record, start_by):
    if record is None:
        return False
    if not isinstance(record, dict):
        raise ValueError("Evidence must be an object")
    evidence, at = record.get("evidence"), record.get("at")
    if not isinstance(evidence, str) or not evidence.strip() or at is None:
        return False
    seen = _timestamp(at)
    return record.get("confirmed") is True and seen <= start_by


def handover_checks(handover: dict, start: datetime) -> dict:
    """Evaluate the documented SET-07 prerequisites for the complete pump group."""
    expected = handover.get("expected_endpoints", [])
    bindings = handover.get("bindings", [])
    if not isinstance(expected, list) or not isinstance(bindings, list):
        raise ValueError("Expected endpoints and bindings must be lists")
    if any(not isinstance(endpoint, str) or not endpoint.strip() for endpoint in expected):
        raise ValueError("Expected endpoint names must be nonempty")
    if any(not isinstance(row, dict) for row in bindings):
        raise ValueError("Each pump-group binding must be an object")
    actual = [row.get("endpoint") for row in bindings]
    channels = [row.get("channel") for row in bindings]
    bindings_complete = (
        len(expected) >= 2 and "pump" in expected
        and len(expected) == len(set(expected)) == len(actual)
        and all(isinstance(endpoint, str) for endpoint in actual)
        and set(expected) == set(actual)
        and all(isinstance(channel, str) and channel.strip() for channel in channels)
        and len(set(channels)) == len(channels)
        and all(_confirmed(row, start) for row in bindings)
    )
    outage = handover.get("outage")
    outage_passed = False
    if _confirmed(outage, start):
        timeout = outage.get("timeout_s")
        outage_started = _timestamp(outage["at"])
        if (type(timeout) in (int, float) and isfinite(timeout) and timeout > 0
                and all(outage.get(key) is not None for key in ("electrical_off_at", "hydraulic_still_at"))):
            electrical = _timestamp(outage["electrical_off_at"])
            hydraulic = _timestamp(outage["hydraulic_still_at"])
            outage_passed = (
                outage.get("pump_was_running") is True
                and outage.get("flow_path_preserved") is True
                and outage_started <= electrical <= hydraulic <= start
                and _seconds(outage_started, hydraulic) <= timeout
            )
    checks = {
        "legacy_controller_disabled": _confirmed(handover.get("legacy_off"), start),
        "whole_pump_group_bindings_confirmed": bindings_complete,
        "independent_outage_test_passed": outage_passed,
    }
    return {"checks": checks, "missing_or_failed": [key for key, passed in checks.items() if not passed],
            "set07_documented": all(checks.values())}


def _reference(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evaluate_site(data: dict) -> dict:
    """Evaluate a manual local record. Decisions and plant access remain external."""
    period, rooms = data["period"], data["rooms"]
    start, end = (_timestamp(period[key]) for key in ("start", "end"))
    comfort = comfort_summary(period, rooms, data["samples"])
    coverage_minimum = period.get("minimum_room_coverage")
    if coverage_minimum is not None and (
        type(coverage_minimum) not in (int, float) or not isfinite(coverage_minimum)
        or not 0 < coverage_minimum <= 1
    ):
        raise ValueError("Room coverage minimum must be in (0, 1]")
    handover = handover_checks(data.get("handover", {}), start)
    releases = data.get("evidence", {})
    monitoring = data.get("monitoring", {})
    violations = monitoring.get("limit_violations", [])
    if not isinstance(violations, list):
        raise ValueError("Limit violations must be a list")
    for row in violations:
        if (not start <= _timestamp(row["at"]) <= end or not _reference(row.get("limit"))
                or not _reference(row.get("evidence"))
                or type(row.get("software_caused")) not in (bool, type(None))):
            raise ValueError("Invalid plant limit observation")
    limit_complete = monitoring.get("limit_log_complete") is True
    minimum_duration = _seconds(start, end) >= MIN_PILOT_DAYS * 86400
    prerequisites = {
        "minimum_14_days": minimum_duration,
        "set07_documented": handover["set07_documented"],
        "software_evidence": _reference(releases.get("software")),
        "hardware_evidence": _reference(releases.get("hardware")),
        "resident_instruction": _reference(releases.get("resident_instruction")),
        "disturbances_reviewed": _reference(releases.get("disturbances_reviewed")),
        "no_software_caused_plant_limit_violation": limit_complete and all(
            row.get("software_caused") is False for row in violations
        ),
        "room_coverage_meets_pilot_target": coverage_minimum is not None and all(
            row["observed_s"] / _seconds(start, end) >= coverage_minimum for row in comfort.values()
        ),
    }
    return {
        "schema": 1,
        "scope": "site_observations",
        "period": period,
        "room_comfort": comfort,
        "plant_limits": {"log_complete": limit_complete, "violations": violations},
        "handover": handover,
        "pilot_prerequisites": prerequisites,
        "pilot_documentation_complete": all(prerequisites.values()),
        "predictive_model_evidence_recorded": _reference(releases.get("model")),
        "site_takeover_authorized": False,
        "energy_savings": METER_RESULT,
    }


def _simulate_handover(sim: Simulation, installation: str) -> dict:
    """Use qualification and a copied, running virtual endpoint for SET-07 evidence."""
    view = sim.snapshot()
    control = view["local_control"]
    qualification = control["qualification"]
    endpoints = ["pump", *(valve_endpoint(group) for group in sorted(control["valves"]))]
    needed = {"pump": {"pump_off", "pump_on", "pump_stop"}}
    needed.update({endpoint: {"valve_logical_0", "valve_logical_100", "valve_profile"}
                   for endpoint in endpoints if endpoint != "pump"})
    bindings = []
    for endpoint in endpoints:
        checks = [check for check in qualification["checks"] if check.get("endpoint") == endpoint]
        if {check["id"] for check in checks if check["passed"]} == needed[endpoint]:
            bindings.append(endpoint)
    legacy_check = any(check["id"] == "legacy_controller_inactive" and check["passed"]
                       for check in qualification["checks"])
    sim.control_action("watchdog_test", {}, installation=installation)
    watchdog = sim.snapshot()["local_control"]["watchdog_test"]
    return {
        "legacy_controller_inactive_at_s": qualification["at"] if legacy_check else None,
        "qualification_at_s": qualification["at"],
        "expected_endpoints": endpoints,
        "qualified_endpoints": bindings,
        "qualification": qualification,
        "watchdog": watchdog,
        "pump_running_at_outage_start": view["pump_on"],
        "passed_in_simulation": legacy_check and qualification["all_passed"] and set(bindings) == set(endpoints)
        and watchdog["passed"] and view["pump_on"] is True,
    }


def simulate() -> dict:
    sim = Simulation(time_zone="Europe/Berlin")
    installation = "synthetic-pilot"
    rejected = Simulation(time_zone="Europe/Berlin")
    try:
        rejected.control_action("commission", {"preset": "reference", "legacy_controller_active": True},
                                installation=installation)
    except ValueError:
        legacy_active_blocked = not rejected.snapshot()["local_control"]["started"]
    else:
        legacy_active_blocked = False
    sim.control_action("commission", {"preset": "reference", "legacy_controller_active": False},
                       installation=installation)
    sim.control_action("mode", {"mode": "FALLBACK"}, installation=installation)
    config = sim.configuration()
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    samples = []
    handover = {}
    interlock = None
    for elapsed in range(0, 1801, 60):
        if elapsed in (1200, 1380):
            sim.control_action("room_sensor", {"room": "main", "online": elapsed == 1380},
                               installation=installation)
        if elapsed == 900:
            handover = _simulate_handover(sim, installation)
            sim.control_action("instruments", {"signals": {"interlock": True}}, installation=installation)
            fault = sim.snapshot()["local_control"]
            request = fault["pump"]["command_requested"]
            interlock = {
                "received_at_s": elapsed,
                "off_requested_at_s": next(
                    (row["at"] for row in reversed(fault["journal"])
                     if row.get("command_id") == request["command_id"] and row["event"] == "command_requested"),
                    None,
                ),
                "electrical_off_confirmed": fault["pump"]["off_confirmed"],
                "state": fault["state"],
                "reason": fault["reason_code"],
            }
            restart = Simulation.from_state(sim.export_state(), restart=True).snapshot()
            interlock["after_restart_pump_on"] = restart["pump_on"]
            interlock["after_restart_state"] = restart["local_control"]["state"]
        view = sim.snapshot()
        samples.append({"at": view["time"], "rooms": {
            room["id"]: {"air_c": room["room_temperature"], "lower_c": room["target_min"],
                         "upper_c": room["target_max"]} for room in view["rooms"]
        }})
        if elapsed < 1800:
            sim.step(60)
    period = {"start": samples[0]["at"], "end": samples[-1]["at"], "max_gap_s": 60}
    return {
        "schema": 1,
        "scope": "simulation",
        "configuration_sha256": config_hash,
        "period": period,
        "room_comfort": comfort_summary(period, [room["id"] for room in config["rooms"]], samples),
        "handover": handover | {"legacy_active_blocked": legacy_active_blocked},
        "interlock": interlock,
        "minimum_14_days": False,
        "site_takeover_authorized": False,
        "energy_savings": METER_RESULT,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-input", type=Path, help="Local JSON record with explicitly observed site data")
    parser.add_argument("--output", type=Path, help="Create a new JSON file instead of printing to stdout")
    args = parser.parse_args()
    try:
        result = evaluate_site(json.loads(args.site_input.read_text(encoding="utf-8"))) if args.site_input else simulate()
        output = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            fd = os.open(args.output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                file.write(output)
        else:
            print(output, end="")
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"Pilot report failed: {error}\n")


if __name__ == "__main__":
    main()
