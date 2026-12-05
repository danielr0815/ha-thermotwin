"""M6 planner acceptance on synthetic scenes and the local M3 sequencer."""
from dataclasses import replace
from datetime import timedelta
from threading import Event

import pytest

from custom_components.thermotwin import planner
from custom_components.thermotwin.actuation import Sequencer
from custom_components.thermotwin.planner import plan_heat, planner_input
from custom_components.thermotwin.planner_objective import passive_upper_episodes
from custom_components.thermotwin.planner_physics import ControlSpan, ThermalPoint, Trajectory, pulse_duty, simulate
from custom_components.thermotwin.planner_timeline import Timeline
from custom_components.thermotwin.planner_types import Budget
from custom_components.thermotwin.simulation import Simulation
from custom_components.thermotwin.thermal_water import ThermalControls
from examples.planning import virtual_scene


def commissioning_example(*, high_headroom=False, period_s=None):
    sim = Simulation()
    if high_headroom:
        config = sim.configuration()
        for program in config["programs"]:
            program["points"] = [
                {
                    "id": "always", "local_time": "00:00", "weekdays": list(range(1, 8)),
                    "nominal_c": 21 if program["id"] == "comfort" else 19,
                    "minimum_offset_k": 0.5, "maximum_offset_k": 5.0,
                },
            ]
        sim.configure(config)
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    if period_s is not None:
        seq = sim._actuators
        checkpoint = seq.serialize()
        checkpoint["profile"]["period_s"] = period_s
        checkpoint["period"]["duration"] = period_s
        clone = Sequencer.restore(checkpoint, restart=False)
        sim._local_control.sequence = sim._actuators = clone
    sim.model_action("enable", {}, 0)
    sim.control_action("mode", {"mode": "CONTROL"}, installation="test")
    return sim


def test_planner_executes_its_first_checked_command_and_retains_room_forecasts():
    sim = commissioning_example(high_headroom=True)
    source = planner_input(sim)
    before = sim._actuators.serialize()
    result = plan_heat(source, budget_s=10)
    assert sim._actuators.serialize() == before
    assert result.first_plan["duty"] > 0
    assert result.actuator_steps[0]["realized_seconds"] > 0
    assert len(result.actuator_steps) == 3
    assert {"pump", "valve:valve_main"} <= {
        target["actuator_id"] for target in result.actuator_steps[0]["logical_targets"]
    }
    assert [edge["target_state"] for edge in result.actuator_steps[0]["observed_virtual_pump_edges"]] == ["on", "off"]
    assert all(step["earliest"].endswith("+00:00") for step in result.actuator_steps)
    assert {"fractional", "immediate", "late", "preopen"} <= {
        row["strategy"] for row in result.candidates
    }
    assert result.energy["heat_input_unit"] == "K_floor_effect"
    assert result.energy["pump_seconds"] > 0
    assert result.energy["pump_power_source"] == "synthetic_nameplate_estimate"
    final_time = (source.now + timedelta(hours=48)).isoformat()
    assert result.predicted_room_temperatures["main"][-1]["at"] == final_time
    assert result.terminal["complete"]
    assert result.terminal["horizon"]["at"] == final_time
    sim.control_action("plan", {"plan": result.first_plan}, installation="test")
    sim.step(600)
    assert sim._actuators.pulse.pulse_id > 0
    assert sim._actuators.pulse.plan_id == result.first_plan["plan_id"]
    assert sim._actuators.pulse.useful_flow_seconds > 0


def test_no_added_heat_baseline_explains_unavoidable_upper_limit():
    sim = commissioning_example()
    source = planner_input(sim)
    result = plan_heat(source, budget_s=8)
    assert result.first_plan is not None
    passive = result.comfort["neighbor"]["unavoidable_upper"]
    assert passive["reason"] == "no_added_heat_baseline"
    assert passive["validated_through"] == result.solver["thermal_validation_through"]
    assert passive["episodes"]
    assert any(row.get("reason") == "upper_limit" for row in result.candidates)
    rejected = next(row for row in result.candidates if row.get("reason") == "upper_limit")
    assert any(item["additional_k"] > 0 for item in rejected["upper_violations"].values())


def test_passive_return_does_not_merge_independent_upper_limit_episodes():
    sim = commissioning_example()
    config = sim.configuration()
    main = next(program for program in config["programs"] if program["id"] == "comfort")
    for label, minute, nominal in (("relax", 10, 21.0), ("setback", 20, 19.0)):
        main["points"].append({
            "id": label, "local_time": f"07:{minute}", "weekdays": list(range(1, 8)),
            "nominal_c": nominal, "minimum_offset_k": 0.5, "maximum_offset_k": 0.3,
        })
    sim.configure(config)
    source = planner_input(sim)
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(source, 1800, budget)
    points = tuple(
        ThermalPoint(second, replace(source.state, air_c=dict(source.state.air_c) | {"main": celsius}), 0.0)
        for second, celsius in ((0, 20.6), (60, 20.25), (120, 20.75), (600, 20.8), (1200, 21.0), (1800, 20.0))
    )
    trajectory = Trajectory(points, 0.0, "K_floor_effect", ())
    cool, superseded, open_end = passive_upper_episodes(timeline, trajectory, budget, scenario="nominal")["main"]
    assert cool["passive_end"] == "returned"
    assert cool["passive_return_at"] == timeline.iso(60)
    assert cool["started_at"] == timeline.iso(0)
    assert superseded["started_at"] == timeline.iso(120)
    assert superseded["passive_end"] == "superseded"
    assert superseded["passive_return_at"] is None
    assert superseded["ended_at"] == timeline.iso(600)
    assert open_end["started_at"] == timeline.iso(1200)
    assert open_end["limit_c"] == 19.3
    assert open_end["passive_end"] == "open"
    assert open_end["passive_return_at"] is None
    assert open_end["validated_through"] == timeline.iso(1800)


def test_deadline_and_version_fail_closed():
    source = planner_input(commissioning_example())
    result = plan_heat(source, budget_s=0)
    assert result.first_plan is None
    assert result.reason == "time_limit"
    cancel = Event()
    cancel.set()
    result = plan_heat(source, cancel=cancel)
    assert result.first_plan is None and result.reason == "cancelled"
    result = plan_heat(replace(source, active_model_version="stale"))
    assert result.first_plan is None and result.reason == "stale_model_version"
    with pytest.raises(ValueError, match="24 to 72"):
        plan_heat(replace(source, horizon_s=23 * 3600))


def test_timeout_after_a_completed_evaluation_returns_the_checked_action(monkeypatch):
    source = planner_input(commissioning_example())
    elapsed = 0.0
    evaluate = planner.evaluate

    def finish_first(*args, **kwargs):
        nonlocal elapsed
        outcome = evaluate(*args, **kwargs)
        elapsed = 1.0
        return outcome

    monkeypatch.setattr(planner, "evaluate", finish_first)
    result = plan_heat(source, budget_s=1, clock=lambda: elapsed)
    assert result.reason == "time_limit"
    assert result.first_plan["duty"] == 0
    assert len(result.candidates) == 1 and result.candidates[0]["validated"]
    clone = Sequencer.restore(source.sequence.serialize(), restart=False)
    assert clone.submit_plan(clone.now, result.first_plan, source.permitted) == "accepted"


def test_demand_keeps_searching_after_only_a_passive_plan_is_checked(monkeypatch):
    source = planner_input(commissioning_example(high_headroom=True))
    assert any(context.demand for context in source.room_context.values())
    elapsed = 0.0
    evaluate = planner.evaluate

    def cross_forecast_reserve(*args, **kwargs):
        nonlocal elapsed
        outcome = evaluate(*args, **kwargs)
        elapsed = .70
        return outcome

    monkeypatch.setattr(planner, "evaluate", cross_forecast_reserve)
    result = plan_heat(source, budget_s=1, clock=lambda: elapsed)
    assert result.first_plan["duty"] > 0
    assert result.actuator_steps[0]["realized_seconds"] > 0


def test_aggregate_m4_uses_coarser_thermal_projection_only():
    source = planner_input(commissioning_example(high_headroom=True))
    flow = ThermalControls(pump_on=True, effective_flow={"loop_main": 0.4})
    detailed = source.model.advance(source.state, 1800, flow, source.disturbances)
    aggregate = source.model.advance(
        source.state, 1800, flow, source.disturbances, resolve_pipe_response=False,
    )
    assert detailed.diagnostics.steps > 3 * aggregate.diagnostics.steps
    for room in source.model.room_ids:
        assert abs(detailed.state.air_c[room] - aggregate.state.air_c[room]) < 0.03


def test_small_discrete_reference_search_agrees_and_is_repeatable():
    source = planner_input(commissioning_example(high_headroom=True, period_s=121))
    checkpoint = source.sequence.serialize()
    checkpoint["profile"]["pump_start_strategy"] = "immediate"
    checkpoint["profile"]["minimum_on_s"] = 120
    source = replace(
        source, sequence=Sequencer.restore(checkpoint, restart=False),
        permitted={"valve_main": True, "valve_neighbor": False}, horizon_s=24 * 3600,
    )
    ordinary = plan_heat(source, budget_s=10)
    exhaustive = plan_heat(source, budget_s=10, exhaustive=True)
    repeated = plan_heat(source, budget_s=10, exhaustive=True)
    assert exhaustive.solver["search"] == "small_reference"
    assert exhaustive.reason == repeated.reason == "search_complete"
    assert exhaustive.first_plan == repeated.first_plan
    assert exhaustive.candidates == repeated.candidates
    assert exhaustive.actuator_steps[0]["realized_seconds"] >= ordinary.actuator_steps[0]["realized_seconds"]
    assert {tuple(row["groups"]) for row in exhaustive.candidates} == {(), ("valve_main",)}
    assert any(row["requested_seconds"] == source.sequence.profile.minimum_on_s for row in exhaustive.candidates)
    assert any(
        row["validated"] and row["actuator_steps"][2]["realized_seconds"] > 0
        and row["actuator_steps"][2]["first_heat_at"] is not None
        for row in exhaustive.candidates
    )


def test_reference_lattice_contains_bounded_followups_and_adaptive_strategies():
    source = planner_input(commissioning_example(high_headroom=True, period_s=360))
    checkpoint = source.sequence.serialize()
    for valve in checkpoint["valves"].values():
        valve["profile"].update(open_delay_s=10, open_time_constant_s=3)
    source = replace(source, sequence=Sequencer.restore(checkpoint, restart=False))
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(source, 7200, budget)
    bounded = set(planner._plans(source, timeline, checkpoint, 0, exhaustive=False))
    exhaustive = set(planner._plans(source, timeline, checkpoint, 0, exhaustive=True))
    assert bounded < exhaustive
    assert {"immediate", "fractional", "late", "preopen"} <= {
        pulse.strategy for plan in exhaustive for pulse in plan if pulse.seconds
    }
    assert any(plan[2].seconds for plan in exhaustive)


def test_actual_program_change_keeps_its_live_minimum_and_nominal_deadline():
    sim = commissioning_example(high_headroom=True)
    config = sim.configuration()
    next(program for program in config["programs"] if program["id"] == "comfort")["points"][0]["nominal_c"] += 1
    sim.configure(config)
    source = planner_input(sim)
    target = sim._anchored_target("main", sim._now)
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(source, 7200, budget)
    assert target.minimum_required_at == sim._now
    assert target.deadline == sim._now + timedelta(hours=2)
    for when in (0, 300, 3600):
        resolved = timeline.band("main", when).target
        assert resolved.minimum_required_at == target.minimum_required_at
        assert resolved.deadline == target.deadline


def test_m4_diagnostic_allowance_and_storage_uncertainties_survive_snapshot():
    source = planner_input(commissioning_example(high_headroom=True))
    assert source.floor_uncertainty_k and source.mass_uncertainty_k and source.air_uncertainty_k
    hot = planner._warm_storage(source, source.model, source.state)
    assert hot.floor_c["main"] > source.state.floor_c["main"]
    assert hot.mass_c["main"] > source.state.mass_c["main"]
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(source, 7200, budget)
    flows = ThermalControls(pump_on=True, effective_flow={"loop_main": 0.4}, uncertainty_fraction=0.1)
    model_result = source.model.advance(source.state, 60, flows, source.disturbances)
    path = simulate(source.model, source.state, timeline, (ControlSpan(0, 60, flows),), 240, (), budget)
    allowance = model_result.diagnostics.process_uncertainty_k
    assert allowance > max(source.model.process_uncertainty_k, source.disturbances.input_uncertainty_k)
    assert path.point_at(60).margin("main") == pytest.approx(allowance)
    assert path.point_at(240).margin("main") >= allowance - 1e-12
    assert path.point_at(60).margin("neighbor") < allowance


def test_known_later_setback_is_checked_against_passive_continuation():
    sim = commissioning_example(high_headroom=True)
    config = sim.configuration()
    main = next(program for program in config["programs"] if program["id"] == "comfort")
    main["points"].append(
        {"id": "setback", "local_time": "14:00", "weekdays": list(range(1, 8)),
         "nominal_c": 16.0, "minimum_offset_k": 0.5, "maximum_offset_k": 0.3},
    )
    sim.configure(config)
    source = planner_input(sim)
    result = plan_heat(source, budget_s=14)
    edge = (source.now + timedelta(hours=7)).isoformat()
    assert edge in result.solver["afterheat_program_checks"]
    assert result.first_plan is not None and result.first_plan["duty"] == 0
    passive = result.comfort["main"]["unavoidable_upper"]
    episodes = [item for item in passive["episodes"] if item["started_at"] == edge]
    assert episodes
    assert all(item["limit_c"] == 16.3 and item["passive_end"] == "open" for item in episodes)
    assert all(item["validated_through"] == result.solver["thermal_validation_through"] for item in episodes)
    assert any(
        row.get("upper_violations", {}).get("main", {}).get("at", "") >= edge
        and row["upper_violations"]["main"]["limit_c"] == 16.3
        for row in result.candidates
    )


def test_short_ventilation_keeps_reference_demand_and_independent_group_available():
    closed = virtual_scene(rooms=3)
    configuration = closed.configuration()
    for room in configuration["rooms"]:
        if room["id"] != "room_01":
            room["program_id"] = "comfort_neighbor"
    quiet = next(program for program in configuration["programs"] if program["id"] == "comfort_neighbor")
    quiet["points"][0]["nominal_c"] = 19.5
    closed.configure(configuration)
    opened = Simulation.from_state(closed.export_state(), restart=False)
    opened.set_window(True, room="room_00")
    closed.step(600)
    opened.step(600)
    before_opening = planner_input(closed)
    during = planner_input(opened)
    assert during.short_openings == {"room_00"}
    assert during.room_context["room_00"].short_reference_required
    assert during.state.air_c["room_00"] < during.demand_state.air_c["room_00"]
    assert during.demand_state.air_c["room_00"] == pytest.approx(before_opening.state.air_c["room_00"], abs=0.1)
    assert during.ventilation_pulse_caps["valve_00"] == 0
    assert "valve_01" not in during.ventilation_pulse_caps
    comparison = plan_heat(before_opening, budget_s=8)
    result = plan_heat(during, budget_s=8)
    assert comparison.first_plan["groups"] == result.first_plan["groups"] == ["valve_01"]
    assert comparison.first_plan["duty"] == result.first_plan["duty"] > 0
    assert all("valve_00" not in step["groups"] for step in result.actuator_steps)


def test_short_ventilation_preserves_confirmed_demand_then_uses_local_long_setback():
    sim = virtual_scene(rooms=3)
    room = "room_00"
    assert sim._local_control.decisions[room].demand
    sim.set_window(True, room=room)
    sim.step(90)
    short = planner_input(sim)
    assert short.room_context[room].demand
    assert "valve_00" not in short.ventilation_pulse_caps
    sim.step(1200)
    long = planner_input(sim)
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(long, long.sequence.now + 7200, budget)
    current = timeline.band(room, long.sequence.now).target
    assert long.room_context[room].regime == "long"
    assert current == sim._local_control.decisions[room].target
    assert current.nominal == pytest.approx(sim._anchored_target(room, sim._now).nominal - 2)
    assert timeline.band("room_01", long.sequence.now).target.nominal == 21


def test_short_window_reevaluation_preserves_already_accepted_pending_pulse():
    sim = virtual_scene(rooms=3)
    seq = sim._actuators
    plan = {
        "plan_id": "already-accepted", "instance_id": seq.instance_id, "config_version": seq.config_version,
        "generation": seq.generation, "issued_at": 0, "valid_until": 300, "starts_at": 600,
        "prepare_at": 150, "duty": 40.0, "groups": ["valve_00"],
    }
    sim.control_action("plan", {"plan": plan}, installation="test")
    sim.set_window(True, room="room_00")
    sim.step(90)
    result = plan_heat(planner_input(sim), budget_s=5)
    assert result.reason == "committed_short_ventilation_sequence" and result.first_plan is None
    sim.step(560)
    assert sim._actuators.pulse.plan_id == plan["plan_id"]
    assert sim._actuators.pulse.pulse_started_at == 600


def test_planner_preheats_before_a_known_program_increase():
    sim = Simulation()
    config = sim.configuration()
    main = next(program for program in config["programs"] if program["id"] == "comfort")
    main["points"] = [
        {"id": "early", "local_time": "00:00", "weekdays": list(range(1, 8)),
         "nominal_c": 19.0, "minimum_offset_k": 0.5, "maximum_offset_k": 10.0},
        {"id": "rise", "local_time": "07:25", "weekdays": list(range(1, 8)),
         "nominal_c": 20.5, "minimum_offset_k": 0.5, "maximum_offset_k": 8.5},
    ]
    neighbor = next(program for program in config["programs"] if program["id"] == "comfort_neighbor")
    neighbor["points"] = [
        {"id": "constant", "local_time": "00:00", "weekdays": list(range(1, 8)),
         "nominal_c": 19.0, "minimum_offset_k": 0.5, "maximum_offset_k": 10.0},
    ]
    sim.configure(config)
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.model_action("enable", {}, 0)
    sim.control_action("mode", {"mode": "CONTROL"}, installation="test")
    source = planner_input(sim)
    result = plan_heat(source, budget_s=8)
    assert source.state.air_c["main"] > result.predicted_room_temperatures["main"][0]["nominal_c"]
    assert result.actuator_steps[0]["realized_seconds"] > 0
    change = next(row for row in result.predicted_room_temperatures["main"] if row["nominal_c"] == 20.5)
    assert result.actuator_steps[0]["first_heat_at"] < change["at"]


def test_too_cold_manual_supply_reports_comfort_slack_and_no_mixer():
    source = planner_input(commissioning_example(high_headroom=True))
    cold = replace(source.state, last_supply_c=16.0)
    source = replace(source, state=cold, disturbances=replace(source.disturbances, supply_c=16.0))
    result = plan_heat(source, budget_s=6)
    assert result.first_plan["duty"] == 0
    assert result.comfort["main"]["minimum_slack_k"] > 0
    assert result.comfort["main"]["reason"] == "insufficient_supply_or_flow"
    assert result.comfort["main"]["manual_supply_hint"] == "check_supply_temperature_and_available_flow"
    assert all(not step["groups"] for step in result.actuator_steps)


def test_quantized_runtime_round_trips_into_m3_on_irregular_period():
    for period in (101, 899, 1800, 2713):
        for seconds in range(period + 1):
            duty = pulse_duty(seconds, period)
            assert 0.0 <= duty <= 100.0
            assert int(period * duty / 100) == seconds
