"""Virtual acceptance checks for state records, actuator profiles and measured flow."""

import json
from dataclasses import replace

import pytest

from custom_components.thermotwin.actuation import Sequencer
from custom_components.thermotwin.actuation_profiles import FlowMeasurement
from custom_components.thermotwin.simulation import Simulation
from test_m3_actuation import commands, plan, pump, tick, valve

PERMITTED = {"a": True}
FLOW_PROFILE = {
    "flow_measurement_source": "virtual_meter",
    "flow_measurement_max_age_s": 24,
    "flow_measurement_minimum": 0.1,
    "flow_measurement_maximum": 1.0,
    "flow_measurement_uncertainty": 0.1,
}


def _measured_sequence(**settings):
    profile = {"no_flow_operation_allowed": False, "minimum_flow": 0.5} | FLOW_PROFILE | settings
    return Sequencer(pump(**profile), {"a": valve(flow_qualified=False)})


def test_control_and_immediate_fault_retain_affected_groups_through_reset():
    seq = Sequencer(pump(), {"a": valve()})
    assert seq.submit_plan(0, plan(seq), PERMITTED) == "accepted"
    seq.step(0, PERMITTED, {})
    status = seq.snapshot()
    control = [row for row in status["journal"] if row["event"] == "state"][-1]
    assert (control["state"], control["reason_code"], control["at"], control["groups"]) == (
        "CONTROL", "plan", 0, ["a"],
    )
    assert control["objects"] == ["pump", "valve:a"]

    seq.set_fault(1, "interlock")
    fault = seq.snapshot()
    assert fault["pump"]["off_confirmed"]
    assert fault["valves"]["a"]["logical_command"] == 0
    assert fault["plan"] is None
    event = [row for row in fault["journal"] if row["event"] == "state"][-1]
    assert (event["state"], event["reason_code"], event["at"], event["groups"]) == (
        "FAULT", "interlock", 1, ["a"],
    )
    assert event["objects"] == ["pump", "valve:a"]
    assert not seq.reconcile(1)
    seq.set_fault(1, "interlock", active=False)
    restored = Sequencer.restore(json.loads(json.dumps(seq.serialize())), restart=False)
    tick(restored, 2)
    status = restored.snapshot()
    assert (status["state"], status["reason_code"], status["transition_at"], status["state_groups"]) == (
        "FAULT", "interlock", 1, ["a"],
    )
    assert status["state_objects"] == ["pump", "valve:a"]
    assert not restored.pump_on
    assert restored.reconcile(2)
    checks = [row for row in restored.snapshot()["journal"] if row["event"] == "reconcile_check"]
    assert [(row["passed"], row["reason_code"], row["objects"]) for row in checks] == [
        (False, "active_faults", ["pump", "valve:a"]),
        (True, "safe_state_confirmed", ["pump", "valve:a"]),
    ]

    fallback = Sequencer(pump(), {"a": valve()})
    fallback.step(0, PERMITTED, PERMITTED)
    tick(fallback, 8)
    assert fallback.pump_on and fallback.snapshot()["plan"] is None
    fallback.inject_transport(8, "pump", drop_electrical=True)
    assert not fallback.request_standstill(8)
    assert fallback.snapshot()["state"] == "OFF"
    assert fallback.snapshot()["state_groups"] == ["a"]
    assert fallback.snapshot()["valves"]["a"]["logical_command"] == 0
    off = commands(fallback)[-1]
    restored = Sequencer.restore(json.loads(json.dumps(fallback.serialize())), restart=False)
    tick(restored, off["valid_until"])
    status = restored.snapshot()
    assert status["reason_code"] == "pump_off_unconfirmed"
    assert status["state_groups"] == ["a"]
    assert status["state_objects"] == ["pump", "valve:a"]


def test_virtual_actuator_feedback_and_shutdown_settings_round_trip():
    sim = Simulation()

    def action(name, payload):
        sim.control_action(name, payload, installation="virtual-profiles")

    action("commission", {"preset": "flow_required"})
    action("configure", {"settings": {
        "pump": {"shutdown_behavior": None, "no_flow_operation_allowed": True},
        "valves": {"valve_main": {"mechanical_feedback": "position"}},
    }})
    # The profile is applied when the existing virtual path is safely closed.
    sim.step(400)
    status = sim.snapshot()["local_control"]
    assert status["state"] == "SETUP"
    assert status["reason_code"] == "pump_shutdown_unqualified"
    assert status["profile"]["shutdown_behavior"] is None
    assert status["profile"]["no_flow_operation_allowed"]
    assert status["valves"]["valve_main"]["mechanical_feedback"]["source"] == "virtual_position_sensor"
    assert status["valve_profiles"]["valve_main"]["mechanical_feedback"] == "position"
    assert not status["authorized"]

    sim = Simulation.from_state(json.loads(json.dumps(sim.export_state())))
    assert sim.snapshot()["local_control"]["profile"]["shutdown_behavior"] is None
    action("configure", {"settings": {
        "pump": {"shutdown_behavior": "confirmed_stop", "no_flow_operation_allowed": False},
        "valves": {"valve_main": {"mechanical_feedback": "unavailable"}},
    }})
    sim.step(400)
    status = sim.snapshot()["local_control"]
    assert status["profile"]["shutdown_behavior"] == "confirmed_stop"
    assert not status["profile"]["no_flow_operation_allowed"]
    assert status["valves"]["valve_main"]["mechanical_feedback"] is None
    assert status["authorized"]


def test_qualified_current_instrument_is_an_independent_flow_path():
    seq = _measured_sequence()
    assert seq.qualify(0)["all_passed"]
    assert seq.submit_plan(0, plan(seq), PERMITTED) == "accepted"
    seq.step(0, PERMITTED, {})
    assert not commands(seq)
    assert seq.snapshot()["period"]["reason_code"] == "awaiting_flow"
    seq.report_flow_measurement(1, FlowMeasurement("virtual_meter", 0.65, 1))
    seq.step(1, PERMITTED, {})
    assert seq.pump_on
    assert [(row["at"], row["target_state"]) for row in commands(seq)] == [(1, 100)]
    assert seq.snapshot()["flow_measurement"]["lower_bound"] == pytest.approx(0.55)
    assert not seq.snapshot()["valves"]["a"]["hydraulic_state_estimated"]["flow_path_qualified"]


@pytest.mark.parametrize("reading", [
    FlowMeasurement("another_meter", 0.75, 12),
    FlowMeasurement("virtual_meter", 1.1, 12),
    FlowMeasurement("virtual_meter", 0.07, 12),
    FlowMeasurement("virtual_meter", 0.58, 12),
    FlowMeasurement("virtual_meter", 0.75, 0),
    None,
])
def test_unqualified_instrument_cannot_start_even_with_subthreshold_bypass(reading):
    seq = _measured_sequence(bypass_flow=0.1)
    tick(seq, 25, demand={})
    if reading is not None and reading.observed_at:
        reading = replace(reading, observed_at=26)
    seq.report_flow_measurement(26, reading)
    seq.step(26, PERMITTED, PERMITTED)
    assert seq.snapshot()["period"]["reason_code"] == "awaiting_flow"
    assert not commands(seq)


def test_unconfigured_or_future_flow_measurement_cannot_start():
    seq = _measured_sequence(flow_measurement_uncertainty=None)
    assert not seq.qualify(0)["all_passed"]
    with pytest.raises(ValueError, match="future"):
        seq.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 1))
    seq.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 0))
    seq.step(0, PERMITTED, PERMITTED)
    assert not commands(seq)


def test_virtual_flow_instrument_uses_existing_settings_and_instrument_actions():
    sim = Simulation()
    installation = "virtual-meter-installation"
    sim.control_action("commission", {"preset": "flow_required"}, installation=installation)
    sim.control_action("configure", {"settings": {"pump": FLOW_PROFILE}}, installation=installation)
    sim.step(1)
    now = sim.snapshot()["local_control"]["period_start"] + 1
    sample = {"source": "virtual_meter", "value": 0.5, "observed_at": now}
    sim.control_action("instruments", {"signals": {"flow_measurement": sample}}, installation=installation)
    status = sim.snapshot()["local_control"]
    measured = status["flow_measurement"]
    assert {key: measured[key] for key in sample} == sample
    assert measured["lower_bound"] == pytest.approx(0.4)
    restored = Simulation.from_state(json.loads(json.dumps(sim.export_state())))
    status = restored.snapshot()["local_control"]
    assert status["flow_measurement"] is None
    assert {key: status["requested_pump"][key] for key in FLOW_PROFILE} == FLOW_PROFILE


@pytest.mark.parametrize(("electrical_delay", "rejections"), [(0, 1), (2, 2)])
def test_stale_flow_leads_electrical_stop_and_restart_requires_new_evidence(electrical_delay, rejections):
    short = _measured_sequence(electrical_delay_s=electrical_delay, flow_measurement_max_age_s=12)
    short.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 0))
    short.step(0, PERMITTED, PERMITTED)
    assert not commands(short)

    seq = _measured_sequence(electrical_delay_s=electrical_delay, flow_measurement_max_age_s=19)
    seq.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 0))
    seq.step(0, PERMITTED, PERMITTED)
    assert commands(seq)[-1]["valid_until"] == 6
    tick(seq, 8)
    assert seq.pump_on
    seq.inject_transport(8, "pump", reject_attempts=rejections)
    replayed = Sequencer.restore(json.loads(json.dumps(seq.serialize())), restart=False)
    assert replayed.snapshot() == seq.snapshot()
    tick(replayed, 9)
    off = commands(replayed)[-1]
    assert (off["target_state"], off["at"], off["valid_until"]) == (0, 9, 19)
    assert replayed.pump_on
    assert replayed.snapshot()["valves"]["a"]["logical_command"] == 100
    tick(replayed, 20)
    assert replayed.confirmed_off
    assert replayed.snapshot()["pulse"]["pulse_end_reason"] == "flow_path_lost"
    evidence = [
        row for row in replayed.snapshot()["journal"]
        if row["event"] == "electrical_state" and row["command_id"] == off["command_id"]
    ]
    assert len(evidence) == 1 and evidence[0]["at"] <= 19

    seq.inject_transport(8, "pump", reject_attempts=0)
    restarted = Sequencer.restore(seq.serialize())
    restarted.report_flow_measurement(8, FlowMeasurement("virtual_meter", 0.75, 8))
    assert restarted.snapshot()["flow_measurement"] is None
    tick(restarted, 11)
    assert restarted.reconcile(11)
    tick(restarted, 120)
    assert not restarted.pump_on
    restarted.report_flow_measurement(121, FlowMeasurement("virtual_meter", 0.75, 121))
    restarted.step(121, PERMITTED, PERMITTED)
    tick(restarted, 123)
    assert restarted.pump_on


def test_meter_loss_cancels_pending_start_and_old_readings_cannot_restore_evidence():
    seq = _measured_sequence(electrical_delay_s=2)
    seq.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 0))
    seq.step(0, PERMITTED, PERMITTED)
    assert commands(seq)[-1]["target_state"] == 100
    assert not seq.pump_on
    assert seq.loses_measured_flow(2, None)
    seq.report_flow_measurement(2, None)
    tick(seq, 5)
    assert seq.confirmed_off
    assert not any(
        row["event"] == "electrical_effect" and row["endpoint"] == "pump"
        for row in seq.snapshot()["journal"]
    )
    seq.report_flow_measurement(5, FlowMeasurement("virtual_meter", 0.75, 1))
    assert seq.snapshot()["flow_measurement"] is None

    seq.report_flow_measurement(5, FlowMeasurement("virtual_meter", 0.75, 5))
    assert seq.snapshot()["flow_measurement"]["observed_at"] == 5
    assert seq.configure(5, replace(seq.profile, flow_measurement_source="new_meter")) == "applied"
    assert seq.snapshot()["flow_measurement"] is None
    seq.report_flow_measurement(5, FlowMeasurement("new_meter", 0.75, 5))
    assert seq.snapshot()["flow_measurement"] is None


def test_meter_loss_preserves_an_independently_qualified_bypass():
    seq = _measured_sequence(bypass_flow=0.7)
    seq.report_flow_measurement(0, FlowMeasurement("virtual_meter", 0.75, 0))
    seq.step(0, PERMITTED, PERMITTED)
    assert seq.pump_on
    assert not seq.loses_measured_flow(1, None)
    seq.report_flow_measurement(1, None)
    tick(seq, 12)
    assert seq.pump_on
    assert len(commands(seq)) == 1


def test_conflicting_readings_at_same_timestamp_revoke_flow_proof():
    seq = _measured_sequence()
    initial = FlowMeasurement("virtual_meter", 0.75, 0)
    seq.report_flow_measurement(0, initial)
    seq.step(0, PERMITTED, PERMITTED)
    assert seq.pump_on
    assert not seq.loses_measured_flow(0, initial)
    conflicting = FlowMeasurement("virtual_meter", 0.15, 0)
    assert seq.loses_measured_flow(0, conflicting)
    seq.report_flow_measurement(0, conflicting)
    assert seq.confirmed_off
    seq.report_flow_measurement(0, initial)
    assert seq.snapshot()["flow_measurement"] is None
