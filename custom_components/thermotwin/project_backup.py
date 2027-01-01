"""Offline, versioned project backup and atomic restoring into an empty project."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
from contextlib import closing
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from . import room_forecast
from .learning_history import LearningJournal
from .model_archive import ModelForecastArchive
from .observe_forecast import ForecastArchive
from .observe_meter import MeterJournal
from .observe_store import ObserveStore, _mapping
from .project_checkpoint import decode_checkpoint, envelope, prepare_restore, read_checkpoint
from .project_data import (
    DATABASES, OBSERVE_JOURNALS, OBSERVE_RESTORE_MARKER, OBSERVE_RESTORE_METADATA, SIDECARS,
    ProjectData, Retention, atomic_json, ensure_regular, sync_directory,
)

_ARCHIVE_VERSION = 1
_OBSERVE_ARCHIVE_VERSION = 2
_MANIFEST = "manifest.json"
_OBSERVE_FILES = {*OBSERVE_JOURNALS, "retention.json"}
_SCAN_TABLES = {"room_installation", "room_training_blocks"}
_ROOM_FORECAST_TABLES = {"room_forecast_config", "room_forecast_ledger"}
_SQLITE_TABLES = {
    "observe.sqlite3": {"mappings", "mapping_versions", "events", "event_streams", "raw_inputs",
                        "event_inputs", "additional_observations", "import_blocks", "inventories", "coverage",
                        "observation_daily_counts", "room_cold_samples", "room_comfort", "room_night_caps", *_SCAN_TABLES, *_ROOM_FORECAST_TABLES},
    "forecasts.sqlite3": {"forecasts", "forecast_rejections"},
    "meters.sqlite3": {"readings", "discontinuities", "alternatives", "confirmations"},
    "model_forecasts.sqlite3": {"model_forecasts"},
    "learning.sqlite3": {"samples", "reference_anchors"},
}


def _db_open(path: Path, *, writable=False):
    mode = "rw" if writable else "ro"
    return sqlite3.connect(f"{path.absolute().as_uri()}?mode={mode}", uri=True)


def _schema(path: Path, name: str):
    """Check integrity and only accept ordinary schema objects in known project tables."""
    with closing(_db_open(path)) as db:
        db.execute("PRAGMA trusted_schema = OFF")
        objects = db.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema").fetchall()
        allowed = _SQLITE_TABLES[name]
        for kind, object_name, table, sql in objects:
            if (kind not in {"table", "index"} or table not in allowed
                    or kind == "table" and not sql.upper().startswith("CREATE TABLE ")):
                raise ValueError(f"Unexpected schema in {name}")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError(f"Corrupt database: {name}")
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError(f"Invalid database relations: {name}")
        return (
            db.execute("PRAGMA user_version").fetchone()[0],
            {object_name: tuple(db.execute("SELECT * FROM pragma_table_xinfo(?)", (object_name,)))
             for kind, object_name, _, _ in objects if kind == "table"},
        )


def _initialize_db(path: Path, name: str) -> None:
    if name == "learning.sqlite3":
        with closing(LearningJournal(path)._open()):
            pass
    else:
        constructor = {
            "observe.sqlite3": ObserveStore,
            "forecasts.sqlite3": ForecastArchive,
            "meters.sqlite3": MeterJournal,
            "model_forecasts.sqlite3": ModelForecastArchive,
        }[name]
        store = constructor(path)
        if name == "observe.sqlite3":
            with store._connection(write=True) as db:
                store._prepare_retention_schema(db)


def _schema_signature(path: Path, name: str):
    version, tables = _schema(path, name)
    # ForecastArchive historically appended 'source' using ALTER TABLE; column order
    # still matches the canonical contract after migration.
    with closing(_db_open(path)) as db:
        structures = {}
        for table, columns in tables.items():
            keys = tuple(db.execute("SELECT * FROM pragma_foreign_key_list(?)", (table,)))
            indices = frozenset(
                (unique, origin, partial, tuple(row[2] for row in
                    db.execute("SELECT * FROM pragma_index_info(?)", (index_name,))))
                for _, index_name, unique, origin, partial
                in db.execute("SELECT * FROM pragma_index_list(?)", (table,))
            )
            structures[table] = (columns, keys, indices)
    return version, structures


def _validate_migration(path: Path, name: str, scratch: Path, *, observe_only=False) -> None:
    version, tables = _schema(path, name)
    if name != "observe.sqlite3" and version != 0:
        raise ValueError(f"Unsupported database version: {name}")
    has_room_forecasts = bool(_ROOM_FORECAST_TABLES & tables.keys())
    if has_room_forecasts and not _ROOM_FORECAST_TABLES <= tables.keys():
        raise ValueError("Incomplete room forecast schema")
    if observe_only:
        if name == "observe.sqlite3" and not has_room_forecasts:
            raise ValueError("OBSERVE backup requires an initialized room forecast schema")
        required = _SQLITE_TABLES[name] - _SCAN_TABLES - {"observation_daily_counts", "room_cold_samples", "room_comfort", "room_night_caps"}
        if not required <= tables.keys():
            raise ValueError(f"Incomplete OBSERVE journal schema: {name}")
    current = scratch / name
    # Migrate only the extracted copy. A failed DDL or consistency check leaves the
    # last released source and the empty destination untouched.
    _initialize_db(path, name)
    _initialize_db(current, name)
    if has_room_forecasts:
        for database in (path, current):
            ObserveStore(database).initialize_room_forecasts()
    if _schema_signature(path, name) != _schema_signature(current, name):
        raise ValueError(f"Incompatible database columns or constraints: {name}")


def _validate_presence_binding(binding):
    expected = {"presence_contact": ("binary_sensor", "binary"), "presence_state": ("sensor", "continuous")}
    if binding["kind"] in expected:
        domain, value_type = expected[binding["kind"]]
        for item in (binding, *binding.get("aliases", ())):
            if (not item["entity_id"].startswith(domain + ".")
                    or not room_forecast.ENTITY_PATTERN.fullmatch(item["entity_id"])
                    or binding.get("value_type") != value_type):
                raise ValueError("Invalid presence binding")


def _validated_observe_bindings(db) -> dict[str, dict]:
    bindings = {}
    for table in ("mappings", "mapping_versions"):
        current = table == "mappings"
        identity = "source, signal_id" if current else "source, signal_id, config_version, effective_from"
        fields = identity.split(", ")
        for *key, encoded in db.execute(f"SELECT {identity}, data FROM {table}"):
            try:
                binding = json.loads(encoded)
                if not isinstance(binding, dict):
                    raise ValueError("Expected a binding object")
                if ([binding[field] for field in fields] != key or _mapping(binding) != binding
                        or "effective_from" not in binding):
                    raise ValueError("Inconsistent binding metadata")
                if binding.get("origin") == "synthetic":
                    raise ValueError("Synthetic binding")
                if binding["source"] != room_forecast.SOURCE:
                    continue
                if (type(binding.get("enabled")) is not bool or binding.get("origin") != "observed"
                        or not room_forecast.ENTITY_PATTERN.fullmatch(binding["entity_id"])):
                    raise ValueError("Invalid live observation binding")
                _validate_presence_binding(binding)
                registry_id = binding.get("registry_id")
                age = binding.get("max_age_seconds")
                if (registry_id is not None and not isinstance(registry_id, str)
                        or age is not None and (type(age) not in (int, float) or not isfinite(age) or age <= 0)):
                    raise ValueError("Invalid binding options")
            except (TypeError, ValueError, KeyError, AttributeError, OverflowError) as error:
                raise ValueError("Invalid persisted OBSERVE binding") from error
            if current:
                bindings[binding["signal_id"]] = binding
    if db.execute("""
        SELECT 1 FROM mappings AS current
        WHERE current.data IS NOT (
            SELECT revision.data FROM mapping_versions AS revision
            WHERE revision.source = current.source AND revision.signal_id = current.signal_id
            ORDER BY config_version DESC LIMIT 1
        ) LIMIT 1
    """).fetchone():
        raise ValueError("Invalid persisted OBSERVE binding history")
    return bindings


def _validate_observe_profile(profile, bindings) -> None:
    if profile is None:
        return
    if not isinstance(profile, dict) or type(profile.get("schema_version", 1)) is not int:
        raise ValueError("Invalid OBSERVE forecast profile")
    # Version 1 was normalized without a stored schema_version.
    normalized = room_forecast.validate_profile({"schema_version": 1, **profile})
    stored = {key: value for key, value in profile.items() if key != "signal_ids"}
    if stored.get("schema_version") == 1:
        stored.pop("schema_version")
    if stored != normalized:
        raise ValueError("Invalid persisted OBSERVE forecast profile")
    roles = room_forecast.required_entities(normalized)
    signals = profile.get("signal_ids")
    if (not isinstance(signals, dict) or signals.keys() - roles.keys()
            or any(not isinstance(signal, str) or not signal.strip() for signal in signals.values())
            or len(set(signals.values())) != len(signals)):
        raise ValueError("Invalid OBSERVE forecast profile signals")

    # Check the saved identities without rebinding by name. Disabled inputs can
    # remain pinned, and missing optional inputs are accepted by bind_profile.
    pinned = []
    for entity, signal in signals.items():
        if (binding := bindings.get(signal)) is not None:
            if binding["kind"] != roles[entity]:
                raise ValueError("Invalid OBSERVE forecast profile binding role")
            _validate_presence_binding(binding)
            pinned.append(dict(binding, enabled=True))
    if room_forecast.bind_profile(normalized, pinned, previous=profile)["signal_ids"] != signals:
        raise ValueError("Invalid OBSERVE forecast profile signals")


def _validate_observe_data(paths: dict[str, Path]) -> None:
    """Check passive provenance and the persisted inputs consumed by the observer."""
    observe = paths["observe.sqlite3"]
    with closing(_db_open(observe)) as db:
        for table in ("mappings", "mapping_versions", "events", "event_streams", "import_blocks",
                      "inventories", "coverage"):
            if db.execute(f"SELECT 1 FROM {table} WHERE source = 'simulation' LIMIT 1").fetchone():
                raise ValueError("OBSERVE backup cannot contain simulation history")
        for table in ("events", "event_streams", "observation_daily_counts"):
            if db.execute(f"SELECT 1 FROM {table} WHERE origin = 'synthetic' LIMIT 1").fetchone():
                raise ValueError("OBSERVE backup cannot contain synthetic observations")
        bindings = _validated_observe_bindings(db)
    _validate_observe_profile(ObserveStore(observe).room_forecast_profile(), bindings)
    from .comfort import apply, initial, validate
    from .installation_store import validate_archive

    validate_archive(ObserveStore(observe))

    programs = ObserveStore(observe).comfort_state()
    if programs is not None:
        validate(programs)
        profile = ObserveStore(observe).room_forecast_profile()
        if initial(profile, programs["timezone"], programs) != programs:
            raise ValueError("Inconsistent SHADOW program bindings")
        if profile and profile.get("schema_version") == 2:
            apply(profile, programs)
    ObserveStore(observe).cold_samples(strict=True)
    ObserveStore(observe).night_caps()
    with closing(_db_open(paths["forecasts.sqlite3"])) as db:
        if (db.execute("SELECT 1 FROM forecasts WHERE source = 'simulation' OR origin = 'synthetic' LIMIT 1")
                .fetchone() or db.execute(
                    "SELECT 1 FROM forecast_rejections WHERE source = 'simulation' LIMIT 1").fetchone()):
            raise ValueError("OBSERVE backup cannot contain simulation forecasts")


def _digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _backup_db(path: Path, target: Path) -> None:
    for suffix in SIDECARS:
        ensure_regular(path.with_name(path.name + suffix))
    target.touch(mode=0o600)
    with closing(_db_open(path)) as source, closing(_db_open(target, writable=True)) as snapshot:
        source.backup(snapshot)
        snapshot.execute("PRAGMA journal_mode = DELETE")


def _require_observe_journals(paths: dict[str, Path], selected: dict[str, Path]) -> None:
    for name in OBSERVE_JOURNALS:
        path = paths[name]
        if name not in selected:
            if any(ensure_regular(path.with_name(path.name + suffix)) for suffix in SIDECARS):
                raise ValueError(f"Orphaned OBSERVE database sidecar: {name}")
            raise ValueError(f"Missing OBSERVE journal: {name}")
        if not path.stat().st_size:
            raise ValueError(f"Incomplete OBSERVE journal schema: {name}")


def backup(project: ProjectData, destination: Path) -> None:
    """Snapshot exactly the known private project files and publish without overwrite."""
    if destination.resolve().is_relative_to(project.storage.parent.resolve()):
        raise ValueError("Store the backup outside the Home Assistant configuration directory")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Heating backup already exists at the target")
    with project.offline(), TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp)
        paths = project.project_files()
        checkpoint = paths["checkpoint.json"]
        observe_only = not ensure_regular(checkpoint)
        if observe_only:
            project.require_observe_candidate()
        else:
            if project.is_observe_restore():
                raise ValueError("Restored OBSERVE project cannot contain a simulation checkpoint")
            decode_checkpoint(read_checkpoint(checkpoint, project.key), restart=False)
        selected = {name: path for name, path in paths.items() if ensure_regular(path)}
        if observe_only:
            _require_observe_journals(paths, selected)
        snapshots = {}
        scratch = staging / "schema"
        scratch.mkdir(mode=0o700)
        for name, path in selected.items():
            target = staging / name
            if name in _SQLITE_TABLES:
                _backup_db(path, target)
                if observe_only:
                    _validate_migration(target, name, scratch, observe_only=True)
                else:
                    _schema(target, name)
            else:
                shutil.copyfile(path, target)
            snapshots[name] = target
        if observe_only:
            _validate_observe_data(snapshots)
        files = {name: {"sha256": _digest(path), "bytes": path.stat().st_size} for name, path in snapshots.items()}
        project.policy()
        manifest = {"version": _ARCHIVE_VERSION, "entry_id": project.entry_id, "files": files}
        if observe_only:
            manifest.update(version=_OBSERVE_ARCHIVE_VERSION, mode="observe")
        archive_path = staging / "backup"
        archive_path.touch(mode=0o600)
        with ZipFile(archive_path, "w", compression=ZIP_STORED) as archive:
            archive.writestr(_MANIFEST, json.dumps(manifest))
            for name in files:
                archive.write(staging / name, name)
        with archive_path.open("rb") as handle:
            os.fsync(handle.fileno())
        os.link(archive_path, destination)
        sync_directory(destination.parent)


def _manifest(archive: ZipFile, storage: Path) -> tuple[str, dict, bool]:
    members = archive.infolist()
    allowed = {_MANIFEST, "checkpoint.json", "retention.json", *_SQLITE_TABLES}
    names = {member.filename for member in members}
    if (len(members) != len(names) or _MANIFEST not in names
            or names - allowed or archive.getinfo(_MANIFEST).file_size > 65536):
        raise ValueError("Unexpected heating backup contents")
    manifest = json.loads(archive.read(_MANIFEST))
    if not isinstance(manifest, dict) or type(manifest.get("version")) is not int:
        raise ValueError("Unsupported heating backup version")
    base_keys = {"version", "entry_id", "files"}
    observe_only = manifest["version"] == _OBSERVE_ARCHIVE_VERSION
    if observe_only:
        if manifest.keys() != base_keys | {"mode"} or manifest["mode"] != "observe":
            raise ValueError("Unsupported heating backup mode")
        if not set(OBSERVE_JOURNALS) <= names or names - (_OBSERVE_FILES | {_MANIFEST}):
            raise ValueError("Unexpected OBSERVE backup contents")
    elif manifest["version"] != _ARCHIVE_VERSION or manifest.keys() != base_keys:
        raise ValueError("Unsupported heating backup version")
    elif "checkpoint.json" not in names:
        raise ValueError("Heating backup checkpoint is missing")
    files = manifest["files"]
    if not isinstance(files, dict) or files.keys() != names - {_MANIFEST}:
        raise ValueError("Incomplete heating backup manifest")
    source = ProjectData(storage, manifest["entry_id"])
    required = 0
    for name, metadata in files.items():
        size = archive.getinfo(name).file_size
        if (not isinstance(metadata, dict) or metadata.keys() != {"bytes", "sha256"}
                or type(metadata["bytes"]) is not int or metadata["bytes"] != size):
            raise ValueError("Invalid heating backup manifest")
        required += size
    if required > shutil.disk_usage(storage).free:
        raise ValueError("Insufficient space to restore the heating project")
    return source.entry_id, files, observe_only


def _extract(archive: ZipFile, name: str, path: Path, metadata: dict) -> None:
    with archive.open(name) as source, os.fdopen(
        os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
    ) as target:
        shutil.copyfileobj(source, target, 1024 * 1024)
        target.flush()
        os.fsync(target.fileno())
    if _digest(path) != metadata["sha256"]:
        raise ValueError(f"Invalid heating backup checksum: {name}")


def restore(project: ProjectData, source: Path) -> None:
    """Validate and migrate in a staging area, then publish by one atomic rename."""
    with project.offline():
        if not project.fresh():
            raise FileExistsError("Heating project already exists at the target")
        with ZipFile(source) as archive, TemporaryDirectory(dir=project.storage) as temp:
            source_id, files, observe_only = _manifest(archive, project.storage)
            scratch = Path(temp) / "schema"
            scratch.mkdir(mode=0o700)
            stage = Path(temp) / "restore"
            stage.mkdir(mode=0o700)
            observations = stage / "observe"
            observations.mkdir(mode=0o700)
            checkpoint = stage / project.key
            retention = stage / (project.key + ".retention")
            targets = {
                "checkpoint.json": checkpoint, "retention.json": retention,
                "learning.sqlite3": checkpoint.with_suffix(".learning-" + project.entry_id + ".sqlite3"),
                **{name: observations / name for name in DATABASES},
            }
            for name, metadata in files.items():
                target = targets[name]
                _extract(archive, name, target, metadata)
                if name in _SQLITE_TABLES:
                    _validate_migration(target, name, scratch, observe_only=observe_only)
                    with target.open("rb") as handle:
                        os.fsync(handle.fileno())
            if retention.exists():
                Retention.from_dict(json.loads(retention.read_text(encoding="utf-8")))
            if observe_only:
                _validate_observe_data({name: targets[name] for name in files})
                atomic_json(stage / OBSERVE_RESTORE_MARKER, OBSERVE_RESTORE_METADATA)
            else:
                saved = read_checkpoint(checkpoint, ProjectData(project.storage, source_id).key)
                prepared = prepare_restore(saved, source_id, project.entry_id)
                atomic_json(checkpoint, envelope(project.key, prepared))
            sync_directory(observations)
            sync_directory(stage)
            if not project.fresh():
                raise FileExistsError("Heating project already exists at the target")
            stage.rename(project.directory)
            sync_directory(project.storage)
