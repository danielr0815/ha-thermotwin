"""P0 boundary checks using only virtual actuation and synthetic pilot records."""

import json
from datetime import datetime, timedelta

import pytest

from custom_components.thermotwin.actuation import Sequencer
from custom_components.thermotwin.actuation_adapter import VirtualActuatorAdapter
from custom_components.thermotwin.simulation import Simulation
from scripts.pilot_report import evaluate_site
from test_m3_actuation import commands, plan, pump, tick, valve
from test_m3_safety import _action, _configure, _virtual
from test_m7_pilot import site_input


def _requests(status):
    return [event for event in status["journal"] if event["event"] == "command_requested"]


@pytest.mark.parametrize("proof", [
    "supply_limit", "surface_limit", "interlock", "pump_data", "pump_failure_state",
    "valve_failure_state", "ha_outage_strategy",
])
def test_safe01_missing_proof_blocks_activation_from_observe(proof):
    sim = _virtual()
    assert _action(sim, "mode", {"mode": "OBSERVE"})["state"] == "OBSERVE"
    field = f"{proof}_proven"
    missing = _configure(sim, **{field: False})
    assert missing["safety_evidence"][field]["source"] == "virtual_profile"
    assert missing["safety"][field] is False

    before = len(_requests(missing))
    requested = _action(sim, "mode", {"mode": "READY"})
    sim.step(400)
    status = sim.snapshot()["local_control"]
    assert requested["state"] == status["state"] == "FAULT"
    assert status["safety_ready"] is False
    assert status["cause_ids"] == [f"{proof}_unproven"]
    assert status["safety"][field] is False
    assert status["pump"]["off_confirmed"]
    assert len(_requests(status)) == before
    assert _action(sim, "reset_fault", {})["state"] == "FAULT"


@pytest.mark.parametrize("allow_no_flow", [False, True])
@pytest.mark.parametrize("interlock", [False, True])
def test_safe07_unconfirmed_stop_reports_failure_in_both_profiles(allow_no_flow, interlock):
    seq = Sequencer(pump(no_flow_operation_allowed=allow_no_flow), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 8)
    assert seq.pump_on and seq.snapshot()["valves"]["a"]["logical_command"] == 100

    seq.inject_transport(8, "pump", drop_electrical=True)
    if interlock:
        seq.set_fault(8, "interlock")
    else:
        assert not seq.request_standstill(8)
    off = commands(seq)[-1]
    assert off["target_state"] == 0
    tick(seq, off["valid_until"])
    status = seq.snapshot()
    assert status["state"] == "FAULT"
    assert status["reason_code"] == ("interlock" if interlock else "pump_off_unconfirmed")
    if interlock:
        assert status["pump"]["failure"] and status["pump"]["command_requested"]["target_state"] == 0
    assert status["pump"]["off_confirmed"] is False
    assert status["valves"]["a"]["logical_command"] == (0 if allow_no_flow else 100)
    assert any(event["event"] == "command_evidence_missing" and event["endpoint"] == "pump"
               and event["command_id"] == off["command_id"] for event in status["journal"])

    if interlock:
        seq.set_fault(seq.now, "interlock", active=False)
    seq.inject_transport(seq.now, "pump", drop_electrical=False)
    assert seq.request_standstill(seq.now)
    stopped = seq.snapshot()
    assert stopped["pump"]["off_confirmed"] and not stopped["pump"]["failure"]
    assert stopped["pump"]["command_requested"]["target_state"] == 0
    assert stopped["state"] == "FAULT"
    assert stopped["reason_code"] == ("interlock" if interlock else "pump_off_unconfirmed")
    assert stopped["valves"]["a"]["logical_command"] == 0
    assert seq.reconcile(seq.now)
    assert seq.snapshot()["state"] != "FAULT"


def test_safe08_virtual_watchdog_trips_at_configured_deadline():
    seq = Sequencer(pump(watchdog_timeout_s=5), {"a": valve()})
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 8)
    assert seq.pump_on
    before = _requests(seq.snapshot())
    assert not seq.simulate_controller_outage(12)
    assert seq.pump_on
    assert not any(event["event"] == "watchdog_cut" for event in seq.snapshot()["journal"])

    assert seq.simulate_controller_outage(13)
    status = seq.snapshot()
    assert status["pump"]["off_confirmed"]
    assert status["reconcile_required"]
    assert _requests(status) == before
    assert [(event["at"], event["endpoint"], event["electrical_state"])
            for event in status["journal"] if event["event"] == "watchdog_cut"] == [(13, "pump", 0)]


def test_safe08_persisted_timeout_without_qualified_cutout_cannot_write():
    seq = Sequencer(pump(watchdog_qualified=False, watchdog_timeout_s=5), {"a": valve()})
    assert not seq.qualify(0)["all_passed"]
    assert seq.set_operating_state(0, "MANUAL") == "watchdog_unqualified"
    seq.step(0, {"a": True}, {"a": True})
    tick(seq, 120)
    assert not seq.simulate_controller_outage(125)
    status = seq.snapshot()
    assert status["reason_code"] == "watchdog_unqualified"
    assert not _requests(status)


@pytest.mark.parametrize("restart_mode", ["CONTROL", "FALLBACK"])
def test_run01_expired_active_plan_cannot_resume_after_restart(restart_mode):
    permitted = {"a": True}
    prohibited = {"a": False}
    seq = Sequencer(pump(execution_lease_s=30), {"a": valve()})
    old = plan(seq)
    assert seq.submit_plan(0, old, permitted) == "accepted"
    seq.step(0, permitted, {})
    tick(seq, 8)
    assert seq.pump_on and seq.snapshot()["state"] == "CONTROL"

    checkpoint = json.loads(json.dumps(seq.serialize()))
    restored_at = max(old["valid_until"], seq.snapshot()["plan"]["execution_until"]) + 1
    restored = Sequencer.restore(checkpoint, now=restored_at)
    status = restored.snapshot()
    assert status["plan"] is None
    assert status["pump"]["off_confirmed"]
    assert status["reconcile_required"]
    assert commands(restored)[-1]["at"] == restored_at
    assert commands(restored)[-1]["target_state"] == 0
    assert restored.submit_plan(restored_at, plan(restored), permitted) == "actuation_blocked"
    restored.step(restored_at, prohibited, permitted)
    assert not restored.pump_on
    assert restored.reconcile(restored_at)

    if restart_mode == "FALLBACK":
        tick(restored, 120, allowed=permitted, demand=permitted)
        assert restored.snapshot()["plan"] is None
        assert restored.pump_on
    else:
        tick(restored, 120, allowed=prohibited, demand=permitted)
        assert not restored.pump_on
        new = plan(restored, plan_id="fresh")
        assert restored.submit_plan(120, old, permitted) == "stale_generation"
        assert restored.submit_plan(120, new, prohibited) == "group_not_permitted"
        assert restored.submit_plan(120, new, permitted) == "accepted"
        restored.step(120, permitted, {})
    assert restored.snapshot()["state"] == restart_mode
    assert [(row["at"], row["target_state"]) for row in commands(restored)] == [
        (0, 100), (restored_at, 0), (120, 100),
    ]


def _last_transition(status):
    return [row for row in status["journal"] if row["event"] == "state"][-1]


def test_fault_transition_and_stationary_query_keep_evidence_through_reconnect():
    permitted = {"a": True}
    seq = Sequencer(pump(no_flow_operation_allowed=False), {"a": valve()})
    requested = plan(seq)
    assert seq.submit_plan(0, requested, permitted) == "accepted"
    seq.step(0, permitted, {})
    tick(seq, 8)
    assert seq.pump_on

    before = seq.snapshot()
    tick(seq, 9)
    unchanged = seq.snapshot()
    assert {key: unchanged[key] for key in ("state", "reason_code", "transition_at")} == {
        key: before[key] for key in ("state", "reason_code", "transition_at")
    }
    assert _last_transition(unchanged) == _last_transition(before)
    assert unchanged["plan"]["groups"] == ["a"]

    seq.inject_transport(9, "pump", drop_electrical=True)
    seq.set_fault(9, "hardware_interlock")
    fault = seq.snapshot()
    assert (fault["state"], fault["reason_code"], fault["transition_at"]) == (
        "FAULT", "hardware_interlock", 9,
    )
    transition = _last_transition(fault)
    assert (transition["state"], transition["reason_code"], transition["at"], transition["groups"]) == (
        "FAULT", "hardware_interlock", 9, ["a"],
    )
    assert commands(seq)[-1]["target_state"] == 0
    assert fault["plan"] is None

    seq.inject_transport(9, "pump", drop_electrical=False)
    assert not seq.reconcile(9)
    assert seq.snapshot()["state"] == "FAULT"
    seq.set_fault(9, "hardware_interlock", active=False)
    tick(seq, 20)
    assert seq.snapshot()["state"] == "FAULT"
    assert _last_transition(seq.snapshot()) == transition
    assert not any(row["event"] == "reconciled" for row in seq.snapshot()["journal"])
    assert seq.submit_plan(20, requested, permitted) == "stale_generation"
    assert seq.reconcile(20)
    status = seq.snapshot()
    assert status["state"] == "READY"
    assert status["pump"]["off_confirmed"]
    assert any(row["event"] == "reconciled" and row["at"] == 20 for row in status["journal"])
    assert [row["target_state"] for row in commands(seq) if row["target_state"] > 0] == [100]


def test_arc03_virtual_legacy_controller_stays_off_after_plan_lease_ends():
    sim = Simulation()
    sim.step(400)
    assert sim.snapshot()["pump_on"]
    legacy = sim._actuators
    with pytest.raises(ValueError, match="Release the previous simulated controller"):
        _action(sim, "commission", {"preset": "reference", "legacy_controller_active": True})
    assert sim._actuators is legacy and legacy.active

    commissioned = _action(sim, "commission", {"preset": "reference", "legacy_controller_active": False})
    assert not legacy.active
    assert commissioned["qualification"]["all_passed"]
    now = commissioned["now"]
    acceptance_end = now + 30
    proposal = {
        "plan_id": "virtual-service", "instance_id": commissioned["instance_id"],
        "config_version": commissioned["config_version"], "generation": commissioned["generation"],
        "issued_at": now, "starts_at": now, "valid_until": acceptance_end,
        "groups": ["valve_main"], "duty": 50,
    }
    active = _action(sim, "plan", {"plan": proposal})
    assert active["state"] == "CONTROL"
    assert active["plan"]["plan_id"] == "virtual-service"
    sim.step(active["plan"]["execution_until"] - now)
    fallback = sim.snapshot()["local_control"]
    assert fallback["plan"] is None
    assert (fallback["state"], fallback["reason_code"]) == ("FALLBACK", "local_fallback")
    assert not legacy.active


def test_arc04_inactive_and_conflicting_instances_write_no_virtual_endpoint():
    adapter = VirtualActuatorAdapter()
    permitted = {"a": True}
    owner = Sequencer(pump(observe=True), {"a": valve()}, instance_id="owner", adapter=adapter)
    owner.step(0, permitted, permitted)
    assert owner.snapshot()["state"] == "OBSERVE"
    assert not _requests(owner.snapshot())

    uncommissioned = Sequencer(pump(commissioned=False), {"a": valve()})
    assert uncommissioned.set_operating_state(0, "CONTROL") == "commissioning_required"
    uncommissioned.step(0, permitted, permitted)
    assert not _requests(uncommissioned.snapshot())

    owner = Sequencer(pump(), {"a": valve()}, instance_id="active-owner", adapter=VirtualActuatorAdapter())
    assert owner.qualify(0)["all_passed"]
    owner.step(0, permitted, permitted)
    assert {row["endpoint"] for row in _requests(owner.snapshot())} == {"pump", "valve:a"}
    before = _requests(owner.snapshot())
    contender = Sequencer(pump(), {"a": valve()}, instance_id="contender", adapter=owner.adapter)
    assert contender.set_operating_state(0, "CONTROL") == "owner_conflict"
    contender.step(0, permitted, permitted)
    assert contender.snapshot()["state"] == "OBSERVE"
    assert _requests(owner.snapshot()) == before


def test_set07_report_enforces_two_week_boundary_without_authorizing_takeover():
    data = site_input()
    report = evaluate_site(data)
    assert report["handover"]["set07_documented"]
    assert report["pilot_documentation_complete"]
    assert report["room_comfort"]["pilot-room"]["underheat_kh"] == 0
    assert report["room_comfort"]["pilot-room"]["overheat_kh"] == 0
    assert report["site_takeover_authorized"] is False
    assert report["energy_savings"] == "not_demonstrated"

    end = datetime.fromisoformat(data["period"]["end"]) - timedelta(seconds=1)
    data["period"]["end"] = end.isoformat()
    data["samples"][-1]["at"] = end.isoformat()
    report = evaluate_site(data)
    assert report["handover"]["set07_documented"]
    assert {key for key, passed in report["pilot_prerequisites"].items() if not passed} == {"minimum_14_days"}
    assert report["pilot_documentation_complete"] is False
    assert report["site_takeover_authorized"] is False


@pytest.mark.parametrize("change", [
    {"supply_limit_proven": 1}, {"unregistered_evidence": True},
    {"independent_supply_limit_c": True}, {"covering_supply_limit_c": float("nan")},
    {"independent_supply_limit_c": 0.99}, {"covering_supply_limit_c": 100.01},
])
def test_virtual_safety_profile_rejects_malformed_evidence(change):
    from custom_components.thermotwin.safety_module import SAFETY_PROFILE, validate_safety_profile

    for boundary in (1, 100):
        validate_safety_profile(SAFETY_PROFILE | {"independent_supply_limit_c": boundary})
    with pytest.raises(ValueError):
        validate_safety_profile(SAFETY_PROFILE | change)


@pytest.mark.parametrize("change", [
    {"groups": "a"}, {"groups": [""]}, {"groups": ["a", "a"]},
    {"instance_id": ""}, {"plan_id": ""}, {"config_version": ""},
    {"prepare_at": 1, "starts_at": 0}, {"duty": float("nan")},
])
def test_malformed_plan_never_commands_virtual_actuators(change):
    seq = Sequencer(pump(), {"a": valve()})
    before = list(seq.adapter.journal)
    assert seq.submit_plan(0, plan(seq, **change), {"a": True}) == "invalid_plan"
    assert list(seq.adapter.journal)[:-1] == before
    assert seq.adapter.journal[-1]["event"] == "plan_rejected"
