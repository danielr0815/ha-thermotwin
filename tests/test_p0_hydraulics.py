"""P0 evidence from the caller-clocked plant and its virtual transport only."""

import json
from dataclasses import replace
from math import exp

import pytest

from custom_components.thermotwin.actuation import ActuationProfile, Sequencer, ValveProfile
from custom_components.thermotwin.simulation import Simulation


def _pump(**settings):
    qualified = ActuationProfile(
        pump_start_strategy="immediate",
        internal_endpoints_qualified=True,
        rest_pwm_excluded=True,
        watchdog_qualified=True,
        watchdog_timeout_s=30,
        safety_qualified=True,
        commissioned=True,
    )
    return replace(qualified, **settings)


def _valve(**settings):
    return replace(
        ValveProfile(
            open_delay_s=0,
            close_delay_s=0,
            open_time_constant_s=2,
            close_time_constant_s=2,
            flow_qualified=True,
        ),
        **settings,
    )


def _run(sequence, until, *, permitted=None, demand=None):
    if permitted is None:
        permitted = dict.fromkeys(sequence.group_profiles, True)
    if demand is None:
        demand = {"a": True}
    for second in range(sequence.now + 1, until + 1):
        sequence.step(second, permitted, demand)


def _edge_trace(sequence, endpoint="pump", *, event="command_requested"):
    value_field = "target_state" if event == "command_requested" else "value"
    return [
        (row["at"], row[value_field])
        for row in sequence.adapter.journal
        if row["event"] == event and row["endpoint"] == endpoint
    ]


def _valve_state(sequence, group="a"):
    return sequence.snapshot()["valves"][group]["hydraulic_state_estimated"]


def _plan(sequence, plan_id, *, groups, duty, starts_at=0):
    return {
        "plan_id": plan_id,
        "instance_id": sequence.instance_id,
        "config_version": sequence.config_version,
        "generation": sequence.generation,
        "issued_at": sequence.now,
        "valid_until": sequence.now + 120,
        "starts_at": starts_at,
        "groups": groups,
        "duty": duty,
    }


@pytest.mark.parametrize(("period_setting", "period", "runtime"), [
    ({}, 1800, 666),
    ({"period_s": 1500}, 1500, 555),
])
def test_act03_leased_37_percent_produces_only_binary_adapter_edges(period_setting, period, runtime):
    sequence = Sequencer(_pump(**period_setting, no_flow_operation_allowed=True), {"a": _valve()})
    assert sequence.snapshot()["profile"]["mode"] == "INTERNAL_PWM"
    assert sequence.snapshot()["period_end"] == period
    permitted = {"a": True}
    plan = _plan(sequence, "fractional-duty", groups=["a"], duty=37)
    assert sequence.submit_plan(0, plan, permitted) == "accepted"
    sequence.step(0, permitted, {})
    _run(sequence, runtime - 1, demand={})
    assert sequence.pump_on
    _run(sequence, runtime, demand={})
    assert not sequence.pump_on
    assert _edge_trace(sequence) == [(0, 100), (runtime, 0)]
    assert _edge_trace(sequence, event="electrical_effect") == [(0, 100), (runtime, 0)]
    status = sequence.snapshot()
    assert status["pulse"]["requested_duty"] == 37
    assert status["pulse"]["pulse_requested_seconds"] == runtime
    assert status["period"]["actual_pump_seconds"] == runtime
    assert status["period"]["actual_duty"] == 37


def test_act03_period_update_waits_for_confirmed_stop_and_old_minimum_pause():
    sequence = Sequencer(
        _pump(period_s=120, duty=100, minimum_on_s=11, minimum_off_s=7,
              electrical_delay_s=2, no_flow_operation_allowed=True),
        {"a": _valve()},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 4)
    profile = replace(sequence.profile, period_s=90, duty=37)
    assert sequence.configure(4, profile, config_version="2") == "pending"
    _run(sequence, 119)
    status = sequence.snapshot()
    assert status["profile"]["period_s"] == 120
    assert status["pending_profile"]["period_s"] == 90
    _run(sequence, 126)
    assert sequence.snapshot()["pump"]["off_confirmed"]
    assert sequence.snapshot()["profile"]["period_s"] == 120
    _run(sequence, 129)
    status = sequence.snapshot()
    assert status["config_version"] == "2"
    assert status["profile"]["period_s"] == 90
    effects = _edge_trace(sequence, event="electrical_effect")
    assert effects[:3] == [(2, 100), (120, 0), (129, 100)]
    assert effects[1][0] - effects[0][0] >= 11
    assert effects[2][0] - effects[1][0] >= 7


@pytest.mark.parametrize("period", [0, -1, 21, 22.0, True])
def test_act03_rejects_periods_incompatible_with_minimum_times(period):
    with pytest.raises(ValueError, match="period_s"):
        _pump(period_s=period, minimum_on_s=12, minimum_off_s=10)
    assert _pump(period_s=22, minimum_on_s=12, minimum_off_s=10).period_s == 22


def test_act07_virtual_installation_round_trips_supported_editable_profile_fields():
    simulation = Simulation()
    simulation.control_action("commission", {"preset": "flow_required"}, installation="p0-hyd")
    pump_fields = {"latency_s": 8, "minimum_on_s": 12, "minimum_off_s": 9}
    valve_fields = {
        "polarity": "NO",
        "open_delay_s": 8,
        "close_delay_s": 11,
        "open_time_constant_s": 17,
        "close_time_constant_s": 23,
        "minimum_dwell_s": 13,
        "uncertainty_factor": 1.5,
    }
    settings = {"pump": pump_fields, "valves": {"valve_main": valve_fields}}
    simulation.control_action("configure", {"settings": settings}, installation="p0-hyd")
    restored = Simulation.from_state(json.loads(json.dumps(simulation.export_state())))
    for plant in (simulation, restored):
        status = plant.snapshot()["local_control"]
        assert status["virtual_only"]
        assert {field: status["requested_pump"][field] for field in pump_fields} == pump_fields
        valve = status["valve_profiles"]["valve_main"]
        assert {field: valve[field] for field in valve_fields} == valve_fields
        assert status["requested_pump"]["no_flow_operation_allowed"] is False


def test_act07_missing_model_times_are_marked_and_used_without_blocking_start():
    sequence = Sequencer(_pump(no_flow_operation_allowed=True), {"a": ValveProfile(flow_qualified=True)})
    fields = {"open_delay_s", "close_delay_s", "open_time_constant_s", "close_time_constant_s"}
    status = sequence.snapshot()["valves"]["a"]
    assert set(status["fallback_fields"]) == fields
    assert all(status["profile"][field] is None for field in fields)
    assert status["upper_readiness_s"] == 660
    assert status["upper_closing_s"] == 840
    sequence.step(0, {"a": True}, {"a": True})
    assert sequence.pump_on
    _run(sequence, 60)
    assert _valve_state(sequence)["opening"] == 0
    _run(sequence, 150)
    assert _valve_state(sequence)["opening"] == pytest.approx(1 - exp(-1))


@pytest.mark.parametrize(("profile_settings", "reason"), [
    ({"watchdog_timeout_s": None}, "watchdog_unqualified"),
    ({"electrical_delay_s": 11}, "pump_latency_unqualified"),
])
def test_act07_nonreplaceable_pump_limits_block_virtual_commands(profile_settings, reason):
    sequence = Sequencer(_pump(**profile_settings, no_flow_operation_allowed=True), {"a": _valve()})
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 30)
    assert sequence.snapshot()["reason_code"] == reason
    assert not sequence.pump_on
    assert _edge_trace(sequence) == []
    assert _edge_trace(sequence, "valve:a") == []


def test_act07_unqualified_valve_blocks_pulse_even_when_zero_flow_is_allowed():
    sequence = Sequencer(
        _pump(no_flow_operation_allowed=True),
        {"a": _valve(command_qualified=False)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 30)
    assert sequence.snapshot()["period"]["reason_code"] == "valve_unqualified"
    assert not sequence.pump_on
    assert _edge_trace(sequence) == []


@pytest.mark.parametrize("allow_no_flow", [False, True])
def test_pwm03_zero_command_preserves_close_delay_and_exponential_decay(allow_no_flow):
    sequence = Sequencer(
        _pump(period_s=100, duty=40, no_flow_operation_allowed=allow_no_flow),
        {"a": _valve(close_delay_s=5, close_time_constant_s=7)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 42)
    closing_at, target = _edge_trace(sequence, "valve:a")[-1]
    assert target == 0
    opening = _valve_state(sequence)["opening"]
    assert opening > 0.99
    assert sequence.snapshot()["valves"]["a"]["logical_command"] == 0
    _run(sequence, closing_at + 5, demand={})
    assert _valve_state(sequence)["opening"] == pytest.approx(opening)
    _run(sequence, closing_at + 12, demand={})
    assert _valve_state(sequence)["opening"] == pytest.approx(opening * exp(-1))
    assert not sequence.pump_on


@pytest.mark.parametrize("allow_no_flow", [False, True])
def test_pwm03_last_path_waits_for_pump_off_only_when_profile_requires_it(allow_no_flow):
    sequence = Sequencer(
        _pump(period_s=100, duty=40, minimum_flow=0.1, electrical_delay_s=3,
              no_flow_operation_allowed=allow_no_flow),
        {"a": _valve(useful_opening=0.9, open_time_constant_s=1, close_time_constant_s=1)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 30)
    assert sequence.pump_on
    assert sequence.flows({"last": "a"})["last"] > 0
    stop_requested_at = 40 if allow_no_flow else 43
    _run(sequence, stop_requested_at + 1)
    assert _edge_trace(sequence)[-1] == (stop_requested_at, 0)
    assert sequence.pump_on
    if allow_no_flow:
        assert _edge_trace(sequence, "valve:a")[-1] == (stop_requested_at, 0)
        assert _valve_state(sequence)["capacity"] == 0
    else:
        assert _edge_trace(sequence, "valve:a") == [(0, 100)]
        assert _valve_state(sequence)["capacity_lower_bound"] >= 0.1
    _run(sequence, 50)
    pump_off_at = stop_requested_at + 3
    assert _edge_trace(sequence, event="electrical_effect")[-1] == (pump_off_at, 0)
    valve_off_at = stop_requested_at if allow_no_flow else pump_off_at
    assert _edge_trace(sequence, "valve:a", event="electrical_effect")[-1] == (valve_off_at, 0)
    assert not sequence.pump_on


@pytest.mark.parametrize("allow_no_flow", [False, True])
def test_pwm03_excludes_residual_flow_into_deselected_room(allow_no_flow):
    sequence = Sequencer(
        _pump(period_s=50, duty=80, no_flow_operation_allowed=allow_no_flow),
        {"a": _valve(close_delay_s=20, close_time_constant_s=5), "b": _valve()},
    )
    permitted = {"a": True, "b": True}
    sequence.step(0, permitted, {"a": True})
    _run(sequence, 35, permitted=permitted)
    assert sequence.flows({"old": "a", "new": "b"})["old"] > 0
    _run(sequence, 50, permitted=permitted, demand={"b": True})
    assert _valve_state(sequence)["capacity_upper_bound"] > 0
    assert sequence.snapshot()["period"]["reason_code"] == "valve_transition_pending"
    assert sequence.flows({"old": "a", "new": "b"}) == {"old": 0.0, "new": 0.0}
    assert [value for _, value in _edge_trace(sequence)] == [100, 0]
    _run(sequence, 78, permitted=permitted, demand={"b": True})
    assert _valve_state(sequence)["capacity_upper_bound"] == 0
    assert sequence.flows({"old": "a", "new": "b"})["old"] == 0
    assert sequence.flows({"old": "a", "new": "b"})["new"] > 0
    assert [value for _, value in _edge_trace(sequence)] == [100, 0, 100]


def test_hyd01_bypass_allows_start_without_any_qualified_valve_capacity():
    profile = _pump(period_s=100, minimum_flow=0.3, bypass_flow=0.3)
    sequence = Sequencer(profile, {"a": _valve(open_delay_s=25, flow_qualified=False)})
    sequence.step(0, {"a": True}, {"a": True})
    assert sequence.pump_on
    assert _valve_state(sequence)["opening"] == 0
    assert _valve_state(sequence)["flow_path_qualified"] is False
    assert _edge_trace(sequence) == [(0, 100)]


def test_hyd01_two_individually_insufficient_qualified_circuits_must_open_together():
    sequence = Sequencer(_pump(period_s=100, minimum_flow=1.5), {
        "a": _valve(weight=1.0, open_delay_s=2),
        "b": _valve(weight=1.0, open_delay_s=10),
    })
    permitted = {"a": True, "b": True}
    sequence.step(0, permitted, {"a": True})
    assert sequence.snapshot()["period"]["reason_code"] == "minimum_flow_unavailable"
    _run(sequence, 1, permitted=permitted, demand=permitted)
    _run(sequence, 12, permitted=permitted, demand=permitted)
    assert sequence.snapshot()["period"]["reason_code"] == "awaiting_flow"
    assert _valve_state(sequence, "a")["capacity_lower_bound"] < 1.0
    assert _valve_state(sequence, "b")["opening"] > 0
    assert not sequence.pump_on
    _run(sequence, 15, permitted=permitted, demand=permitted)
    bounds = [_valve_state(sequence, group)["capacity_lower_bound"] for group in permitted]
    assert sum(bounds) >= 1.5
    assert max(bounds) < 1.5
    assert _edge_trace(sequence) == [(13, 100)]


def test_hyd01_unqualified_valve_and_subthreshold_bypass_cannot_start():
    sequence = Sequencer(
        _pump(period_s=60, minimum_flow=0.3, bypass_flow=0.29),
        {"a": _valve(flow_qualified=False, weight=5)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 120)
    assert sequence.snapshot()["period"]["reason_code"] == "minimum_flow_unavailable"
    assert _edge_trace(sequence) == []
    assert _edge_trace(sequence, "valve:a") == []
    assert not sequence.pump_on


def test_hyd02_new_group_plan_cannot_change_active_impulse_but_opening_evolves():
    sequence = Sequencer(
        _pump(period_s=80, no_flow_operation_allowed=True),
        {"a": _valve(open_delay_s=3, open_time_constant_s=5), "b": _valve()},
    )
    permitted = {"a": True, "b": True}
    assert sequence.submit_plan(0, _plan(sequence, "first", groups=["a"], duty=50), permitted) == "accepted"
    sequence.step(0, permitted, {})
    assert sequence.pump_on
    assert _valve_state(sequence)["opening"] == 0
    _run(sequence, 8, demand={}, permitted=permitted)
    revised = _plan(sequence, "second", groups=["b"], duty=50, starts_at=80)
    assert sequence.submit_plan(8, revised, permitted) == "accepted"
    assert _valve_state(sequence)["opening"] == pytest.approx(1 - exp(-1))
    _run(sequence, 20, demand={"b": True}, permitted=permitted)
    assert _valve_state(sequence)["opening"] == pytest.approx(1 - exp(-17 / 5))
    assert sequence.snapshot()["pulse"]["active_plan_id"] == "first"
    _run(sequence, 39, demand={"b": True}, permitted=permitted)
    assert sequence.pump_on
    assert _edge_trace(sequence, "valve:a") == [(0, 100)]
    assert _edge_trace(sequence, "valve:b") == []
    _run(sequence, 80, demand={"b": True}, permitted=permitted)
    assert sequence.snapshot()["pulse"]["active_plan_id"] == "second"
    assert _edge_trace(sequence, "valve:a") == [(0, 100), (40, 0)]
    assert _edge_trace(sequence, "valve:b") == [(80, 100)]
    assert _edge_trace(sequence) == [(0, 100), (40, 0), (80, 100)]


def test_pmp02_unset_approval_waits_until_qualified_flow_is_available():
    sequence = Sequencer(_pump(period_s=100, minimum_flow=0.4), {"a": _valve(open_delay_s=12)})
    assert sequence.snapshot()["profile"]["no_flow_operation_allowed"] is False
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 13)
    assert sequence.snapshot()["period"]["reason_code"] == "awaiting_flow"
    assert _valve_state(sequence)["capacity_lower_bound"] < 0.4
    assert _edge_trace(sequence) == []
    _run(sequence, 14)
    assert _valve_state(sequence)["capacity_lower_bound"] >= 0.4
    assert _edge_trace(sequence) == [(14, 100)]


def test_pmp02_explicit_approval_allows_start_without_optional_limit():
    sequence = Sequencer(
        _pump(period_s=100, no_flow_operation_allowed=True),
        {"a": _valve(open_delay_s=60)},
    )
    assert sequence.snapshot()["profile"]["max_no_flow_s"] is None
    sequence.step(0, {"a": True}, {"a": True})
    assert sequence.pump_on
    assert _valve_state(sequence)["opening"] == 0
    _run(sequence, 39)
    assert sequence.pump_on
    assert sequence.flows({"room": "a"}) == {"room": 0.0}
    _run(sequence, 40)
    assert sequence.snapshot()["pulse"]["pulse_end_reason"] == "completed"
    assert _edge_trace(sequence) == [(0, 100), (40, 0)]


@pytest.mark.parametrize("electrical_delay", [0, 3])
def test_pmp02_optional_limit_caps_electrically_realized_zero_flow(electrical_delay):
    sequence = Sequencer(
        _pump(period_s=100, max_no_flow_s=12, electrical_delay_s=electrical_delay,
              no_flow_operation_allowed=True),
        {"a": _valve(open_delay_s=60)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, electrical_delay + 11)
    assert sequence.pump_on
    assert sequence.flows({"room": "a"}) == {"room": 0.0}
    _run(sequence, electrical_delay + 12)
    status = sequence.snapshot()
    assert status["pulse"]["pulse_end_reason"] == "maximum_no_flow"
    assert status["pulse"]["pulse_elapsed_seconds"] == 12
    assert status["pulse"]["useful_flow_seconds"] == 0
    assert status["pump"]["off_confirmed"]
    assert _edge_trace(sequence, event="electrical_effect") == [
        (electrical_delay, 100), (electrical_delay + 12, 0)
    ]


def test_pmp02_shorter_zero_flow_limit_keeps_pump_off_until_flow_is_ready():
    sequence = Sequencer(
        _pump(period_s=100, max_no_flow_s=4, minimum_on_s=8, minimum_flow=0.4,
              no_flow_operation_allowed=True),
        {"a": _valve(open_delay_s=12)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 13)
    assert sequence.snapshot()["period"]["reason_code"] == "awaiting_flow"
    assert _edge_trace(sequence) == []
    _run(sequence, 14)
    assert _valve_state(sequence)["capacity_lower_bound"] >= 0.4
    assert _edge_trace(sequence) == [(14, 100)]


def test_act07_valve_dwell_delays_normal_close_without_prolonging_pump_runtime():
    sequence = Sequencer(
        _pump(period_s=100, duty=20, no_flow_operation_allowed=True),
        {"a": _valve(minimum_dwell_s=30)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 29)
    assert _edge_trace(sequence) == [(0, 100), (20, 0)]
    assert _edge_trace(sequence, "valve:a") == [(0, 100)]
    _run(sequence, 30)
    assert _edge_trace(sequence, "valve:a") == [(0, 100), (30, 0)]


def test_hyd01_opening_estimate_is_insufficient_without_current_valve_ack():
    sequence = Sequencer(
        _pump(period_s=100, minimum_flow=0.3),
        {"a": _valve(ack_delay_s=7)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 6)
    status = _valve_state(sequence)
    assert status["capacity_lower_bound"] > 0.3
    assert status["flow_path_qualified"] is False
    assert sequence.snapshot()["period"]["reason_code"] == "awaiting_flow"
    assert _edge_trace(sequence) == []
    _run(sequence, 7)
    assert _valve_state(sequence)["flow_path_qualified"] is True
    assert _edge_trace(sequence) == [(7, 100)]


@pytest.mark.parametrize(("preset", "approval"), [("reference", True), ("flow_required", False)])
def test_pmp02_virtual_plant_presets_keep_distinct_approval_after_restore(preset, approval):
    simulation = Simulation()
    simulation.control_action("commission", {"preset": preset}, installation="p0-hyd")
    restored = Simulation.from_state(json.loads(json.dumps(simulation.export_state())))
    for plant in (simulation, restored):
        status = plant.snapshot()["local_control"]
        assert status["preset"] == preset
        assert status["profile"]["no_flow_operation_allowed"] is approval
        assert status["requested_pump"]["no_flow_operation_allowed"] is approval
        hydraulic = next(
            row for row in status["qualification"]["checks"] if row["id"] == "hydraulic_path"
        )
        assert hydraulic["no_flow_operation_allowed"] is approval
        assert hydraulic["passed"]


def test_pmp02_timely_verified_flow_clears_the_zero_flow_deadline():
    sequence = Sequencer(
        _pump(period_s=100, max_no_flow_s=12, no_flow_operation_allowed=True),
        {"a": _valve(open_delay_s=7)},
    )
    sequence.step(0, {"a": True}, {"a": True})
    _run(sequence, 7)
    assert sequence.pump_on
    assert sequence.flows({"room": "a"}) == {"room": 0.0}
    _run(sequence, 8)
    assert sequence.flows({"room": "a"})["room"] > 0
    assert _valve_state(sequence)["flow_path_qualified"]
    _run(sequence, 39)
    assert sequence.pump_on
    _run(sequence, 40)
    assert sequence.snapshot()["pulse"]["pulse_end_reason"] == "completed"
    assert _edge_trace(sequence) == [(0, 100), (40, 0)]


@pytest.mark.parametrize("allow_no_flow", [False, True])
def test_pwm03_thermal_replay_separates_afterheat_from_new_input(allow_no_flow):
    """Compare equal integration steps with and without a subsequent pulse."""
    from custom_components.thermotwin.planner import planner_input
    from custom_components.thermotwin.planner_physics import ControlSpan, simulate
    from custom_components.thermotwin.planner_timeline import Timeline
    from custom_components.thermotwin.planner_types import Budget
    from custom_components.thermotwin.thermal_water import ThermalControls
    from test_m6_planner import commissioning_example

    source = planner_input(commissioning_example())
    sequence = Sequencer(
        _pump(period_s=50, duty=80, no_flow_operation_allowed=allow_no_flow),
        {"a": _valve(close_delay_s=20, close_time_constant_s=5), "b": _valve()},
    )
    trace = []
    for second in range(100):
        sequence.step(second, {"a": True, "b": True}, {"a" if second < 35 else "b": True})
        flows = sequence.flows({"loop_main": "a", "loop_neighbor": "b"})
        trace.append(ThermalControls(sequence.pump_on, flows))
    assert any(c.effective_flow["loop_main"] > 0 for c in trace[:40])
    assert any(c.effective_flow["loop_neighbor"] > 0 for c in trace[50:])
    assert all(c.effective_flow["loop_main"] == 0 for c in trace[50:])
    budget = Budget(1, lambda: 0, lambda: False)
    timeline = Timeline(source, 3600, budget)

    def temperatures(controls):
        spans = tuple(ControlSpan(i, i + 1, c) for i, c in enumerate(controls))
        path = simulate(source.model, source.state, timeline, spans, 3600, (), budget)
        return path.point_at(3600).state.air_c

    off = ThermalControls()
    cold = temperatures([off] * 100)
    coast = temperatures(trace[:50] + [off] * 50)
    switched = temperatures(trace)
    # Independent rooms isolate hydraulic leakage from inter-room heat transfer.
    assert coast["main"] > cold["main"]
    assert switched["main"] == pytest.approx(coast["main"], abs=1e-8)
    assert switched["neighbor"] > coast["neighbor"]
