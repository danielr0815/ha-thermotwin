"""Exercise the custom integration against an isolated Home Assistant Core."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER, ConfigEntries, ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry, entity_registry
from homeassistant.setup import async_setup_component
from homeassistant.util.file import WriteError

DOMAIN = "thermotwin"
COMPONENTS = Path(__file__).resolve().parents[1] / "custom_components"


class ManualSimulationClock:
    """Deliver simulation intervals on demand, leaving HA maintenance scheduled normally."""

    def __init__(self):
        from custom_components.thermotwin.runtime import async_track_time_interval

        self.active = {}
        self.track_interval = async_track_time_interval

    def __call__(self, hass, action, interval):
        if action.__name__ != "_async_tick":
            return self.track_interval(hass, action, interval)
        handle = object()
        self.active[handle] = (action, interval)
        return lambda: self.active.pop(handle)

    async def tick(self):
        for action, _ in tuple(self.active.values()):
            await action(datetime.now(timezone.utc))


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
        result = await flow.async_configure(result["flow_id"], {"mode": "simulation"})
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

    async def test_fresh_observe_entry_has_no_virtual_endpoints(self) -> None:
        await self.hass.config_entries.async_remove(self.entry_id)
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        result = await flow.async_configure(step["flow_id"], {"mode": "observe"})
        await self.hass.async_block_till_done()
        entry = result["result"]
        self.assertIs(entry.state, ConfigEntryState.LOADED)
        self.assertEqual((await entry.runtime_data.async_report())["bindings"], [])
        self.assertEqual(entity_registry.async_entries_for_config_entry(
            entity_registry.async_get(self.hass), entry.entry_id), [])
        self.assertEqual(device_registry.async_entries_for_config_entry(
            device_registry.async_get(self.hass), entry.entry_id), [])

        from unittest.mock import Mock
        from custom_components.thermotwin.panel import handle_message
        connection = Mock()
        message = {"id": 1, "type": "thermotwin/room_forecast"}
        connection.user.is_admin = False
        await handle_message(self.hass, connection, message)
        connection.send_error.assert_called_once_with(1, "unauthorized", "Insufficient permissions")
        connection.send_result.assert_not_called()
        connection.user.is_admin = True
        await handle_message(self.hass, connection, message)
        connection.send_result.assert_called_once_with(1, {
            "configured": False, "profile": None, "rows": [], "mode": "OBSERVE",
            "storage": {"recorder_signals": 0, "journal_signals": 0},
        })
        with patch.object(type(self.hass.services), "async_call") as service:
            await entry.runtime_data._room_forecast_hour(datetime.now().astimezone())
            service.assert_not_called()

    async def test_observe_report_sampling_and_profile_edit_guard(self) -> None:
        from asyncio import gather
        from copy import deepcopy
        from unittest.mock import Mock
        from custom_components.thermotwin.panel import handle_message
        from custom_components.thermotwin.room_forecast import required_entities, validate_profile

        await self.hass.config_entries.async_remove(self.entry_id)
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        entry = (await flow.async_configure(step["flow_id"], {"mode": "observe"}))["result"]
        await self.hass.async_block_till_done()
        observer = entry.runtime_data
        profile = json.loads((COMPONENTS.parent / "examples/room_forecast_v2.json").read_text())
        for entity, kind in required_entities(validate_profile(profile)).items():
            self.hass.states.async_set(entity, "off")
            await observer.async_bind({"entity_id": entity, "kind": kind, "max_age_seconds": 600})
        original = (await observer.async_room_forecast(change=True, profile=profile, expected_profile=None))["profile"]
        await self.hass.async_block_till_done(wait_background_tasks=True)
        observer._diagnostic_profile = original
        observer._mpc = cached = {"status": "ok"}
        generation = observer._mpc_generation
        window = original["zones"]["example_zone"]["windows"][0]
        with patch.object(observer, "_sample", wraps=observer._sample) as sample, patch.object(
            observer, "_schedule_shadow_diagnostics"
        ) as schedule:
            self.hass.states.async_set(window, "off")
            await self.hass.async_block_till_done()
            self.assertIsNotNone(sample.call_args.kwargs["reported_at"])
            self.assertIs(observer._mpc, cached)
            self.assertEqual(observer._mpc_generation, generation)
            schedule.assert_not_called()
            self.hass.states.async_set(window, "on")
            await self.hass.async_block_till_done()
            self.assertIsNone(observer._mpc)
            self.assertEqual(observer._mpc_generation, generation + 1)
            schedule.assert_called_once()

        async def edit(name):
            updated = deepcopy(original)
            updated["zones"]["example_zone"]["name"] = name
            return await observer.async_room_forecast(change=True, profile=updated, expected_profile=original)

        # Both editors start with the same profile. Only the first may commit.
        first, stale = await gather(edit("Office"), edit("Hall"), return_exceptions=True)
        self.assertEqual(first["profile"]["zones"]["example_zone"]["name"], "Office")
        self.assertIsInstance(stale, ValueError)
        self.assertIn("Profile changed", str(stale))
        current = first["profile"]
        message = {"id": 1, "type": "thermotwin/room_forecast", "profile": None}
        connection = Mock()
        connection.user.is_admin = True
        for fields in ({}, {"expected_profile": original, "confirm_program_loss": True},
                       {"expected_profile": current}, {"expected_profile": current, "profile": {"schema_version": 1}},
                       {"expected_profile": current, "profile": dict(current, zones={})}):
            connection.reset_mock()
            await handle_message(self.hass, connection, message | fields)
            self.assertEqual(connection.send_error.call_args.args[1], "invalid_input")
            connection.send_result.assert_not_called()
        self.assertEqual((await observer.async_room_forecast())["profile"], current)
        await handle_message(self.hass, connection, message | dict(expected_profile=current, confirm_program_loss=True))
        self.assertIsNone(connection.send_result.call_args.args[1]["profile"])

    async def test_observe_v2_profile_reload_has_no_service_calls(self) -> None:
        from custom_components.thermotwin.room_forecast import required_entities, validate_profile

        await self.hass.config_entries.async_remove(self.entry_id)
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        entry = (await flow.async_configure(step["flow_id"], {"mode": "observe"}))["result"]
        await self.hass.async_block_till_done()
        profile = json.loads((COMPONENTS.parent / "examples/room_forecast_v2.json").read_text())
        observer = entry.runtime_data
        for e, kind in required_entities(validate_profile(profile)).items():
            value, unit = {"window_contact": ("off", None), "co2": ("1600", "ppm"),
                           "power": ("0.8", "kW"), "pump_command": ("40", "%"),
                           "valve_command": ("80", "%"), "outdoor_temperature": ("5", "°C")}.get(
                               kind, ("20", "°C"))
            self.hass.states.async_set(e, value, {"unit_of_measurement": unit} if unit else {})
            await observer.async_bind({"entity_id": e, "kind": kind, "max_age_seconds": 600})
        self.hass.states.async_set("sensor.example_air", "1601", {"unit_of_measurement": "ppm"})
        await self.hass.async_block_till_done()
        with patch.object(type(self.hass.services), "async_call") as service:
            first = await observer.async_room_forecast(change=True, profile=profile)
            self.assertEqual(first["rows"], [])
            zone = first["current"]["example_zone"]
            self.assertEqual(zone["ppm"], 1601)
            self.assertEqual(zone["ventilation"]["1"]["status"], "due")
            self.assertAlmostEqual(zone["ventilation"]["1"]["loss_wh"], 226.8)
            self.assertIn("warming_up", zone["quality"])
            service.assert_not_called()
        self.assertTrue(await self.hass.config_entries.async_reload(entry.entry_id))
        await self.hass.async_block_till_done()
        with patch.object(type(self.hass.services), "async_call") as service:
            second = await entry.runtime_data.async_room_forecast()
            self.assertEqual(second["profile"], first["profile"])
            self.assertEqual(second["current"]["example_zone"]["measurement_key"], zone["measurement_key"])
            service.assert_not_called()

    async def test_failed_unload_keeps_legacy_mode(self) -> None:
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        self.hass.config_entries.async_update_entry(entry, data={})
        runtime = entry.runtime_data
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        with patch.object(runtime, "async_quiesce", return_value=False):
            result = await flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "observe_unavailable")
        self.assertIs(entry.state, ConfigEntryState.FAILED_UNLOAD)
        self.assertEqual(dict(entry.data), {})
        await self._stop_core()
        self.hass = await self._start_core()
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        result = await flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "reconfigure_successful")
        self.assertEqual(dict(entry.data), {"mode": "observe"})

    async def test_observe_keeps_device_with_another_identifier(self) -> None:
        registry = device_registry.async_get(self.hass)
        device, = device_registry.async_entries_for_config_entry(registry, self.entry_id)
        shared = ("other_integration", "existing-device")
        registry.async_update_device(device.id, new_identifiers=device.identifiers | {shared})
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        result = await flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "reconfigure_successful")
        self.assertEqual(registry.async_get(device.id).identifiers, {shared})
        self.assertEqual(entity_registry.async_entries_for_config_entry(
            entity_registry.async_get(self.hass), self.entry_id), [])

    async def test_switch_legacy_entry_to_passive_observation(self) -> None:
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        self.hass.config_entries.async_update_entry(entry, data={})
        original = entry.runtime_data.observer
        entity = "sensor.test_external_temperature"
        self.hass.states.async_set(entity, "20", {"unit_of_measurement": "°C"})
        await original.async_bind({
            "entity_id": entity, "kind": "room_temperature", "room_id": "Test room",
            "max_age_seconds": 600,
        })
        await original.async_record_meter({
            "meter_id": "test-meter", "measurement_boundary": "dwelling_import",
            "timestamp": datetime.now().astimezone().isoformat(),
            "cumulative_energy_kwh": 10, "display_resolution": 0.001,
        })
        before = await original.async_report()
        self.assertTrue(any(b["source"] == "simulation" for b in before["bindings"]))
        external = next(b for b in before["bindings"] if b["entity_id"] == entity)
        self.assertTrue(before["meters"]["readings"])

        await self._stop_core()
        self.hass = await self._start_core()
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        self.assertEqual(dict(entry.data), {})
        self.hass.states.async_set(entity, "21", {"unit_of_measurement": "°C"})
        registry = entity_registry.async_get(self.hass)
        retained = registry.async_get_or_create("sensor", DOMAIN, f"{self.entry_id}_unrelated",
                                                config_entry=entry)
        options = self.hass.config_entries.options
        menu = await options.async_init(self.entry_id)
        room_form = await options.async_configure(menu["flow_id"], {"next_step_id": "room"})
        self.assertEqual(room_form["step_id"], "room")
        flow = self.hass.config_entries.flow
        step = await flow.async_init(DOMAIN, context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        self.assertEqual(step["step_id"], "reconfigure")
        result = await flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "reconfigure_successful")
        await self.hass.async_block_till_done()
        self.assertIs(entry.state, ConfigEntryState.LOADED)
        self.assertEqual(dict(entry.data), {"mode": "observe"})
        self.assertEqual(device_registry.async_entries_for_config_entry(
            device_registry.async_get(self.hass), self.entry_id), [])
        self.assertEqual(entity_registry.async_entries_for_config_entry(registry, self.entry_id), [retained])
        stale = await options.async_configure(room_form["flow_id"], {
            "name": "Stale room", "program_id": "comfort",
        })
        self.assertEqual(stale["reason"], "observe_in_panel")
        self.assertEqual(self.hass.states.get(entity).state, "21")
        observer = entry.runtime_data
        self.assertEqual(observer.directory, original.directory)
        report = await observer.async_report()
        self.assertEqual(len(report["bindings"]), 1)
        binding = report["bindings"][0]
        for field in ("signal_id", "entity_id", "room_id", "max_age_seconds", "enabled"):
            self.assertEqual(binding[field], external[field])
        self.assertEqual(report["meters"], before["meters"])
        self.assertTrue(observer.store.mappings(source="simulation"))
        report_value = report["quality"][external["signal_id"]]["latest"]
        self.assertEqual(report_value["value"], 21)
        with self.assertRaisesRegex(HomeAssistantError, "Only observation"):
            await self.hass.services.async_call(DOMAIN, "set_manual_supply", {
                "installation_id": self.entry_id, "revision": 0, "setpoint_c": 30,
            }, blocking=True)

        await self._stop_core()
        self.hass = await self._start_core()
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        self.assertIs(entry.state, ConfigEntryState.LOADED)
        self.assertEqual((await entry.runtime_data.async_report())["bindings"], [binding])
        self.assertEqual([item.entity_id for item in entity_registry.async_entries_for_config_entry(
            entity_registry.async_get(self.hass), self.entry_id)], [retained.entity_id])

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
        clock = ManualSimulationClock()
        self.enterContext(patch("custom_components.thermotwin.runtime.async_track_time_interval", clock))
        initial_time = self._time()
        await self._control("switch", "turn_on", "automatic")
        self.assertEqual(len(clock.active), 1)
        self.assertEqual(next(iter(clock.active.values()))[1], timedelta(seconds=1))
        await clock.tick()
        self.assertEqual(self._time() - initial_time, timedelta(minutes=1))
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        previous = entry.runtime_data
        self.assertTrue(await self.hass.config_entries.async_unload(self.entry_id))
        stopped_at = previous.data["time"]
        self.assertFalse(clock.active)
        await clock.tick()
        self.assertEqual(previous.data["time"], stopped_at)

        self.assertTrue(await self.hass.config_entries.async_setup(self.entry_id))
        await self.hass.async_block_till_done()
        self.assertEqual(self._state("switch", "automatic"), "on")
        restored_time = self._time()
        self.assertEqual(len(clock.active), 1)
        await clock.tick()
        self.assertEqual(self._time() - restored_time, timedelta(minutes=1))
        self.assertEqual(previous.data["time"], stopped_at)
        await self._control("switch", "turn_off", "automatic")
        self.assertEqual(self._state("switch", "automatic"), "off")
        self.assertFalse(clock.active)
