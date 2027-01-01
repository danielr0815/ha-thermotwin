"""Exercise the editor contract through authenticated HA WebSockets and real entities."""

import asyncio
import json
import socket
import time
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from aiohttp import ClientSession
from homeassistant.auth.const import GROUP_ID_ADMIN, GROUP_ID_READ_ONLY, GROUP_ID_USER
from homeassistant.components import frontend
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component

from scripts import ha_demo


class HeatingEditorTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.actuator_calls = []
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}"
        self.enterContext(patch.object(ha_demo, "PORT", port))
        self.hass = await self._boot()
        self.addAsyncCleanup(self._stop)
        self.client = await self.enterAsyncContext(ClientSession())
        self.admin = await self._connect(GROUP_ID_ADMIN)
        self.i = 0

    async def _boot(self):
        cfg = ha_demo.prepare(self.directory, serve=True)
        hass = HomeAssistant(str(self.directory))

        @callback
        def count_actuation(event):
            domain = event.data["domain"]
            if domain in {
                "switch",
                "valve",
                "number",
                "input_number",
                "input_boolean",
                "climate",
                "cover",
                "water_heater",
                "button",
                "script",
                "automation",
            } or (
                domain == "homeassistant"
                and event.data["service"] in {"turn_on", "turn_off", "toggle"}
            ):
                self.actuator_calls.append((domain, event.data["service"]))

        hass.bus.async_listen(EVENT_CALL_SERVICE, count_actuation)
        await ha_demo.setup_core(hass, cfg, serve=True)
        self.entry_id = await ha_demo.setup_simulation(hass)
        return hass

    async def _stop(self):
        await self.hass.async_stop(force=True)

    def _track_durable_trip(self, checkpoint):
        marked = asyncio.Event()
        mark = checkpoint.async_mark_trip

        async def signal(*args, **kwargs):
            await mark(*args, **kwargs)
            marked.set()

        return marked, patch.object(checkpoint, "async_mark_trip", signal)

    async def _connect(self, group):
        user = await self.hass.auth.async_create_user(group, group_ids=[group])
        refresh = await self.hass.auth.async_create_refresh_token(user, client_id=self.url)
        ws = await self.enterAsyncContext(self.client.ws_connect(self.url + "/api/websocket"))
        self.assertEqual((await ws.receive_json())["type"], "auth_required")
        await ws.send_json(
            {"type": "auth", "access_token": self.hass.auth.async_create_access_token(refresh)}
        )
        self.assertEqual((await ws.receive_json())["type"], "auth_ok")
        return ws

    async def _call(self, command, *, ws=None, error=None, **data):
        ws = self.admin if ws is None else ws
        self.i += 1
        await ws.send_json({"id": self.i, "type": "thermotwin/" + command, **data})
        result = await ws.receive_json(timeout=30)
        self.assertEqual(result["id"], self.i)
        if error:
            self.assertFalse(result["success"], result)
            self.assertEqual(result["error"]["code"], error)
            return None
        self.assertTrue(result["success"], result)
        return result["result"]

    async def test_frontend_can_load_onboarding_preferences_and_services(self):
        # A browser resuming onboarding asks for these without resubmitting
        # the previous step. The first request needs a loaded Analytics entry.
        await self.admin.send_json({"id": 1, "type": "analytics"})
        reply = await self.admin.receive_json(timeout=10)
        self.assertTrue(reply["success"], reply)
        self.assertFalse(reply["result"]["onboarded"])
        self.assertFalse(any(reply["result"]["preferences"].values()))

        # Core's location step also installs a shopping list. Its to-do
        # services exercise HA's validation of supported entity features.
        self.assertTrue(await async_setup_component(self.hass, "todo", {}))
        await self.admin.send_json({"id": 2, "type": "get_services"})
        reply = await self.admin.receive_json(timeout=10)
        self.assertTrue(reply["success"], reply)
        self.assertIn("press", reply["result"]["button"])
        self.assertIn("add_item", reply["result"]["todo"])

    async def test_frontend_advertises_manifest_versioned_assets_and_serves_legacy_aliases(self):
        integration = Path(__file__).resolve().parents[1] / "custom_components" / "thermotwin"
        version = json.loads((integration / "manifest.json").read_text())["version"]
        base = f"/thermotwin_ui/{version}"
        panel = self.hass.data[frontend.DATA_PANELS]["thermotwin"]
        self.assertEqual(panel.sidebar_title, "ThermoTwin")
        self.assertEqual(panel.config["_panel_custom"]["module_url"], f"{base}/heating-panel.js")
        extra_modules = self.hass.data[frontend.DATA_EXTRA_MODULE_URL].urls
        self.assertEqual(
            {url for url in extra_modules if url.startswith("/thermotwin_ui/")},
            {f"{base}/room-forecast-card.js"},
        )
        for name in ("heating-panel.js", "room-forecast-card.js", "planning-configuration.js", "installation-dialog.js"):
            expected = (integration / "frontend" / name).read_bytes()
            for prefix in (base, "/thermotwin_ui"):
                path = f"{prefix}/{name}"
                async with self.client.get(self.url + path) as response:
                    self.assertEqual(response.status, 200, msg=path)
                    self.assertIn(response.content_type, {"application/javascript", "text/javascript"}, msg=path)
                    self.assertEqual(await response.read(), expected, msg=path)

    async def test_observe_switch_retains_only_the_route_across_the_unloaded_gap(self):
        from homeassistant.config_entries import SOURCE_RECONFIGURE

        manager = self.hass.config_entries
        route = self.hass.data[frontend.DATA_PANELS]["thermotwin"]
        step = await manager.flow.async_init("thermotwin", context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        reload_entry = manager.async_reload

        async def verify_gap(_manager, entry_id):
            self.assertEqual(entry_id, self.entry_id)
            self.assertIsNone(self.hass.data["thermotwin"].entry_id)
            self.assertIs(self.hass.data[frontend.DATA_PANELS].get("thermotwin"), route)
            await self._call("get", error="not_loaded")
            await self._call("advance", seconds=60, error="not_loaded")
            return await reload_entry(entry_id)

        with patch.object(type(manager), "async_reload", verify_gap):
            result = await manager.flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "reconfigure_successful")
        self.assertIs(self.hass.data[frontend.DATA_PANELS]["thermotwin"], route)
        self.assertEqual((await self._call("get"))["mode"], "observe")
        await self._call("advance", seconds=60, error="observe_only")
        self.assertTrue(await manager.async_unload(self.entry_id))
        self.assertNotIn("thermotwin", self.hass.data[frontend.DATA_PANELS])

    async def test_failed_observe_reload_removes_the_retained_route(self):
        from homeassistant.config_entries import SOURCE_RECONFIGURE

        manager = self.hass.config_entries
        step = await manager.flow.async_init("thermotwin", context={
            "source": SOURCE_RECONFIGURE, "entry_id": self.entry_id,
        })
        with patch.object(type(manager), "async_reload", return_value=False):
            result = await manager.flow.async_configure(step["flow_id"], {})
        self.assertEqual(result["reason"], "observe_unavailable")
        self.assertIsNone(self.hass.data["thermotwin"].entry_id)
        self.assertNotIn("thermotwin", self.hass.data[frontend.DATA_PANELS])
        await self._call("advance", seconds=60, error="not_loaded")

    async def test_saved_third_room_controls_two_circuits_and_survives_restart(self):
        view = await self._call("get")
        cfg = view["config"]
        for room in cfg["rooms"]:
            room["program_id"] = "reduced"
        cfg["programs"].append(
            {
                "id": "studio_day",
                "name": "Atelierwoche",
                "points": [
                    {
                        "id": "low",
                        "weekdays": [1, 2, 3, 4, 5, 6, 7],
                        "local_time": "00:00",
                        "nominal_c": 16.0,
                        "minimum_offset_k": 0.5,
                        "maximum_offset_k": 0.3,
                    },
                    {
                        "id": "high",
                        "weekdays": [1],
                        "local_time": "07:30",
                        "nominal_c": 22.0,
                        "minimum_offset_k": 0.8,
                        "maximum_offset_k": 0.4,
                    },
                ],
            }
        )
        cfg["rooms"].append({"id": "studio", "name": "Atelier", "program_id": "studio_day"})
        for key in ("north", "south"):
            cfg["circuits"].append(
                {"id": key, "room_id": "studio", "name": key, "valve_group": "studio_valve"}
            )
        saved = await self._call("save", config=cfg, revision=view["revision"])
        preview = await self._call("preview", at="2026-01-05T07:30:00+01:00")
        predicted = next(r for r in preview["rooms"] if r["id"] == "studio")
        self.assertEqual(
            [predicted[k] for k in ("target_min", "target_nominal", "target_max")], [21.2, 22, 22.4]
        )
        for seconds in (900, 900, 60):
            view = await self._call("advance", seconds=seconds)
        actual = next(r for r in view["snapshot"]["rooms"] if r["id"] == "studio")
        self.assertEqual(actual["target_nominal"], predicted["target_nominal"])
        self.assertTrue(view["snapshot"]["pump_on"])
        circuits = [c for c in view["snapshot"]["circuits"] if c["room_id"] == "studio"]
        self.assertEqual(len(circuits), 2)
        self.assertTrue(all(c["valve_command"] and c["effective_flow"] > 0 for c in circuits))
        self.assertEqual(circuits[0]["valve_opening"], circuits[1]["valve_opening"])
        await self.hass.async_block_till_done()
        registry = er.async_get(self.hass)
        sensor_id = registry.async_get_entity_id(
            "sensor", ha_demo.DOMAIN, f"{self.entry_id}_rooms_studio"
        )
        self.assertEqual(float(self.hass.states.get(sensor_id).state), 22)
        edit = saved["config"]
        edit["rooms"][-1]["name"] = "Werkstatt"
        view = await self._call("save", config=edit, revision=view["revision"])
        await self._call("save", config=cfg, revision=saved["revision"], error="conflict")
        time_before = view["snapshot"]["time"]
        original_entry = self.entry_id
        await self.admin.close()
        await self._stop()
        self.hass = await self._boot()
        self.assertEqual(self.entry_id, original_entry)
        self.admin = await self._connect(GROUP_ID_ADMIN)
        restored = await self._call("get")
        self.assertEqual(restored["config"]["rooms"][-1]["name"], "Werkstatt")
        self.assertEqual(restored["snapshot"]["time"], time_before)
        self.assertEqual(restored["revision"], view["revision"])
        self.assertFalse(restored["snapshot"]["pump_on"])
        self.assertEqual(
            er.async_get(self.hass).async_get_entity_id(
                "sensor", ha_demo.DOMAIN, f"{self.entry_id}_rooms_studio"
            ),
            sensor_id,
        )
        edit = restored["config"]
        edit["rooms"].pop()
        edit["circuits"] = [c for c in edit["circuits"] if c["room_id"] != "studio"]
        await self._call("save", config=edit, revision=restored["revision"])
        await self.hass.async_block_till_done()
        self.assertIsNone(self.hass.states.get(sensor_id))

    async def test_resident_permissions_and_invalid_drafts(self):
        resident = await self._connect(GROUP_ID_USER)
        reader = await self._connect(GROUP_ID_READ_ONLY)
        view = await self._call("get", ws=reader)
        self.assertFalse(view["can_control"])
        await self._call("advance", ws=reader, seconds=60, error="unauthorized")
        cfg = view["config"]
        cfg["rooms"][0]["name"] = "private topology edit"
        await self._call(
            "save", ws=resident, config=cfg, revision=view["revision"], error="unauthorized"
        )
        view = await self._call("get", ws=resident)
        self.assertTrue(view["can_control"])
        self.assertFalse(view["can_admin"])
        cfg = view["config"]
        cfg["rooms"][0]["program_id"] = "reduced"
        bad = deepcopy(cfg)
        bad["programs"][0]["points"].append(deepcopy(bad["programs"][0]["points"][0]))
        await self._call(
            "save", ws=resident, config=bad, revision=view["revision"], error="invalid_input"
        )
        result = await self._call("save", ws=resident, config=cfg, revision=view["revision"])
        self.assertEqual(result["config"]["rooms"][0]["program_id"], "reduced")
        await self._call("preview", ws=reader, at="2026-01-05T07:30:00", error="invalid_input")

    async def test_native_options_create_room_and_shared_circuit(self):
        manager = self.hass.config_entries.options
        first = await manager.async_init(self.entry_id)
        form = await manager.async_configure(first["flow_id"], {"next_step_id": "room"})
        self.assertEqual(form["step_id"], "room")
        done = await manager.async_configure(
            form["flow_id"], {"name": "Galerie", "program_id": "reduced", "circuit_name": "West"}
        )
        self.assertEqual(done["type"], "create_entry", done)
        view = await self._call("get")
        room = view["config"]["rooms"][-1]
        circuit = view["config"]["circuits"][-1]
        self.assertEqual(room["id"], circuit["room_id"])
        second = await manager.async_init(self.entry_id)
        form = await manager.async_configure(second["flow_id"], {"next_step_id": "circuit"})
        done = await manager.async_configure(
            form["flow_id"],
            {"name": "Ost", "room_id": room["id"], "valve_group": circuit["valve_group"]},
        )
        self.assertEqual(done["type"], "create_entry", done)
        result = await self._call("get")
        self.assertEqual(result["config"]["circuits"][-1]["valve_group"], circuit["valve_group"])

    def entity_id(self, domain: str, key: str) -> str:
        return er.async_get(self.hass).async_get_entity_id(
            domain, ha_demo.DOMAIN, f"{self.entry_id}_{key}"
        )

    async def test_device_controls_follow_room_and_program_removal(self):
        view = await self._call("get")
        config = view["config"]
        selector = self.entity_id("select", "neighbor_program")
        self.assertEqual(self.hass.states.get(selector).state, "comfort")
        await self.hass.services.async_call(
            "select",
            "select_option",
            {"entity_id": selector, "option": "comfort (main)"},
            blocking=True,
        )
        view = await self._call("get")
        self.assertEqual(view["config"]["rooms"][1]["program_id"], "comfort")
        config["rooms"] = [room for room in config["rooms"] if room["id"] != "main"]
        config["circuits"] = [
            circuit for circuit in config["circuits"] if circuit["room_id"] != "main"
        ]
        config["programs"] = [
            program for program in config["programs"] if program["id"] != "comfort"
        ]
        await self._call("save", config=config, revision=view["revision"])
        state = self.hass.states.get(selector)
        self.assertIn(state.state, state.attributes["options"])
        self.assertEqual(state.state, "comfort_neighbor")
        self.assertEqual(
            self.hass.states.get(self.entity_id("switch", "window_open")).state, "unavailable"
        )

    async def test_reset_button_preserves_activated_party_and_revision_poll(self):
        view = await self._call("get")
        config = view["config"]
        config["overrides"] = [
            {
                "id": "evening",
                "room_ids": ["main"],
                "reason": "Besuch",
                "kind": "party",
                "starts_at": "2026-01-05T07:01:00+01:00",
                "ends_at": "2026-01-05T09:00:00+01:00",
                "timezone": "Europe/Berlin",
                "priority": 2,
                "targets": {"main": {"nominal_delta_k": 1.0}},
            }
        ]
        view = await self._call("save", config=config, revision=view["revision"])
        view = await self._call("advance", seconds=60)
        self.assertEqual(view["snapshot"]["target_nominal"], 21)
        config = view["config"]
        config["programs"][0]["points"][0]["nominal_c"] = 18
        view = await self._call("save", config=config, revision=view["revision"])
        self.assertNotIn("config", await self._call("get", revision=view["revision"]))
        await self.hass.services.async_call(
            "button", "press", {"entity_id": self.entity_id("button", "reset")}, blocking=True
        )
        view = await self._call("advance", seconds=60)
        self.assertEqual(view["snapshot"]["target_nominal"], 21)

    async def test_week_uses_local_days_and_effective_segments(self):
        week = await self._call("week", room_id="main", at="2026-01-05T12:00:00+01:00")
        self.assertEqual(
            [row["date"] for row in week["days"]], [f"2026-01-{day:02d}" for day in range(5, 12)]
        )
        point = next(
            segment for segment in week["days"][0]["segments"] if "T07:00" in segment["at"]
        )
        self.assertEqual(
            (point["target_min"], point["target_nominal"], point["target_max"]), (19.5, 20, 20.3)
        )
        self.assertIn("T09:00", point["target_deadline"])
        await self._call(
            "week", room_id="removed", at="2026-01-05T12:00:00+01:00", error="invalid_input"
        )

    async def test_invalid_reset_reference_leaves_original_checkpoint_on_disk(self):
        from custom_components.thermotwin.runtime import (
            SimulationCheckpoint,
            SimulationRuntime,
        )

        file = self.directory / ".storage" / f"{ha_demo.DOMAIN}.{self.entry_id}"
        envelope = json.loads(file.read_bytes())
        for assignments in ({"main": "absent"}, {"deleted_room": "comfort"}):
            envelope["data"]["reset_programs"] = assignments
            damaged = json.dumps(envelope).encode()
            file.write_bytes(damaged)
            checkpoint = SimulationCheckpoint(self.hass, self.entry_id)
            with self.assertRaisesRegex(HomeAssistantError, "Could not read"):
                await SimulationRuntime.async_restore(self.hass, checkpoint)
            self.assertEqual(file.read_bytes(), damaged)

    async def test_observe_receives_virtual_pump_and_never_dispatches_a_service(self):
        from zoneinfo import ZoneInfo
        from scripts.observe_import import import_csv

        obs = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data.observer
        view = await self._call("observe")
        self.assertEqual(view["mode"], "OBSERVE")
        self.assertFalse(view["physical_control_enabled"])
        pump = next(b for b in view["bindings"] if b["kind"] == "pump_command")
        self.assertEqual(pump["origin"], "synthetic")
        # Only the internal simulated clock advances. No HA service actuates either the demo or the house.
        await self._call("advance", seconds=900)
        view = await self._call("observe")
        events = obs.store.events(
            view["start"], view["end"], signal_ids=[pump["signal_id"]], source="simulation"
        )
        self.assertEqual(
            [e["state"] for e in events if not e["boundary"] and e["event_role"] != "report"][-1],
            "off",
        )
        self.assertTrue(view["quality"][pump["signal_id"]]["edges"])
        # A committed first file survives an interrupted import. Replay must not actuate anything.
        data = self.directory / "fixture.csv"
        data.write_text("entity_id,state,last_changed\nsensor.fixture,20,2026-01-01T00:01:00Z\n")
        stamp = "2026-01-01T00:00:00Z"
        broken = self.directory / "incomplete.csv"
        broken.write_text("unreadable,csv\n")
        await self.hass.async_add_executor_job(
            obs.store.put_mappings,
            [
                dict(
                    source="fixture",
                    signal_id="air",
                    entity_id="sensor.fixture",
                    kind="room_temperature",
                )
            ],
        )

        def import_files(files):
            return import_csv(
                obs.store,
                "fixture",
                stamp,
                "2026-01-02T00:00:00Z",
                [(stamp, path) for path in files],
                zone=ZoneInfo("UTC"),
                origin="synthetic",
            )

        with self.assertRaises(ValueError):
            await self.hass.async_add_executor_job(import_files, [data, broken])
        broken.write_text("entity_id,state,last_changed\nsensor.fixture,24,2026-01-01T00:02:00Z\n")
        result = await self.hass.async_add_executor_job(import_files, [data, broken])
        self.assertEqual(result, {"skipped": 1, "written": 1})
        from custom_components.thermotwin.observe_quality import iter_minutes

        def replay():
            end = "2026-01-01T00:03:00Z"
            mappings, events, windows = obs.store.report_inputs(stamp, end, source="fixture")
            self.assertEqual([e["value"] for e in events], [20, 24])
            return list(iter_minutes(mappings, events, stamp, end, coverage=windows))

        minutes = await self.hass.async_add_executor_job(replay)
        self.assertEqual(len(minutes), 3)
        self.assertIsNone(minutes[-1]["signals"]["air"]["value"])
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        self.assertFalse((await self._call("observe"))["physical_control_enabled"])
        self.assertEqual(self.actuator_calls, [])

    async def test_observe_bindings_permissions_and_restart(self):
        from homeassistant.auth.const import GROUP_ID_USER

        reader = await self._connect(GROUP_ID_USER)
        for action, args in (
            ("observe", {}),
            ("observe_bind", {"binding": {}}),
            ("observe_meter", {"reading": {}}),
        ):
            await self._call(action, ws=reader, error="unauthorized", **args)
        entity = "sensor.observe_test_temperature"
        self.hass.states.async_set(entity, "18.5", {"unit_of_measurement": "°C"})
        options = {
            "entity_id": entity,
            "kind": "room_temperature",
            "room_id": "test",
            "max_age_seconds": 900,
        }
        view = await self._call("observe_bind", binding=options)
        binding = next(b for b in view["bindings"] if b["entity_id"] == entity)
        self.assertEqual(binding["source"], "ha-local")
        self.assertFalse(binding["confirmed"])
        self.hass.states.async_set(entity, "unavailable")
        self.hass.states.async_set(entity, "0", {"unit_of_measurement": "°C"})
        view = await self._call("observe")
        observer = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data.observer
        events = observer.store.events(
            view["start"], view["end"], signal_ids=[binding["signal_id"]], source=binding["source"]
        )
        self.assertEqual(
            [e["quality"] for e in events if not e["boundary"]], ["unavailable", "measured"]
        )
        self.assertEqual(events[-1]["value"], 0)
        await self._call("observe_bind", binding=options | {"enabled": False})
        self.hass.states.async_set(entity, "99")
        await self._call("observe")
        count = observer.store.inventory(source="ha-local")["signals"][0]["events"]
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        view = await self._call("observe")
        current = next(b for b in view["bindings"] if b["entity_id"] == entity)
        self.assertFalse(current["enabled"])
        observer = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data.observer
        self.assertEqual(observer.store.inventory(source="ha-local")["signals"][0]["events"], count)

    async def test_observe_journal_breaks_at_meter_replacement(self):
        base = {
            "meter_id": "Wohnung",
            "measurement_boundary": "dwelling_import",
            "display_resolution": 0.1,
        }
        for day, value, action in (
            (1, 100, "reading"),
            (2, 101.2, "reading"),
            (3, 0.3, "replacement"),
            (4, 1.3, "reading"),
        ):
            reading = base | {
                "timestamp": f"2026-01-{day:02d}T08:00:00+01:00",
                "cumulative_energy_kwh": value,
                "action": action,
            }
            if day == 3:
                disputed = await self._call(
                    "observe_meter", reading=reading | {"action": "reading"}
                )
                self.assertEqual(disputed["meters"]["intervals"][-1]["status"], "needs_review")
                future = reading | {
                    "timestamp": "2026-01-04T08:00:00+01:00",
                    "action": "reading",
                    "cumulative_energy_kwh": 1.3,
                }
                unclear = await self._call("observe_meter", reading=future)
                self.assertIsNone(unclear["meters"]["intervals"][-1]["energy_kwh"])
            view = await self._call("observe_meter", reading=reading)
        intervals = view["meters"]["intervals"]
        self.assertEqual([i["energy_kwh"] for i in intervals], [1.2, None, 1.0])
        self.assertEqual(intervals[0]["uncertainty_kwh"], 0.1)
        repeated = await self._call("observe_meter", reading=reading)
        self.assertEqual(repeated["meters"], view["meters"])

    async def test_observe_keeps_registry_identity_over_a_roundtrip_rename(self):
        view = await self._call("observe")
        original = next(row for row in view["bindings"] if row["kind"] == "pump_command")
        registry = er.async_get(self.hass)
        entity = original["entity_id"]
        temporary_id = "binary_sensor.simulation_renamed_pump"
        for before, after in ((entity, temporary_id), (temporary_id, entity)):
            registry.async_update_entity(before, new_entity_id=after)
            await self.hass.async_block_till_done()
            view = await self._call("observe")
            binding = next(
                row for row in view["bindings"] if row["signal_id"] == original["signal_id"]
            )
            self.assertEqual(binding["entity_id"], after)
        self.assertEqual([a["entity_id"] for a in binding["aliases"]], [entity, temporary_id])

    async def test_observe_conflicting_meter_anchors_require_explicit_selection(self):
        from datetime import UTC, datetime, timedelta

        # The restart applies raw retention. Keep all samples within it,
        # including the identical instant used to resolve the conflict.
        first = datetime.now(UTC).date() - timedelta(days=4)
        base = dict(meter_id="M", measurement_boundary="dwelling_import", display_resolution=0.1)

        def reading(day, value, action="reading"):
            return dict(
                base,
                timestamp=f"{first + timedelta(days=day - 1)}T00:00:00Z",
                cumulative_energy_kwh=value,
                action=action,
            )

        for day, value in ((1, 100), (2, 110), (2, 101), (3, 120)):
            view = await self._call("observe_meter", reading=reading(day, value))
        self.assertEqual([i["energy_kwh"] for i in view["meters"]["intervals"]], [None, None])
        self.assertEqual(view["meters"]["readings"][1]["conflicting_values_kwh"], [101, 110])
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        self.assertEqual((await self._call("observe"))["meters"], view["meters"])
        view = await self._call("observe_meter", reading=reading(2, 101, "confirm_reading"))
        self.assertEqual([i["energy_kwh"] for i in view["meters"]["intervals"]], [1, 19])

    async def test_observe_hourly_weather_with_reload_and_invalid_delivery(self):
        from datetime import UTC, datetime, timedelta
        from homeassistant.components.weather import WeatherEntity
        from homeassistant.components.weather.const import DATA_COMPONENT, WeatherEntityFeature
        from homeassistant.setup import async_setup_component

        target = (datetime.now(UTC) + timedelta(hours=1)).isoformat()

        class TestWeather(WeatherEntity):
            _attr_unique_id = "observe_local_forecast"
            _attr_name = "Observe Weather"
            _attr_native_temperature_unit = "°C"
            _attr_supported_features = WeatherEntityFeature.FORECAST_HOURLY
            _attr_should_poll = False

            def __init__(self, value):
                self.value = value

            async def async_forecast_hourly(self):
                return [{"datetime": target, "native_temperature": self.value}]

        self.assertTrue(await async_setup_component(self.hass, "weather", {}))
        component = self.hass.data[DATA_COMPONENT]
        weather = TestWeather(11)
        await component.async_add_entities([weather])
        await self.hass.async_block_till_done()
        entity = weather.entity_id
        view = await self._call(
            "observe_bind", binding={"entity_id": entity, "kind": "weather_forecast"}
        )
        observer = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data.observer
        binding = next(b for b in view["bindings"] if b["entity_id"] == entity)
        key = binding["signal_id"]
        await self.hass.async_block_till_done()
        await observer.async_flush()

        def latest():
            return observer.forecasts.as_of(key, datetime.now(UTC), target, source="ha-local")

        first = latest()
        self.assertEqual(first["issue_time_basis"], "receipt_only")
        self.assertEqual(first["value"], 11)
        await component.async_remove_entity(entity)
        await self.hass.async_block_till_done()
        weather = TestWeather(13)
        await component.async_add_entities([weather])
        await self.hass.async_block_till_done()
        sample = dict(
            signal_id=key,
            source="ha-local",
            received_at=datetime.now(UTC).isoformat(),
            valid_at=target,
            value=14,
            origin="observed",
            unit="°C",
        )
        observer.pending_forecasts.extend(
            [sample | {"valid_at": "2026-12-01"}, sample | {"value": float("nan")}]
        )
        view = await self._call("observe")
        self.assertEqual(view["forecasts"]["eligible_observed_points"], 2)
        self.assertEqual(view["forecasts"]["rejected_points_total"], 2)
        self.assertEqual(latest()["value"], 13)

    async def test_observe_promotes_renamed_import_candidate_once(self):
        from custom_components.thermotwin.observe_live import LiveObserver
        from custom_components.thermotwin.observe_store import ObserveStore

        existing = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data.observer
        actual = next(b for b in existing.bindings.values() if b["kind"] == "pump_command")
        independent = LiveObserver(self.hass, self.entry_id)
        independent.directory = self.directory / "fresh_observer"
        independent.directory.mkdir()
        store = ObserveStore(independent.directory / "observe.sqlite3")
        old_id = "binary_sensor.previous_demo_pump"
        old = dict(actual, entity_id=old_id, live=False)
        foreign = dict(old, source="another-installation", signal_id="another-pump")
        store.put_mappings([old, foreign])
        await independent.async_start()
        try:
            current = independent.bindings[actual["signal_id"]]
            self.assertEqual(current["entity_id"], actual["entity_id"])
            self.assertEqual(current["config_version"], 2)
            self.assertEqual([a["entity_id"] for a in current["aliases"]], [old_id])
            self.assertEqual(store.mappings(source="another-installation")[0]["config_version"], 1)
        finally:
            await independent.async_stop()

    async def _controller(self, action, payload, revision=1, **kwargs):
        return await self._call(
            "controller", api_version=1, revision=revision, action=action, payload=payload, **kwargs
        )

    async def test_m4_passive_model_forecast_archive_and_resident_cancel(self):
        resident = await self._connect(GROUP_ID_USER)
        await self._call("model", ws=resident, action="enable", error="unauthorized")
        await self._controller("commission", {"preset": "reference"}, 0)
        await self._controller("mode", {"mode": "OFF"})
        await self._call("model", action="enable")
        report = await self._call("model", action="issue")
        forecasts = report["report"]["forecasts"]
        self.assertEqual([f["horizon_seconds"] for f in forecasts], [1800, 3600, 10800, 21600, 43200, 86400])
        self.assertEqual(len(report["report"]["timeline"]), 2)
        self.assertLessEqual(forecasts[0]["data_through"], forecasts[0]["issued_at"])
        await self._call("model", action="supply", revision=1, payload={"setpoint_c": 36})
        await self.hass.async_block_till_done()
        archived = (await self._call("model", action="report"))["report"]["forecasts"]
        self.assertEqual(archived[0]["plan"]["supply_revision"], 1)
        self.assertNotEqual(archived[0]["issue_id"], forecasts[0]["issue_id"])
        await self._call("advance", seconds=900)
        await self._call("advance", seconds=900)
        await self._call("model", action="authorize", revision=2,
                         payload={"policy": {"enabled": True, "rooms": ["main"]}})
        await self._call("model", action="start", revision=3, payload={"group": "valve_main"})
        await self._call("advance", seconds=900)
        view = (await self._call("get"))["snapshot"]
        self.assertEqual(view["model_lab"]["trial"]["current"]["phase"], "cooling")
        self.assertFalse(view["pump_on"])
        stopped = await self._call("model", ws=resident, action="cancel", revision=0)
        self.assertFalse(stopped["model_lab"]["trial"]["policy"]["enabled"])
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        again = await self._call("model", action="report")
        self.assertEqual(again["report"]["forecasts"][0]["issue_id"], archived[0]["issue_id"])
        self.assertFalse(again["model_lab"]["trial"]["policy"]["enabled"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m4_cancel_preempts_blocked_advance_and_prevents_replay(self):
        import threading
        await self._controller("commission", {"preset": "flow_required"}, 0)
        await self._controller("mode", {"mode": "OFF"})
        await self._call("model", action="enable")
        await self._call("model", action="authorize", revision=1,
                         payload={"policy": {"enabled": True, "rooms": ["main"]}})
        await self._call("model", action="start", revision=2, payload={"group": "valve_main"})
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        await runtime.async_advance(600)
        self.assertTrue(runtime.data["pump_on"])
        entered, release = threading.Event(), threading.Event()
        checkpoint = runtime._checkpoint
        original_write = checkpoint._save
        def delayed(data):
            if not entered.is_set():
                entered.set()
                if not release.wait(8):
                    raise AssertionError("slow checkpoint was not released")
            original_write(data)
        marked, track = self._track_durable_trip(checkpoint)
        with patch.object(checkpoint, "_save", delayed), track:
            pending = asyncio.create_task(runtime.async_advance(60))
            try:
                self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                cancel = asyncio.create_task(runtime.async_model("cancel", {}, 0))
                await asyncio.wait_for(marked.wait(), 2)
                self.assertTrue(checkpoint._trip_path.exists())
                self.assertFalse(runtime.data["pump_on"])
                self.assertFalse(runtime.data["model_lab"]["trial"]["policy"]["enabled"])
            finally:
                release.set()
            with self.assertRaises(HomeAssistantError):
                await pending
            await cancel
        self.assertFalse(runtime.data["pump_on"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m5_learning_websocket_roles_generation_and_restart(self):
        resident = await self._connect(GROUP_ID_USER)
        reader = await self._connect(GROUP_ID_READ_ONLY)
        await self._controller("commission", {"preset": "reference"}, 0)
        await self._call("model", action="enable")
        for user in (resident, reader):
            for action in ("learning_info", "learning_enable", "learning_fit", "learning_cancel_fit", "learning_version"):
                await self._call("model", ws=user, action=action, revision=1, error="unauthorized")
        await self._call("model", action="learning_info", error="invalid_input")
        await self._call("model", action="learning_enable", revision=0, error="invalid_input")
        enabled = await self._call("model", action="learning_enable", revision=1)
        self.assertEqual(enabled["report_status"], "learning")
        revision = enabled["model_lab"]["revision"]
        await self._call("advance", seconds=60)
        initial = (await self._call("model", action="learning_info"))["report"]
        self.assertEqual(initial["origin"], "synthetic")
        self.assertIn("actuator_profile", initial)
        self.assertGreater(initial["counts"]["samples"], 0)
        self.assertIsNone(initial["storage_error"])
        self.assertIsNone(initial["status"]["candidate_id"])
        self.assertEqual(initial["status"]["active_id"], initial["status"]["base_id"])
        not_ready = await self._call("model", action="learning_fit", revision=revision)
        self.assertEqual(not_ready["report"]["status"], "insufficient_history")
        self.assertEqual(not_ready["model_lab"]["revision"], revision)
        await self._call("model", action="learning_fit", revision=revision - 1, error="invalid_input")
        await self._call("model", action="learning_fit", revision=revision,
                         payload={"usable_days": 30}, error="invalid_input")
        await self._call("model", action="learning_promote", revision=revision,
                         payload={"candidate_id": "unregistered", "passed": True}, error="invalid_input")
        await self._call("model", action="learning_promote", revision=revision,
                         payload={"candidate_id": "unregistered"}, error="invalid_input")

        cfg = (await self._call("get"))["config"]
        settings = {"room_use": {"main": "Büro"}, "sensor_offsets_k": {"main": .35},
                    "fixed_factors": {"loss": .9}}
        await self._call("model", action="learning_settings", revision=revision - 1,
                         payload={"settings": settings}, error="invalid_input")
        await self._call("model", action="learning_settings", revision=revision,
                         payload={"settings": {"sensor_offsets_k": {"unknown_room": .35}}}, error="invalid_input")
        updated = await self._call("model", action="learning_settings", revision=revision,
                                   payload={"settings": settings})
        self.assertEqual(updated["config"], cfg)
        self.assertEqual(updated["model_lab"]["revision"], revision + 1)
        await self._call("advance", seconds=60)
        current = (await self._call("model", action="learning_info"))["report"]
        self.assertEqual(current["settings"], settings)
        self.assertNotEqual(current["generation"], initial["generation"])
        self.assertNotEqual(current["status"]["base_id"], initial["status"]["base_id"])
        self.assertIn("generation_changed", [entry["event"] for entry in current["decisions"]])
        self.assertGreater(current["counts"]["first"], initial["counts"]["first"])
        self.assertIsNone(current["last_evaluation"])

        before_timezone = await self._call("get")
        timezone_config = before_timezone["config"] | {"timezone": "UTC"}
        saved = await self._call("save", config=timezone_config, revision=before_timezone["revision"])
        self.assertEqual(saved["config"], timezone_config)
        # HA forks its simulation from the new checkpoint for the next mutation.
        await self._call("advance", seconds=60)
        rebased = (await self._call("model", action="learning_info"))["report"]
        self.assertEqual(rebased["profile"]["timezone"], "UTC")
        self.assertNotEqual(rebased["generation"], current["generation"])

        previous_hass, previous_entry_id = self.hass, self.entry_id
        prior_runtime = previous_hass.config_entries.async_get_entry(previous_entry_id).runtime_data
        prior_publication = prior_runtime.data["publication"]["runtime_id"]
        await self._stop()
        self.assertFalse(previous_hass.is_running)
        self.hass = await self._boot()
        self.assertIsNot(self.hass, previous_hass)
        self.assertEqual(self.entry_id, previous_entry_id)
        self.admin = await self._connect(GROUP_ID_ADMIN)
        response = await self._call("model", action="learning_info")
        self.assertNotEqual(response["publication"]["runtime_id"], prior_publication)
        restored = response["report"]
        for field in ("settings", "generation", "profile", "status", "decisions", "counts"):
            self.assertEqual(restored[field], rebased[field], field)
        self.assertEqual((await self._call("get"))["config"], timezone_config)
        self.assertEqual(self.actuator_calls, [])

    async def test_m5_checkpoint_replays_unacknowledged_outbox_across_generations(self):
        import asyncio
        import sqlite3
        from threading import Event

        from custom_components.thermotwin.learning_history import LearningJournal, decode_outbox

        await self._controller("commission", {"preset": "reference"}, 0)
        await self._call("model", action="enable")
        await self._call("model", action="learning_enable", revision=1)
        await self.hass.async_block_till_done()
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        service = runtime._learning_service
        old_generation = service.state()[2].generation
        initial = await self.hass.async_add_executor_job(service.journal.stats, old_generation, service.state()[0]._now)
        attempted = Event()

        def unavailable(_journal, _entries):
            attempted.set()
            raise sqlite3.OperationalError("test journal unavailable")

        with patch.object(LearningJournal, "append_rows", unavailable):
            await self._call("advance", seconds=900)
            before = (await self._call("model", action="learning_info"))["report"]
            self.assertTrue(attempted.is_set())
            self.assertEqual(before["storage_error"], "test journal unavailable")
            self.assertGreater(before["pending_history_rows"], 0)
            self.assertEqual((await self._call("model", action="learning_fit", revision=2))
                             ["report"]["status"], "storage_unavailable")
            await self._call("model", action="learning_settings", revision=2,
                             payload={"settings": {"room_use": {"main": "Büro"}}})
            await self._call("advance", seconds=60)
            after = (await self._call("model", action="learning_info"))["report"]
            new_generation = after["generation"]
            self.assertNotEqual(new_generation, old_generation)
            self.assertGreater(after["pending_history_rows"], before["pending_history_rows"])
            self.assertEqual(after["dropped_history_rows"], 0)
            # The priority marker also persists pending batches without waiting
            # for SQLite to recover before switching the virtual pump off.
            trip = await self._controller("instruments", {"signals": {"interlock": True}}, revision=0)
            self.assertFalse(trip["snapshot"]["pump_on"])
            self.assertEqual(trip["snapshot"]["local_control"]["state"], "FAULT")
            saved = await runtime._checkpoint.async_load()
            await self._stop()
            # Reopen the last durable checkpoint from before the simulated
            # interruption, without any checkpoint written by graceful stop.
            await asyncio.to_thread(runtime._checkpoint._save, saved)

        rows = saved["learning_outbox"]["rows"]
        counts = {generation: sum(row["generation"] == generation for row in rows)
                  for generation in (old_generation, new_generation)}
        self.assertTrue(all(counts.values()), counts)
        counts[old_generation] += initial["samples"]
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        recovered = (await self._call("model", action="learning_info"))["report"]
        self.assertIsNone(recovered["storage_error"])
        self.assertEqual(recovered["pending_history_rows"], 0)
        service = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data._learning_service
        self.assertEqual(service.journal.path.stat().st_mode & 0o777, 0o600)
        replay, _ = decode_outbox(saved["learning_outbox"])
        await asyncio.gather(*(
            self.hass.async_add_executor_job(service.journal.append_rows, replay.items()) for _ in range(2)
        ))
        sim = service.state()[0]
        for generation, count in counts.items():
            stats = await self.hass.async_add_executor_job(service.journal.stats, generation, sim._now)
            self.assertEqual(stats["samples"], count, generation)
        self.assertEqual(self.actuator_calls, [])

    async def test_m5_worker_does_not_block_m3_trip_or_admin_cancellation(self):
        import asyncio
        import threading
        from datetime import timedelta

        from custom_components.thermotwin.learning_data import LearningSample
        from custom_components.thermotwin.model_observer import ModelObservation
        from custom_components.thermotwin.thermal_model import ThermalControls, ThermalDisturbances

        operator = await self._connect(GROUP_ID_ADMIN)
        await self._controller("commission", {"preset": "reference"}, 0)
        await self._call("model", action="enable")
        await self._call("model", action="learning_enable", revision=1)
        view = (await self._call("advance", seconds=900))["snapshot"]
        self.assertTrue(view["pump_on"])
        await self.hass.async_block_till_done()

        # Seed the private journal to exercise the real fit/manifest path without
        # simulating 26 days of per-second actuator transitions in a WebSocket test.
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        service = runtime._learning_service
        sim, _, learning = service.state()
        hour = timedelta(hours=1)
        through = sim._now.replace(minute=0, second=0, microsecond=0) - hour
        first = through - 26 * 24 * hour
        samples = tuple(
            LearningSample(ModelObservation(first + offset * hour, air_c={zone: 20 for zone in learning.profile.critical_zones}),
                           ThermalControls(False, {}), ThermalDisturbances(outdoor_c=10, supply_c=33),
                           source_status="synthetic")
            for offset in range(26 * 24 + 1)
        )
        await self.hass.async_add_executor_job(service.journal.append, learning.generation, samples)

        loop = asyncio.get_running_loop()
        entered, returned = asyncio.Event(), asyncio.Event()
        release = threading.Event()
        cancellation = []

        def held_fit(_learning, _active, manifest, cancel, full):
            loop.call_soon_threadsafe(entered.set)
            if not release.wait(8):
                raise AssertionError("M5 worker was not released")
            self.assertTrue(full)
            cancellation.append(cancel.is_set())
            self.assertGreater(len(manifest.end.samples), 0)
            loop.call_soon_threadsafe(returned.set)
            return {}, []

        self.i += 1
        request_id = self.i
        async def hold_compute(*args):
            return await service._worker(held_fit, *args)

        with patch.object(service, "_evaluate", hold_compute):
            await self.admin.send_json({
                "id": request_id, "type": "thermotwin/model", "action": "learning_full",
                "revision": view["model_lab"]["revision"],
            })
            try:
                await asyncio.wait_for(entered.wait(), 4)
                during = (await self._call("model", ws=operator, action="learning_info"))["report"]
                self.assertTrue(during["job_running"])
                self.assertEqual(during["status"]["active_id"], during["status"]["base_id"])
                async with asyncio.timeout(3):
                    tripped = (await self._controller(
                        "instruments", {"signals": {"interlock": True}}, revision=0, ws=operator
                    ))["snapshot"]
                    self.assertFalse(tripped["pump_on"])
                    self.assertEqual(tripped["local_control"]["state"], "FAULT")
                    self.assertTrue(service.cancel.is_set())
                    cancelled = await self._call("model", ws=operator, action="learning_cancel_fit")
                self.assertFalse(returned.is_set())
                self.assertEqual(cancelled["report"]["status"], "cancelling")
            finally:
                release.set()
            reply = await self.admin.receive_json(timeout=5)

        self.assertEqual(reply["id"], request_id)
        self.assertFalse(reply["success"])
        self.assertEqual(reply["error"]["code"], "invalid_input")
        self.assertEqual(reply["error"]["message"], "learning_job_cancelled")
        self.assertEqual(cancellation, [True])
        settled = (await self._call("model", action="learning_info"))["report"]
        self.assertFalse(settled["job_running"])
        self.assertIsNone(settled["status"]["candidate_id"])
        self.assertIsNone(settled["last_evaluation"])
        self.assertEqual(settled["status"]["active_id"], during["status"]["active_id"])
        self.assertEqual([entry["event"] for entry in settled["decisions"]][-2:],
                         ["fit_reserved", "fit_discarded"])
        self.assertFalse((await self._call("get"))["snapshot"]["pump_on"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_virtual_commission_control_and_restart(self):
        reader = await self._connect(GROUP_ID_USER)
        await self._controller(
            "commission", {"preset": "reference"}, 0, ws=reader, error="unauthorized"
        )
        first = await self._controller("commission", {"preset": "reference"}, 0)
        control = first["snapshot"]["local_control"]
        self.assertTrue(control["qualification"]["all_passed"])
        self.assertEqual(control["state"], "FALLBACK")
        self.assertTrue(control["virtual_only"])
        await self._controller(
            "configure", {"settings": {"environment": {"grace_s": 12}}}, 0, error="conflict"
        )
        # A local user can advance the virtual clock. Only the authenticated admin can submit a plan.
        await self._call("advance", seconds=900)
        active = await self._call("get")
        self.assertTrue(active["snapshot"]["pump_on"])
        self.assertGreater(active["snapshot"]["total_effective_flow"], 0)
        control = active["snapshot"]["local_control"]
        plan = dict(
            plan_id="scheduled",
            generation=control["generation"],
            instance_id=self.entry_id,
            config_version=control["config_version"],
            issued_at=900,
            valid_until=1500,
            starts_at=1800,
            groups=["valve_main"],
            duty=40,
            revision=1,
        )
        await self._controller(
            "plan", {"plan": dict(plan, instance_id="other-installation")}, error="invalid_input"
        )
        accepted = await self._controller("plan", {"plan": plan})
        self.assertEqual(accepted["snapshot"]["local_control"]["plan"]["plan_id"], "scheduled")
        await self._controller("instruments", {"signals": {"interlock": True}}, 0)
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        view = (await self._call("get"))["snapshot"]
        self.assertEqual(view["local_control"]["state"], "FAULT")
        self.assertFalse(view["pump_on"])
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        await runtime.async_reset()
        self.assertEqual(runtime.data["local_control"]["state"], "FAULT")
        await self._controller("reset_fault", {}, error="invalid_input")
        await self._controller("instruments", {"signals": {"interlock": False}})
        cleared = await self._controller("reset_fault", {})
        self.assertNotEqual(cleared["snapshot"]["local_control"]["state"], "FAULT")
        self.assertIsNone(cleared["snapshot"]["local_control"]["plan"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_priority_stop_during_blocked_checkpoint(self):
        import threading

        await self._controller("commission", {"preset": "reference"}, 0)
        await self._call("advance", seconds=900)
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        self.assertTrue(runtime.data["pump_on"])
        checkpoint = runtime._checkpoint
        entered = threading.Event()
        release = threading.Event()
        original_write = checkpoint._save

        def delayed(data):
            if not entered.is_set():
                entered.set()
                if not release.wait(8):
                    raise AssertionError("slow checkpoint was not released")
            original_write(data)

        marked, track = self._track_durable_trip(checkpoint)
        with patch.object(checkpoint, "_save", delayed), track:
            old = asyncio.create_task(runtime.async_advance(1))
            try:
                self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                started = time.monotonic()
                trip = asyncio.create_task(
                    runtime.async_controller(
                        "instruments", {"signals": {"supply_c": 60}}, 0, self.entry_id
                    )
                )
                await asyncio.wait_for(marked.wait(), 2)
                self.assertLess(time.monotonic() - started, 2)
                self.assertTrue(checkpoint._trip_path.exists())
                self.assertFalse(runtime.data["pump_on"])
                self.assertEqual(runtime.data["local_control"]["state"], "FAULT")
                marker = await checkpoint.async_load()
                self.assertEqual(marker["simulation"]["local_control"]["signals"]["supply_c"], 60)
            finally:
                release.set()
            with self.assertRaises(HomeAssistantError):
                await old
            await trip
        self.assertFalse(runtime.data["pump_on"])
        self.assertEqual(runtime.data["local_control"]["now"], 900)
        self.assertFalse(checkpoint._trip_path.exists())
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_independent_backup_sensor_trip_through_ha(self):
        await self._controller("commission", {"preset": "flow_required"}, 0)
        settings = {"backup_supply_qualified": True, "backup_supply_independent": True}
        view = await self._controller("configure", {"settings": {"safety": settings}})
        control = view["snapshot"]["local_control"]
        revision = control["revision"]
        self.assertTrue(control["safety"]["backup_supply_qualified"])
        await self._controller(
            "instruments", {"signals": {"backup_supply_c": 32, "backup_supply_online": True,
                                       "supply_online": False}}, revision
        )
        await self._call("advance", seconds=900)
        view = (await self._call("get"))["snapshot"]
        self.assertTrue(view["pump_on"])
        self.assertEqual(view["local_control"]["critical_channels"]["supply"]["source"], "backup")

        # A safety event from the independent channel must bypass an obsolete editor revision.
        view = await self._controller("instruments", {"signals": {"backup_supply_c": 60}}, 0)
        self.assertFalse(view["snapshot"]["pump_on"])
        self.assertEqual(view["snapshot"]["local_control"]["state"], "FAULT")
        self.assertIn("backup_supply_overtemperature", view["snapshot"]["local_control"]["cause_ids"])
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        view = (await self._call("get"))["snapshot"]
        self.assertEqual(view["local_control"]["state"], "FAULT")
        self.assertTrue(view["local_control"]["safety"]["backup_supply_independent"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_unload_waits_for_confirmed_stop(self):
        await self._controller("commission", {"preset": "flow_required"}, 0)
        await self._call("advance", seconds=900)
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        runtime = entry.runtime_data
        self.assertTrue(runtime.data["pump_on"])
        await self._controller(
            "transport", {"endpoint": "pump", "options": {"drop_electrical": True}}
        )
        self.assertFalse(await self.hass.config_entries.async_unload(self.entry_id))
        self.assertEqual(self.hass.data["thermotwin"].entry_id, self.entry_id)
        self.assertFalse(runtime.data["local_control"]["pump"]["off_confirmed"])
        self.assertTrue(any(v["valve_command"] for v in runtime.data["rooms"]))
        await self._controller(
            "transport", {"endpoint": "pump", "options": {"drop_electrical": False}}
        )
        # Supply independent stop feedback and run the virtual transport through its retry.
        await self._controller("external_change", {"endpoint": "pump", "electrical_state": 0})
        self.assertTrue(await runtime.async_quiesce())
        self.assertTrue(runtime.data["local_control"]["pump"]["off_confirmed"])
        # Core marks a failed unload as non-recoverable for the life of this HA process.
        # The repaired, confirmed stop survives a normal application restart.
        await self._stop()
        self.hass = await self._boot()
        self.admin = await self._connect(GROUP_ID_ADMIN)
        self.assertFalse((await self._call("get"))["snapshot"]["pump_on"])
        self.assertTrue(await self.hass.config_entries.async_unload(self.entry_id))
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_windows_reach_effective_targets_and_observe(self):
        await self._controller("commission", {"preset": "reference"}, 0)
        view = await self._controller("configure", {"settings": {"environment": {"grace_s": 60}}})
        rev = view["snapshot"]["local_control"]["revision"]
        before = next(r for r in view["snapshot"]["rooms"] if r["id"] == "main")["target_nominal"]
        for contact in ("left", "right"):
            await self._controller(
                "window", {"room": "main", "contact": contact, "open": True}, rev
            )
        await self._call("advance", seconds=60)
        await self._call("advance", seconds=1)
        view = (await self._call("get"))["snapshot"]
        main = next(r for r in view["rooms"] if r["id"] == "main")
        self.assertEqual(main["window_mode"], "long")
        self.assertEqual(main["target_nominal"], before - 2)
        obs = await self._call("observe")
        self.assertEqual(obs["mode"], "OBSERVE")
        self.assertTrue(any(row["origin"] == "synthetic" for row in obs["bindings"]))
        self.assertEqual(self.actuator_calls, [])

    async def test_m3_overlapping_safety_events_persist_during_trip_marker_cleanup(self):
        await self._controller("commission", {"preset": "reference"}, 0)
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        checkpoint = runtime._checkpoint
        clearing, release = asyncio.Event(), asyncio.Event()
        clear = checkpoint.async_clear_trip

        async def late_clear():
            if not clearing.is_set():
                clearing.set()
                await release.wait()
            await clear()

        def trip(signals):
            return asyncio.create_task(
                runtime.async_controller("instruments", {"signals": signals}, 0, self.entry_id)
            )

        with patch.object(checkpoint, "async_clear_trip", late_clear):
            first = trip({"interlock": True})
            published = asyncio.Event()

            @callback
            def on_publication():
                if "surface_overtemperature" in runtime.data["local_control"]["cause_ids"]:
                    published.set()

            detach = runtime.async_add_listener(on_publication)
            try:
                await asyncio.wait_for(clearing.wait(), 2)
                second = trip({"surface_c": 55})
                await asyncio.wait_for(published.wait(), 2)
            finally:
                detach()
                release.set()
            await asyncio.gather(first, second)
        loaded = await checkpoint.async_load()
        self.assertEqual(
            set(loaded["simulation"]["local_control"]["causes"]),
            {"hardware_interlock", "surface_overtemperature"},
        )

    async def test_m3_timed_out_plan_never_replaces_operating_checkpoint(self):
        from custom_components.thermotwin import runtime as runtime_module

        await self._controller(
            "commission",
            {"preset": "reference", "legacy_controller_active": True},
            0,
            error="invalid_input",
        )
        first = await self._controller("commission", {"preset": "reference"}, 0)
        control = first["snapshot"]["local_control"]
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        checkpoint = runtime._checkpoint
        write = checkpoint._write_file
        before = checkpoint._path.read_bytes()
        clock = SimpleNamespace(monotonic=lambda: 0.0)
        staged = checkpoint._path.with_name(checkpoint._path.name + ".plan-pending")

        def expire_after_stage(path, data, **kwargs):
            write(path, data, **kwargs)
            if path == staged:
                clock.monotonic = lambda: runtime_module.PLAN_TIMEOUT_S

        plan = dict(
            plan_id="queued",
            generation=control["generation"],
            instance_id=self.entry_id,
            config_version=control["config_version"],
            issued_at=0,
            valid_until=300,
            starts_at=1,
            groups=["valve_main"],
            duty=40,
        )
        with (
            patch.object(runtime_module, "time", clock),
            patch.object(checkpoint, "_write_file", expire_after_stage),
        ):
            await self._controller("plan", {"plan": plan}, error="save_failed")
        self.assertIsNone(runtime.data["local_control"]["plan"])
        self.assertEqual(checkpoint._path.read_bytes(), before)
        self.assertFalse(staged.exists())
        persisted = await checkpoint.async_load()
        self.assertIsNone(persisted["simulation"]["local_control"]["sequence"]["plan"])
        self.assertEqual(self.actuator_calls, [])

    async def test_m4_model_publication_rejects_forecast_after_clock_advance(self):
        await self._check_m4_model_publication("clock")

    async def test_m4_model_publication_rejects_forecast_after_supply_change(self):
        await self._check_m4_model_publication("supply")

    async def test_m4_model_publication_rejects_forecast_after_site_change(self):
        await self._check_m4_model_publication("site")

    async def test_m4_model_publication_rejects_forecast_after_plan_change(self):
        await self._check_m4_model_publication("plan")

    async def _check_m4_model_publication(self, case: str) -> None:
        import asyncio
        import threading
        from datetime import datetime

        from custom_components.thermotwin import model_reports

        change_client = await self._connect(GROUP_ID_ADMIN)
        await self._controller("commission", {"preset": "reference"}, 0, ws=change_client)
        await self._call("model", ws=change_client, action="enable")
        original = model_reports.model_report
        initial = await self._call("get", ws=change_client)
        delta = await self._call("get", ws=change_client, revision=initial["revision"],
                                 runtime_id=initial["snapshot"]["publication"]["runtime_id"])
        self.assertNotIn("config", delta)
        restarted = await self._call("get", ws=change_client, revision=initial["revision"], runtime_id="prior-runtime")
        self.assertEqual(restarted["config"], initial["config"])

        request_id = 900
        earlier = (await self._call("get", ws=change_client))["snapshot"]
        entered, release = threading.Event(), threading.Event()

        def delayed(sim, observer, action, payload):
            if action == "issue" and not entered.is_set():
                entered.set()
                if not release.wait(10):
                    raise AssertionError("forecast executor was not released")
            return original(sim, observer, action, payload)

        with patch.object(model_reports, "model_report", delayed):
            await self.admin.send_json({
                "id": request_id, "type": "thermotwin/model", "action": "issue",
            })
            try:
                self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                revision = earlier["model_lab"]["revision"]
                if case == "clock":
                    await self._call("advance", ws=change_client, seconds=60)
                elif case == "supply":
                    await self._call("model", ws=change_client, action="supply", revision=revision,
                                     payload={"setpoint_c": 36})
                elif case == "site":
                    await self._call("model", ws=change_client, action="site", revision=revision,
                                     payload={"profile": {"schema_version": 1, "rooms": {
                                         "main": {"volume_m3": 45},
                                     }}})
                else:
                    control = earlier["local_control"]
                    now = control["now"]
                    plan = {
                        "plan_id": "replacement-during-forecast", "generation": control["generation"],
                        "instance_id": self.entry_id, "config_version": control["config_version"],
                        "issued_at": now, "valid_until": now + 300, "starts_at": now + 1,
                        "groups": ["valve_main"], "duty": 40,
                    }
                    await self._controller("plan", {"plan": plan}, control["revision"], ws=change_client)
                newer = (await self._call("get", ws=change_client))["snapshot"]
                self.assertGreater(newer["publication"]["sequence"], earlier["publication"]["sequence"])
                self.assertEqual(newer["publication"]["runtime_id"], earlier["publication"]["runtime_id"])
                if case == "plan":
                    self.assertEqual(newer["local_control"]["plan"]["plan_id"], plan["plan_id"])
                    # Queue a second client's forecast while the first executor is still blocked.
                    self.i += 1
                    await change_client.send_json({
                        "id": self.i, "type": "thermotwin/model", "action": "issue",
                    })
            finally:
                release.set()

            response = await self.admin.receive_json(timeout=30)
            self.assertTrue(response["success"], response)
            self.assertEqual(response["id"], request_id)
            obsolete = response["result"]
            self.assertEqual(obsolete["publication"], newer["publication"])
            self.assertEqual(obsolete["snapshot"], newer)
            self.assertEqual(obsolete["model_lab"], newer["model_lab"])
            self.assertEqual(obsolete["report_status"], "superseded")
            self.assertIsNone(obsolete["report"])
            if case == "plan":
                response = await change_client.receive_json(timeout=30)
                self.assertTrue(response["success"], response)
                self.assertEqual(response["id"], self.i)
                fresh = response["result"]
                self.assertEqual(fresh["report_status"], "current")
                self.assertEqual(fresh["publication"], newer["publication"])
                for forecast in fresh["report"]["forecasts"]:
                    self.assertEqual(forecast["model_version"], newer["model_lab"]["model_version"])
                    self.assertEqual(forecast["plan"]["supply_revision"], newer["model_lab"]["supply_revision"])
                    self.assertEqual(forecast["plan"]["active_plan_id"], plan["plan_id"])
                    self.assertEqual(datetime.fromisoformat(forecast["issued_at"]),
                                     datetime.fromisoformat(newer["time"]))
        await self.hass.async_block_till_done()

        if case == "plan":
            await self._call("advance", ws=change_client, seconds=60)
            historical = await self._call("model", ws=change_client, action="report")
            self.assertEqual(historical["report_status"], "archived")
            self.assertLess(datetime.fromisoformat(historical["report"]["forecasts"][0]["issued_at"]),
                            datetime.fromisoformat(historical["snapshot"]["time"]))
        self.assertEqual(self.actuator_calls, [])

    async def test_m6_rest_protocol_services_and_persistent_observations(self):
        import asyncio
        from datetime import timedelta
        from uuid import uuid4

        user = await self.hass.auth.async_create_user("planner-tests", group_ids=[GROUP_ID_ADMIN])
        refresh = await self.hass.auth.async_create_refresh_token(user, client_id=self.url)
        headers = {"Authorization": "Bearer " + self.hass.auth.async_create_access_token(refresh)}
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data

        async def api(method, path, *, envelope=None, auth=headers, **fields):
            data = {"api_version": 1, "installation_id": self.entry_id, "config_version": runtime.revision,
                    "request_id": uuid4().hex, **(envelope or {}), **fields}
            kwargs = {"params": data} if method == "GET" else {"json": data}
            async with self.client.request(method, self.url + "/v1/" + path, headers=auth, **kwargs) as result:
                body = await result.json() if result.content_type == "application/json" else {}
                return result.status, body

        self.assertEqual((await api("GET", "health", auth={}))[0], 401)
        guest = await self.hass.auth.async_create_user("guest-planning", group_ids=[GROUP_ID_READ_ONLY])
        guest_token = await self.hass.auth.async_create_refresh_token(guest, client_id=self.url)
        guest_headers = {"Authorization": "Bearer " + self.hass.auth.async_create_access_token(guest_token)}
        self.assertEqual((await api("POST", "plan", auth=guest_headers))[0], 403)
        code, health = await api("GET", "health")
        self.assertEqual(code, 200, health)
        self.assertEqual(health["result"]["scope"], "virtual")
        self.assertNotIn("rooms", health["result"])
        for method, path, fields in [
            ("GET", "health", {"api_version": 2}), ("POST", "plan", {"actuator_steps": [{"service": "switch.turn_on"}]}),
            ("GET", "health", {"installation_id": "other"}), ("POST", "plan", {"config_version": -1}),
        ]:
            code, response = await api(method, path, **fields)
            self.assertGreaterEqual(code, 400, response)
            self.assertEqual(set(response["error"]), {"code", "message", "retryable", "affected_ids"})

        previous = runtime.revision
        a, b = runtime.configuration(), runtime.configuration()
        a["rooms"][0]["name"], b["rooms"][0]["name"] = "West", "Ost"
        outcomes = await asyncio.gather(*(api("PUT", "config", config=cfg, config_version=previous) for cfg in (a, b)))
        self.assertEqual(sorted(code for code, _ in outcomes), [200, 409])

        stamp = runtime._simulation._now
        event = {"event_id": "co2-demo", "at": stamp.isoformat(), "room": "main",
                 "kind": "co2", "unit": "ppm", "value": 1620, "origin": "synthetic"}
        code, accepted = await api("POST", "observations", events=[event])
        self.assertEqual((code, accepted["result"]["accepted_ids"]), (200, ["co2-demo"]))
        code, duplicate = await api("POST", "observations", events=[event])
        self.assertEqual((code, duplicate["result"]["duplicates"]), (200, 1))
        code, conflict = await api("POST", "observations", events=[dict(event, value=2000)])
        self.assertEqual((code, conflict["error"]["code"]), (409, "event_id_conflict"))
        for bad in [dict(event, event_id="f", at=stamp.replace(tzinfo=None).isoformat()),
                    dict(event, event_id="f", at=(stamp + timedelta(seconds=1)).isoformat()),
                    dict(event, event_id="f", unit="K"), dict(event, event_id="f", value=float("nan"))]:
            self.assertEqual((await api("POST", "observations", events=[bad]))[0], 400)
        self.assertEqual((await self._call("planning", action="status"))["assistance"]["air"]["main"]["channels"]["co2"]["value"], 1620)
        await runtime.planning.change("settings", {"assistance": {"air": {"notification_channel": "persistent_notification"}}},
                                      runtime.revision, settings_revision=0)
        code, result = await api("POST", "observations", events=[dict(event, event_id="urgent", value=3000)])
        self.assertEqual(code, 200, result)
        from homeassistant.components.persistent_notification.helpers import _async_get_or_create_notifications
        notices = _async_get_or_create_notifications(self.hass)
        self.assertTrue(any(str(key).startswith("thermotwin_") for key in notices))
        self.assertFalse(runtime.rows["rooms"]["main"]["window_open"])
        self.assertTrue(await self.hass.config_entries.async_reload(self.entry_id))
        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        self.assertEqual((await api("POST", "observations", events=[event]))[1]["result"]["duplicates"], 1)

        async def native(name, **args):
            await self.hass.services.async_call("thermotwin", name, {"installation_id": self.entry_id, **args}, blocking=True)

        change = {"id": "m6-party", "room_ids": ["main"], "starts_at": stamp.isoformat(),
                  "ends_at": (stamp + timedelta(hours=1)).isoformat(), "timezone": "UTC", "priority": 20,
                  "reason": "Besuch", "targets": {"main": {"nominal_delta_k": 1, "minimum_offset_k": .5, "maximum_offset_k": .3}}, "kind": "party"}
        invalid = dict(change)
        del invalid["ends_at"]
        with self.assertRaises(HomeAssistantError):
            await native("create_override", override=invalid, revision=runtime.revision)
        with self.assertRaises(HomeAssistantError):
            await native("create_override", override=dict(change, targets={"main": {"nominal_delta_k": 1}}), revision=runtime.revision)
        await native("create_override", override=change, revision=runtime.revision)
        self.assertEqual(runtime.rows["rooms"]["main"]["active_override_id"], change["id"])
        await native("cancel_override", override_id=change["id"], revision=runtime.revision)
        await runtime.async_controller("commission", {"preset": "reference"}, 0, self.entry_id)
        await native("set_operating_mode", mode="OFF", revision=runtime.data["local_control"]["revision"])
        await runtime.async_model("enable", {}, 0)
        await native("set_manual_supply", setpoint_c=32, revision=runtime._simulation._model_lab.revision)
        self.assertEqual(runtime._simulation._model_lab.supply_setpoint_c, 32)
        await runtime.async_model("learning_enable", {}, runtime._simulation._model_lab.revision)
        await native("request_training", request_id="native-fit")
        await runtime.planning.training
        code, job = await api("POST", "training/jobs", mode="full", request_id="fit-demo")
        self.assertEqual(code, 200, job)
        job_id = job["result"]["job_id"]
        await runtime.planning.training
        self.assertNotEqual((await api("GET", "training/jobs/" + job_id))[1]["result"]["status"], "running")
        self.assertEqual((await api("POST", "training/jobs", mode="full", request_id="fit-demo"))[1]["result"]["job_id"], job_id)
        for action in ("promote", "rollback"):
            self.assertEqual((await api("POST", "models/unknown/" + action, model_revision=runtime._simulation._model_lab.revision))[0], 409)
        self.assertFalse(runtime.data["pump_on"])
        self.assertEqual(self.actuator_calls, [])
        self.assertIn("manual_supply_c", [row["action"] for row in (await runtime.planning.status())["audit"]])

    async def test_m6_regular_replanning_and_safety_during_a_slow_plan(self):
        import asyncio
        from threading import Event
        from time import monotonic

        runtime = self.hass.config_entries.async_get_entry(self.entry_id).runtime_data
        await runtime.planning.change("settings", {"enabled": True}, runtime.revision, settings_revision=0)
        await self.hass.async_block_till_done()
        initial = len(runtime.planning.triggers)
        await runtime.async_advance(900)
        await self.hass.async_block_till_done()
        self.assertEqual([row["at_s"] for row in runtime.planning.triggers[initial:]], [300, 600, 900])
        await runtime.async_set_window(True)
        await self.hass.async_block_till_done()
        self.assertEqual(runtime.planning.last["trigger"], "inputs_changed")
        await runtime.planning.change("settings", {"enabled": False}, runtime.revision, settings_revision=1)
        await runtime.async_controller("commission", {"preset": "reference"}, 0, self.entry_id)
        await runtime.async_model("enable", {}, 0)
        await runtime.async_set_window(False)
        ready, done = Event(), Event()
        original = runtime.planning._solve
        async def delayed(*args, **kwargs):
            ready.set()
            await self.hass.async_add_executor_job(done.wait, 8)
            return await original(*args, **kwargs)
        with patch.object(runtime.planning, "_solve", delayed):
            preview = asyncio.create_task(runtime.planning.preview())
            try:
                self.assertTrue(await self.hass.async_add_executor_job(ready.wait, 4))
                started = monotonic()
                await runtime.async_controller("instruments", {"signals": {"interlock": True}},
                                               runtime.data["local_control"]["revision"], self.entry_id)
                self.assertLess(monotonic() - started, 2)
                self.assertFalse(runtime.data["pump_on"])
            finally:
                done.set()
            with self.assertRaisesRegex(ValueError, "superseded"):
                await preview
        self.assertEqual(self.actuator_calls, [])
