"""Offline, versioned project backup and atomic restoring into an empty project."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from .learning_history import LearningJournal
from .model_archive import ModelForecastArchive
from .observe_forecast import ForecastArchive
from .observe_meter import MeterJournal
from .observe_store import ObserveStore
from .project_checkpoint import decode_checkpoint, envelope, prepare_restore, read_checkpoint
from .project_data import DATABASES, ProjectData, Retention, atomic_json, ensure_regular, sync_directory

_ARCHIVE_VERSION = 1
_MANIFEST = "manifest.json"
_SQLITE_TABLES = {
    "observe.sqlite3": {"mappings", "mapping_versions", "events", "event_streams", "raw_inputs",
                        "event_inputs", "additional_observations", "import_blocks", "inventories", "coverage",
                        "observation_daily_counts"},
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


def _validate_migration(path: Path, name: str, scratch: Path) -> None:
    version, _ = _schema(path, name)
    if name != "observe.sqlite3" and version != 0:
        raise ValueError(f"Unsupported database version: {name}")
    current = scratch / name
    # Migrate only the extracted copy. A failed DDL or consistency check leaves the
    # last released source and the empty destination untouched.
    _initialize_db(path, name)
    _initialize_db(current, name)
    if _schema_signature(path, name) != _schema_signature(current, name):
        raise ValueError(f"Incompatible database columns or constraints: {name}")


def _digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _backup_db(path: Path, target: Path) -> None:
    target.touch(mode=0o600)
    with closing(_db_open(path)) as source, closing(_db_open(target, writable=True)) as snapshot:
        source.backup(snapshot)
        snapshot.execute("PRAGMA journal_mode = DELETE")


def backup(project: ProjectData, destination: Path) -> None:
    """Snapshot exactly the known private project files and publish without overwrite."""
    if destination.resolve().is_relative_to(project.storage.parent.resolve()):
        raise ValueError("Store the backup outside the Home Assistant configuration directory")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Heating backup already exists at the target")
    with project.offline(), TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp)
        paths = project.project_files()
        saved = read_checkpoint(paths["checkpoint.json"], project.key)
        decode_checkpoint(saved, restart=False)
        files = {}
        for name, path in paths.items():
            if not ensure_regular(path):
                continue
            target = staging / name
            if name in _SQLITE_TABLES:
                _backup_db(path, target)
                _schema(target, name)
            else:
                shutil.copyfile(path, target)
            files[name] = {"sha256": _digest(target), "bytes": target.stat().st_size}
        project.policy()
        archive_path = staging / "backup"
        archive_path.touch(mode=0o600)
        with ZipFile(archive_path, "w", compression=ZIP_STORED) as archive:
            archive.writestr(_MANIFEST, json.dumps(
                {"version": _ARCHIVE_VERSION, "entry_id": project.entry_id, "files": files}
            ))
            for name in files:
                archive.write(staging / name, name)
        with archive_path.open("rb") as handle:
            os.fsync(handle.fileno())
        os.link(archive_path, destination)
        sync_directory(destination.parent)


def _manifest(archive: ZipFile, storage: Path) -> tuple[str, dict]:
    members = archive.infolist()
    allowed = {_MANIFEST, "checkpoint.json", "retention.json", *_SQLITE_TABLES}
    names = {member.filename for member in members}
    if (len(members) != len(names) or not {_MANIFEST, "checkpoint.json"} <= names
            or names - allowed or archive.getinfo(_MANIFEST).file_size > 65536):
        raise ValueError("Unexpected heating backup contents")
    manifest = json.loads(archive.read(_MANIFEST))
    if (not isinstance(manifest, dict) or manifest.keys() != {"version", "entry_id", "files"}
            or type(manifest["version"]) is not int or manifest["version"] != _ARCHIVE_VERSION):
        raise ValueError("Unsupported heating backup version")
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
    return source.entry_id, files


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
            source_id, files = _manifest(archive, project.storage)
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
                    _validate_migration(target, name, scratch)
                    with target.open("rb") as handle:
                        os.fsync(handle.fileno())
            if retention.exists():
                Retention.from_dict(json.loads(retention.read_text(encoding="utf-8")))
            saved = read_checkpoint(checkpoint, ProjectData(project.storage, source_id).key)
            prepared = prepare_restore(saved, source_id, project.entry_id)
            atomic_json(checkpoint, envelope(project.key, prepared))
            sync_directory(observations)
            sync_directory(stage)
            if not project.fresh():
                raise FileExistsError("Heating project already exists at the target")
            stage.rename(project.directory)
            sync_directory(project.storage)
