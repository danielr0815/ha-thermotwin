"""Virtual safety evidence, sensor failover and restart through the product model."""

import json

import pytest

from custom_components.thermotwin.simulation import Simulation


_INSTALLATION = "m3-safety-fixture"


def _action(sim, action, payload):
    sim.control_action(action, payload, installation=_INSTALLATION)
    return sim.snapshot()["local_control"]


def _virtual(*, running=False):
    sim = Simulation()
    _action(sim, "commission", {"preset": "reference"})
    if running:
        sim.step(400)
        assert sim.snapshot()["pump_on"]
    return sim


def _configure(sim, **safety):
    return _action(sim, "configure", {"settings": {"safety": safety}})


def _instrument(sim, **signals):
    return _action(sim, "instruments", {"signals": signals})


def _restart(sim):
    return Simulation.from_state(json.loads(json.dumps(sim.export_state())))


@pytest.mark.parametrize("requirement", [
    "supply_limit", "surface_limit", "interlock", "pump_data", "pump_failure_state",
    "valve_failure_state", "ha_outage_strategy",
])
def test_safe01_missing_proof_stops_the_running_virtual_pump_and_survives_restart(requirement):
    sim = _virtual(running=True)
    field = f"{requirement}_proven"
    cause = f"{requirement}_unproven"
    trip_at = sim.snapshot()["local_control"]["now"]
    tripped = _configure(sim, **{field: False})
    assert tripped["cause_ids"] == [cause]
    assert tripped["state"] == "FAULT"
    assert not tripped["safety_ready"]
    assert tripped["pump"]["off_confirmed"]
    assert any(
        item["event"] == "command_requested" and item["endpoint"] == "pump"
        and item["target_state"] == 0 and item["at"] == trip_at
        for item in tripped["journal"]
    )
    sim = _restart(sim)
    assert sim.snapshot()["local_control"]["cause_ids"] == [cause]
    assert _action(sim, "reset_fault", {})["state"] == "FAULT"
    now_valid = _configure(sim, **{field: True})
    assert now_valid["cause_ids"] == []
    assert now_valid["state"] == "FAULT"
    assert now_valid["safety_evidence"][field] == {"at": trip_at, "source": "virtual_profile"}
    assert _action(sim, "reset_fault", {})["state"] == "READY"
    assert not sim.snapshot()["pump_on"]


def test_safe01_an_unconfirmed_interlock_is_an_independent_urgent_fault():
    sim = _virtual(running=True)
    signals = {"interlock_online": False}
    assert sim.is_emergency("instruments", {"signals": signals})
    assert _instrument(sim, **signals)["cause_ids"] == ["hardware_interlock_unavailable"]
    assert not sim.snapshot()["pump_on"]


def test_safe01_watchdog_mechanism_is_required_for_external_duty_too():
    sim = _virtual()
    result = _action(sim, "configure", {"settings": {
        "pump": {"mode": "EXTERNAL_DUTY", "watchdog_timeout_s": None},
    }})
    assert result["cause_ids"] == ["ha_outage_strategy_unproven"]
    assert result["state"] == "FAULT"


def test_safe03_surface_without_sensor_requires_two_compatible_independent_proofs():
    sim = _virtual(running=True)
    status = _configure(sim, surface_sensor_installed=False, independent_supply_limit_c=39)
    assert status["cause_ids"] == ["covering_supply_limit_missing"]
    assert status["critical_channels"]["surface"]["source"] is None
    status = _configure(sim, independent_supply_limit_c=None, covering_supply_limit_c=38)
    assert status["cause_ids"] == ["independent_supply_limit_missing"]
    status = _configure(sim, independent_supply_limit_c=39)
    assert status["cause_ids"] == ["covering_incompatible_supply_limit"]

    status = _configure(sim, independent_supply_limit_c=37)
    assert status["cause_ids"] == []
    assert status["critical_channels"]["surface"]["source"] == "independent_limit"
    assert status["critical_channels"]["supply"]["limit_c"] == 37
    assert _action(sim, "reset_fault", {})["state"] == "READY"
    assert _instrument(sim, surface_c=70, surface_online=False)["cause_ids"] == []
    sim.step(130)
    assert sim.is_emergency("instruments", {"signals": {"supply_c": 37}})
    assert _instrument(sim, supply_c=37)["cause_ids"] == ["supply_overtemperature"]


@pytest.mark.parametrize("key", ["supply", "surface"])
def test_safe05_qualified_backup_keeps_heat_and_expires_at_its_own_timeout(key):
    sim = _virtual(running=True)
    _configure(sim, **{f"backup_{key}_independent": True, f"backup_{key}_qualified": True})
    status = _instrument(sim, **{f"{key}_online": False, f"backup_{key}_online": True})
    assert status["critical_channels"][key]["source"] == "backup"
    assert status["critical_channels"][key]["backup_evidence_at"] == 400
    sim.step(120)
    assert sim.snapshot()["pump_on"]
    status = _instrument(sim, **{f"backup_{key}_online": False})
    assert status["critical_channels"][key]["backup_seen_at"] == 520
    sim.step(119)
    assert sim.snapshot()["local_control"]["critical_channels"][key]["source"] == "backup"
    sim.step(1)
    status = sim.snapshot()["local_control"]
    assert status["cause_ids"] == [f"{key}_stale"]
    assert status["critical_channels"][key]["backup_reason_code"] == "backup_stale"
    assert not sim.snapshot()["pump_on"]

    sim = _restart(sim)
    status = _instrument(sim, **{f"{key}_online": True})
    assert status["critical_channels"][key]["source"] == "primary"
    assert status["cause_ids"] == []
    assert status["state"] == "FAULT"
    assert _action(sim, "reset_fault", {})["state"] == "READY"
    assert not sim.snapshot()["pump_on"]


@pytest.mark.parametrize(("evidence", "reason"), [
    ({"backup_supply_qualified": True}, "backup_independence_unproven"),
    ({"backup_supply_independent": True}, "backup_qualification_unproven"),
])
def test_safe05_each_backup_proof_required_and_primary_loss_grace_is_bounded(evidence, reason):
    sim = _virtual()
    _configure(sim, **evidence)
    _instrument(sim, supply_online=False, backup_supply_online=True)
    sim.step(119)
    status = sim.snapshot()["local_control"]
    assert status["critical_channels"]["supply"]["source"] == "primary_last_seen"
    assert status["critical_channels"]["supply"]["backup_reason_code"] == reason
    assert status["cause_ids"] == []
    sim.step(1)
    assert sim.snapshot()["local_control"]["cause_ids"] == ["supply_stale"]


def test_safe05_hot_primary_or_qualified_backup_is_urgent_and_cannot_be_masked():
    sim = _virtual(running=True)
    _configure(sim, backup_supply_independent=True, backup_supply_qualified=True)
    _instrument(sim, backup_supply_online=True, backup_supply_c=32)
    before = sim.export_state()
    assert sim.is_emergency("instruments", {"signals": {"backup_supply_c": 55}})
    assert sim.is_emergency("instruments", {"signals": {"supply_c": 55}})
    assert sim.export_state() == before

    assert _instrument(sim, supply_c=55)["cause_ids"] == ["supply_overtemperature"]
    status = _instrument(sim, supply_online=False, supply_c=32, backup_supply_c=30)
    assert status["critical_channels"]["supply"]["source"] == "backup"
    assert status["cause_ids"] == ["supply_overtemperature"]
    status = _instrument(sim, supply_online=True)
    assert status["cause_ids"] == []
    assert _action(sim, "reset_fault", {})["state"] == "READY"
    status = _instrument(sim, backup_supply_c=55)
    assert status["cause_ids"] == ["backup_supply_overtemperature"]
    assert _restart(sim).snapshot()["local_control"]["cause_ids"] == status["cause_ids"]


def test_existing_m3_checkpoint_migrates_with_virtual_preset_and_no_backup_reading():
    sim = _virtual()
    state = sim.export_state()
    legacy = state["local_control"]
    for field in ("safety", "safety_evidence_at", "safety_readings"):
        legacy.pop(field)
    for field in ("backup_supply_c", "backup_supply_online", "backup_surface_c", "backup_surface_online", "interlock_online"):
        legacy["signals"].pop(field)
    for field in ("backup_supply", "backup_surface"):
        legacy["seen"].pop(field)
    restored = Simulation.from_state(state)
    status = restored.snapshot()["local_control"]
    assert status["safety"]["pump_failure_state_proven"]
    assert status["critical_channels"]["surface"]["source"] == "primary"
    assert status["critical_channels"]["supply"]["backup_seen_at"] is None
    assert status["cause_ids"] == []


@pytest.mark.parametrize(("tolerance", "want"), [(0.01, True), (0.1, False)])
def test_run03_product_fallback_applies_configured_nominal_tolerance(tolerance, want):
    sim = Simulation()
    configuration = sim.configuration()
    configuration["nominal_tolerance_k"] = tolerance
    configuration["coast_max_s"] = 0
    sim.configure(configuration)
    sim._plant["main"].air = sim._plant["main"].floor = 19.96
    status = _action(sim, "commission", {"preset": "reference"})
    assert status["room_status"]["main"]["demand"] is want
