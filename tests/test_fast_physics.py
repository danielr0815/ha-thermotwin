"""Short physics and HA plan lifecycle checks with synthetic release evidence."""

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant

from custom_components.thermotwin import learning_reference as reference
from custom_components.thermotwin.learning_lab import model_for
from custom_components.thermotwin.learning_registry import LearningRegistry
from custom_components.thermotwin.planner import planner_input
from custom_components.thermotwin.planner_service import PlanningService
from custom_components.thermotwin.runtime import RevisionConflict, SimulationCheckpoint, SimulationRuntime
from custom_components.thermotwin.thermal_model import ThermalControls
from scripts import ha_demo
from test_ha_integration import ManualSimulationClock
from test_m5_registry import DAY, HOUR, HOURS, evidence, reserved, sealed
from test_m6_qualified import prepare_control


@pytest.fixture
def qualified_plant():
    """Admit a synthetic fit report with synthetic prospective observations."""
    at = datetime(2026, 1, 25, 7, tzinfo=timezone.utc)
    promoted_at = at + 7 * (DAY + HOUR)
    sim = reference._reference_simulation(promoted_at)
    lab = sim._model_lab
    learning = lab.learning
    registry = LearningRegistry(learning.generation, learning.profile.profile_id, learning.profile.critical_zones)
    active = lab.model.version
    ticket = reserved(registry, at, full=True)
    fit, reports = evidence(at, active, active=active, profile=learning.profile)
    room, = learning.profile.critical_zones
    fit.pop("candidate_id")
    fit = sealed("candidate", fit | {
        "base_model_version": active,
        "candidate_model_version": model_for(learning.base, fit["multipliers"]).version,
        "critical_zones": {room: [room]},
        "calibration_k": {room: fit["calibration_k"]["office"]},
    })
    for index, report in enumerate(reports):
        report.pop("evaluation_id")
        reports[index] = sealed("evaluation", report | {
            "candidate_id": fit["candidate_id"],
            "candidate_model_version": fit["candidate_model_version"],
            "metrics": {"regular_rooms": {room: report["metrics"]["regular_rooms"]["office"]}},
        })
    candidate = registry.record_fit(fit, ticket=ticket, now=at, evaluations=reports, active_model_version=active)
    assert candidate
    for offset in range(7):
        origin = at + HOUR + offset * (DAY + HOUR)
        registry.observe(at=origin, usable=True, air_c={room: 20.0})
        assert registry.issue_prediction(origin=origin, model_id=candidate, forecasts={
            room: {hour: (20.0, 19.6, 20.4) for hour in HOURS},
        })
        for hour in HOURS:
            registry.observe(at=origin + int(hour) * HOUR, usable=True, air_c={room: 20.1})
    assert registry.promote(candidate, now=promoted_at) == candidate
    learning.registry = registry
    learning.synchronize(sim, lab)
    return prepare_control(sim)


async def checked_intent(sim, horizon, _deadline, _cancel):
    """Stand in for compute with a short, valid command at the local plan boundary."""
    seq = sim._actuators
    now = sim._seconds
    return {
        "reason": "synthetic_checked_intent",
        "model_version": sim._model_lab.model.version,
        "horizon_s": horizon,
        "first_plan": {
            "plan_id": "synthetic-intent",
            "generation": seq.generation,
            "instance_id": seq.instance_id,
            "config_version": seq.config_version,
            "issued_at": now,
            "valid_until": now + 10,
            "starts_at": now + 1,
            "groups": ["test_valve"],
            "duty": 40,
        },
    }


def test_synthetic_release_short_thermal_pulse(qualified_plant):
    plan = planner_input(qualified_plant)
    registry = qualified_plant._model_lab.learning.registry
    assert registry.active_id != registry.base_id
    assert plan.model.version == plan.state.model_version == plan.active_model_version
    circuit, = plan.model.circuit_ids
    passive = plan.model.advance(plan.state, 120, ThermalControls(), plan.disturbances)
    heated = plan.model.advance(
        plan.state, 120, ThermalControls(pump_on=True, effective_flow={circuit: 0.5}), plan.disturbances,
    )
    floor, = plan.state.floors_c
    assert heated.state.floors_c[floor] > passive.state.floors_c[floor]
    assert heated.state.model_version == plan.model.version


def test_synthetic_qualified_plan_rejects_stale_publication_and_retired_service(tmp_path, qualified_plant):
    async def verify():
        hass = HomeAssistant(str(tmp_path))
        await ha_demo.setup_core(hass, ha_demo.prepare(tmp_path, serve=False), serve=False)
        cp = SimulationCheckpoint(hass, reference.SOURCE)
        runtime = SimulationRuntime(hass, cp, qualified_plant, False, 0, {})
        try:
            service = runtime.planning
            with patch.object(service, "_solve", checked_intent):
                initial = await service.preview()
                assert initial["dispatchable"]
                await runtime.async_advance(1)
                with pytest.raises(RevisionConflict, match="superseded"):
                    await service.apply(initial["plan_id"])
                old = await service.preview()
                save = cp.async_save

                async def retire_after_durable_write(*args, **kwargs):
                    await save(*args, **kwargs)
                    if kwargs.get("deadline") is not None:
                        persisted = await cp.async_load()
                        plan = persisted["simulation"]["local_control"]["sequence"]["plan"]
                        assert plan["plan_id"] == old["plan_id"]
                        service.stop()

                with patch.object(cp, "async_save", retire_after_durable_write):
                    with pytest.raises(ValueError, match="expired before publication"):
                        await service.apply(old["plan_id"])
            assert runtime.data["local_control"]["plan"] is None
            saved = await cp.async_load()
            assert saved["simulation"]["local_control"]["sequence"]["plan"] is None
            runtime.planning = PlanningService(runtime)
            with patch.object(runtime.planning, "_solve", checked_intent):
                plan = await runtime.planning.preview()
                assert plan["plan_id"] != old["plan_id"]
                with pytest.raises(RevisionConflict, match="superseded"):
                    await runtime.planning.apply(old["plan_id"])
                assert (await runtime.planning.apply(plan["plan_id"]))["status"] == "accepted"
        finally:
            await runtime.async_quiesce(retire=True)
            await runtime.async_drain()
            await hass.async_stop(force=True)

    asyncio.run(verify())


def test_synthetic_qualified_automatic_plan_keeps_timer_while_compute_waits(tmp_path, qualified_plant):
    async def verify():
        hass = HomeAssistant(str(tmp_path))
        await ha_demo.setup_core(hass, ha_demo.prepare(tmp_path, serve=False), serve=False)
        cp = SimulationCheckpoint(hass, reference.SOURCE)
        runtime = SimulationRuntime(hass, cp, qualified_plant, False, 0, {})
        service = runtime.planning
        clock = ManualSimulationClock()
        try:
            with patch("custom_components.thermotwin.runtime.async_track_time_interval", clock):
                await runtime.async_set_automatic(True)
                with patch.object(service, "_solve", checked_intent):
                    await service.change("settings", {"enabled": True}, 0, settings_revision=0)
                    await asyncio.wait_for(service.driver, 5)
                active = runtime.data["local_control"]["plan"]
                assert active and active["duty"] > 0
                assert len(clock.active) == 1
                assert next(iter(clock.active.values()))[1] == timedelta(seconds=25)
                started, release = asyncio.Event(), asyncio.Event()

                async def held_intent(*args):
                    started.set()
                    await release.wait()
                    return await checked_intent(*args)

                with patch.object(service, "_solve", held_intent):
                    preview = asyncio.create_task(service.preview())
                    try:
                        await asyncio.wait_for(started.wait(), 2)
                        before = runtime._simulation._seconds
                        await asyncio.wait_for(clock.tick(), 5)
                        assert runtime._simulation._seconds == before + 60
                        assert not preview.done()
                    finally:
                        release.set()
                    with pytest.raises(RevisionConflict, match="snapshot_superseded"):
                        await preview
                assert runtime.data["local_control"]["operating_state"] == "CONTROL"
        finally:
            runtime.async_stop_timer()
            await runtime.async_quiesce(retire=True)
            await runtime.async_drain()
            await hass.async_stop(force=True)

    asyncio.run(verify())
