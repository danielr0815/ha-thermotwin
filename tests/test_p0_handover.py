"""Virtual plant ownership and automatic commissioning evidence."""

import asyncio
import json
import subprocess
import sys

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.thermotwin.actuation import Sequencer
from custom_components.thermotwin.actuator_registry import ActuatorConflict, ActuatorRegistry
from custom_components.thermotwin.simulation import Simulation
from scripts import ha_demo


def test_partial_overlap_rolls_back_and_releases_only_the_holder(tmp_path):
    registry = ActuatorRegistry(tmp_path)
    other = ActuatorRegistry(tmp_path)
    first = registry.claim(["valve:a"])
    try:
        with pytest.raises(ActuatorConflict):
            other.claim(["pump", "valve:*"])
        # Pump sorted before the shared bank. Its partial reservation was rolled back.
        independent = other.claim(["pump"])
        try:
            assert first.instance_key != independent.instance_key
        finally:
            independent.close()
        with pytest.raises(ActuatorConflict):
            registry.claim(["valve:b"])
    finally:
        first.close()
    successor = registry.claim(["pump", "valve:a"])
    try:
        first.close()
        with pytest.raises(ActuatorConflict):
            other.claim(["pump"])
    finally:
        successor.close()


def test_separate_process_cannot_reclaim_virtual_endpoint(tmp_path):
    script = """
import sys
from pathlib import Path
from custom_components.thermotwin.actuator_registry import ActuatorConflict, ActuatorRegistry
try:
    lease = ActuatorRegistry(Path(sys.argv[1])).claim(["pump"])
except ActuatorConflict:
    print("busy")
else:
    print("held")
    lease.close()
"""
    def contender():
        return subprocess.check_output([sys.executable, "-B", "-c", script, str(tmp_path)],
                                       timeout=20, text=True).strip()

    lease = ActuatorRegistry(tmp_path).claim(["pump"])
    try:
        assert contender() == "busy"
    finally:
        lease.close()
    assert contender() == "held"


def test_ha_claim_survives_reload_and_is_absent_in_observe(tmp_path):
    config = ha_demo.prepare(tmp_path, serve=False)

    async def run():
        hass = HomeAssistant(str(tmp_path))
        registry = ActuatorRegistry(tmp_path / ".storage")
        try:
            await ha_demo.setup_core(hass, config, serve=False)
            key = await ha_demo.setup_simulation(hass)
            entry = hass.config_entries.async_get_entry(key)
            identity = entry.runtime_data.data["publication"]["runtime_id"]
            with pytest.raises(ActuatorConflict):
                await hass.async_add_executor_job(registry.claim, ["valve:valve_main"])
            await hass.config_entries.async_reload(key)
            assert entry.runtime_data.data["publication"]["runtime_id"] != identity
            with pytest.raises(ActuatorConflict):
                await hass.async_add_executor_job(registry.claim, ["pump"])
            await hass.config_entries.async_remove(key)
            held = await hass.async_add_executor_job(registry.claim, ["pump", "valve:*"])
            try:
                flow = hass.config_entries.flow
                step = await flow.async_init("thermotwin", context={"source": SOURCE_USER})
                result = await flow.async_configure(step["flow_id"], {"mode": "observe"})
                assert result["type"] is FlowResultType.CREATE_ENTRY
                await hass.async_block_till_done()
                assert result["result"].runtime_data.observe_only
            finally:
                held.close()
        finally:
            await hass.async_stop(force=True)
    asyncio.run(run())


@pytest.mark.parametrize("preset", ["reference", "flow_required"])
def test_handover_records_complete_checks_before_first_virtual_demand(preset):
    sim = Simulation()
    sim.control_action("commission", {"preset": preset}, installation="pilot")
    status = sim.snapshot()["local_control"]
    audit = sim.export_state()["operator_audit"][-1]
    assert audit["action"] == "virtual_handover"
    record = audit["current"]
    assert record["legacy_off"] and record["scope"] == "virtual"
    assert record["site_takeover_authorized"] is False
    assert record["endpoints"] == ["pump", "valve:valve_main", "valve:valve_neighbor"]
    trial = record["outage"]
    assert trial["off_confirmed_at_s"] - trial["running_at_s"] == status["profile"]["watchdog_timeout_s"]
    events = [row["event"] for row in status["journal"]]
    assert events.index("virtual_handover") < events.index("command_requested")
    assert status["state"] == "FALLBACK"
    copy = Simulation.from_state(json.loads(json.dumps(sim.export_state())), restart=True)
    assert copy.export_state()["operator_audit"][-1] == audit


@pytest.mark.parametrize("failure", ["legacy", "binding", "incomplete", "watchdog", "fabricated"])
def test_failed_handover_never_installs_the_new_controller(monkeypatch, failure):
    sim = Simulation()
    previous = sim._actuators
    payload = {"preset": "flow_required"}
    if failure == "legacy":
        payload["legacy_controller_active"] = True
    elif failure == "binding":
        qualify = Sequencer.qualify

        def missing_endpoint(seq, *args, **kwargs):
            result = qualify(seq, *args, **kwargs)
            seq.adapter.channels.pop("valve:valve_main")
            return result
        monkeypatch.setattr(Sequencer, "qualify", missing_endpoint)
    elif failure == "incomplete":
        snapshot = Sequencer.snapshot

        def missing_safety_check(seq):
            status = snapshot(seq)
            if report := status.get("qualification"):
                report["checks"] = [c for c in report["checks"] if c["id"] != "watchdog"]
            return status
        monkeypatch.setattr(Sequencer, "snapshot", missing_safety_check)
    elif failure == "watchdog":
        monkeypatch.setattr(Sequencer, "simulate_controller_outage", lambda *_: False)
    else:
        payload["site_takeover_authorized"] = True
    with pytest.raises(ValueError):
        sim.control_action("commission", payload, installation="pilot")
    assert sim._actuators is previous and sim._local_control is None
    assert not sim.export_state().get("operator_audit")
