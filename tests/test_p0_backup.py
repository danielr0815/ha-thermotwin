"""Exercise passive project archives and isolation from Recorder and simulation."""

import asyncio
from contextlib import closing
from functools import partial
import hashlib
import json
import sqlite3
from types import MappingProxyType
from zipfile import ZipFile

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant

from custom_components.thermotwin import room_forecast
from custom_components.thermotwin.observe_forecast import ForecastArchive
from custom_components.thermotwin.observe_live import LiveObserver
from custom_components.thermotwin.observe_meter import MeterJournal
from custom_components.thermotwin.observe_store import ObserveStore
from custom_components.thermotwin.project_backup import backup, restore
from custom_components.thermotwin.project_data import ProjectData, Retention
from scripts import ha_demo
from test_primary_storage import PROFILE as SCHEMA_TWO_PROFILE


@pytest.fixture
def passive_project(tmp_path):
    project = ProjectData(tmp_path / "source" / ".storage", "source")
    with project.acquire():
        project.observations.mkdir(mode=0o700)
    store = ObserveStore(project.observations / "observe.sqlite3")
    store.initialize_room_forecasts()
    ForecastArchive(project.observations / "forecasts.sqlite3")
    MeterJournal(project.observations / "meters.sqlite3")
    return project, store


SCHEMA_ONE_PROFILE = {
    "schema_version": 1, "pump": "switch.pump", "outdoor": "sensor.outdoor",
    "zones": {"room": {"name": "Room", "indoor": "sensor.room", "neighbor": "sensor.neighbor",
                       "windows": [], "valves": {"number.valve": 1}, "models": {"1": {"slope": 1}}}},
}


@pytest.mark.parametrize("raw_profile", [SCHEMA_ONE_PROFILE, SCHEMA_TWO_PROFILE], ids=["schema-1", "schema-2"])
def test_observe_roundtrip_loads_passive_ha_entry_with_its_private_data(tmp_path, passive_project, raw_profile):
    project, store = passive_project
    anchor = "2026-01-08T11:00:00+00:00"
    target_end = "2026-01-08T12:00:00+00:00"
    optional = "sensor.optional_outdoor"
    if raw_profile["schema_version"] == 2:
        raw_profile = raw_profile | {"fallback_outdoor": optional}
    profile = room_forecast.validate_profile(raw_profile)
    store.put_mappings([
        {"source": "ha-local", "origin": "observed", "signal_id": entity, "entity_id": entity,
         "kind": kind, "enabled": True, "live": True,
         "value_type": "binary" if entity.startswith(("switch.", "binary_sensor.")) else "continuous"}
        for entity, kind in room_forecast.required_entities(profile).items()
        if entity != optional
    ])
    profile = room_forecast.bind_profile(profile, store.mappings())
    assert optional not in profile["signal_ids"]
    store.put_room_forecast_profile(profile)
    zone = next(iter(profile["zones"]))
    old_entity = profile["zones"][zone]["indoor"]
    indoor = next(binding for binding in store.mappings() if binding["entity_id"] == old_entity)
    store.put_mappings([dict(indoor, entity_id="sensor.renamed_room", config_version=2,
                             effective_from=anchor, aliases=[{"entity_id": old_entity, "until": anchor}])])
    bindings = store.mappings()
    store.save_room_forecast_tick([
        {"zone": zone, "horizon": 1, "anchor": anchor, "target_start": anchor, "target_end": target_end,
         "predicted": 21, "measured_entity": old_entity, "signal_id": indoor["signal_id"]},
    ], [(zone, 1, anchor, 20.9, False)], anchor)
    weather = ForecastArchive(project.observations / "forecasts.sqlite3")
    weather.append({"signal_id": "weather", "source": "ha-local", "received_at": anchor,
                    "valid_at": target_end, "value": 10, "unit": "°C"})
    MeterJournal(project.observations / "meters.sqlite3").record({
        "meter_id": "meter", "measurement_boundary": "dwelling_import", "action": "reading",
        "timestamp": anchor, "cumulative_energy_kwh": 123, "display_resolution": 0.1,
    })
    default_policy = project.status()["retention"]
    project.set_policy({"expected": default_policy, "retention": default_policy | {"raw_days": 90},
                        "confirm_reduction": True})
    recorder = project.storage.parent / "home-assistant_v2.db"
    recorder.write_bytes(b"separately managed Recorder")
    archive = tmp_path / "passive.zip"
    backup(project, archive)
    assert archive.stat().st_mode & 0o777 == 0o600
    with ZipFile(archive) as saved:
        manifest = json.loads(saved.read("manifest.json"))
        assert manifest["mode"] == "observe"
        assert set(saved.namelist()) == {"manifest.json", "observe.sqlite3", "forecasts.sqlite3",
                                       "meters.sqlite3", "retention.json"}
    assert recorder.read_bytes() == b"separately managed Recorder"

    directory = tmp_path / "isolated"
    directory.mkdir()
    config = ha_demo.prepare(directory, serve=False)
    target = ProjectData(directory / ".storage", "recovered")
    restore(target, archive)
    assert target.policy() == Retention(raw_days=90)
    assert not target.checkpoint.exists()
    assert not target.learning.exists()
    assert not (directory / recorder.name).exists()
    with pytest.raises(FileExistsError):
        restore(target, archive)
    with pytest.raises(FileExistsError):
        backup(project, archive)
    with pytest.raises(ValueError, match="requires an OBSERVE config entry"):
        target.acquire(active=True, observe_only=False)

    async def open_restored_entry():
        hass = HomeAssistant(str(directory))
        try:
            await ha_demo.setup_core(hass, config, serve=False)
            entry = ConfigEntry(
                domain="thermotwin", entry_id=target.entry_id, data={"mode": "observe"},
                version=1, minor_version=1, title="Recovered observation", source=SOURCE_USER,
                unique_id=None, options={}, subentries_data=(), discovery_keys=MappingProxyType({}),
            )
            await hass.config_entries.async_add(entry)
            assert entry.state is ConfigEntryState.LOADED
            observer = entry.runtime_data
            assert isinstance(observer, LiveObserver) and observer.observe_only
            assert list(observer.bindings.values()) == bindings
            assert await hass.async_add_executor_job(observer.store.room_forecast_profile) == profile
            assert (await observer.async_room_forecast())["configured"]
            rows = await hass.async_add_executor_job(observer.store.room_forecast_rows, anchor)
            assert rows == store.room_forecast_rows(anchor)
            assert rows[0]["actual"] == 20.9 and rows[0]["settled"]
            current = await hass.async_add_executor_job(
                partial(observer.forecasts.as_of, "weather", anchor, target_end, source="ha-local")
            )
            assert current == weather.as_of("weather", anchor, target_end, source="ha-local")
            meters = await hass.async_add_executor_job(observer.meters.report)
            assert meters == MeterJournal(project.observations / "meters.sqlite3").report()
            assert not [state for state in hass.states.async_all() if "thermotwin" in state.entity_id]
        finally:
            await hass.async_stop(force=True)

    asyncio.run(open_restored_entry())
    backup(target, tmp_path / "second.zip")
    target.delete(target.entry_id)
    assert target.fresh()


@pytest.mark.parametrize("condition", ["untyped", "simulation_started", "simulation_data", "invalid_checkpoint",
                                       "missing_forecasts", "missing_meters", "orphaned_wal"])
def test_missing_checkpoint_does_not_infer_observe(tmp_path, passive_project, condition):
    project, store = passive_project
    if condition == "untyped":
        with closing(sqlite3.connect(store.path)) as db, db:
            db.execute("DROP TABLE room_forecast_ledger")
            db.execute("DROP TABLE room_forecast_config")
        expected = "initialized room forecast schema"
    elif condition == "simulation_started":
        with project.acquire(active=True, observe_only=False):
            pass
        expected = "simulation state"
    elif condition == "simulation_data":
        store.put_mappings([{"source": "simulation", "origin": "synthetic", "signal_id": "room",
                             "entity_id": "sensor.room", "kind": "room_temperature"}])
        expected = "simulation history"
    elif condition in {"missing_forecasts", "missing_meters", "orphaned_wal"}:
        missing = "meters.sqlite3" if condition == "missing_meters" else "forecasts.sqlite3"
        (project.observations / missing).unlink()
        expected = f"Missing OBSERVE journal: {missing}"
        if condition == "orphaned_wal":
            sidecar = project.observations / (missing + "-wal")
            sidecar.write_bytes(b"orphaned WAL evidence")
            expected = "Orphaned OBSERVE database sidecar"
    else:
        project.checkpoint.write_text("{}")
        expected = "Unsupported heating simulation checkpoint"
    before = store.path.read_bytes()
    archive = tmp_path / "invalid.zip"
    with pytest.raises(ValueError, match=expected):
        backup(project, archive)
    assert store.path.read_bytes() == before
    assert not archive.exists()
    if condition == "orphaned_wal":
        assert sidecar.read_bytes() == b"orphaned WAL evidence"


@pytest.mark.parametrize("tamper", ["checksum", "schema", "night_caps", "profile", "profile_without_pins", "unbound_profile",
                                    "invalid_binding", "inconsistent_binding", "empty_forecasts", "partial_meters",
                                    "partial_observe", "missing_database", "missing_forecasts", "missing_meters",
                                    "checkpoint", "version_one"])
def test_invalid_observe_archive_never_publishes_target(tmp_path, passive_project, tamper):
    project, store = passive_project
    archive = tmp_path / "passive.zip"
    backup(project, archive)
    with ZipFile(archive) as original:
        manifest = json.loads(original.read("manifest.json"))
        members = {name: original.read(name) for name in manifest["files"]}
    name = "observe.sqlite3"
    if tamper == "checksum":
        members[name] = bytes(len(members[name]))
        expected = "checksum"
    elif tamper in {"schema", "night_caps", "profile", "profile_without_pins", "unbound_profile", "invalid_binding",
                    "inconsistent_binding", "empty_forecasts", "partial_meters", "partial_observe"}:
        if tamper == "empty_forecasts":
            name = "forecasts.sqlite3"
        elif tamper == "partial_meters":
            name = "meters.sqlite3"
        path = project.observations / name
        if tamper == "empty_forecasts":
            path.write_bytes(b"")
            expected = "Incomplete OBSERVE journal schema"
        elif tamper in {"invalid_binding", "inconsistent_binding"}:
            store.put_mappings([{"source": "ha-local", "origin": "observed", "signal_id": "signal",
                                 "entity_id": "sensor.room", "kind": "room_temperature", "enabled": True}])
        with closing(sqlite3.connect(path)) as db, db:
            if tamper == "schema":
                db.execute("PRAGMA user_version=999")
                expected = "unsupported OBSERVE database version"
            elif tamper == "night_caps":
                db.execute("INSERT INTO room_night_caps VALUES (1, '[]')")
                expected = "Invalid SHADOW night zones"
            elif tamper == "profile":
                db.execute("INSERT INTO room_forecast_config VALUES (1, '[]')")
                expected = "Invalid OBSERVE forecast profile"
            elif tamper == "invalid_binding":
                db.execute("UPDATE mappings SET data = '[]'")
                expected = "Invalid persisted OBSERVE binding"
            elif tamper == "inconsistent_binding":
                db.execute("UPDATE mappings SET data = json_set(data, '$.entity_id', 'sensor.wrong')")
                expected = "Invalid persisted OBSERVE binding history"
            elif tamper in {"partial_meters", "partial_observe"}:
                db.execute("DROP TABLE confirmations" if tamper == "partial_meters" else "DROP TABLE coverage")
                expected = "Incomplete OBSERVE journal schema"
        if tamper in {"profile_without_pins", "unbound_profile"}:
            profile = room_forecast.validate_profile(SCHEMA_ONE_PROFILE)
            expected = "Invalid OBSERVE forecast profile signals"
            if tamper == "unbound_profile":
                profile["signal_ids"] = {entity: entity for entity in room_forecast.required_entities(profile)}
                expected = "Missing or ambiguous OBSERVE bindings"
            store.put_room_forecast_profile(profile)
        members[name] = path.read_bytes()
        before = members[name]
        with pytest.raises(ValueError, match=expected):
            backup(project, tmp_path / "refused-source.zip")
        assert path.read_bytes() == before
        assert not (tmp_path / "refused-source.zip").exists()
        manifest["files"][name] = {"sha256": hashlib.sha256(members[name]).hexdigest(), "bytes": len(members[name])}
    elif tamper in {"missing_database", "missing_forecasts", "missing_meters"}:
        name = {"missing_database": "observe.sqlite3", "missing_forecasts": "forecasts.sqlite3",
                "missing_meters": "meters.sqlite3"}[tamper]
        del members[name], manifest["files"][name]
        expected = "Unexpected OBSERVE backup contents"
    elif tamper == "checkpoint":
        members["checkpoint.json"] = b"{}"
        expected = "Unexpected OBSERVE backup contents"
    else:
        manifest["version"] = 1
        del manifest["mode"]
        expected = "checkpoint is missing"
    invalid = tmp_path / "invalid.zip"
    with ZipFile(invalid, "w") as modified:
        modified.writestr("manifest.json", json.dumps(manifest))
        for name, payload in members.items():
            modified.writestr(name, payload)

    target = ProjectData(tmp_path / "target" / ".storage", "restored")
    before = store.path.read_bytes()
    with pytest.raises(ValueError, match=expected):
        restore(target, invalid)
    assert target.fresh()
    assert not list(target.storage.glob("tmp*"))
    assert store.path.read_bytes() == before


def test_private_cold_samples_roundtrip_migration_and_rejection(tmp_path, passive_project):
    from test_room_cold import _learning, _sample
    from test_room_thermal import NOW, HOUR

    project, store = passive_project
    profile = room_forecast.validate_profile(_learning())
    store.put_mappings([
        dict(source="ha-local", origin="observed", signal_id=e, entity_id=e, kind=k, enabled=True,
             live=True, value_type="binary" if k == "window_contact" else "continuous")
        for e, k in room_forecast.required_entities(profile).items()
    ])
    cfg = room_forecast.bind_profile(profile, store.mappings())
    store.put_room_forecast_profile(cfg)
    row = _sample()
    store.save_cold_samples(cfg, [row], NOW + HOUR)
    for label in ("learned", "legacy"):
        if label == "legacy":
            with closing(sqlite3.connect(store.path)) as db, db:
                db.execute("DROP TABLE room_cold_samples")
        archive = tmp_path / f"{label}.zip"
        backup(project, archive)
        target = ProjectData(tmp_path / label / ".storage", label)
        restore(target, archive)
        restored = ObserveStore(target.observations / "observe.sqlite3")
        assert restored.cold_samples(strict=True) == ([row] if label == "learned" else [])
        assert restored.room_forecast_profile() == cfg
        assert restored.path.stat().st_mode & 0o777 == 0o600
    store.initialize_room_forecasts()
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("INSERT INTO room_cold_samples VALUES ('loop', 'invalid', '{}')")
    bad = tmp_path / "rejected.zip"
    with pytest.raises(ValueError, match="cold-start"):
        backup(project, bad)
    assert not bad.exists()


def test_private_program_restore_without_external_targets(tmp_path, passive_project):
    from test_comfort import _start, _state
    from test_shadow_schedule import _scheduled_profile

    project, store = passive_project
    profile = room_forecast.validate_profile(_scheduled_profile())
    store.put_mappings([
        dict(source="ha-local", origin="observed", signal_id=e, entity_id=e, kind=k, enabled=True,
             live=True, value_type="binary" if k == "window_contact" else "continuous")
        for e, k in room_forecast.required_entities(profile).items()
    ])
    store.put_room_forecast_profile(room_forecast.bind_profile(profile, store.mappings()))
    state = _start(_state())
    store.save_comfort(state)
    for label in ("configured", "old"):
        if label == "old":
            with closing(sqlite3.connect(store.path)) as db, db:
                db.execute("DROP TABLE room_comfort")
        archive = tmp_path / f"{label}.zip"
        backup(project, archive)
        target = ProjectData(tmp_path / label / ".storage", label)
        restore(target, archive)
        restored = ObserveStore(target.observations / "observe.sqlite3")
        assert restored.comfort_state() == (state if label == "configured" else None)
    store.initialize_room_forecasts()
    from copy import deepcopy

    orphan = deepcopy(state)
    orphan["config"]["zones"]["unbound"] = dict(points=[], presets=[])
    store.save_comfort(orphan)
    with pytest.raises(ValueError, match="Inconsistent SHADOW program bindings"):
        backup(project, tmp_path / "orphan.zip")
    assert not (tmp_path / "orphan.zip").exists()
    state["active"][next(iter(state["active"]))]["entity_id"] = "switch.relay"
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("INSERT OR REPLACE INTO room_comfort VALUES (1, ?)", (json.dumps(state),))
    with pytest.raises(ValueError):
        backup(project, tmp_path / "unsafe.zip")
    assert not (tmp_path / "unsafe.zip").exists()


def test_night_limits_validate_before_export_and_restore_old_schema(tmp_path, passive_project):
    project, store = passive_project
    stamp = "2026-01-02T22:00:00Z"
    caps = {"a": {stamp: 19.15}}
    for invalid in ([], {"a": []}, {"a": {stamp: True}}, {"a": {stamp: float("nan")}},
                    {"a": {"2026-02-31T22:00:00Z": 19.15}}):
        with pytest.raises(ValueError):
            store.save_night_caps(invalid)
    store.save_night_caps(caps)
    for name in ("configured", "old"):
        if name == "old":
            with closing(sqlite3.connect(store.path)) as db, db:
                db.execute("DROP TABLE room_night_caps")
        archive = tmp_path / f"{name}.zip"
        backup(project, archive)
        target = ProjectData(tmp_path / name / ".storage", name)
        restore(target, archive)
        assert ObserveStore(target.observations / "observe.sqlite3").night_caps() == (
            caps if name == "configured" else {}
        )
    store.initialize_room_forecasts()
    for payload in ("{", "[]", '{"a":{"invalid":20}}'):
        with closing(sqlite3.connect(store.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO room_night_caps VALUES (1, ?)", (payload,))
        with pytest.raises(ValueError):
            backup(project, tmp_path / "invalid.zip")
        assert not (tmp_path / "invalid.zip").exists()
