"""Run M6 planning and the next M3 sequence against synthetic fixtures."""
import argparse
import json
import os
from statistics import median
from time import monotonic

from custom_components.thermotwin.planner import plan_heat, planner_input
from custom_components.thermotwin.simulation import Simulation


def virtual_scene(*, rooms=2):
    sim = Simulation()
    config = sim.configuration()
    for program in config["programs"]:
        program["points"] = [
            {"id": "always", "local_time": "00:00", "weekdays": list(range(1, 8)),
             "nominal_c": 21 if program["id"] == "comfort" else 19,
             "minimum_offset_k": 0.5, "maximum_offset_k": 5.0},
        ]
    if rooms > 2:
        config["rooms"] = [
            {**config["rooms"][0], "id": f"room_{index:02}", "name": f"Room {index:02}",
             "temperature_sensor": f"virtual:room_{index:02}"} for index in range(rooms)
        ]
        config["circuits"] = [
            {**config["circuits"][0], "id": f"loop_{index:02}_{side}", "name": f"Loop {index:02} {side}",
             "room_id": f"room_{index:02}", "valve_group": f"valve_{index:02}"}
            for index in range(rooms) for side in range(2)
        ]
    sim.configure(config)
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.model_action("enable", {}, 0)
    sim.control_action("mode", {"mode": "CONTROL"}, installation="test")
    return sim


def reference():
    sim = virtual_scene()
    source = planner_input(sim)
    result = plan_heat(source, budget_s=10)
    assert result.first_plan is not None
    assert result.actuator_steps[0]["realized_seconds"] > 0
    sim.control_action("plan", {"plan": result.first_plan}, installation="test")
    sim.step(600)
    pulse = sim._actuators.snapshot()["pulse"]
    assert pulse["plan_id"] == result.first_plan["plan_id"] and pulse["useful_flow_seconds"] > 0
    return {
        "scope": "synthetic_two_room_m3_m4",
        "model_version": source.model.version,
        "horizon_s": source.horizon_s,
        "solver": result.solver,
        "actuator_steps": result.actuator_steps,
        "selected_m3_receipt": pulse,
        "terminal": result.terminal,
        "candidate_summary": [
            {key: value for key, value in item.items() if key != "actuator_steps"} for item in result.candidates
        ],
    }


def load(samples):
    source = planner_input(virtual_scene(rooms=30))
    runs = []
    for _ in range(samples):
        started = monotonic()
        result = plan_heat(source, budget_s=10)
        runs.append({
            "elapsed_s": round(monotonic() - started, 6), "reason": result.reason,
            "first_plan": result.first_plan, "validated": sum(row["validated"] for row in result.candidates),
            "horizon_complete": result.terminal.get("complete", False),
        })
    times = sorted(run["elapsed_s"] for run in runs)
    rank_95 = (95 * len(times) + 99) // 100
    return {
        "scope": "synthetic_thermal_and_hydraulic_load",
        "room_count": len(source.model.rooms), "circuit_count": len(source.model.circuits),
        "valve_group_count": len(source.sequence.group_profiles), "cpu_count_visible": os.cpu_count(),
        "p50_s": median(times), "p95_s": times[rank_95 - 1],
        "runs": runs,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--load-samples", type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(load(args.load_samples) if args.load_samples else reference(), ensure_ascii=False, indent=2))
