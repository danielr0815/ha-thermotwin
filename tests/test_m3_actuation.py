"""Acceptance checks for the virtual, caller-clocked M3 actuator sequence."""

import json
from dataclasses import replace

import pytest

from custom_components.thermotwin.actuation import (
    EXTERNAL_DUTY, ActuationProfile, Sequencer, ValveProfile,
)
from custom_components.thermotwin.actuation_adapter import Command, VirtualActuatorAdapter


def pump(**overrides):
    baseline = ActuationProfile(
        period_s=120, no_flow_operation_allowed=True, minimum_on_s=3, pump_start_strategy="immediate",
        internal_endpoints_qualified=True, external_off_qualified=True, rest_pwm_excluded=True,
        watchdog_qualified=True, watchdog_timeout_s=30, safety_qualified=True, commissioned=True,
    )
    return replace(baseline, **overrides)


def valve(**overrides):
    return replace(ValveProfile(open_delay_s=0, close_delay_s=0, open_time_constant_s=2,
                                close_time_constant_s=2, flow_qualified=True), **overrides)


def tick(seq, end, *, allowed=None, demand=None):
    if allowed is None:
        allowed = {"a": True}
    if demand is None:
        demand = {"a": True}
    for now in range(seq.now + 1, end + 1):
        seq.step(now, allowed, demand)


def plan(seq, **overrides):
    return {
        "plan_id": "p1", "instance_id": seq.instance_id, "config_version": seq.config_version,
        "generation": seq.generation, "issued_at": seq.now, "valid_until": seq.now + 30,
        "starts_at": seq.now, "groups": ["a"], "duty": 50, **overrides,
    }


def commands(seq, endpoint="pump"):
    return [
        e for e in seq.adapter.journal if e["event"] == "command_requested" and e["endpoint"] == endpoint
    ]


def test_adapter_idempotency_retry_deadline_and_receipt_generation():
    adapter = VirtualActuatorAdapter()
    owner = object()
    adapter.add("pump", 0, ack_delay_s=2, electrical_delay_s=4, now=0)
    command = Command("one", 1, 8, 100)
    assert adapter.request(0, owner, "pump", command) == "accepted"
    assert adapter.request(1, owner, "pump", command) == "duplicate"
    adapter.tick(2)
    assert adapter.channels["pump"].command_acknowledged == command
    assert adapter.channels["pump"].electrical_state == 0
    adapter.tick(4)
    assert adapter.channels["pump"].electrical_state == 100
    adapter.advance_generation(4, owner)
    assert not adapter.acknowledge(5, "pump", "one", 1)
    assert adapter.request(5, owner, "pump", command) == "stale_generation"
    assert adapter.request(5, owner, "pump", Command("expired", 2, 4, 0)) == "expired"
    adapter.inject("pump", reject_attempts=30)
    assert adapter.request(5, owner, "pump", Command("two", 2, 13, 0)) == "accepted"
    for now in range(5, 15):
        adapter.tick(now)
    attempts = [event for event in adapter.journal if event.get("command_id") == "two" and event["event"] == "command_attempt"]
    assert len(attempts) == 3
    assert max(event["at"] for event in attempts) <= 13
    assert adapter.channels["pump"].failure


def test_modes_polarity_and_unqualified_mode():
    groups = {"a": valve(), "b": valve(polarity="NO")}
    seq = Sequencer(pump(mode=EXTERNAL_DUTY), groups)
    seq.step(0, dict.fromkeys(groups, True), dict.fromkeys(groups, True))
    tick(seq, 400, allowed=dict.fromkeys(groups, True), demand=dict.fromkeys(groups, True))
    assert [c["target_state"] for c in commands(seq)] == [40]
    assert [c["target_state"] for c in commands(seq, "valve:a")] == [100]
    assert [c["target_state"] for c in commands(seq, "valve:b")] == [0]
    assert seq.snapshot()["external_phase"] == "unknown"
    assert seq.snapshot()["period"]["actual_duty"] is None
    data = seq.snapshot()["pulse"]
    assert data["pulse_elapsed_seconds"] is None
    assert data["release_elapsed_seconds"] == 400
    assert data["useful_flow_seconds"] is None
    assert 0 < data["estimated_useful_flow_seconds"] < data["flow_path_available_seconds"]
    blocked = Sequencer(pump(rest_pwm_excluded=False), groups)
    blocked.step(0, {"a": True}, {"a": True})
    assert blocked.snapshot()["reason_code"] == "internal_endpoints_unqualified"
    assert not commands(blocked)
    fallback = Sequencer(pump(mode=EXTERNAL_DUTY, internal_endpoints_qualified=False), groups)
    fallback.step(0, {"a": True}, {"a": True})
    assert fallback.pump_on


@pytest.mark.parametrize("period", [900, 1800, 2700, 3600])
def test_internal_period_scales_real_duration(period):
    seq = Sequencer(pump(period_s=period), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, period * 2 - 1)
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [
        (0, 100), (period * 4 // 10, 0), (period, 100), (period + period * 4 // 10, 0),
    ]


@pytest.mark.parametrize("duty,expected", [(0, 0), (1, 0), (40, 200), (100, 1)])
def test_two_hundred_periods_with_bounded_journal(duty, expected):
    seq = Sequencer(pump(duty=duty), {"a": valve()})
    rising = []
    previous = False
    for now in range(200 * 120):
        seq.step(now, {"a": True}, {"a": True})
        if seq.pump_on and not previous:
            rising.append(now)
        previous = seq.pump_on
    assert len(rising) == expected
    assert len({start // 120 for start in rising}) == expected
    assert len(seq.snapshot()["journal"]) <= 1024
    if duty == 40:
        records = [event for event in seq.adapter.journal if event["event"] == "period_completed"]
        assert records and all(event["actual_pump_seconds"] == 48 for event in records)
    if duty == 100:
        assert seq.pump_on
        assert seq.set_operating_state(seq.now, "OFF") == "accepted"
        assert not seq.pump_on


@pytest.mark.parametrize("strategy,delay", [("immediate", 0), ("fractional", 180), ("adaptive", 180), ("wait", 360)])
def test_start_strategy_does_not_change_physical_delay(strategy, delay):
    seq = Sequencer(pump(period_s=1200, pump_start_strategy=strategy), {
        "a": valve(open_delay_s=180, open_time_constant_s=60),
    })
    for now in range(361):
        seq.step(now, {"a": True}, {"a": True})
        if now <= 180:
            assert seq.valves["a"].opening == 0
            assert seq.flows({"main": "a"}) == {"main": 0}
    assert [event["at"] for event in commands(seq) if event["target_state"] == 100] == [delay]


def test_strict_flow_never_selects_warm_extra_group_and_weights_capacities():
    strict = pump(no_flow_operation_allowed=False, minimum_flow=1.5)
    groups = {"a": valve(), "b": valve(weight=2)}
    seq = Sequencer(strict, groups)
    seq.step(0, {"a": True, "b": False}, {"a": True, "b": True})
    tick(seq, 15, allowed={"a": True, "b": False}, demand=dict.fromkeys(groups, True))
    assert not seq.pump_on
    assert seq.snapshot()["period"]["reason_code"] == "minimum_flow_unavailable"
    assert not commands(seq, "valve:b")
    seq.step(15, dict.fromkeys(groups, True), dict.fromkeys(groups, True))
    tick(seq, 25, allowed=dict.fromkeys(groups, True), demand=dict.fromkeys(groups, True))
    flow = seq.flows({"main": "a", "small": "a", "large": "b"})
    assert flow["small"] == flow["main"]
    assert flow["large"] == pytest.approx(4 * flow["main"])
    unequal = seq.flows({"main": "a", "small": "a", "large": "b"}, {"main": 3, "small": 1})
    assert unequal["main"] == pytest.approx(3 * unequal["small"])
    assert seq.pump_on


def test_lease_identity_expiry_and_fallback_shared_period():
    seq = Sequencer(pump(period_s=120, execution_lease_s=30), {"a": valve()})
    permitted = {"a": True}
    assert seq.submit_plan(0, plan(seq, instance_id="other"), permitted) == "wrong_instance"
    assert seq.submit_plan(0, plan(seq, config_version="other"), permitted) == "wrong_config_version"
    assert seq.submit_plan(0, plan(seq, valid_until=0), permitted) == "plan_expired"
    assert seq.submit_plan(0, plan(seq), {"a": False}) == "group_not_permitted"
    assert seq.submit_plan(0, plan(seq), permitted) == "accepted"
    assert seq.submit_plan(0, plan(seq), permitted) == "duplicate_plan"
    seq.step(0, permitted, {})
    assert seq.snapshot()["state"] == "CONTROL"
    tick(seq, 119)
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [(0, 100), (30, 0)]
    tick(seq, 120)
    assert seq.snapshot()["state"] == "FALLBACK"
    assert [event["at"] for event in commands(seq) if event["target_state"] == 100] == [0, 120]


def test_restart_clears_lease_and_preserves_simulated_motion_and_spent_slot():
    seq = Sequencer(pump(), {"a": valve(open_delay_s=5, open_time_constant_s=20)})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 20)
    payload = json.loads(json.dumps(seq.serialize()))
    exact = Sequencer.restore(payload, restart=False)
    assert exact.snapshot() == seq.snapshot()
    restarted = Sequencer.restore(payload)
    assert restarted.valves["a"].opening == seq.valves["a"].opening
    assert restarted.generation > seq.generation
    assert not restarted.pump_on
    assert restarted.pulse.pulse_end_reason == "restart"
    assert restarted.snapshot()["reconcile_required"]
    assert restarted.reconcile(20)
    tick(restarted, 119)
    assert not restarted.pump_on
    tick(restarted, 120)
    assert restarted.pump_on


def test_latched_fault_stops_and_keeps_needed_path_until_off_feedback():
    seq = Sequencer(pump(no_flow_operation_allowed=False), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 8)
    assert seq.pump_on
    seq.inject_transport(8, "pump", drop_electrical=True)
    seq.set_fault(8, "overtemperature")
    assert commands(seq)[-1]["at"] == 8
    assert commands(seq)[-1]["target_state"] == 0
    assert seq.snapshot()["state"] == "FAULT"
    assert seq.valves["a"].command
    seq.step(8, {"a": True}, {"a": True}, frost=True)
    tick(seq, 20)
    assert seq.snapshot()["pump"]["off_confirmed"] is False
    assert seq.valves["a"].command
    assert not seq.reconcile(20)
    assert not seq.pump_on
    seq.set_fault(20, "overtemperature", active=False)
    seq.inject_transport(20, "pump", drop_electrical=False)
    assert seq.reconcile(20)
    assert not seq.valves["a"].command


def test_observe_exclusive_authority_and_three_external_conflicts():
    adapter = VirtualActuatorAdapter()
    first = Sequencer(pump(), {"a": valve()}, instance_id="first", adapter=adapter)
    observe = Sequencer(pump(), {"b": valve()}, instance_id="second", adapter=adapter)
    observe.step(0, {"b": True}, {"b": True})
    assert observe.snapshot()["reason_code"] == "owner_conflict"
    assert not commands(first)
    assert first.set_operating_state(0, "OBSERVE") == "accepted"
    first.step(0, {"a": True}, {"a": True})
    assert not commands(first)
    assert first.set_operating_state(0, "READY") == "accepted"
    first.step(0, {"a": True}, {"a": True})
    for now in range(1, 4):
        first.report_external_change(now, "pump", 40)
    assert first.snapshot()["state"] == "FAULT"
    assert first.snapshot()["reason_code"] == "external_conflict"
    assert sum(event["event"] == "actuator_conflict" for event in first.adapter.journal) == 3
    assert not first.pump_on


def test_clock_jump_keeps_period_and_invalidates_future_plan():
    seq = Sequencer(pump(), {"a": valve()})
    permitted = {"a": True}
    seq.step(0, permitted, permitted)
    assert seq.submit_plan(0, plan(seq, starts_at=120), permitted) == "accepted"
    generation = seq.generation
    seq.clock_jump(0, -30)
    assert seq.generation == generation
    seq.clock_jump(0, 31)
    assert seq.generation > generation
    assert seq.snapshot()["plan"] is None
    assert seq.snapshot()["period_start"] == 0
    tick(seq, 119)
    assert not seq.pump_on
    tick(seq, 120)
    assert seq.pump_on


def test_period_change_waits_for_boundary_and_external_phase_stays_unknown():
    seq = Sequencer(pump(minimum_off_s=7), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 20)
    assert seq.configure(20, replace(seq.profile, period_s=80)) == "pending"
    assert seq.profile.period_s == 120
    tick(seq, 119)
    assert seq.profile.period_s == 120
    tick(seq, 120)
    assert seq.profile.period_s == 80
    assert seq.snapshot()["period_start"] == 120
    assert seq.configure(120, replace(seq.profile, mode=EXTERNAL_DUTY, period_s=90, external_period_s=120)) == "pending"
    tick(seq, 135)
    assert seq.profile.mode == EXTERNAL_DUTY
    status = seq.snapshot()
    assert status["external_phase"] == "unknown"
    assert not status["external_period_confirmed"]


def test_qualification_checks_actual_endpoint_trace_and_default_times():
    seq = Sequencer(pump(), {"a": ValveProfile(polarity="NO", flow_qualified=True, open_delay_s=0)})
    report = seq.qualify(0)
    assert report["all_passed"]
    assert report["scope"] == "virtual"
    energize = next(check for check in report["checks"] if check["id"] == "valve_logical_0")
    assert energize["electrical_state"] == 100
    assert seq.snapshot()["valves"]["a"]["upper_readiness_s"] == 540
    assert not commands(seq)
    seq.inject_transport(0, "pump", drop_ack=True)
    assert not seq.qualify(0)["all_passed"]
    assert seq.configure(0, replace(seq.profile, mode=EXTERNAL_DUTY)) == "qualification_failed"
    assert seq.profile.mode == "INTERNAL_PWM"


def test_preopening_in_spent_period_remains_part_of_same_physical_sequence():
    seq = Sequencer(pump(), {"a": valve(), "b": valve(open_time_constant_s=15)})
    permitted = {"a": True, "b": True}
    seq.step(0, permitted, {"a": True})
    tick(seq, 60, allowed=permitted)
    assert seq.submit_plan(60, plan(seq, starts_at=120, prepare_at=65, groups=["b"]), permitted) == "accepted"
    tick(seq, 119, allowed=permitted)
    assert seq.valves["b"].opening > 0.95
    assert not seq.pump_on
    tick(seq, 120, allowed=permitted, demand={})
    assert seq.pump_on
    assert seq.is_controlled
    assert seq.pulse.plan_id == "p1"


def test_revised_preparation_preserves_unfinished_valve_motion():
    seq = Sequencer(pump(), {
        "a": valve(open_time_constant_s=15, close_delay_s=3),
        "b": valve(open_time_constant_s=15),
    })
    permitted = {"a": True, "b": True}
    assert seq.submit_plan(0, plan(seq, starts_at=60, prepare_at=0), permitted) == "accepted"
    seq.step(0, permitted, {})
    tick(seq, 10, allowed=permitted, demand={})
    opening = seq.valves["a"].opening
    replacement = plan(seq, plan_id="p2", groups=["b"], starts_at=60, prepare_at=10)
    assert seq.submit_plan(10, replacement, permitted) == "accepted"
    seq.step(10, permitted, {})
    assert not seq.valves["a"].command
    assert seq.valves["a"].opening == opening
    assert seq.valves["b"].command
    tick(seq, 28, allowed=permitted, demand={})
    assert seq.valves["a"].opening < opening
    assert seq.valves["b"].opening > 0


def test_external_group_switch_confirms_off_before_next_group_start():
    seq = Sequencer(pump(mode=EXTERNAL_DUTY, electrical_delay_s=2), {"a": valve(), "b": valve()})
    allowed = {"a": True, "b": True}
    seq.step(0, allowed, {"a": True})
    tick(seq, 10, allowed=allowed)
    assert seq.pump_on
    seq.step(10, allowed, {"b": True})
    assert seq.pump_on
    assert not seq.confirmed_off
    assert not seq.valves["b"].command
    tick(seq, 11, allowed=allowed, demand={"b": True})
    assert not seq.confirmed_off
    tick(seq, 25, allowed=allowed, demand={"b": True})
    assert [event["target_state"] for event in commands(seq)] == [40, 0, 40]
    assert seq.pump_on
    assert seq.valves["b"].command
    assert not seq.valves["a"].command


def test_no_flow_limit_and_minimum_pause_prevent_unqualified_starts():
    bounded = Sequencer(pump(max_no_flow_s=12), {"a": valve(open_delay_s=60)})
    bounded.step(0, {"a": True}, {"a": True})
    tick(bounded, 20)
    assert [(event["at"], event["target_state"]) for event in commands(bounded)] == [(0, 100), (12, 0)]
    assert bounded.pulse.pulse_end_reason == "maximum_no_flow"
    paused = Sequencer(pump(duty=90, minimum_off_s=20), {"a": valve()})
    paused.step(0, {"a": True}, {"a": True})
    tick(paused, 241)
    assert [event["at"] for event in commands(paused) if event["target_state"] == 100] == [0, 240]


def test_independent_watchdog_and_explicit_reconciliation():
    seq = Sequencer(pump(watchdog_timeout_s=5), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 8)
    assert seq.simulate_controller_outage(20)
    assert seq.confirmed_off
    assert not seq.pump_on
    assert seq.pulse.pulse_finished_at == 13
    assert seq.pulse.pulse_end_reason == "virtual_watchdog"
    assert [event["target_state"] for event in commands(seq)] == [100]
    assert seq.snapshot()["reconcile_required"]
    assert seq.reconcile(20)


def test_standstill_retries_after_failed_off_with_own_evidence():
    seq = Sequencer(pump(mode=EXTERNAL_DUTY), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    assert seq.pump_on
    seq.inject_transport(0, "pump", drop_electrical=True)
    assert not seq.request_standstill(0)
    assert not seq.request_standstill(0)
    assert [event["target_state"] for event in commands(seq)] == [40, 0]
    tick(seq, 10)
    assert seq.snapshot()["state"] == "FAULT"
    seq.inject_transport(10, "pump", drop_electrical=False)
    seq.report_external_change(10, "pump", 0)
    assert not seq.confirmed_off
    assert seq.request_standstill(10)
    assert seq.snapshot()["state"] == "FAULT"
    assert [event["target_state"] for event in commands(seq)] == [40, 0, 0]


def test_explicit_transition_to_observe_writes_nothing_and_preserves_latch():
    seq = Sequencer(pump(), {"a": valve()})
    assert seq.set_operating_state(0, "OBSERVE") == "accepted"
    seq.set_fault(0, "hardware_interlock")
    seq.step(0, {"a": True}, {"a": True}, frost=True)
    assert seq.snapshot()["state"] == "FAULT"
    assert seq.operating_state == "OBSERVE"
    assert seq.snapshot()["frost_warning"] == "hardware_interlock"
    assert not commands(seq)


def test_invalid_profile_patch_leaves_accepted_active_profile_intact():
    seq = Sequencer(pump(), {"a": valve()})
    with pytest.raises(ValueError, match="cannot fit"):
        seq.configure(0, replace(seq.profile, minimum_off_s=200))
    with pytest.raises(ValueError, match="range"):
        seq.configure(0, replace(seq.profile, duty=float("nan")))
    assert seq.profile == pump()
    assert seq.snapshot()["pending_profile"] is None


def test_external_cap_is_checked_against_real_period_without_a_second_pwm():
    known = Sequencer(pump(mode=EXTERNAL_DUTY, external_period_s=120, fallback_max_pulse_s=48), {"a": valve()})
    known.step(0, {"a": True}, {"a": True})
    tick(known, 380)
    assert [event["target_state"] for event in commands(known)] == [40]
    unknown = Sequencer(pump(mode=EXTERNAL_DUTY, fallback_max_pulse_s=48), {"a": valve()})
    unknown.step(0, {"a": True}, {"a": True})
    assert not unknown.pump_on
    assert unknown.snapshot()["period"]["reason_code"] == "external_fallback_limit_unverified"


def test_continuous_internal_duty_preserves_one_flank_with_adapter_delay():
    seq = Sequencer(pump(duty=100, electrical_delay_s=2), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 311)
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [(0, 100)]
    assert seq.pump_on


@pytest.mark.parametrize("delay", [0, 3])
def test_adjacent_full_duty_control_plans_keep_one_physical_pulse(delay):
    seq = Sequencer(pump(minimum_off_s=7, electrical_delay_s=delay), {"a": valve()})
    permitted = {"a": True}
    assert seq.set_operating_state(0, "CONTROL") == "accepted"
    assert seq.submit_plan(0, plan(seq, duty=100), permitted) == "accepted"
    seq.step(0, permitted, {})
    for boundary, plan_id in [(120, "p2"), (240, "p3")]:
        tick(seq, boundary - max(1, delay + 1), demand={})
        assert seq.submit_plan(seq.now, plan(seq, plan_id=plan_id, starts_at=boundary, duty=100), permitted) == "accepted"
        tick(seq, boundary, demand={})
        assert seq.pump_on
        assert seq.pulse.pulse_id == 1
        assert seq.snapshot()["pulse"]["active_plan_id"] == plan_id
    tick(seq, 360, demand={})
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [(0, 100), (360 - delay, 0)]
    assert not seq.pump_on
    handoffs = [event for event in seq.adapter.journal if event["event"] == "pulse_continued"]
    assert [(event["at"], event["previous_plan_id"], event["plan_id"], event["execution_until"])
            for event in handoffs] == [(120, "p1", "p2", 240), (240, "p2", "p3", 360)]


@pytest.mark.parametrize("next_start,next_groups,issue_at", [(120, ["a"], 119), (120, ["b"], 110), (121, ["a"], 110)])
def test_control_handoff_cannot_skip_electrical_stop_point_or_change_groups(next_start, next_groups, issue_at):
    seq = Sequencer(pump(minimum_off_s=7, electrical_delay_s=3), {"a": valve(), "b": valve()})
    permitted = {"a": True, "b": True}
    assert seq.set_operating_state(0, "CONTROL") == "accepted"
    assert seq.submit_plan(0, plan(seq, duty=100), permitted) == "accepted"
    seq.step(0, permitted, {})
    tick(seq, issue_at, allowed=permitted, demand={})
    assert seq.submit_plan(issue_at, plan(seq, plan_id="p2", starts_at=next_start, duty=100, groups=next_groups),
                           permitted) == "accepted"
    tick(seq, 120, allowed=permitted, demand={})
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [(0, 100), (117, 0)]
    assert not seq.pump_on


def test_control_handoff_rejects_late_revision_but_yields_to_safety_stop():
    seq = Sequencer(pump(electrical_delay_s=3), {"a": valve()})
    permitted = {"a": True}
    assert seq.set_operating_state(0, "CONTROL") == "accepted"
    assert seq.submit_plan(0, plan(seq, duty=100), permitted) == "accepted"
    seq.step(0, permitted, {})
    tick(seq, 116, demand={})
    assert seq.submit_plan(116, plan(seq, plan_id="p2", starts_at=120, duty=100), permitted) == "accepted"
    tick(seq, 118, demand={})
    assert seq.submit_plan(118, plan(seq, plan_id="withdraw", starts_at=120, duty=0), permitted) == "transition_committed"
    seq.set_fault(118, "hardware_interlock")
    tick(seq, 121, demand={})
    assert [(event["at"], event["target_state"]) for event in commands(seq)] == [(0, 100), (118, 0)]
    assert not seq.pump_on
    assert seq.snapshot()["state"] == "FAULT"


def test_uncommissioned_profile_cannot_write_after_stop_fault_or_restore():
    seq = Sequencer(pump(safety_qualified=False), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    seq.set_fault(0, "hardware_interlock")
    assert seq.request_standstill(0)
    copy = Sequencer.restore(seq.serialize())
    assert not commands(copy)
    assert copy.snapshot()["state"] == "FAULT"


def test_active_service_plan_is_exactly_replayable_after_json_round_trip():
    seq = Sequencer(pump(), {"a": valve()})
    assert seq.submit_plan(0, plan(seq), {"a": True}) == "accepted"
    seq.step(0, {"a": True}, {})
    tick(seq, 22)
    copy = Sequencer.restore(json.loads(json.dumps(seq.serialize())), restart=False)
    assert seq.snapshot() == copy.snapshot()
    tick(seq, 125)
    tick(copy, 125)
    assert seq.snapshot() == copy.snapshot()


def test_manual_heat_obeys_requested_lease_and_cannot_restart_a_spent_slot():
    seq = Sequencer(pump(), {"a": valve()})
    permitted = {"a": True}
    assert seq.request_manual(0, ["a"], 40, 20, permitted) == "manual_unavailable"
    assert seq.set_operating_state(0, "MANUAL", duration_s=35) == "accepted"
    assert seq.request_manual(0, ["a"], 1, 20, permitted) == "below_minimum_on"
    assert seq.request_manual(0, ["a"], 40, 20, {"a": False}) == "group_not_permitted"
    assert seq.request_manual(0, ["a"], 40, 20, permitted) == "accepted"
    seq.step(0, permitted, {})
    assert seq.snapshot()["state"] == "MANUAL"
    assert seq.pump_on
    tick(seq, 20)
    assert not seq.pump_on
    assert seq.pulse.pulse_end_reason == "manual_limit"
    assert seq.request_manual(20, ["a"], 40, 20, permitted) == "manual_waiting_for_new_slot"
    tick(seq, 35)
    assert seq.operating_state == "OFF"
    assert [event["target_state"] for event in commands(seq)] == [100, 0]


@pytest.mark.parametrize("cause", ["hardware_interlock", "overtemperature", "target_limit"])
def test_manual_heat_cannot_override_a_new_thermal_limit_even_with_frost(cause):
    seq = Sequencer(pump(minimum_on_s=15), {"a": valve()})
    assert seq.set_operating_state(0, "MANUAL") == "accepted"
    assert seq.request_manual(0, ["a"], 90, 90, {"a": True}) == "accepted"
    seq.step(0, {"a": True}, {})
    assert seq.pump_on
    if cause == "target_limit":
        seq.step(1, {"a": False}, {"a": True}, frost=True)
    else:
        seq.set_fault(1, cause)
        seq.step(1, {"a": True}, {"a": True}, frost=True)
        assert seq.snapshot()["state"] == "FAULT"
    assert not seq.pump_on
    assert seq.snapshot()["frost_warning"] == cause
    assert commands(seq)[-1]["at"] == 1
    assert commands(seq)[-1]["target_state"] == 0


def test_active_legacy_controller_and_missing_watchdog_time_each_block_takeover():
    for profile, reason in (
        (pump(legacy_controller_active=True), "legacy_controller_active"),
        (pump(watchdog_timeout_s=None), "watchdog_unqualified"),
    ):
        seq = Sequencer(profile, {"a": valve()})
        seq.step(0, {"a": True}, {"a": True})
        assert seq.snapshot()["reason_code"] == reason
        assert not seq.qualify(0)["all_passed"]
        assert not commands(seq)


def test_failed_commissioning_blocks_all_modes_until_a_new_successful_test():
    seq = Sequencer(pump(), {"a": valve()})
    assert seq.set_operating_state(0, "OBSERVE") == "accepted"
    seq.inject_transport(0, "pump", drop_electrical=True)
    assert not seq.qualify(0)["all_passed"]
    seq = Sequencer.restore(seq.serialize(), restart=False)
    seq.inject_transport(0, "pump", drop_electrical=False)
    for mode in ("READY", "FALLBACK", "CONTROL", "MANUAL"):
        assert seq.set_operating_state(0, mode) == "qualification_failed"
    seq.step(0, {"a": True}, {"a": True})
    assert not commands(seq)
    assert seq.qualify(0)["all_passed"]
    assert seq.set_operating_state(0, "READY") == "accepted"
    seq.step(0, {"a": True}, {"a": True})
    assert seq.pump_on
    seq.inject_transport(0, "pump", drop_ack=True)
    assert not seq.qualify(0)["all_passed"]
    assert not seq.pump_on
    assert seq.snapshot()["reason_code"] == "qualification_failed"


def test_strict_flow_uses_slowest_qualified_opening_bound_and_replays_it():
    profile = pump(period_s=1800, no_flow_operation_allowed=False, minimum_flow=0.90)
    seq = Sequencer(profile, {"a": ValveProfile(flow_qualified=True)})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 330)
    evidence = seq.snapshot()["valves"]["a"]["hydraulic_state_estimated"]
    assert evidence["capacity"] == pytest.approx(0.9378, abs=1e-3)
    assert evidence["capacity_lower_bound"] == pytest.approx(0.6107, abs=1e-3)
    assert not seq.pump_on
    copy = Sequencer.restore(json.loads(json.dumps(seq.serialize())), restart=False)
    tick(seq, 575)
    tick(copy, 575)
    assert seq.valves["a"].capacity_lower_bound >= 0.90
    assert copy.snapshot() == seq.snapshot()
    assert [command["at"] for command in commands(seq)] == [575]
    seq.set_fault(575, "overtemperature")
    before_release = seq.valves["a"].opening_lower_bound
    tick(seq, 605)
    assert seq.valves["a"].opening_lower_bound == before_release
    tick(seq, 606)
    assert seq.valves["a"].opening_lower_bound < before_release
    assert seq.valves["a"].opening_lower_bound < seq.valves["a"].opening


@pytest.mark.parametrize("allow_no_flow,switch_mode", [(True, False), (False, False), (True, True), (False, True)])
def test_slow_closing_bound_blocks_heating_forbidden_old_group(allow_no_flow, switch_mode):
    profile = pump(period_s=900, duty=100, no_flow_operation_allowed=allow_no_flow)
    seq = Sequencer(profile, {"a": ValveProfile(flow_qualified=True), "b": valve()})
    allowed = {"a": True, "b": True}
    old_demand = {"a": True}
    new_demand = {"b": True}
    seq.step(0, allowed, old_demand)
    tick(seq, 895, allowed=allowed, demand=old_demand)
    assert seq.pump_on
    allowed["a"] = False
    seq.step(895, allowed, new_demand)
    assert not seq.pump_on
    tick(seq, 900, allowed=allowed, demand=new_demand)
    if switch_mode:
        assert seq.configure(900, replace(seq.profile, mode=EXTERNAL_DUTY, external_period_s=900)) == "applied"
    tick(seq, 1149, allowed=allowed, demand=new_demand)
    evidence = seq.snapshot()["valves"]["a"]["hydraulic_state_estimated"]
    assert evidence["opening"] == pytest.approx(0.19854, abs=1e-4)
    assert evidence["opening_upper_bound"] == pytest.approx(0.57216, abs=1e-4)
    assert evidence["capacity_upper_bound"] == pytest.approx(0.46520, abs=1e-4)
    assert seq.interlocked_groups == {"a"}
    assert not seq.pump_on
    copy = Sequencer.restore(json.loads(json.dumps(seq.serialize())), restart=False)
    tick(seq, 1401, allowed=allowed, demand=new_demand)
    assert not seq.pump_on
    tick(seq, 1402, allowed=allowed, demand=new_demand)
    tick(copy, 1402, allowed=allowed, demand=new_demand)
    assert seq.pump_on
    assert copy.snapshot() == seq.snapshot()
    assert seq.valves["a"].capacity_upper_bound == 0
    assert commands(seq)[-1]["at"] == 1402


def test_older_checkpoint_without_closing_bound_recovers_conservatively():
    seq = Sequencer(pump(), {"a": valve(close_delay_s=60, close_time_constant_s=120)})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 24)
    checkpoint = seq.serialize()
    checkpoint["valves"]["a"].pop("opening_upper_bound")
    restored = Sequencer.restore(checkpoint, restart=False)
    assert restored.valves["a"].opening == seq.valves["a"].opening
    assert restored.valves["a"].opening_upper_bound == 1


def test_overlapping_fault_sources_survive_restart_independently():
    seq = Sequencer(pump(), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    seq.set_fault(0, "overtemperature")
    seq.set_fault(0, "hardware_interlock")
    restarted = Sequencer.restore(seq.serialize())
    assert set(restarted.snapshot()["active_faults"]) == {"overtemperature", "hardware_interlock"}
    restarted.set_fault(0, "overtemperature", active=False)
    assert not restarted.reconcile(0)
    restarted.set_fault(0, "hardware_interlock", active=False)
    assert restarted.reconcile(0)


def test_plan_can_choose_adaptive_start_fraction_only_for_internal_adaptive_profile():
    group = {"a": valve(open_delay_s=20, open_time_constant_s=5)}
    allowed = {"a": True}
    adaptive = pump(pump_start_strategy="adaptive")
    starts = []
    for fraction in (0.0, 0.5, 1.0):
        seq = Sequencer(adaptive, group)
        assert seq.submit_plan(0, plan(seq, adaptive_start_fraction=fraction), allowed) == "accepted"
        seq.step(0, allowed, {})
        tick(seq, 45, allowed=allowed, demand={})
        starts.append(seq.pulse.pulse_started_at)
    assert starts == [0, 18, 35]
    fixed = Sequencer(pump(), group)
    assert fixed.submit_plan(0, plan(fixed, adaptive_start_fraction=0.0), allowed) == "adaptive_strategy_unavailable"
    external = Sequencer(replace(adaptive, mode=EXTERNAL_DUTY), group)
    assert external.submit_plan(0, plan(external, adaptive_start_fraction=0.0), allowed) == "adaptive_strategy_unavailable"
    unavailable = Sequencer(adaptive, group)
    assert unavailable.submit_plan(0, plan(unavailable, adaptive_start_fraction=True), allowed) == "invalid_plan"


def test_adaptive_request_checkpoint_keeps_preparation_and_loads_legacy_fields():
    seq = Sequencer(pump(pump_start_strategy="adaptive"), {"a": valve(open_delay_s=20)})
    assert seq.submit_plan(0, plan(seq, adaptive_start_fraction=0.25), {"a": True}) == "accepted"
    seq.step(0, {"a": True}, {})
    saved = seq.serialize()
    restored = Sequencer.restore(saved, restart=False)
    assert restored.serialize() == saved
    old = Sequencer(pump(), {"a": valve()}).serialize()
    del old["prepared_start_fraction"]
    assert Sequencer.restore(old, restart=False).serialize()["prepared_start_fraction"] is None
