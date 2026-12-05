"""Use the genuinely promoted M5 virtual reference at the regular HA plan boundary."""

import asyncio
from datetime import datetime
from threading import Event
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from homeassistant.core import HomeAssistant
from custom_components.thermotwin import learning_reference as reference
from custom_components.thermotwin.runtime import SimulationCheckpoint, SimulationRuntime
from scripts import ha_demo


def approved_plant():
    # Capture the actual publication after fitting, holdout and independent shadow days.
    # End the existing reference run here, before its deliberate subsequent drift fault.
    class Captured(Exception):
        pass
    captured = []
    serving = reference._serving
    def capture(sim):
        registry = sim._model_lab.learning.registry
        if registry.active_id != registry.base_id:
            captured.append(sim.fork())
            raise Captured
        return serving(sim)
    with patch.object(reference, "_serving", capture):
        try:
            reference.run_reference()
        except Captured:
            pass
    sim, = captured
    config = sim.configuration()
    for program in config["programs"]:
        program["points"] = [{"id": "comfort", "local_time": "00:00", "weekdays": list(range(1, 8)),
                              "nominal_c": 29, "minimum_offset_k": .5, "maximum_offset_k": 6}]
    sim.configure(config)
    sim.control_action("mode", {"mode": "CONTROL"}, installation=reference.SOURCE)
    sim.step(61)
    return sim


class QualifiedPlanTest(unittest.IsolatedAsyncioTestCase):
    async def test_real_model_release_acceptance_lease_and_loss_of_planning_service(self):
        with TemporaryDirectory() as directory:
            hass = HomeAssistant(directory)
            await ha_demo.setup_core(hass, ha_demo.prepare(Path(directory), serve=False), serve=False)
            try:
                plant = await hass.async_add_executor_job(approved_plant)
                cp = SimulationCheckpoint(hass, reference.SOURCE)
                runtime = SimulationRuntime(hass, cp, plant, False, 0, {})
                approved_id = plant._model_lab.learning.registry.active_id
                initial = await runtime.planning.preview()
                self.assertTrue(initial["dispatchable"], (initial["reason"], initial["model_qualified"], plant.snapshot()["local_control"]["reason_code"]))
                await runtime.async_advance(1)
                with self.assertRaisesRegex(ValueError, "superseded"):
                    await runtime.planning.apply(initial["plan_id"])
                from custom_components.thermotwin.planner_service import PlanningService
                previous_service = runtime.planning
                old = await previous_service.preview()
                original_save = cp.async_save
                async def retire_after_durable_write(*args, **kwargs):
                    await original_save(*args, **kwargs)
                    if kwargs.get("deadline"):
                        previous_service.stop()
                with patch.object(cp, "async_save", retire_after_durable_write):
                    with self.assertRaises(ValueError):
                        await previous_service.apply(old["plan_id"])
                self.assertIsNone(runtime.data["local_control"]["plan"])
                saved = await cp.async_load()
                self.assertIsNone(saved["simulation"]["local_control"]["sequence"]["plan"])
                runtime.planning = PlanningService(runtime)
                plan = await runtime.planning.preview()
                self.assertNotEqual(old["plan_id"], plan["plan_id"])
                with self.assertRaises(ValueError):
                    await runtime.planning.apply(old["plan_id"])
                self.assertTrue(plan["dispatchable"])
                self.assertGreater(plan["feasible_duty"], 0, (plan["reason"], plan["comfort"]))
                receipt = await runtime.planning.apply(plan["plan_id"])
                self.assertEqual(receipt["status"], "accepted")
                self.assertEqual(runtime._simulation._model_lab.learning.registry.active_id, approved_id)
                with self.assertRaises(ValueError):
                    await runtime.planning.apply(plan["plan_id"])
                heat_at = datetime.fromisoformat(plan["actuator_steps"][0]["first_heat_at"])
                wait = int((heat_at - runtime._simulation._now).total_seconds()) + 15
                await runtime.async_advance(wait)
                pulse = runtime._simulation._actuators.pulse
                self.assertEqual(pulse.plan_id, plan["plan_id"])
                self.assertGreater(pulse.useful_flow_seconds, 0)
                self.assertTrue(runtime.data["pump_on"])
                ready, release = Event(), Event()
                async def unavailable(*args, **kwargs):
                    ready.set()
                    await hass.async_add_executor_job(release.wait, 25)
                    return {"reason": "compute_unavailable"}
                with patch.object(runtime.planning, "_solve", unavailable):
                    await runtime.planning.change("settings", {"enabled": True}, runtime.revision, settings_revision=0)
                    self.assertTrue(await hass.async_add_executor_job(ready.wait, 6))
                    try:
                        lease_end = runtime._simulation._predictive_lease[0]
                        remaining = lease_end - runtime._simulation._seconds
                        await asyncio.wait_for(runtime.async_advance(remaining), timeout=17)
                        self.assertEqual(runtime.data["local_control"]["operating_state"], "FALLBACK")
                        self.assertFalse(runtime.data["pump_on"])
                        self.assertEqual(runtime._simulation._actuators.pulse.pulse_id, pulse.pulse_id)
                    finally:
                        runtime.planning.stop()
                        release.set()
                    await runtime.planning.driver
                old_id = runtime.data["publication"]["runtime_id"]
                await runtime.async_quiesce(retire=True)
                await runtime.async_drain()
                restored = await SimulationRuntime.async_restore(hass, cp)
                self.assertNotEqual(restored.data["publication"]["runtime_id"], old_id)
                with self.assertRaises(ValueError):
                    await restored.planning.apply(plan["plan_id"])
                self.assertFalse(restored.data["pump_on"])
                await restored.async_quiesce(retire=True)
                await restored.async_drain()
                # Start a second instance from the genuinely qualified virtual plant, keeping the regular HA timer on.
                second_cp = SimulationCheckpoint(hass, "timer-reference")
                timed = SimulationRuntime(hass, second_cp, plant.fork(), False, 0, {})
                await timed.async_set_automatic(True)
                tick = asyncio.Event()
                def clock_has_advanced():
                    if timed._simulation._seconds >= plant._seconds + 60:
                        tick.set()
                detach = timed.async_add_listener(clock_has_advanced)
                try:
                    solve = timed.planning._solve
                    async def delayed(*args, **kwargs):
                        await asyncio.sleep(1.2)
                        return await solve(*args, **kwargs)
                    with patch.object(timed.planning, "_solve", delayed):
                        await timed.planning.change("settings", {"enabled": True}, 0, settings_revision=0)
                        await asyncio.wait_for(timed.planning.driver, 24)
                        active = timed.data["local_control"]["plan"]
                        self.assertIsNotNone(active, timed.planning.last)
                        self.assertGreater(active["duty"], 0)
                        await asyncio.wait_for(tick.wait(), 30)
                        self.assertEqual(timed.data["local_control"]["operating_state"], "CONTROL")
                finally:
                    detach()
                    timed.async_stop_timer()
                    await timed.async_quiesce(retire=True)
                    await timed.async_drain()
            finally:
                await hass.async_stop(force=True)
