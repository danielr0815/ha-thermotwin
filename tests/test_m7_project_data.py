"""Exercise private project operations with temporary synthetic Home Assistant directories."""

import asyncio
import fcntl
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
from threading import Event
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from custom_components.thermotwin import project_backup
from custom_components.thermotwin.learning_data import LearningSample
from custom_components.thermotwin.learning_history import CHANGED_REFERENCE, EXPIRED_REFERENCE, LearningJournal
from custom_components.thermotwin.model_observer import ModelObservation
from custom_components.thermotwin.observe_meter import MeterJournal
from custom_components.thermotwin.observe_store import ObserveStore, utc_text
from custom_components.thermotwin.project_backup import backup, restore
from custom_components.thermotwin.project_checkpoint import decode_checkpoint, envelope, read_checkpoint
from custom_components.thermotwin.project_data import ProjectBusy, ProjectData, Retention, atomic_json, trim_decisions
from custom_components.thermotwin.project_maintenance import diagnostics, maintain
from custom_components.thermotwin.simulation import Simulation
from custom_components.thermotwin.thermal_model import ThermalControls, ThermalDisturbances


def sample_project(tmp_path):
    project = ProjectData(tmp_path / "source" / ".storage", "entry-source")
    recorder = project.storage.parent / "home-assistant_v2.db"
    with project.acquire():
        recorder.write_bytes(b"untouched recorder")
        project.observations.mkdir()
        observations = ObserveStore(project.observations / "observe.sqlite3")
        observations.put_mappings([{
            "source": "private-source", "signal_id": "private-signal", "entity_id": "sensor.secret_room",
            "kind": "room_temperature", "room_id": "personal-address", "unit": "Bearer api-token",
        }])
        meter = MeterJournal(project.observations / "meters.sqlite3")
        meter.record({
            "meter_id": "private-person", "measurement_boundary": "dwelling_import", "timestamp": "2026-04-04T00:00:00Z",
            "cumulative_energy_kwh": 321, "display_resolution": 1, "note": "private-secret",
        })
        sim = Simulation()
        config = sim.configuration()
        config["rooms"][0]["name"] = "Secret room name"
        sim.configure(config)
        sim.set_program("reduced", room="main")
        sim.control_action("commission", {"preset": "reference"}, installation=project.entry_id)
        sim.control_action("mode", {"mode": "READY"}, installation=project.entry_id)
        sim.model_action("enable", {}, 0)
        sim._model_lab.enable_learning(sim, project.entry_id)
        learning = sim._model_lab.learning
        LearningJournal(project.learning).append(learning.generation, learning.pending_samples)
        data = {"simulation": sim.export_state(), "automatic": True, "revision": 7, "reset_programs": {}}
        atomic_json(project.checkpoint, envelope(project.key, data))
    return project, recorder, sim


def test_project_round_trip_uses_exclusive_lease_and_restores_safe_state(tmp_path):
    source, recorder, original_sim = sample_project(tmp_path)
    archive_path = tmp_path / "project.zip"
    target = ProjectData(tmp_path / "target" / ".storage", "entry-fresh")
    with source.acquire(active=True), pytest.raises(ProjectBusy):
        backup(source, archive_path)
    backup(source, archive_path)
    assert archive_path.stat().st_mode & 0o777 == 0o600
    with ZipFile(archive_path) as archive:
        assert set(archive.namelist()) == {
            "manifest.json", "checkpoint.json", "observe.sqlite3", "meters.sqlite3", "learning.sqlite3",
        }
    restore(target, archive_path)
    restored, automatic, revision, _, _ = decode_checkpoint(read_checkpoint(target.checkpoint, target.key))
    assert automatic is False
    assert revision == 7
    assert restored.configuration() == original_sim.configuration()
    assert restored._model_lab.model.version == original_sim._model_lab.model.version
    generation = original_sim._model_lab.learning.generation
    assert restored._model_lab.learning.generation == generation
    assert LearningJournal(target.learning).stats(generation, restored._now)["samples"] == 1
    assert restored._local_control.installation == target.entry_id
    assert restored._local_control.sequence.operating_state == "OBSERVE"
    assert restored.confirmed_standstill()
    restored.step(300)
    assert restored._local_control.sequence.operating_state == "OBSERVE"
    assert restored.confirmed_standstill()
    restored_meter = target.observations / "meters.sqlite3"
    with closing(sqlite3.connect(restored_meter)) as db:
        assert json.loads(db.execute("SELECT payload FROM readings").fetchone()[0])["cumulative_energy_kwh"] == 321
    with pytest.raises(FileExistsError):
        restore(target, archive_path)
    with pytest.raises(ValueError, match="exact heating entry ID"):
        target.delete("unconfirmed")
    assert restored_meter.exists()
    target.delete(target.entry_id)
    assert target.fresh()
    source.delete(source.entry_id)
    assert recorder.read_bytes() == b"untouched recorder"


def test_corrupt_migration_preserves_source_and_never_activates_target(tmp_path):
    source, _, _ = sample_project(tmp_path)
    db_path = source.observations / "observe.sqlite3"
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("PRAGMA user_version = 999")
    original_checkpoint = source.checkpoint.read_bytes()
    original_db = db_path.read_bytes()
    archive = tmp_path / "future.zip"
    backup(source, archive)
    target = ProjectData(tmp_path / "target" / ".storage", "target")
    with pytest.raises(ValueError, match="unsupported OBSERVE"):
        restore(target, archive)
    assert source.checkpoint.read_bytes() == original_checkpoint
    assert db_path.read_bytes() == original_db
    assert target.fresh()
    assert not list(target.storage.glob("tmp*"))
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("DROP TABLE mapping_versions")
        db.execute("PRAGMA user_version = 2")
    old = tmp_path / "old.zip"
    backup(source, old)
    restore(target, old)
    with closing(sqlite3.connect(target.observations / "observe.sqlite3")) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
        assert db.execute("SELECT COUNT(*) FROM mappings").fetchone()[0] == 1
    with closing(sqlite3.connect(db_path)) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2


def test_interrupted_migration_discards_all_staged_files(tmp_path, monkeypatch):
    source, _, _ = sample_project(tmp_path)
    target = ProjectData(tmp_path / "target" / ".storage", "target")
    db_path = source.observations / "observe.sqlite3"
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("DROP TABLE mapping_versions")
        db.execute("PRAGMA user_version = 2")
    archive = tmp_path / "prior.zip"
    backup(source, archive)
    db_before = db_path.read_bytes()
    initialize = project_backup._initialize_db

    def interrupt(path, name):
        initialize(path, name)
        if name == "observe.sqlite3":
            raise OSError("simulated interrupted migration")

    monkeypatch.setattr(project_backup, "_initialize_db", interrupt)
    with pytest.raises(OSError, match="interrupted migration"):
        restore(target, archive)
    assert target.fresh()
    assert db_path.read_bytes() == db_before
    assert not list(target.storage.glob("tmp*"))


def test_legacy_forecast_rejections_gain_source_on_staged_restore(tmp_path):
    source, _, _ = sample_project(tmp_path)
    forecast = source.observations / "forecasts.sqlite3"
    forecast.touch(mode=0o600)
    with closing(sqlite3.connect(forecast)) as db, db:
        db.execute("""CREATE TABLE forecast_rejections (
                      signal_id TEXT, received_at TEXT, reason TEXT, raw TEXT,
                      PRIMARY KEY (signal_id, received_at, reason, raw))""")
        db.execute("INSERT INTO forecast_rejections VALUES (?, ?, ?, ?)",
                   ("signal", "2026-01-05T07:00:00+00:00", "synthetic input invalid", "{}"))
    archive = tmp_path / "legacy-weather.zip"
    backup(source, archive)
    target = ProjectData(tmp_path / "target" / ".storage", "target")
    restore(target, archive)
    with closing(sqlite3.connect(target.observations / "forecasts.sqlite3")) as db:
        assert db.execute("SELECT signal_id, source FROM forecast_rejections").fetchall() == [("signal", None)]
    with closing(sqlite3.connect(forecast)) as db:
        assert {row[1] for row in db.execute("PRAGMA table_info(forecast_rejections)")} == {
            "signal_id", "received_at", "reason", "raw",
        }


def test_offline_actions_refuse_legacy_ha_lock(tmp_path):
    source, _, _ = sample_project(tmp_path)
    with (source.storage.parent / ".ha_run.lock").open("a+") as legacy:
        fcntl.flock(legacy.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ProjectBusy):
            backup(source, tmp_path / "old-core-running.zip")
        with pytest.raises(ProjectBusy):
            source.delete(source.entry_id)
        assert source.checkpoint.exists()


def _hass_for_storage(project):
    def complete_job(fn, *args):
        future = asyncio.get_running_loop().create_future()
        try:
            future.set_result(fn(*args))
        except Exception as error:
            future.set_exception(error)
        return future

    return SimpleNamespace(
        config=SimpleNamespace(path=lambda *parts: str(project.storage.parent.joinpath(*parts))),
        async_add_executor_job=complete_job,
        async_create_task=lambda coroutine, name: asyncio.create_task(coroutine, name=name),
    )


@pytest.mark.parametrize("version", [2, 3])
def test_failed_normal_storage_setup_preserves_earlier_journal_and_checkpoint(tmp_path, version):
    from custom_components.thermotwin.observe_live import LiveObserver
    from custom_components.thermotwin.runtime import SimulationCheckpoint, SimulationRuntime

    source, _, _ = sample_project(tmp_path)
    db_file = source.observations / "observe.sqlite3"
    if version == 2:
        with closing(sqlite3.connect(db_file)) as db:
            db.execute("DROP TABLE mapping_versions")
            db.execute("PRAGMA user_version = 2")
    (source.observations / "meters.sqlite3").write_bytes(b"corrupt synthetic meter file")
    old_db = db_file.read_bytes()
    old_checkpoint = source.checkpoint.read_bytes()
    hass = _hass_for_storage(source)
    checkpoint = SimulationCheckpoint(hass, source.entry_id)
    observer = LiveObserver(hass, source.entry_id)
    with pytest.raises(sqlite3.DatabaseError):
        asyncio.run(SimulationRuntime.async_restore(hass, checkpoint, prepare_storage=observer.async_prepare_storage))
    assert db_file.read_bytes() == old_db
    assert source.checkpoint.read_bytes() == old_checkpoint


def test_confirmed_decision_retention_prunes_live_and_both_checkpoints_in_standby(tmp_path):
    from custom_components.thermotwin.runtime import SimulationCheckpoint, SimulationRuntime

    project = ProjectData(tmp_path / "site" / ".storage", "standby")
    with project.acquire():
        sim = Simulation()
        sim._seconds = 60 * 86400
        sim._now = sim._epoch + timedelta(seconds=sim._seconds)
        old = {"at": sim._epoch.isoformat(), "action": "old", "previous": {}, "current": {}}
        current = {"at": sim._now.isoformat(), "action": "current", "previous": {}, "current": {}}
        sim._audit = (old, current)
        data = {"simulation": sim.export_state(), "automatic": False, "revision": 7, "reset_programs": {}}
        atomic_json(project.checkpoint, envelope(project.key, data))
        atomic_json(project.trip, envelope(project.key, data | {"revision": 8}))

        async def reduce_retention():
            runtime = object.__new__(SimulationRuntime)
            runtime.hass = _hass_for_storage(project)
            runtime._checkpoint = SimulationCheckpoint(runtime.hass, project.entry_id)
            runtime._simulation = sim
            runtime._retiring = runtime._maintenance_error = False
            runtime._maintenance_lock, runtime._priority_lock, runtime._lock = (asyncio.Lock() for _ in range(3))
            publications = []
            runtime._publish_snapshot = publications.append
            original = project.status()["retention"]
            status = await runtime.async_project_data("retention", {
                "expected": original, "retention": original | {"decision_days": 10}, "confirm_reduction": True,
            })
            assert status["retention"]["decision_days"] == 10
            assert len(publications) == 1

        asyncio.run(reduce_retention())
        assert sim._audit == (current,)
        for path, revision in ((project.checkpoint, 7), (project.trip, 8)):
            saved = read_checkpoint(path, project.key)
            assert saved["revision"] == revision
            assert saved["automatic"] is False
            assert saved["simulation"]["operator_audit"] == [current]


def test_diagnostics_discloses_only_fixed_projection_and_capacity(tmp_path):
    source, _, _ = sample_project(tmp_path)
    report = diagnostics(source)
    encoded = json.dumps(report)
    for secret in ("secret_room", "Secret room name", "api-token", "private-", "personal-address", source.entry_id):
        assert secret not in encoded
    assert report["rooms"] == [{"id": "room-1"}, {"id": "room-2"}]
    assert report["observed_bindings"] == 1
    assert report["model_configured"] is True
    assert report["storage"]["bytes"] > 0
    assert report["storage"]["retention"] == {"raw_days": 365, "decision_days": 90, "quality_days": 730}


def test_default_retention_and_policy_cas_at_simulated_cutoffs(tmp_path):
    source, recorder, _ = sample_project(tmp_path)
    store = ObserveStore(source.observations / "observe.sqlite3")
    now = datetime(2026, 12, 4, tzinfo=timezone.utc)

    def event(age):
        at = utc_text(now - timedelta(days=age))
        return {"source": "private-source", "signal_id": "private-signal", "entity_id": "sensor.secret_room",
                "event_at": at, "received_at": at, "origin": "observed", "source_kind": "ha_rest",
                "state": "20", "quality": "measured"}

    keep, expired, forgotten = store.append_events(event(age) for age in (365, 366, 731))
    maintain(source, now, now=now)
    assert store.raw_event(keep) is not None
    assert store.raw_event(expired) is None
    assert store.raw_event(forgotten) is None
    assert diagnostics(source)["archived_observation_quality"]["measured"] == 1
    with closing(sqlite3.connect(store.path)) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
    maintain(source, now + timedelta(days=365), now=now + timedelta(days=365))
    assert diagnostics(source)["archived_observation_quality"]["measured"] == 1

    settings = source.status()["retention"]
    request = {"expected": settings, "retention": {**settings, "raw_days": 30}, "confirm_reduction": False}
    with pytest.raises(ValueError, match="requires confirmation"):
        source.set_policy(request)
    source.set_policy({**request, "confirm_reduction": True})
    with pytest.raises(ValueError, match="settings have changed"):
        source.set_policy({**request, "confirm_reduction": True})
    assert source.policy() == Retention(raw_days=30)
    assert recorder.read_bytes() == b"untouched recorder"

    state = {"epoch_utc": utc_text(now - timedelta(days=100)), "seconds": 86400 * 100,
             "operator_audit": [{"at": utc_text(now - timedelta(days=days))} for days in (91, 90)]}
    trim_decisions(state, Retention())
    assert state["operator_audit"] == [{"at": utc_text(now - timedelta(days=90))}]


def _learning_sample(at):
    return LearningSample(ModelObservation(at, air_c={"main": 20, "neighbor": 20}),
                          ThermalControls(False, {}), ThermalDisturbances(outdoor_c=10, supply_c=33),
                          source_status="synthetic")


def _learning_hours(start, days):
    return (_learning_sample(start + timedelta(hours=hour)) for hour in range(days * 24 + 1))


@pytest.mark.parametrize("legacy", [False, True])
def test_learning_reference_cannot_slide_after_retention_or_restore(tmp_path, legacy):
    project, _, sim = sample_project(tmp_path)
    learning = sim._model_lab.learning
    generation, profile = learning.generation, learning.profile
    journal = LearningJournal(project.learning)
    start = sim._now
    journal.append(generation, _learning_hours(start, 30))
    frozen = None
    if legacy:
        # A previous release's journal holds samples but has no anchor table.
        with closing(sqlite3.connect(project.learning)) as db, db:
            db.execute("DROP TABLE reference_anchors")
    else:
        frozen = journal.manifest(generation, profile, start + timedelta(days=30)).reference
        assert frozen.start == start
    # There is enough newer data to fit again if the reference silently slides.
    recent = start + timedelta(days=370)
    now = recent + timedelta(days=30)
    journal.append(generation, _learning_hours(recent, 30))
    maintain(project, now, now=now)
    stats = journal.stats(generation, now)
    assert stats["first"] == utc_text(recent).replace(".000000Z", "Z")
    assert stats["samples"] == 30 * 24 + 1
    assert stats["reference_status"] == EXPIRED_REFERENCE
    with pytest.raises(ValueError, match=EXPIRED_REFERENCE):
        journal.manifest(generation, profile, now)
    with closing(sqlite3.connect(project.learning)) as db:
        anchor, block_id = db.execute(
            "SELECT start_at, block_id FROM reference_anchors WHERE generation = ?", (generation,)
        ).fetchone()
        assert datetime.fromisoformat(anchor) == start
        assert block_id == (frozen.block_id if frozen else None)

    archive = tmp_path / "model-project.zip"
    backup(project, archive)
    target = ProjectData(tmp_path / "restored" / ".storage", "restored")
    restore(target, archive)
    reopened = LearningJournal(target.learning)
    with pytest.raises(ValueError, match=EXPIRED_REFERENCE):
        reopened.manifest(generation, profile, now)
    reopened.append("new-generation", _learning_hours(recent, 30))
    assert reopened.manifest("new-generation", profile, now).reference.start == recent


def test_learning_rejects_late_evidence_changes_within_pinned_window(tmp_path):
    project, _, sim = sample_project(tmp_path)
    learning = sim._model_lab.learning
    journal = LearningJournal(project.learning)
    start = sim._now
    end = start + timedelta(days=30)
    journal.append(learning.generation, _learning_hours(start, 30))
    original = journal.manifest(learning.generation, learning.profile, end)
    journal.append(learning.generation, [_learning_sample(start - timedelta(hours=2))])
    assert journal.manifest(learning.generation, learning.profile, end).reference.block_id == original.reference.block_id
    journal.append(learning.generation, [_learning_sample(start + timedelta(minutes=30))])
    with pytest.raises(ValueError, match=CHANGED_REFERENCE):
        journal.manifest(learning.generation, learning.profile, end)


def test_learning_manifest_and_retention_are_serialized(tmp_path, monkeypatch):
    project, _, sim = sample_project(tmp_path)
    learn = sim._model_lab.learning
    journal = LearningJournal(project.learning)
    start = sim._now
    end = start + timedelta(days=30)
    journal.append(learn.generation, _learning_hours(start, 30))
    pin_entered, release_pin, prune_started = Event(), Event(), Event()
    pin = journal._pin_reference

    def held_pin(*args):
        pin(*args)
        pin_entered.set()
        assert release_pin.wait(4)

    def prune():
        prune_started.set()
        LearningJournal(project.learning).prune(start + timedelta(hours=1))

    monkeypatch.setattr(journal, "_pin_reference", held_pin)
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending_manifest = pool.submit(journal.manifest, learn.generation, learn.profile, end)
        assert pin_entered.wait(4)
        try:
            pending_prune = pool.submit(prune)
            assert prune_started.wait(4)
        finally:
            release_pin.set()
        old = pending_manifest.result(timeout=4)
        pending_prune.result(timeout=4)
    assert old.reference.start == start
    assert old.reference.samples[0].at == start
    with pytest.raises(ValueError, match=EXPIRED_REFERENCE):
        journal.manifest(learn.generation, learn.profile, end)


def test_retention_rollback_keeps_evidence_and_unexpired_anchor_together(tmp_path):
    project, _, sim = sample_project(tmp_path)
    journal = LearningJournal(project.learning)
    learning = sim._model_lab.learning
    generation, profile = learning.generation, learning.profile
    start = sim._now
    end = start + timedelta(days=30)
    journal.append(generation, _learning_hours(start, 30))
    frozen = journal.manifest(generation, profile, end).reference
    with closing(sqlite3.connect(project.learning)) as db, db:
        db.execute("""CREATE TRIGGER test_interrupt_expiry BEFORE DELETE ON samples BEGIN
                      SELECT RAISE(ABORT, 'simulated retention write failure'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="simulated retention write failure"):
        journal.prune(start + timedelta(hours=1))
    assert journal.stats(generation, end)["reference_status"] == "frozen"
    assert journal.manifest(generation, profile, end).reference.block_id == frozen.block_id
