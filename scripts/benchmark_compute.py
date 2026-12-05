"""Measure the 30-room synthetic reference site under concurrent model fitting."""
from __future__ import annotations

import argparse
import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from platform import uname
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
from uuid import uuid4
import json
import os
import sys

# Running this file from a release checkout must import its own integration.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import aiohttp
from homeassistant.core import HomeAssistant

from custom_components.thermotwin.compute import client
from custom_components.thermotwin.compute.protocol import LIMITS, MAX_REQUEST, VERSION, encode
from custom_components.thermotwin.compute.snapshots import fit_snapshot
from custom_components.thermotwin.learning_data import LearningManifest, LearningProfile
from custom_components.thermotwin.learning_reference import reference_blocks
from custom_components.thermotwin.observe_live import LiveObserver
from custom_components.thermotwin.observe_quality import utc_text
from custom_components.thermotwin.planning_state import ensure_state
from custom_components.thermotwin.runtime import SimulationCheckpoint, SimulationRuntime
from examples.planning import virtual_scene
from scripts import ha_demo


def entities(sim):
    signals = []
    for room in sim._configuration.rooms:
        signals.extend((f"sensor.{room.id}_{location}_air", "room_temperature", room.id, 20.0)
                       for location in ("occupied", "floor_level", "thermostat"))
        signals.extend((f"binary_sensor.{room.id}_window_{number}", "window_contact", room.id, False)
                       for number in range(5))
    for circuit in sim._configuration.circuits:
        signals.extend((f"sensor.{circuit.id}_{kind}", f"{kind}_temperature", circuit.room_id, value)
                       for kind, value in (("supply", 32.0), ("return", 26.0)))
        signals.extend((f"binary_sensor.{circuit.id}_{kind}", f"valve_{kind}", circuit.room_id, False)
                       for kind in ("command", "feedback"))
    signals.extend((f"sensor.manifold_{number}_{kind}", f"{kind}_temperature", None, value)
                   for number in range(6) for kind, value in (("supply", 33.0), ("return", 28.0)))
    signals.extend((f"sensor.outdoor_{place}", "outdoor_temperature", None, 10.0)
                   for place in ("north", "east", "south", "west", "roof"))
    signals.extend((('sensor.main_boiler_supply', 'supply_temperature', None, 33.0),
                    ('binary_sensor.site_pump_command', 'pump_command', None, False),
                    ('binary_sensor.site_pump_feedback', 'pump_feedback', None, False)))
    return signals


def state_value(value):
    return ("on" if value else "off") if type(value) is bool else str(value)


async def start_observer(hass, signal_rows):
    entry_id = "compute-load"
    for entity, _, _, value in signal_rows:
        hass.states.async_set(entity, state_value(value))
    observer = LiveObserver(hass, entry_id)
    await observer.async_start()
    bindings = [observer._mapping(entity, kind, room) for entity, kind, room, _ in signal_rows]
    await hass.async_add_executor_job(observer.store.put_mappings, bindings)
    for binding in bindings:
        observer.bindings[binding["signal_id"]] = binding
        observer._attach(binding)
    await observer.async_flush()
    return observer


def fit_payload(sim):
    """Use recorded, chronological synthetic weather and multizone measurements."""
    _, reference, _, _ = reference_blocks()
    model = sim._model_lab.model
    rooms = model.room_ids
    circuits = model.circuit_ids
    profile = LearningProfile(rooms)

    def controls(source):
        total = source.effective_flow.get("test_loop", 0)
        return replace(source, effective_flow={identifier: total / len(circuits) for identifier in circuits})

    def extend(sample):
        observation = sample.observation
        air = observation.air_c["test_room"]
        floor = observation.floor_c["test_room"]
        observed = replace(observation, air_c={room: air + (index % 5) * 0.1 for index, room in enumerate(rooms)},
                           floor_c={room: floor + (index % 3) * 0.1 for index, room in enumerate(rooms)},
                           air_sigma_k=dict.fromkeys(rooms, 0.09), floor_sigma_k=dict.fromkeys(rooms, 0.09))
        return replace(sample, observation=observed, controls=controls(sample.controls),
                       plan=tuple(replace(step, controls=controls(step.controls)) for step in sample.plan))

    blocks = [replace(block, samples=tuple(map(extend, block.samples)))
              for block in (reference.training, reference.selection, reference.end, reference.reference)]
    manifest = LearningManifest(profile, *blocks)
    learning = SimpleNamespace(base=model, registry=SimpleNamespace(active_learned_parameters=()), priors=dict,
                               actuator_profile={"source": "synthetic_30_room_load"})
    payload = encode({"version": VERSION, "operation": "fit", "budget_s": LIMITS["fit"],
                      "snapshot": fit_snapshot(learning, model, manifest, True)}, limit=MAX_REQUEST)
    return payload, len(manifest.training.samples)


async def observe_scenario(runtime, signal_rows, run, budget_s):
    opened = {f"room_{index:02}" for index in range(30) if (index + run * 3) % 31 < run % 5}

    def scenario(sim):
        state = ensure_state(sim)
        state.settings = state.settings | {"horizon_h": (24, 48, 72)[run % 3], "budget_s": budget_s}
        for room in sim._rooms:
            sim.set_window(room in opened, room=room)
        for index, plant in enumerate(sim._plant.values()):
            target = 19.0 + 0.07 * ((index * 7 + run * 3) % 17)
            plant.air = target
        sim.step(61)

    await runtime._async_submit(runtime._async_change(scenario))
    for index, (entity, kind, room, value) in enumerate(signal_rows):
        if kind == "window_contact":
            current = room in opened and index % 5 == run % 5
        elif type(value) is bool:
            current = (run + index) % 3 == 0
        else:
            current = value + 0.01 * ((run * 17 + index) % 53)
        runtime.hass.states.async_set(entity, state_value(current), force_update=True)
    # The observer writes the actual state reports while the planner starts.
    return len(opened)


def verify_intent(sim, plan):
    """Use the real local transition contract for the measured detached candidate."""
    candidate = sim.fork()
    reasons = {"source_model_qualified": bool(plan["model_qualified"]), "scope": "virtual_sequencer_copy"}
    intention = plan.get("first_plan")
    steps = plan.get("actuator_steps") or []
    heating_at = steps[0].get("first_heat_at") if steps else None
    if intention and intention["duty"] > 0 and heating_at:
        candidate.control_action("plan", {"plan": intention}, installation="test")
        if candidate.controller_outcome == "accepted":
            at = datetime.fromisoformat(heating_at)
            advance = int((at - candidate._now).total_seconds()) + 15
            candidate.step(max(advance, 1))
            pulse = candidate._actuators.pulse
            if candidate._actuators.pump_on and pulse.plan_id == intention["plan_id"] and pulse.useful_flow_seconds > 0:
                edges = [row for row in candidate._actuators.adapter.journal if row["event"] == "command_requested"
                         and row.get("endpoint") == "pump" and row.get("target_state", 0) > 0]
                if edges:
                    return reasons | {"disposition": "sequencer_heated", "plan_id": pulse.plan_id,
                                      "pump_on": True, "useful_flow_s": pulse.useful_flow_seconds,
                                      "pump_request_at_s": edges[-1]["at"]}
        failure = candidate.controller_outcome if candidate.controller_outcome != "accepted" else "no_effect"
    else:
        failure = "no_heat_intent"
    fallback = sim.fork()
    fallback.control_action("mode", {"mode": "FALLBACK"}, installation="test")
    fallback.step(60)
    observed = fallback._actuators.operating_state == "FALLBACK"
    return reasons | {"disposition": "fallback_observed" if observed else "replay_failed",
                      "failure": failure, "fallback_pump_on": fallback._actuators.pump_on}


def environment():
    system = uname()
    cpu = next((line.partition(":")[2].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")), system.processor or system.machine)
    return {"client_os": system.system, "client_architecture": system.machine, "client_kernel": system.release,
            "client_cpu_model": cpu, "client_python": sys.version.split()[0], "home_assistant": version("homeassistant"),
            "benchmark_script_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}


def energized_site():
    sim = virtual_scene(rooms=30)
    seq = sim._actuators
    plan = {"plan_id": "m7-safety-measurement", "instance_id": seq.instance_id, "config_version": seq.config_version,
            "generation": seq.generation, "issued_at": seq.now, "valid_until": seq.now + 10,
            "starts_at": seq.now, "duty": 100, "groups": ["valve_00"]}
    sim.control_action("plan", {"plan": plan}, installation="test")
    sim.step(330)
    if sim.controller_outcome != "accepted" or not sim.snapshot()["pump_on"]:
        raise RuntimeError("could not establish an energized virtual pump")
    return sim


async def trip_under_load(hass, signal_rows, observer, observed_since, session, health):
    sim = await hass.async_add_executor_job(energized_site)
    runtime = SimulationRuntime(hass, SimulationCheckpoint(hass, "compute-safety"), sim, False, 0, {})
    plan_task = asyncio.create_task(runtime.planning.preview(trigger="benchmark_safety"))
    try:
        async with asyncio.timeout(5):
            while "plan" not in (await health(session))["running"].values() and not plan_task.done():
                await asyncio.sleep(.01)
        running = set((await health(session))["running"].values())
        for index, (entity, _, _, value) in enumerate(signal_rows):
            state = (index % 2 == 0) if type(value) is bool else value + .25
            hass.states.async_set(entity, state_value(state), force_update=True)
        history = hass.async_add_executor_job(
            observer.store.events, utc_text(observed_since), utc_text(datetime.now(UTC) + timedelta(seconds=1)),
        )
        off_received_at = None
        previous_generation = sim._actuators.generation

        def observe_trip():
            nonlocal off_received_at
            if off_received_at is None and any(
                row["event"] == "command_requested" and row.get("endpoint") == "pump"
                and row.get("target_state") == 0 and row["generation"] > previous_generation
                for row in runtime._simulation._actuators.adapter.journal
            ):
                off_received_at = monotonic()

        detach = runtime.async_add_listener(observe_trip)
        try:
            started = monotonic()
            history_active = not history.done()
            await runtime.async_controller("instruments", {"signals": {"interlock": True}},
                                           runtime.data["local_control"]["revision"], "test")
            handler_wall = monotonic() - started
        finally:
            detach()
        return {"off_request_s": off_received_at - started if off_received_at is not None else None,
                "handler_wall_s": handler_wall, "pump_off": runtime.data["pump_on"] is False,
                "fit_active": "fit" in running, "plan_active": "plan" in running,
                "history_active_at_trip": history_active, "history_rows": len(await history)}
    finally:
        await asyncio.gather(plan_task, return_exceptions=True)
        await runtime.async_quiesce(retire=True)
        await runtime.async_drain()


async def benchmark(host, port, token, runs):
    if host != "127.0.0.1":
        raise ValueError("benchmark transport is limited to loopback")
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    origin = f"http://{host}:{port}/v1"

    async def health(session):
        async with session.get(origin + "/health", headers=headers, allow_redirects=False) as response:
            response.raise_for_status()
            return await response.json()

    async def fit(session, url, payload):
        async with session.post(url, headers=headers | {"X-Compute-Operation": "fit", "X-Compute-Budget": str(LIMITS["fit"])},
                                data=payload, allow_redirects=False) as response:
            response.raise_for_status()
            return await response.json()

    client.PORT = port
    results = []
    with TemporaryDirectory(prefix="heating-m7-benchmark-") as temporary:
        directory = Path(temporary)
        core_config = ha_demo.prepare(directory, serve=False)
        config_path = directory / client.CONFIG
        config_path.write_text(json.dumps({"host": host, "token": token}))
        config_path.chmod(0o600)
        hass = HomeAssistant(temporary)
        await ha_demo.setup_core(hass, core_config, serve=False)
        sim = await hass.async_add_executor_job(lambda: virtual_scene(rooms=30))
        runtime = SimulationRuntime(hass, SimulationCheckpoint(hass, "compute-load"), sim, False, 0, {})
        signal_rows = entities(sim)
        observer = await start_observer(hass, signal_rows)
        try:
            observed_since = datetime.now(UTC)
            await hass.async_start()
            payload, training_samples = await hass.async_add_executor_job(fit_payload, sim)
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=LIMITS["fit"] + 2)) as session:
                service_limits = (await health(session)).get("limits")

                async def measure(run, budget_s):
                    job_id = uuid4().hex
                    fit_url = origin + "/jobs/" + job_id
                    fit_task = asyncio.create_task(fit(session, fit_url, payload))
                    try:
                        async with asyncio.timeout(5):
                            while (await health(session))["running"].get(job_id) != "fit" and not fit_task.done():
                                await asyncio.sleep(.02)
                        opened = await observe_scenario(runtime, signal_rows, run, budget_s)
                        fit_at_start = (await health(session))["running"].get(job_id) == "fit"
                        started = monotonic()
                        plan = await runtime.planning.preview(trigger="benchmark")
                        elapsed = monotonic() - started
                        fit_at_finish = (await health(session))["running"].get(job_id) == "fit"
                    finally:
                        async with session.delete(fit_url, headers=headers, allow_redirects=False):
                            pass
                        fit_outcome = await fit_task
                    verification = await hass.async_add_executor_job(verify_intent, runtime._simulation, plan)
                    result = {"case": run, "wall_s": elapsed, "active_window_rooms": opened, "budget_s": budget_s,
                              "horizon_h": plan["horizon_s"] // 3600, "reason": plan["reason"],
                              "verification": verification,
                              "fit_at_start": fit_at_start, "fit_at_finish": fit_at_finish,
                              "fit_outcome": fit_outcome.get("error", "finished")}
                    print(json.dumps(result), file=sys.stderr, flush=True)
                    return result

                for run in range(runs):
                    results.append(await measure(run, 10))
                hard_limit_case = await measure(runs, 20)
                fit_url = origin + "/jobs/" + uuid4().hex
                fit_task = asyncio.create_task(fit(session, fit_url, payload))
                try:
                    async with asyncio.timeout(5):
                        while "fit" not in (await health(session))["running"].values() and not fit_task.done():
                            await asyncio.sleep(.02)
                    safety = await trip_under_load(hass, signal_rows, observer, observed_since, session, health)
                finally:
                    async with session.delete(fit_url, headers=headers, allow_redirects=False):
                        pass
                    await fit_task
            await observer.async_flush()
            recorded = await hass.async_add_executor_job(
                observer.store.events, utc_text(observed_since), utc_text(datetime.now(UTC) + timedelta(seconds=1)),
            )
            accepted_signals = len({row["signal_id"] for row in recorded})
        finally:
            await observer.async_stop()
            await runtime.async_quiesce(retire=True)
            await runtime.async_drain()
            await hass.async_stop(force=True)
    elapsed = sorted(item["wall_s"] for item in results)
    p95 = elapsed[(95 * runs + 99) // 100 - 1]
    observations = (*results, hard_limit_case)
    heat_under_ten = sum(item["wall_s"] <= 10 and item["verification"]["disposition"] == "sequencer_heated"
                         for item in results)
    passed = (runs >= 20 and heat_under_ten * 100 >= 95 * runs and p95 <= 10 and max(elapsed) <= 20
              and hard_limit_case["wall_s"] <= 20 and all(item["fit_at_start"] and item["fit_at_finish"]
                  and item["verification"]["disposition"] in {"sequencer_heated", "fallback_observed"}
                  for item in observations)
              and accepted_signals == 500 and safety["off_request_s"] is not None and safety["off_request_s"] <= 2
              and safety["pump_off"] and safety["fit_active"] and safety["plan_active"]
              and safety["history_active_at_trip"] and safety["history_rows"] >= 5_000
              and service_limits == {"cpu_max": "200000 100000", "memory_max": "4294967296"})
    return {"scope": "synthetic_home_assistant_reference", "rooms": len(sim._configuration.rooms),
            "circuits": len(sim._configuration.circuits), "windows": sum(kind == "window_contact" for _, kind, _, _ in signal_rows),
            "entities": accepted_signals, "training_samples": training_samples, "fit_request_bytes": len(payload),
            "environment": environment(), "fit_request_sha256": sha256(payload).hexdigest(),
            "entity_fixture_sha256": sha256(json.dumps(signal_rows, separators=(",", ":")).encode()).hexdigest(),
            "heat_under_ten": heat_under_ten,
            "service_limits": service_limits, "safety": safety, "hard_limit_case": hard_limit_case, "p50_s": median(elapsed), "p95_s": p95,
            "maximum_s": max(elapsed), "passed": passed, "cases": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=("127.0.0.1",), default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--runs", type=int, default=20, choices=range(1, 101), metavar="1..100")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    token = os.environ.get("THERMOTWIN_COMPUTE_TOKEN")
    if not token:
        parser.error("THERMOTWIN_COMPUTE_TOKEN is required")
    report = asyncio.run(benchmark(args.host, args.port, token, args.runs))
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}))
    raise SystemExit(0 if report["passed"] else 1)
