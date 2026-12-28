"""Operational acceptance in isolated HA instances, with synthetic inputs only."""

import asyncio
from datetime import datetime, timedelta, timezone
from functools import partial
import json
import socket
from threading import Event
from time import monotonic, sleep
from zipfile import ZipFile

import pytest
from homeassistant.components.recorder import history
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.thermotwin.actuation_adapter import PUMP, VirtualActuatorAdapter
from custom_components.thermotwin.diagnostics import async_get_config_entry_diagnostics
from custom_components.thermotwin.learning_evaluation import fit_candidate
from custom_components.thermotwin.learning_reference import reference_blocks
from custom_components.thermotwin.observe_live import LiveObserver
from custom_components.thermotwin.observe_store import ObserveStore
from custom_components.thermotwin.project_backup import backup, restore
from custom_components.thermotwin.project_checkpoint import decode_checkpoint, read_checkpoint
from custom_components.thermotwin.project_data import ProjectBusy, ProjectData
from scripts import ha_demo, history_import
from test_primary_storage import commit_recorder, recorder_observer, register_entity


def _history_fixture(directory):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    entity = "sensor.synthetic"
    records = [
        {"entity_id": entity, "last_updated": (start + timedelta(seconds=i)).isoformat(),
         "state": str(i % 30), "attributes": {}}
        for i in range(1, 10001)
    ]
    (directory / "rows.json").write_text(json.dumps([records]))
    manifest = directory / "manifest.json"
    manifest.write_text(json.dumps({
        "version": 1, "source": "synthetic", "entities": [entity],
        "from": start.isoformat(), "until": end.isoformat(),
        "blocks": [{"path": "rows.json", "query_from": (start - timedelta(minutes=1)).isoformat(),
                    "query_until": (end + timedelta(minutes=1)).isoformat(),
                    "exported_at": (end + timedelta(hours=1)).isoformat()}],
    }))
    return manifest


def test_shutdown_during_fit_and_history_import(tmp_path, monkeypatch):
    config = ha_demo.prepare(tmp_path, serve=False)
    manifest = _history_fixture(tmp_path)
    base, blocks, _, _ = reference_blocks()
    fit_active, import_active, stop = Event(), Event(), Event()
    import_progress = Event()
    accepted = []
    request = VirtualActuatorAdapter.request
    read_rows = history_import._read_rows

    class Cancellation:
        checks = 0

        def is_set(self):
            self.checks += 1
            if self.checks > 1:
                fit_active.set()
            return stop.is_set()

    def train():
        try:
            with pytest.raises(ValueError, match="learning_job_cancelled"):
                fit_candidate(base, blocks.profile, blocks.training, blocks.selection,
                              manifest=blocks, cancel=Cancellation())
        finally:
            fit_active.clear()

    def trace_rows(*args):
        try:
            for index, row in enumerate(read_rows(*args)):
                yield row
                # Resuming the generator proves the importer consumed a row.
                if not import_active.is_set():
                    import_active.set()
                    import_progress.set()
                # Yield the CPU periodically on single-core runners.
                if index % 32 == 0:
                    sleep(0)
        finally:
            import_active.clear()

    def trace_command(adapter, now, owner, endpoint, command):
        result = request(adapter, now, owner, endpoint, command)
        if endpoint == PUMP and command.target_state == 0 and result == "accepted":
            accepted.append((monotonic(), fit_active.is_set(), import_active.is_set()))
        return result

    async def run():
        hass = HomeAssistant(str(tmp_path))
        jobs = []
        try:
            await ha_demo.setup_core(hass, config, serve=False)
            entry_id = await ha_demo.setup_simulation(hass)
            runtime = hass.config_entries.async_get_entry(entry_id).runtime_data
            await runtime.async_controller("commission", {"preset": "reference"}, 0, entry_id)
            await runtime.async_advance(900)
            assert runtime.data["pump_on"]
            monkeypatch.setattr(history_import, "_read_rows", trace_rows)
            jobs.append(hass.async_add_executor_job(train))
            assert await asyncio.to_thread(fit_active.wait, 10)
            jobs.append(hass.async_add_executor_job(history_import.import_history, manifest))
            assert await asyncio.to_thread(import_progress.wait, 10)
            monkeypatch.setattr(VirtualActuatorAdapter, "request", trace_command)
            started = monotonic()
            await runtime.async_controller("instruments", {"signals": {"interlock": True}}, 0, entry_id)
            elapsed = accepted[0][0] - started
            print(f"Virtual OFF accepted after {elapsed:.6f} s")
            assert accepted[0][1:] == (True, True)
            assert 0 <= elapsed <= 2
            assert not runtime.data["pump_on"]
            assert runtime.data["local_control"]["state"] == "FAULT"
        finally:
            stop.set()
            try:
                results = await asyncio.gather(*jobs)
            finally:
                await hass.async_stop(force=True)
        assert results[1]["entities"]["sensor.synthetic"]["recorded_in_interval"] == 10000

    asyncio.run(run())


def test_remove_observe_project_preserves_real_recorder(tmp_path, monkeypatch):
    directory = tmp_path / "observe"
    directory.mkdir()
    ha_demo.prepare(directory, serve=False)
    attempts = []
    original = socket.socket.connect

    def local_only(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            attempts.append(address)
            raise AssertionError("Unexpected network connection")
        return original(sock, address)

    async def run():
        async with recorder_observer(directory) as (hass, _, recorder):
            monkeypatch.setattr(socket.socket, "connect", local_only)
            flow = hass.config_entries.flow
            step = await flow.async_init("thermotwin", context={"source": SOURCE_USER})
            result = await flow.async_configure(step["flow_id"], {"mode": "observe"})
            assert result["type"] is FlowResultType.CREATE_ENTRY
            await hass.async_block_till_done()
            entry = result["result"]
            project = ProjectData(directory / ".storage", entry.entry_id)
            entity = "sensor.synthetic_private_name"
            register_entity(hass, entity)
            start = datetime.now(timezone.utc) - timedelta(minutes=1)
            hass.states.async_set(entity, "21", {"unit_of_measurement": "°C", "note": "synthetic-secret"})
            await entry.runtime_data.async_bind({"entity_id": entity, "kind": "room_temperature",
                                                 "max_age_seconds": 900})
            window = "binary_sensor.synthetic_contact"
            register_entity(hass, window)
            hass.states.async_set(window, "on")
            await entry.runtime_data.async_bind({"entity_id": window, "kind": "window_contact",
                                                 "max_age_seconds": 900})
            await commit_recorder(recorder)
            assert await async_get_config_entry_diagnostics(hass, entry) == {"mode": "observe", "bindings": 2}
            query = partial(history.get_significant_states, hass, start, datetime.now(timezone.utc),
                            entity_ids=[entity], include_start_time_state=False, significant_changes_only=False)

            async def read():
                rows = await recorder.async_add_executor_job(query)
                return [(s.last_updated, s.state) for s in rows[entity]]

            before = await read()
            assert [v for _, v in before] == ["21"]
            archive = tmp_path / "observe.zip"
            with pytest.raises(ProjectBusy):
                await hass.async_add_executor_job(backup, project, archive)
            assert not archive.exists()
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_add_executor_job(backup, project, archive)
            assert archive.is_file()
            assert await read() == before
            await hass.config_entries.async_remove(entry.entry_id)
            await hass.async_block_till_done()
            assert hass.config_entries.async_get_entry(entry.entry_id) is None
            assert project.observations.is_dir()
            assert await read() == before
            await hass.async_add_executor_job(project.delete, project.entry_id)
            assert project.fresh()
            assert await read() == before
            assert not attempts

    asyncio.run(run())


def test_offline_backup_before_simulation_removal(tmp_path):
    directory = tmp_path / "source"
    directory.mkdir()
    config = ha_demo.prepare(directory, serve=False)
    archive = tmp_path / "offline.zip"

    async def run():
        hass = HomeAssistant(str(directory))
        try:
            await ha_demo.setup_core(hass, config, serve=False)
            key = await ha_demo.setup_simulation(hass)
            runtime = hass.config_entries.async_get_entry(key).runtime_data
            await runtime.async_controller("commission", {"preset": "flow_required"}, 0, key)
            await runtime.async_advance(900)
            expected = runtime._simulation.configuration()
            source = ProjectData(directory / ".storage", key)
            flow = hass.config_entries.flow
            step = await flow.async_init("thermotwin", context={"source": SOURCE_RECONFIGURE, "entry_id": key})
            result = await flow.async_configure(step["flow_id"], {})
            assert result["reason"] == "reconfigure_successful"
            assert isinstance(hass.config_entries.async_get_entry(key).runtime_data, LiveObserver)
            assert await hass.config_entries.async_unload(key)
            with pytest.raises(ValueError, match="outside"):
                await hass.async_add_executor_job(backup, source, directory / "bad.zip")
            await hass.async_add_executor_job(backup, source, archive)
            await hass.config_entries.async_remove(key)
            assert not source.checkpoint.exists()
            missing = tmp_path / "removed-simulation.zip"
            with pytest.raises(ValueError, match="requires a valid checkpoint"):
                await hass.async_add_executor_job(backup, source, missing)
            assert not missing.exists()
            return expected
        finally:
            await hass.async_stop(force=True)

    configuration = asyncio.run(run())
    with ZipFile(archive) as staged:
        assert json.loads(staged.read("manifest.json"))["version"] == 1
    target = ProjectData(tmp_path / "recovery" / ".storage", "restored")
    restore(target, archive)
    sim, automatic, *_ = decode_checkpoint(read_checkpoint(target.checkpoint, target.key))
    assert sim.configuration() == configuration
    assert not automatic and sim.confirmed_standstill()
    assert ObserveStore(target.observations / "observe.sqlite3").room_forecast_profile() is None


def test_presence_does_not_change_diagnostic_payload(tmp_path, monkeypatch):
    from custom_components.thermotwin.planning_state import ensure_state
    from custom_components.thermotwin.project_maintenance import diagnostics
    from custom_components.thermotwin.simulation import Simulation

    def unexpected(*args):
        pytest.fail("No network transport expected for a local presence event")

    for name in ("connect", "connect_ex", "sendto"):
        monkeypatch.setattr(socket.socket, name, unexpected)
    project = ProjectData(tmp_path, "synthetic")
    sim = Simulation()
    state = ensure_state(sim)

    def report():
        payload = diagnostics(project, sim, revision=1)
        # Free space can change independently of the test process.
        payload["storage"].pop("free_bytes")
        return payload

    initial = report()
    for present in (True, False):
        result = state.ingest(sim, [{
            "event_id": f"presence-{int(present)}", "room": "main", "kind": "presence",
            "value": present, "unit": "bool", "origin": "synthetic", "at": sim._now.isoformat(),
        }])
        assert result["accepted"] == 1
        assert state.assistance.readings["main"]["presence"][1][1] is present
        assert report() == initial
