"""Exercise the shared compute snapshots and the real bounded worker transports."""

import asyncio
from dataclasses import replace
from functools import wraps
from pathlib import Path
from threading import Event, Thread, current_thread
from time import monotonic
from types import SimpleNamespace
import json

import aiohttp
from homeassistant.core import HomeAssistant
import pytest

from custom_components.thermotwin.compute import client, server as compute_server
from custom_components.thermotwin.compute.process import run_worker
from custom_components.thermotwin.compute.protocol import ComputeError, MAX_REQUEST, VERSION, decode, encode
from custom_components.thermotwin.compute.server import ComputeServer
from custom_components.thermotwin.compute.snapshots import fit_snapshot, plan_snapshot, restore_manifest, restore_plan
from custom_components.thermotwin import learning_service
from custom_components.thermotwin.learning_reference import reference_blocks
from custom_components.thermotwin.planner import planner_input
from custom_components.thermotwin.runtime import SimulationCheckpoint, SimulationRuntime
from examples.planning import virtual_scene
from scripts import ha_demo
from scripts.stage_compute_app import stage


def run_async(test):
    @wraps(test)
    def run(*args, **kwargs):
        return asyncio.run(test(*args, **kwargs))
    return run


def plan_fixture():
    sim = virtual_scene()
    snapshot = plan_snapshot(planner_input(sim), sim._configuration)
    return sim, snapshot


def packet(operation, snapshot, budget):
    return encode({"version": VERSION, "operation": operation,
                   "budget_s": budget, "snapshot": snapshot}, limit=MAX_REQUEST)


@run_async
async def test_native_worker_restores_model_identity_and_delivers_checked_intent():
    sim, snapshot = plan_fixture()
    request = packet("plan", snapshot, 9.0)
    restored = restore_plan(decode(request, limit=MAX_REQUEST)["snapshot"])
    assert type(restored.model) is type(sim._model_lab.model)
    assert restored.model.version == sim._model_lab.model.version
    assert restored.sequence.serialize() == sim._local_control.sequence.serialize()
    before = sim._actuators.serialize()
    response = await run_worker(request, "plan", monotonic() + 9, Event())
    result = client._result(response, "plan")
    assert result["model_version"] == restored.model.version
    assert result["first_plan"]["duty"] > 0
    assert result["actuator_steps"][0]["realized_seconds"] > 0
    assert sim._actuators.serialize() == before


@run_async
async def test_isolated_fit_snapshot_preserves_frozen_evidence_identity():
    model, manifest, _, _ = reference_blocks()
    # This proves transport identity, not qualification. Retain one complete
    # day of hourly targets and both disjoint holdouts. M6 fits the full plant.
    def prefix(block, count):
        rows = block.samples[:count]
        return replace(block, samples=rows, end=rows[-1].at)
    manifest = replace(manifest, training=prefix(manifest.training, 25), selection=prefix(manifest.selection, 25),
                       end=prefix(manifest.end, 2), reference=prefix(manifest.reference, 2))
    learning = SimpleNamespace(base=model, registry=SimpleNamespace(active_learned_parameters=()), priors=dict,
                               actuator_profile={"source": "synthetic_test"})
    snapshot = fit_snapshot(learning, model, manifest, False)
    request = packet("fit", snapshot, 60)
    assert restore_manifest(decode(request, limit=MAX_REQUEST)["snapshot"]).manifest_id == manifest.manifest_id
    outcome = client._result(await run_worker(request, "fit", monotonic() + 60, Event()), "fit")
    assert outcome["evidence"]["manifest"] == manifest.as_dict()
    assert outcome["evidence"]["manifest_id"] == manifest.manifest_id
    assert "training_no_covered_windows" not in outcome["evidence"]["reasons"]
    assert outcome["comparisons"] == []


def test_ha_app_stage_excludes_integration_credentials_and_private_data(tmp_path):
    build = stage(tmp_path / "thermotwin_compute")
    original = Path(__file__).resolve().parents[1]
    assert (build / "Dockerfile").read_bytes() == (original / "Dockerfile").read_bytes()
    assert (build / "config.yaml").is_file()
    assert (build / "LICENSE").read_bytes() == (original / "LICENSE").read_bytes()
    manifest = Path("custom_components/thermotwin/manifest.json")
    assert (build / manifest).read_bytes() == (original / manifest).read_bytes()
    assert (build / "custom_components/thermotwin/compute/server.py").is_file()
    assert not (build / "custom_components/thermotwin/compute/client.py").exists()
    assert not (build / "custom_components/thermotwin/runtime.py").exists()
    assert not (build / "docs").exists()


@run_async
async def test_ha_http_worker_can_cancel_learning_and_keeps_plan_slot_separate(tmp_path, monkeypatch):
    token = "m" * 43
    server = ComputeServer(("127.0.0.1", 0), token)
    port = server.server_port
    monkeypatch.setattr(client, "PORT", port)
    (tmp_path / client.CONFIG).write_text(json.dumps({"host": "127.0.0.1", "token": token}))
    # Observe admission atomically. A poll between two HTTP calls can miss a
    # short-lived planning job even when it held its own slot successfully.
    loop_thread = current_thread()
    loop = asyncio.get_running_loop()
    admitted = asyncio.Event()
    release = Event()
    plan_task = None
    def client_now():
        if release.is_set() and current_thread() is loop_thread and asyncio.current_task() is plan_task:
            return plan_deadline
        return monotonic()

    async def record_admission(payload, operation, deadline, cancelled):
        if operation == "plan":
            loop.call_soon_threadsafe(admitted.set)
            if not await asyncio.to_thread(release.wait, 6):
                raise AssertionError("plan slot inspection did not finish")
        return await run_worker(payload, operation, deadline, cancelled)

    monkeypatch.setattr(compute_server, "run_worker", record_admission)
    monkeypatch.setattr(client, "monotonic", client_now)
    thread = Thread(target=server.serve_forever)
    thread.start()
    hass = HomeAssistant(str(tmp_path))
    origin = f"http://127.0.0.1:{port}/v1"
    async with aiohttp.ClientSession() as session:
        async def running():
            async with session.get(origin + "/health", headers={"Authorization": "Bearer " + token}) as response:
                response.raise_for_status()
                return (await response.json())["running"]

        cancel = Event()
        fitting = asyncio.create_task(client.execute(hass, "reference", dict, monotonic() + 30, cancel))
        try:
            async with asyncio.timeout(3):
                while "reference" not in (await running()).values():
                    await asyncio.sleep(.02)
            with pytest.raises(ComputeError, match="compute_busy"):
                await client.execute(hass, "reference", dict, monotonic() + 30, Event())
            _, snapshot = plan_fixture()
            async with asyncio.timeout(5):
                # Only the plan client reaches its deadline after the
                # HTTP health endpoint confirms both jobs concurrently.
                plan_deadline = monotonic() + 3
                plan_task = asyncio.create_task(client.execute(hass, "plan", lambda: snapshot, plan_deadline, Event()))
                try:
                    await admitted.wait()
                    assert set((await running()).values()) == {"reference", "plan"}
                finally:
                    release.set()
                with pytest.raises(ComputeError, match="time_limit"):
                    await plan_task
            cancel.set()
            with pytest.raises(ComputeError, match="cancelled"):
                await fitting
            async with asyncio.timeout(3):
                while await running():
                    await asyncio.sleep(.02)
        finally:
            cancel.set()
            release.set()
            tasks = [fitting] if plan_task is None else [fitting, plan_task]
            await asyncio.gather(*tasks, return_exceptions=True)
            await asyncio.to_thread(server.stop)
            await asyncio.to_thread(thread.join)
            await asyncio.to_thread(server.server_close)

    offline_dir = tmp_path / "offline"
    offline_dir.mkdir()
    core_config = ha_demo.prepare(offline_dir, serve=False)
    (offline_dir / client.CONFIG).write_text(json.dumps({"host": "127.0.0.1", "token": token}))
    hass = HomeAssistant(str(offline_dir))
    await ha_demo.setup_core(hass, core_config, serve=False)
    runtime = SimulationRuntime(hass, SimulationCheckpoint(hass, "offline"), virtual_scene(), False, 0, {})
    monkeypatch.undo()
    monkeypatch.setattr(client, "PORT", port)  # The configured endpoint has been shut down.
    try:
        await runtime.planning.change("settings", {"enabled": True}, 0, settings_revision=0)
        await asyncio.wait_for(runtime.planning.driver, 6)
        assert runtime.planning.last["reason"] == "compute_unavailable"
        assert runtime.planning.last["dispatchable"] is False
        assert runtime.data["local_control"]["operating_state"] == "FALLBACK"
        assert runtime.data["pump_on"] is False
    finally:
        await runtime.async_quiesce(retire=True)
        await runtime.async_drain()
        await hass.async_stop(force=True)


@run_async
async def test_running_fit_cancels_when_checkpoint_disk_runs_low(tmp_path, monkeypatch):
    hass = HomeAssistant(str(tmp_path))
    service = learning_service.LearningService(SimpleNamespace(hass=hass, _checkpoint=SimulationCheckpoint(hass, "disk")))
    service.cancel = Event()
    started = asyncio.Event()
    monkeypatch.setattr(learning_service, "_FIT_RESOURCE_POLL_S", 0.01)
    monkeypatch.setattr(service, "_fit_resources_available", lambda: not started.is_set())

    async def busy(_hass, operation, _snapshot, _deadline, cancel):
        assert operation == "fit"
        started.set()
        while not cancel.is_set():
            await asyncio.sleep(.01)
        raise ComputeError("cancelled")

    monkeypatch.setattr(client, "execute", busy)
    with pytest.raises(ComputeError, match="resources_unavailable"):
        await asyncio.wait_for(service._compute("fit", dict, service.cancel), timeout=1)
    assert service.cancel.is_set()


@run_async
async def test_unprovisioned_ha_defers_jobs_before_building_snapshots(tmp_path):
    hass = HomeAssistant(str(tmp_path))

    def forbidden_snapshot():
        raise AssertionError("snapshot preparation started before provisioning was checked")

    for operation in ("plan", "fit", "reference"):
        with pytest.raises(ComputeError, match="compute_unavailable"):
            await client.execute(hass, operation, forbidden_snapshot, monotonic() + 1, Event())


@run_async
async def test_timed_out_prepare_keeps_slot_until_the_running_copy_finishes(tmp_path):
    hass = HomeAssistant(str(tmp_path))
    hass.data[client.DEVELOPMENT_LOCAL_WORKER] = True
    loop = asyncio.get_running_loop()
    started = asyncio.Event()
    release = Event()

    def held_snapshot():
        loop.call_soon_threadsafe(started.set)
        if not release.wait(5):
            raise AssertionError("snapshot was not released")
        return {}

    running = asyncio.create_task(client.execute(hass, "plan", held_snapshot, monotonic() + 1, Event()))
    try:
        await asyncio.wait_for(started.wait(), .75)
        with pytest.raises(ComputeError, match="time_limit"):
            await running
        with pytest.raises(ComputeError, match="compute_busy"):
            await client.execute(hass, "plan", dict, monotonic() + 1, Event())
    finally:
        release.set()
        await asyncio.gather(running, return_exceptions=True)


def test_thermal_water_optimization_preserves_states_and_diagnostics(monkeypatch):
    """Use the prior hydraulic and sensor equations as the numerical oracle."""
    from collections import defaultdict
    from math import exp, fsum, isclose

    from custom_components.thermotwin import thermal_model as thermal
    from custom_components.thermotwin.thermal_water import HeatingCircuit, PipeSensor, route_temperature

    def reference_route(circuit, floors):
        return fsum(floors[floor] * share for floor, share in circuit.floor_shares) / fsum(
            share for _, share in circuit.floor_shares
        )

    def reference_water(model, interval, floors, seconds):
        routes = {circuit.id: reference_route(circuit, floors) for circuit in model.circuits}
        if interval.supply_c is None:
            zero = dict.fromkeys(routes, 0.0)
            return routes, zero, zero
        supply = interval.supply_c
        loads = {circuit.id: circuit.heat_transfer_w_k * interval.flow[circuit.id] * max(0.0, supply - routes[circuit.id])
                 for circuit in model.circuits}
        summed = defaultdict(float)
        for circuit in model.circuits:
            for floor, share in circuit.floor_shares:
                summed[floor] += share * loads[circuit.id]
        factors = {floor.id: min(1.0, floor.capacity_j_k * max(0.0, supply - floors[floor.id]) / (summed[floor.id] * seconds))
                   for floor in model.floors if summed[floor.id] > 0}
        delivered = {circuit.id: loads[circuit.id] * min(factors.get(floor, 1.0) for floor, share in circuit.floor_shares if share > 0)
                     for circuit in model.circuits}
        return routes, loads, delivered

    def reference_pipe(sensor, old_pipe, old_reading, target, ambient, active, seconds):
        pipe_s = sensor.pipe_flow_s if active else sensor.pipe_idle_s
        response_s = sensor.response_s
        pipe_decay, sensor_decay = exp(-seconds / pipe_s), exp(-seconds / response_s)
        difference = old_pipe - target
        settled = (1 - sensor.ambient_fraction) * target + sensor.ambient_fraction * ambient + sensor.offset_k
        transient = (seconds / response_s * sensor_decay if isclose(pipe_s, response_s, rel_tol=1e-8)
                     else pipe_s / (pipe_s - response_s) * (pipe_decay - sensor_decay))
        return (target + difference * pipe_decay,
                settled + (old_reading - settled) * sensor_decay + (1 - sensor.ambient_fraction) * difference * transient)

    sensor = PipeSensor(response_s=45, pipe_flow_s=45, pipe_idle_s=180, ambient_fraction=.23, offset_k=.12)
    circuits = (HeatingCircuit("one", "group_a", (("west_floor", 1.0),), sensor=sensor),
                HeatingCircuit("shared", "group_b", (("west_floor", .6), ("east_floor", .3)),
                               other_losses_share=.1),
                HeatingCircuit("idle", "group_c", (("east_floor", .75), ("west_floor", 0)),
                               other_losses_share=.25))
    west, east = thermal.RoomThermal("west"), thermal.RoomThermal("east")
    model = thermal.ThermalModel(
        (west, east), (thermal.FloorThermal("west_floor", "west", capacity_j_k=1500), thermal.FloorThermal("east_floor", "east")),
        circuits, links=(thermal.RoomLink("west", "east", thermal_conductance_w_k=2),),
        energy_anchor="measured", energy_calibration=thermal.EnergyCalibration("measured", "hydronic_input", 60,
                                                                                ("one", "shared", "idle")),
    )
    assert route_temperature(circuits[0], {"west_floor": -0.0}).hex() == reference_route(circuits[0], {"west_floor": -0.0}).hex()
    air = {"west": 19.25, "east": 23.8}
    floors = {"west_floor": 29.99, "east_floor": 23.9}
    inactive = thermal.ThermalControls(False, {"one": .7})
    active = thermal.ThermalControls(True, {"one": .7, "shared": .7}, uncertainty_fraction=.12)
    missed_heat = thermal.ThermalControls(True, {"one": 0, "shared": 0})
    normal = thermal.ThermalDisturbances(outdoor_c=6, supply_c=30, supply_setpoint_c=30, ambient_c=18.1)
    low = thermal.ThermalDisturbances(outdoor_c=5, supply_c=11, supply_setpoint_c=11)
    absent = thermal.ThermalDisturbances(outdoor_c=None, supply_c=None)
    ventilation = replace(normal, window_open={"west": True}, supply_c=33, supply_setpoint_c=34)
    changes = (thermal.ThermalEvent(32, active, ventilation), thermal.ThermalEvent(86, inactive, normal))

    def calculate():
        state = model.initial_state(air, floor_nodes_c=floors)
        return [model.advance(state, 127, controls, disturbance, events=events) for controls, disturbance, events in (
            (inactive, normal, ()), (active, absent, ()), (missed_heat, normal, ()),
            (active, low, ()), (active, normal, ()), (inactive, normal, changes),
        )]

    optimized = calculate()
    with monkeypatch.context() as prior:
        prior.setattr(thermal, "route_temperature", reference_route)
        prior.setattr(thermal, "pipe_step", reference_pipe)
        prior.setattr(thermal.ThermalModel, "_water_load", reference_water)
        legacy = calculate()
    assert optimized == legacy
    assert optimized[4].diagnostics.heat_input_j["one"] > 0
    assert optimized[4].diagnostics.heat_input_j["idle"] == 0
    assert optimized[-1].diagnostics.replanning_required
