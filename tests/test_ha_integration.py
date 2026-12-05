"""Exercise the custom integration against an isolated Home Assistant Core."""

import asyncio
from datetime import datetime, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.config_entries import SOURCE_USER, ConfigEntries, ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry, entity_registry
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.setup import async_setup_component
from homeassistant.util.file import WriteError

DOMAIN = "thermotwin"
COMPONENTS = Path(__file__).resolve().parents[1] / "custom_components"


class HeatingSimulationHATest(unittest.IsolatedAsyncioTestCase):
    """Use HA's real config flow, entity platforms, services, and storage."""

    async def asyncSetUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.config_dir = Path(temporary.name)
        (self.config_dir / "custom_components").symlink_to(COMPONENTS, target_is_directory=True)
        self.hass = await self._start_core()
        self.addAsyncCleanup(self._stop_core)
        self.entry_id = await self._add_integration()

    async def _start_core(self) -> HomeAssistant:
        hass = HomeAssistant(str(self.config_dir))
        loader.async_setup(hass)
        hass.config.skip_pip = True
        hass.config_entries = ConfigEntries(hass, {})
        await loader.async_get_custom_components(hass)
        self.assertTrue(await async_load_base_functionality(hass))
        self.assertTrue(await async_setup_component(hass, "homeassistant", {}))
        if hass.config_entries.async_entries(DOMAIN):
            self.assertTrue(await async_setup_component(hass, DOMAIN, {}))
        await hass.async_start()
        await hass.async_block_till_done()
        return hass

    async def _stop_core(self) -> None:
        if self.hass.is_running:
            await self.hass.async_stop()

    async def _add_integration(self) -> str:
        flow = self.hass.config_entries.flow
        result = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        self.assertEqual(result["type"], FlowResultType.FORM)
        self.assertEqual(result["step_id"], "user")
        result = await flow.async_configure(result["flow_id"], {})
        self.assertEqual(result["type"], FlowResultType.CREATE_ENTRY)
        await self.hass.async_block_till_done()
        self.assertEqual(result["result"].state, ConfigEntryState.LOADED)
        self.assertEqual(result["result"].title, "ThermoTwin")
        return result["result"].entry_id

    def _entity_id(self, domain: str, key: str) -> str:
        entry = entity_registry.async_get(self.hass).async_get_entity_id(
            domain, DOMAIN, f"{self.entry_id}_{key}"
        )
        self.assertIsNotNone(entry, f"Missing entity {domain}.{key}")
        return entry

    def _state(self, domain: str, key: str) -> str:
        entity_id = self._entity_id(domain, key)
        state = self.hass.states.get(entity_id)
        self.assertIsNotNone(state, f"Missing state for {entity_id}")
        return state.state

    def _time(self) -> datetime:
        return datetime.fromisoformat(self._state("sensor", "time"))

    async def _control(self, domain: str, service: str, key: str, **data) -> None:
        await self.hass.services.async_call(
            domain,
            service,
            {ATTR_ENTITY_ID: self._entity_id(domain, key), **data},
            blocking=True,
        )

    async def test_config_flow_and_manual_cycle_use_only_virtual_entities(self) -> None:
        entries = entity_registry.async_entries_for_config_entry(
            entity_registry.async_get(self.hass), self.entry_id
        )
        devices = device_registry.async_entries_for_config_entry(
            device_registry.async_get(self.hass), self.entry_id
        )
        self.assertEqual(len(devices), 1)
        self.assertEqual(devices[0].name, "ThermoTwin")
        self.assertTrue(all(entry.device_id == devices[0].id for entry in entries))
        self.assertEqual(self._state("switch", "automatic"), "off")
        self.assertEqual(self._state("sensor", "target_nominal"), "20.0")
        self.assertEqual(self._state("binary_sensor", "valve_command"), "on")
        self.assertEqual(self._state("binary_sensor", "pump_on"), "on")
        self.assertEqual(float(self._state("sensor", "effective_flow")), 0)
        self.assertEqual(self._state("sensor", "reason"), "warming_up_valve")
        duplicate = await self.hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        self.assertEqual(duplicate["reason"], "already_configured")

        services = []

        @callback
        def capture(event) -> None:
            services.append((event.data["domain"], event.data["service"]))

        unlisten = self.hass.bus.async_listen(EVENT_CALL_SERVICE, capture)
        self.addCleanup(unlisten)
        initial_time = self._time()
        pulse_id = self._state("sensor", "pulse_id")
        await self._control("button", "press", "advance_second")
        self.assertEqual(initial_time + timedelta(seconds=1), self._time())
        await self._control("button", "press", "advance_minute")
        self.assertEqual(initial_time + timedelta(seconds=61), self._time())
        self.assertGreater(float(self._state("sensor", "effective_flow")), 0)
        self.assertEqual(self._state("sensor", "reason"), "heating")

        for _ in range(14):
            await self._control("button", "press", "advance_minute")
        self.assertEqual(self._state("sensor", "pulse_id"), pulse_id)
        self.assertEqual(self._state("binary_sensor", "pump_on"), "off")
        self.assertEqual(float(self._state("sensor", "effective_flow")), 0)
        self.assertGreater(float(self._state("sensor", "afterheat")), 0)
        self.assertEqual(self._state("sensor", "reason"), "waiting_for_period")
        self.assertEqual(self._state("sensor", "pulse_end_reason"), "completed")

        await self._control("select", "select_option", "neighbor_program", option="reduced")
        self.assertEqual(self._state("select", "neighbor_program"), "reduced")
        self.assertEqual(self._state("select", "program"), "comfort")
        await self._control("button", "press", "reset")
        self.assertEqual(self._time(), initial_time)
        self.assertEqual(self._state("select", "neighbor_program"), "comfort")
        self.assertEqual(
            services,
            [("button", "press")] * 16 + [("select", "select_option"), ("button", "press")],
        )

    async def test_reload_and_restart_keep_window_and_end_inflight_pulse(self) -> None:
        await self._control("button", "press", "advance_minute")
        await self._control("switch", "turn_on", "window_open")
        self.assertEqual(self._state("sensor", "window_mode"), "opening")
        await self._control("button", "press", "advance_minute")
        self.assertEqual(self._state("sensor", "window_mode"), "short")
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        snapshot = entry.runtime_data.data.copy()

        self.assertTrue(await self.hass.config_entries.async_reload(self.entry_id))
        await self.hass.async_block_till_done()
        self._assert_safe_restore(snapshot)

        await self._control("button", "press", "reset")
        await self._control("switch", "turn_on", "window_open")
        for _ in range(3):
            await self._control("button", "press", "advance_minute")
        self.assertEqual(self._state("binary_sensor", "pump_on"), "on")
        snapshot = entry.runtime_data.data.copy()

        await self.hass.async_stop()
        self.hass = await self._start_core()
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        self.assertEqual(entry.state, ConfigEntryState.LOADED)
        self._assert_safe_restore(snapshot)
        await self._control("switch", "turn_off", "window_open")
        await self._control("button", "press", "advance_minute")
        self.assertEqual(self._state("switch", "window_open"), "off")
        self.assertEqual(self._state("sensor", "window_mode"), "recovery")
        self.assertEqual(self._state("binary_sensor", "pump_on"), "off")
        self.assertEqual(self._state("sensor", "pulse_id"), str(snapshot["pulse_id"]))

    def _assert_safe_restore(self, snapshot: dict) -> None:
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        restored = entry.runtime_data.data
        for key in (
            "time", "pulse_id", "pulse_elapsed_seconds", "target_deadline", "window_opened_at"
        ):
            self.assertEqual(restored[key], snapshot[key], key)
        self.assertEqual(restored["pulse_finished_at"], snapshot["time"])
        self.assertEqual(self._state("sensor", "pulse_end_reason"), "restart")
        self.assertEqual(self._state("binary_sensor", "pump_on"), "off")
        self.assertEqual(self._state("switch", "window_open"), "on")

    async def test_last_durable_checkpoint_preserves_new_pulse_without_shutdown(self) -> None:
        from custom_components.thermotwin.runtime import (
            SimulationCheckpoint,
            SimulationRuntime,
        )
        from custom_components.thermotwin.simulation import Simulation

        checkpoint = self.config_dir / ".storage" / f"{DOMAIN}.{self.entry_id}"
        initial = json.loads(checkpoint.read_text(encoding="utf-8"))["data"]
        initial_snapshot = Simulation.from_state(initial["simulation"], restart=False).snapshot()
        self.assertEqual(datetime.fromisoformat(initial_snapshot["time"]), self._time())
        self.assertTrue(initial_snapshot["pump_on"])

        for _ in range(29):
            await self._control("button", "press", "advance_minute")
        await self._control("switch", "turn_on", "window_open")
        await self._control("button", "press", "advance_minute")
        self.assertEqual(self._state("sensor", "pulse_id"), "2")
        self.assertEqual(self._state("binary_sensor", "pump_on"), "on")
        self.assertEqual(self._state("sensor", "window_mode"), "short")

        # Read the file while the original runtime is still loaded. An orderly
        # stop or config-entry reload cannot flush a pending write for this test.
        durable = json.loads(checkpoint.read_text(encoding="utf-8"))["data"]["simulation"]
        last_snapshot = Simulation.from_state(durable, restart=False).snapshot()
        self.assertEqual(datetime.fromisoformat(last_snapshot["time"]), self._time())
        self.assertTrue(last_snapshot["pump_on"])
        self.assertEqual(last_snapshot["pulse_id"], 2)
        self.assertTrue(last_snapshot["window_open"])
        restored = await SimulationRuntime.async_restore(
            self.hass, SimulationCheckpoint(self.hass, self.entry_id)
        )
        self.assertEqual(datetime.fromisoformat(restored.data["time"]), self._time())
        self.assertEqual(restored.data["pulse_end_reason"], "restart")
        self.assertEqual(restored.data["window_mode"], "short")
        await restored.async_advance(60)
        self.assertEqual(restored.data["pulse_id"], 2)
        self.assertFalse(restored.data["pump_on"])

    async def test_failed_atomic_write_leaves_entities_and_checkpoint_unchanged(self) -> None:
        checkpoint = self.config_dir / ".storage" / f"{DOMAIN}.{self.entry_id}"
        time_before = self._time()
        stored_before = checkpoint.read_bytes()
        with patch(
            "custom_components.thermotwin.runtime.write_utf8_file_atomic",
            side_effect=WriteError(OSError("disk unavailable")),
        ):
            with self.assertRaisesRegex(HomeAssistantError, "Could not save"):
                await self._control("button", "press", "advance_minute")
            with self.assertRaisesRegex(HomeAssistantError, "Could not save"):
                await self._control("switch", "turn_on", "window_open")
        self.assertEqual(checkpoint.read_bytes(), stored_before)
        self.assertEqual(self._time(), time_before)
        self.assertEqual(self._state("switch", "window_open"), "off")
        self.assertEqual(float(self._state("sensor", "effective_flow")), 0)

    async def test_automatic_timer_stops_on_unload_and_resumes_once(self) -> None:
        entity_id = self._entity_id("sensor", "time")

        async def next_tick() -> None:
            changed = asyncio.Event()

            @callback
            def on_change(event) -> None:
                if event.data["new_state"] is not None:
                    changed.set()

            unlisten = async_track_state_change_event(self.hass, [entity_id], on_change)
            try:
                await asyncio.wait_for(changed.wait(), timeout=4)
            finally:
                unlisten()

        initial_time = self._time()
        await self._control("switch", "turn_on", "automatic")
        await next_tick()
        self.assertEqual(self._time() - initial_time, timedelta(minutes=1))
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        previous = entry.runtime_data
        self.assertTrue(await self.hass.config_entries.async_unload(self.entry_id))
        stopped_at = previous.data["time"]
        await asyncio.sleep(1.1)
        self.assertEqual(previous.data["time"], stopped_at)

        self.assertTrue(await self.hass.config_entries.async_setup(self.entry_id))
        await self.hass.async_block_till_done()
        self.assertEqual(self._state("switch", "automatic"), "on")
        restored_time = self._time()
        await next_tick()
        self.assertEqual(self._time() - restored_time, timedelta(minutes=1))
        self.assertEqual(previous.data["time"], stopped_at)
        await self._control("switch", "turn_off", "automatic")
        self.assertEqual(self._state("switch", "automatic"), "off")
