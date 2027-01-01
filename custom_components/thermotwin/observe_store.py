"""Private SQLite store for OBSERVE inputs and their normalized events."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import zlib
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from math import isfinite
from pathlib import Path


QUALITIES = frozenset({"measured", "derived", "estimated", "held", "suspect", "missing", "unavailable"})
_ORIGINS = frozenset({"observed", "synthetic"})
_AVAILABILITIES = frozenset({"available", "unknown", "unavailable", "missing", "indeterminate"})
_SCHEMA = """
CREATE TABLE IF NOT EXISTS mappings (
    source TEXT NOT NULL, signal_id TEXT NOT NULL, data TEXT NOT NULL,
    PRIMARY KEY (source, signal_id)
);
CREATE TABLE IF NOT EXISTS mapping_versions (
    source TEXT NOT NULL, signal_id TEXT NOT NULL, config_version INTEGER NOT NULL,
    effective_from TEXT, data TEXT NOT NULL,
    PRIMARY KEY (source, signal_id, config_version)
);
CREATE TABLE IF NOT EXISTS events (
    sequence INTEGER PRIMARY KEY, event_id TEXT NOT NULL UNIQUE,
    fingerprint TEXT NOT NULL UNIQUE, source TEXT NOT NULL, signal_id TEXT NOT NULL,
    event_at TEXT NOT NULL, origin TEXT NOT NULL, evidence_stream TEXT NOT NULL, data BLOB NOT NULL, raw TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS events_by_window ON events (event_at);
CREATE INDEX IF NOT EXISTS events_by_binding ON events (source, signal_id, origin, evidence_stream, event_at);
CREATE TABLE IF NOT EXISTS event_streams (
    source TEXT NOT NULL, signal_id TEXT NOT NULL, origin TEXT NOT NULL, evidence_stream TEXT NOT NULL,
    PRIMARY KEY (source, signal_id, origin, evidence_stream)
);
CREATE TABLE IF NOT EXISTS raw_inputs (sha256 TEXT PRIMARY KEY, data BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS event_inputs (
    event_id TEXT NOT NULL REFERENCES events(event_id),
    sha256 TEXT NOT NULL REFERENCES raw_inputs(sha256),
    PRIMARY KEY (event_id, sha256)
);
CREATE TABLE IF NOT EXISTS additional_observations (
    event_id TEXT NOT NULL REFERENCES events(event_id), sha256 TEXT NOT NULL,
    received_at TEXT NOT NULL, source_kind TEXT NOT NULL, raw TEXT NOT NULL,
    PRIMARY KEY (event_id, sha256)
);
CREATE TABLE IF NOT EXISTS import_blocks (
    block_id TEXT PRIMARY KEY, source TEXT NOT NULL,
    received_at TEXT NOT NULL, sha256 TEXT NOT NULL REFERENCES raw_inputs(sha256), data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS inventories (
    inventory_key TEXT NOT NULL, captured_at TEXT NOT NULL, source TEXT NOT NULL, data TEXT NOT NULL,
    PRIMARY KEY (inventory_key, captured_at)
);
CREATE TABLE IF NOT EXISTS coverage (
    source TEXT NOT NULL, signal_id TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL,
    data TEXT NOT NULL UNIQUE
);
CREATE INDEX IF NOT EXISTS coverage_by_window ON coverage (source, start, end);
"""
_ROOM_FORECAST_SCHEMA = """
CREATE TABLE IF NOT EXISTS room_installation (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS room_training_blocks (
    start TEXT PRIMARY KEY NOT NULL, data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS room_comfort (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS room_night_caps (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS room_forecast_config (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1), data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS room_cold_samples (
    circuit TEXT NOT NULL, started TEXT NOT NULL, data TEXT NOT NULL,
    PRIMARY KEY (circuit, started)
);
CREATE TABLE IF NOT EXISTS room_forecast_ledger (
    zone TEXT NOT NULL, horizon INTEGER NOT NULL, anchor TEXT NOT NULL,
    target_end TEXT NOT NULL, data TEXT NOT NULL, actual REAL, settled INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (zone, horizon, anchor)
);
CREATE INDEX IF NOT EXISTS room_forecast_by_target ON room_forecast_ledger (target_end);
"""
_RETENTION_SCHEMA = (
    """CREATE TABLE IF NOT EXISTS observation_daily_counts (
        day TEXT NOT NULL, origin TEXT NOT NULL, quality TEXT NOT NULL, samples INTEGER NOT NULL,
        PRIMARY KEY (day, origin, quality)
    )""",
    "CREATE INDEX IF NOT EXISTS event_inputs_by_input ON event_inputs (sha256)",
    "CREATE INDEX IF NOT EXISTS import_blocks_by_input ON import_blocks (sha256)",
)


def instant(value: str | datetime) -> datetime:
    """Require an offset and convert to UTC."""
    parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
    if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
        raise ValueError("a timestamp with an explicit UTC offset is required")
    return parsed.astimezone(timezone.utc)


def utc_text(value: str | datetime) -> str:
    """Use fixed precision so SQLite can compare UTC instants lexically."""
    return instant(value).isoformat(timespec="microseconds").replace("+00:00", "Z")


def utc_now() -> str:
    return utc_text(datetime.now(timezone.utc))


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value) -> str:
    return hashlib.sha256(_json(value).encode()).hexdigest()


def signal_id_for_entity(source: str, entity_id: str, registry_id: str | None = None) -> str:
    """Derive a stable binding candidate ID within one HA source."""
    identity = ["registry", registry_id] if registry_id else ["entity", entity_id]
    return "signal_" + _digest([source, *identity])[:24]


def _packed_event(value: dict) -> bytes:
    return zlib.compress(_json(value).encode(), level=1)


def _unpacked_event(value: str | bytes) -> dict:
    return json.loads(zlib.decompress(value) if isinstance(value, bytes) else value)


def _required_text(data: dict, key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"provide {key}")
    return value


def _window(start, end) -> tuple[str, str]:
    start, end = utc_text(start), utc_text(end)
    if start >= end:
        raise ValueError("a nonempty half-open interval is required")
    return start, end


def _selectors(source, signal_ids) -> tuple[str, list[str]]:
    clauses, values = [], []
    if source is not None:
        clauses.append("source = ?")
        values.append(source)
    if signal_ids is not None:
        signals = tuple(signal_ids)
        clauses.append(f"signal_id IN ({','.join('?' for _ in signals)})" if signals else "0")
        values.extend(signals)
    return "".join(f" AND {clause}" for clause in clauses), values


def _mapping(source: dict) -> dict:
    result = dict(source)
    result.pop("config_history", None)
    result.pop("config_history_complete", None)
    for key in ("source", "signal_id", "entity_id", "kind"):
        _required_text(result, key)
    result.setdefault("binding_id", result["signal_id"])
    _required_text(result, "binding_id")
    result.setdefault("config_version", 1)
    if type(result["config_version"]) is not int or not 1 <= result["config_version"] < 2**63:
        raise ValueError("config_version must be a positive integer")
    if result.get("effective_from") is not None:
        result["effective_from"] = utc_text(result["effective_from"])
    if not isinstance(result.get("aliases", []), list):
        raise ValueError("mapping aliases must be a list")
    aliases = []
    for alias in result.get("aliases", []):
        entity = _required_text(alias, "entity_id")
        lower = utc_text(alias["from"]) if alias.get("from") is not None else None
        upper = utc_text(alias["until"]) if alias.get("until") is not None else None
        if lower and upper and lower >= upper:
            raise ValueError("invalid alias or alias interval")
        aliases.append(dict(alias, entity_id=entity, **{"from": lower, "until": upper}))
    ordered = sorted(aliases, key=lambda item: item["from"] or "")
    for previous, current in zip(ordered, ordered[1:]):
        if previous["until"] is None or current["from"] is None or previous["until"] > current["from"]:
            raise ValueError("mapping alias intervals must not overlap")
    if "aliases" in result:
        result["aliases"] = ordered
    return result


def _availability(state) -> str:
    if state is None or state == "":
        return "missing"
    if state in ("unknown", "unavailable"):
        return state
    return "available"


def _quality(event: dict) -> str:
    if event["availability"] in ("missing", "unknown"):
        return "missing"
    if event["availability"] == "unavailable":
        return "unavailable"
    if event["availability"] == "indeterminate" or event["source_kind"] == "ha_csv":
        return "suspect"
    return "held" if event["boundary"] else "measured"


def _value(value, mapping: dict):
    kind = mapping.get("kind")
    if mapping.get("value_type") in {"binary", "text"} or (kind and kind.startswith("binary")):
        return value, True
    if isinstance(value, str):
        try:
            return int(value), True
        except ValueError:
            try:
                numeric = float(value)
            except ValueError:
                return value, True
        return (numeric, True) if isfinite(numeric) else (None, False)
    if isinstance(value, float) and not isfinite(value):
        return None, False
    return value, True


def _event(data: dict, received_at: str, mapping: dict) -> dict:
    result = {key: value for key, value in data.items() if key not in ("raw", "prior", "source_sha256")}
    for key in ("source", "signal_id", "entity_id"):
        _required_text(result, key)
    result.setdefault("binding_id", mapping.get("binding_id", result["signal_id"]))
    result.setdefault("config_version", mapping.get("config_version"))
    if result["config_version"] is None:
        result["binding_version_unverified"] = True
    event_time = result.get("event_at", result.get("occurred_at_utc"))
    receive_time = result.get("received_at", result.get("received_at_utc", received_at))
    result["event_at"] = result["occurred_at_utc"] = utc_text(event_time)
    result["received_at"] = result["received_at_utc"] = utc_text(receive_time)
    result.setdefault("state", result.get("value"))
    result.setdefault("source_kind", "manual")
    result.setdefault("origin", "observed")
    result.setdefault("boundary", False)
    result.setdefault("event_role", "prior" if result["boundary"] else "update")
    result.setdefault("availability", _availability(result["state"]))
    result.setdefault("attributes", {})
    if not isinstance(result["attributes"], dict):
        raise ValueError("observation attributes must be an object")
    result.setdefault("unit", result["attributes"].get("unit_of_measurement"))
    value = result.get("value", result["state"])
    value, valid = _value(value, mapping)
    if not valid:
        result.update(availability="indeterminate", quality="suspect")
    result.setdefault("quality", _quality(result))
    result["value"] = value if result["availability"] == "available" else None
    if result["origin"] not in _ORIGINS or result["availability"] not in _AVAILABILITIES:
        raise ValueError("invalid observation origin or availability")
    if result["quality"] not in QUALITIES or type(result["boundary"]) is not bool:
        raise ValueError("invalid observation quality or boundary flag")
    if result.get("source_order") is not None and type(result["source_order"]) is not int:
        raise ValueError("source_order must be an integer")
    return result


def _event_identity(event: dict) -> str:
    # REST and live observations can identify the same HA State. CSV can also
    # contain frontend statistics, so its timeline is distinct evidence.
    source_kind = event["source_kind"]
    stream = "ha_state" if source_kind in ("ha_rest", "ha_live") else source_kind
    state_attributes = event.get("state_attributes", event["attributes"])
    return _digest([event["source"], event["entity_id"], event["event_at"], event["state"],
                    state_attributes, event["origin"], stream, event["event_role"],
                    event["signal_id"], event["binding_id"], event["config_version"], event["unit"]])


def _evidence_stream(event: dict) -> str:
    return "csv" if event["source_kind"] == "ha_csv" else "state"


class ObserveStore:
    """Use a separate transaction and connection for each operation."""

    def __init__(self, path: str | Path, *, retention=None):
        self.path = Path(path).resolve()
        self._retention = retention
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        if self.path.stat().st_mode & 0o077:
            raise PermissionError("OBSERVE database must be private (mode 0600)")
        with self._connection() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version in (0, 1, 2):
                db.executescript(f"BEGIN IMMEDIATE;{_SCHEMA}")
                self._migrate_mapping_history(db)
                db.execute("PRAGMA user_version = 3")
            elif version != 3:
                raise ValueError(f"unsupported OBSERVE database version {version}")

    def initialize_room_forecasts(self):
        with self._connection() as db:
            db.executescript(f"BEGIN IMMEDIATE;{_ROOM_FORECAST_SCHEMA}")
            columns = {r["name"] for r in db.execute("PRAGMA table_info(room_forecast_ledger)")}
            if "actual_opened" not in columns:
                db.execute("ALTER TABLE room_forecast_ledger ADD COLUMN actual_opened INTEGER")
            if "reconcile_after" not in columns:
                db.execute("ALTER TABLE room_forecast_ledger ADD COLUMN reconcile_after TEXT")

    @staticmethod
    def _checked_night_caps(caps):
        if not isinstance(caps, dict) or len(caps) > 16:
            raise ValueError("Invalid SHADOW night zones")
        for zone, entries in caps.items():
            if (not isinstance(zone, str) or not re.fullmatch(r"[a-z0-9_]{1,48}", zone)
                    or not isinstance(entries, dict) or len(entries) > 11):
                raise ValueError("Invalid SHADOW night entries")
            for stamp, value in entries.items():
                if (not isinstance(stamp, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00Z", stamp)
                        or type(value) not in (int, float) or not 5 <= value <= 35):
                    raise ValueError("Invalid SHADOW night limit")
                datetime.fromisoformat(stamp)
        return caps

    def night_caps(self):
        with self._connection() as db:
            row = db.execute("SELECT data FROM room_night_caps WHERE singleton=1").fetchone()
            return self._checked_night_caps(json.loads(row["data"])) if row else {}

    def save_night_caps(self, caps):
        with self._connection(write=True) as db:
            db.execute("INSERT OR REPLACE INTO room_night_caps VALUES (1, ?)", (_json(self._checked_night_caps(caps)),))

    def comfort_state(self):
        with self._connection() as db:
            row = db.execute("SELECT data FROM room_comfort WHERE singleton=1").fetchone()
            return json.loads(row["data"]) if row else None

    def save_comfort(self, state):
        from .comfort import validate

        with self._connection(write=True) as db:
            db.execute("INSERT OR REPLACE INTO room_comfort VALUES (1, ?)", (_json(validate(state)),))

    def room_forecast_profile(self):
        with self._connection() as db:
            row = db.execute("SELECT data FROM room_forecast_config WHERE singleton=1").fetchone()
            return json.loads(row["data"]) if row else None

    def put_room_forecast_profile(self, profile):
        with self._connection(write=True) as db:
            self.replace_profile(db, profile)

    @staticmethod
    def replace_profile(db, profile):
        """Keep profile, personal schedules and optional learning decision atomic."""
        from .comfort import initial
        from .room_cold import enabled

        # Profile and retained program bindings must change in the same transaction.
        row = db.execute("SELECT data FROM room_comfort WHERE singleton=1").fetchone()
        if row:
            old = json.loads(row["data"])
            updated = initial(profile, old["timezone"], old)
            updated["revision"] += 1
            db.execute("UPDATE room_comfort SET data=? WHERE singleton=1", (_json(updated),))
        if not enabled(profile):
            db.execute("DELETE FROM room_cold_samples")
        if profile is None:
            db.execute("DELETE FROM room_forecast_config WHERE singleton=1")
        else:
            db.execute("INSERT OR REPLACE INTO room_forecast_config VALUES (1, ?)", (_json(profile),))

    def cold_samples(self, *, strict=False):
        """Only compact, verified derived samples. Fail closed on a malformed backup."""
        from .room_cold import valid

        with self._connection() as db:
            saved = db.execute("SELECT * FROM room_cold_samples ORDER BY circuit,started").fetchall()
        samples = []
        for row in saved:
            try:
                data = json.loads(row["data"])
                if valid(data) and data["group"] == row["circuit"] and utc_text(data["start"]) == row["started"]:
                    samples.append(data)
                    continue
            except (ValueError, TypeError):
                pass
            if strict:
                raise ValueError("Invalid cold-start sample")
        return samples

    def cold_retention(self):
        """Maximum age at a new start, reserving its full 12 h observation window."""
        from . import room_cold

        if self._retention is None:
            return room_cold.RETENTION
        return min(room_cold.RETENTION, timedelta(days=self._retention().raw_days) - timedelta(hours=12))

    def save_cold_samples(self, profile, samples, learned_at):
        """First observation wins. Replaying a report or changing a profile cannot train it."""
        from . import room_cold

        if not room_cold.enabled(profile):
            return
        lifetime = self.cold_retention() + timedelta(hours=12)
        with self._connection(write=True) as db:
            row = db.execute("SELECT data FROM room_forecast_config WHERE singleton=1").fetchone()
            if not row or row["data"] != _json(profile):
                return
            settings = profile["shadow_joint"]["slab_feedback"]
            for sample in samples:
                if (not room_cold.valid(sample) or sample["group"] not in settings
                        or instant(sample["learned_at"]) > learned_at):
                    continue
                data = dict(sample, learned_at=room_cold.utc_text(learned_at))
                if room_cold.valid(data):
                    db.execute("INSERT OR IGNORE INTO room_cold_samples VALUES (?, ?, ?)",
                               (data["group"], utc_text(data["start"]), _json(data)))
            # Keep one extra entry and half a day so today's start cannot
            # evict a valid predecessor while its slab correction is active.
            since = learned_at - lifetime
            db.execute("DELETE FROM room_cold_samples WHERE started < ?", (utc_text(since),))
            for group, in db.execute("SELECT DISTINCT circuit FROM room_cold_samples").fetchall():
                db.execute("DELETE FROM room_cold_samples WHERE circuit=? AND started IN ("
                           "SELECT started FROM room_cold_samples WHERE circuit=? "
                           "ORDER BY started DESC LIMIT -1 OFFSET ?)",
                           (group, group, room_cold.LIMIT + 1 if group in settings else 0))

    def room_forecast_rows(self, cutoff, *, pending_before=None, recover_at=None, retry_before=None):
        clause = ""
        args = (cutoff,)
        if pending_before is not None:
            clause = "AND settled=0 AND target_end <= ?"
            args += (pending_before,)
            if retry_before is not None:
                clause += " AND (reconcile_after IS NULL OR reconcile_after <= ?)"
                args += (retry_before,)
        with self._connection() as db:
            if recover_at is not None:
                clause = "AND actual IS NULL AND target_end <= ? AND (reconcile_after IS NULL OR reconcile_after <= ?)"
                args = (cutoff, pending_before, recover_at)
                newest, = db.execute(
                    f"SELECT max(target_end) FROM room_forecast_ledger WHERE target_end >= ? {clause}", args,
                ).fetchone()
                if newest is None:
                    return []
                # Bound each raw Recorder read to at most 24 target hours.
                cutoff = max(cutoff, utc_text(instant(newest) - timedelta(hours=23)))
                args = (cutoff, newest, recover_at)
            rows = db.execute(
                f"SELECT data,actual,settled,actual_opened FROM room_forecast_ledger "
                f"WHERE target_end >= ? {clause} ORDER BY target_end,zone,horizon", args,
            ).fetchall()
        return [json.loads(row["data"]) | {"actual": row["actual"], "settled": bool(row["settled"]),
                "actual_opened": None if row["actual_opened"] is None else bool(row["actual_opened"])}
                for row in rows]

    def save_room_forecast_tick(self, issued, completed, cutoff, *, retry=(), retry_at=None):
        with self._connection(write=True) as db:
            db.executemany(
                "INSERT OR IGNORE INTO room_forecast_ledger(zone,horizon,anchor,target_end,data) VALUES (?,?,?,?,?)",
                ((r["zone"], r["horizon"], r["anchor"], r["target_end"], _json(r)) for r in issued),
            )
            db.executemany(
                "UPDATE room_forecast_ledger SET actual=?,actual_opened=coalesce(actual_opened,?),settled=1 "
                "WHERE zone=? AND horizon=? AND anchor=? AND (settled=0 OR (actual IS NULL AND ? IS NOT NULL))",
                ((actual, opened[0] if opened else None, zone, horizon, anchor, actual)
                 for zone, horizon, anchor, actual, *opened in completed),
            )
            db.executemany(
                "UPDATE room_forecast_ledger SET reconcile_after=? "
                "WHERE zone=? AND horizon=? AND anchor=? AND actual IS NULL",
                ((retry_at, row["zone"], row["horizon"], row["anchor"]) for row in retry),
            )
            db.execute("DELETE FROM room_forecast_ledger WHERE target_end < ?", (cutoff,))

    @contextmanager
    def _connection(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def prune(self, now: datetime, *, raw_days: int, quality_days: int) -> None:
        """Expire raw inputs with their references and retain anonymous daily quality counts."""
        raw_cutoff = utc_text(now - timedelta(days=raw_days))
        quality_cutoff = (now - timedelta(days=quality_days)).astimezone(timezone.utc).date().isoformat()
        with self._connection(write=True) as db:
            self._prepare_retention_schema(db)
            db.execute("PRAGMA secure_delete = ON")
            db.create_function("observation_quality", 1, lambda data: _unpacked_event(data)["quality"])
            db.execute("""
                INSERT INTO observation_daily_counts
                SELECT substr(event_at, 1, 10), origin, observation_quality(data), count(*)
                FROM events WHERE event_at < ? AND event_at >= ?
                GROUP BY 1, 2, 3
                ON CONFLICT(day, origin, quality) DO UPDATE SET samples = samples + excluded.samples
            """, (raw_cutoff, f"{quality_cutoff}T00:00:00.000000Z"))
            db.execute("DELETE FROM observation_daily_counts WHERE day < ?", (quality_cutoff,))
            for name in ("event_inputs", "additional_observations"):
                db.execute(f"DELETE FROM {name} WHERE event_id IN (SELECT event_id FROM events WHERE event_at < ?)",
                           (raw_cutoff,))
            db.execute("DELETE FROM events WHERE event_at < ?", (raw_cutoff,))
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='room_cold_samples'").fetchone():
                db.execute("DELETE FROM room_cold_samples WHERE started < ?", (raw_cutoff,))
            db.execute("""
                INSERT OR IGNORE INTO coverage
                SELECT source, signal_id, ?, end, json_set(data, '$.start', ?)
                FROM coverage WHERE start < ? AND end > ?
            """, (raw_cutoff,) * 4)
            db.execute("DELETE FROM coverage WHERE start < ?", (raw_cutoff,))
            db.execute("DELETE FROM import_blocks WHERE received_at < ?", (raw_cutoff,))
            db.execute("DELETE FROM inventories WHERE captured_at < ?", (raw_cutoff,))
            db.execute("""
                WITH inventory_inputs AS MATERIALIZED (
                    SELECT DISTINCT json_each.value AS digest
                    FROM inventories, json_each(inventories.data, '$.sha256')
                    WHERE json_each.type = 'text'
                )
                DELETE FROM raw_inputs
                WHERE NOT EXISTS (SELECT 1 FROM event_inputs WHERE event_inputs.sha256 = raw_inputs.sha256)
                  AND NOT EXISTS (SELECT 1 FROM import_blocks WHERE import_blocks.sha256 = raw_inputs.sha256)
                  AND NOT EXISTS (SELECT 1 FROM inventory_inputs WHERE inventory_inputs.digest = raw_inputs.sha256)
            """)

    @staticmethod
    def _prepare_retention_schema(db):
        # Additive objects preserve v3's read and write contract. Create them
        # together with retention, outside normal setup and version migration.
        for statement in _RETENTION_SCHEMA:
            db.execute(statement)

    @staticmethod
    def _save_mapping(db, item: dict) -> None:
        source, signal, version = item["source"], item["signal_id"], item["config_version"]
        encoded = _json(item)
        db.execute("INSERT INTO mapping_versions VALUES (?, ?, ?, ?, ?)",
                   (source, signal, version, item["effective_from"], encoded))
        db.execute("""
            INSERT INTO mappings VALUES (?, ?, ?)
            ON CONFLICT (source, signal_id) DO UPDATE SET data = excluded.data
        """, (source, signal, encoded))

    @classmethod
    def _migrate_mapping_history(cls, db) -> None:
        for row in db.execute("SELECT data FROM mappings").fetchall():
            item = _mapping(json.loads(row["data"]))
            if "effective_from" not in item:
                item["effective_from"] = None
                if item["config_version"] > 1:
                    item.update(effective_from=utc_now(), effective_from_basis="legacy_mapping_observed_at_migration")
            cls._save_mapping(db, item)

    def put_mappings(self, values: Iterable[dict], *, import_only: bool = False) -> None:
        """Publish immutable, forward-only binding versions in a transaction."""
        normalized = [_mapping(value) for value in values]
        if not normalized:
            return
        with self._connection(write=True) as db:
            for item in normalized:
                key = item["source"], item["signal_id"]
                row = db.execute("SELECT data FROM mappings WHERE source=? AND signal_id=?", key).fetchone()
                old = json.loads(row[0]) if row else None
                if old and item["config_version"] == old["config_version"]:
                    item.setdefault("effective_from", old["effective_from"])
                    if "effective_from_basis" in old:
                        item.setdefault("effective_from_basis", old["effective_from_basis"])
                    if item == old:
                        continue
                    raise ValueError(f"binding {key[1]} version already exists with different content")
                if old and item["config_version"] < old["config_version"]:
                    raise ValueError(f"binding {key[1]} has a newer published version")
                if old and old.get("live") and import_only:
                    raise ValueError(f"binding {key[1]} is managed by live OBSERVE")
                if item.get("effective_from") is None:
                    item["effective_from"] = utc_now() if old or item["config_version"] > 1 else None
                if old and old["effective_from"] is not None and item["effective_from"] <= old["effective_from"]:
                    raise ValueError(f"binding {key[1]} must advance its effective time")
                self._save_mapping(db, item)

    def mappings(self, *, source: str | None = None, signal_ids=None, with_history: bool = False) -> list[dict]:
        with self._connection() as db:
            db.execute("BEGIN")
            signals = tuple(signal_ids) if signal_ids is not None else None
            return self._mappings(db, source, signals, with_history=with_history)

    @staticmethod
    def _mappings(db, source, signal_ids, *, with_history=False) -> list[dict]:
        clause, args = _selectors(source, signal_ids)
        values = [json.loads(row[0]) for row in db.execute(
            f"SELECT data FROM mappings WHERE 1 {clause} ORDER BY source, signal_id", args)]
        if with_history:
            for value in values:
                key = value["source"], value["signal_id"]
                versions = [json.loads(row[0]) for row in db.execute("""
                    SELECT data FROM mapping_versions WHERE source=? AND signal_id=? ORDER BY config_version
                """, key)]
                value["config_history"] = versions
                value["config_history_complete"] = len(versions) == value["config_version"] and all(
                    old["config_version"] == expected for expected, old in enumerate(versions, 1)
                )
        return values

    def append_event(self, event: dict) -> str:
        return self.append_events([event])[0]

    def append_events(self, events: Iterable[dict]) -> list[str]:
        with self._connection(write=True) as db:
            return self._append_events(db, events, utc_now())

    @staticmethod
    def _append_events(db: sqlite3.Connection, events: Iterable[dict], received_at: str,
                       sha256: str | None = None, block_source: str | None = None,
                       counts: dict | None = None) -> list[str]:
        ids = []
        mappings: dict[tuple, dict] = {}
        next_order = db.execute("SELECT COALESCE(MAX(sequence), 0) + 1 FROM events").fetchone()[0]
        for data in events:
            key = data["source"], data["signal_id"]
            if block_source is not None and key[0] != block_source:
                raise ValueError("an import block may only store events from its declared source")
            lookup = (*key, data["config_version"]) if "config_version" in data else key
            if lookup not in mappings:
                if len(lookup) == 3:
                    row = db.execute("""
                        SELECT data FROM mapping_versions WHERE source=? AND signal_id=? AND config_version=?
                    """, lookup).fetchone()
                else:
                    row = db.execute("SELECT data FROM mappings WHERE source=? AND signal_id=?", key).fetchone()
                mappings[lookup] = json.loads(row[0]) if row else {}
            event = _event(data, received_at, mappings[lookup])
            identity = _event_identity(event)
            if event.get("source_order") is None:
                event["source_order"] = next_order
            event_id = event.get("event_id", identity)
            if not isinstance(event_id, str) or not event_id:
                raise ValueError("invalid event_id")
            existing_id = db.execute("SELECT fingerprint FROM events WHERE event_id=?", (event_id,)).fetchone()
            if existing_id and existing_id[0] != identity:
                raise ValueError("event_id was already used for a different event")
            existing = db.execute("SELECT event_id FROM events WHERE fingerprint=?", (identity,)).fetchone()
            if counts is not None:
                count_key = event["signal_id"], event["config_version"]
                signal_counts = counts.setdefault(count_key, {"new_events": 0, "matches_existing": 0})
                counter = "matches_existing" if existing else "new_events"
                signal_counts[counter] += 1
            if existing:
                event_id = existing[0]
                if sha256 is None:
                    ObserveStore._keep_alternate_observation(db, event_id, event, data)
            else:
                event["event_id"] = event_id
                stream = _evidence_stream(event)
                db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           (next_order, event_id, identity, *key, event["event_at"], event["origin"],
                            stream, _packed_event(event), _json(data.get("raw", data))))
                db.execute("INSERT OR IGNORE INTO event_streams VALUES (?, ?, ?, ?)",
                           (*key, event["origin"], stream))
                next_order += 1
            if sha256 is not None:
                db.execute("INSERT OR IGNORE INTO event_inputs VALUES (?, ?)", (event_id, sha256))
            ids.append(event_id)
        return ids

    @staticmethod
    def _keep_alternate_observation(db, event_id: str, event: dict, data: dict) -> None:
        known_row = db.execute("SELECT data, raw FROM events WHERE event_id=?", (event_id,)).fetchone()
        known = _unpacked_event(known_row["data"])
        raw = data.get("raw", data)
        old_state = event.get("old_state")
        known_state = known.get("old_state")
        if "raw" not in data and event["source_kind"] == known["source_kind"] and old_state == known_state:
            return
        if (_json(raw) == known_row["raw"] and event["source_kind"] == known["source_kind"]
                and old_state == known_state):
            return
        evidence = {"original": raw, "old_state": old_state}
        digest = _digest([event["source_kind"], evidence])
        db.execute("INSERT OR IGNORE INTO additional_observations VALUES (?, ?, ?, ?, ?)",
                   (event_id, digest, event["received_at"], event["source_kind"], _json(evidence)))
        # A later live delivery can supply previous-state evidence absent
        # from a History row. Preserve the first receipt and original data.
        if event["source_kind"] != "ha_live" or old_state is None or known.get("old_state_conflict"):
            return
        if known_state is None:
            known.update(old_state=old_state, old_state_received_at=event["received_at"])
        elif known_state != old_state:
            known.update(old_state=None, old_state_conflict=True)
        else:
            return
        db.execute("UPDATE events SET data=? WHERE event_id=?", (_packed_event(known), event_id))

    @staticmethod
    def _decode_event(row: sqlite3.Row, *, prior: bool = False) -> dict:
        event = _unpacked_event(row["data"])
        return dict(event, prior=prior, source_sha256=sorted(row["hashes"].split(",")) if row["hashes"] else [])

    def events(self, start: str, end: str, *, signal_ids=None, source: str | None = None,
               include_prior: bool = True, origin: str | None = None) -> list[dict]:
        start, end = _window(start, end)
        with self._connection() as db:
            db.execute("BEGIN")
            current, prior = self._event_rows(db, start, end, source, signal_ids, include_prior, origin)
        return self._decode_events(current, prior)

    @staticmethod
    def _event_rows(db, start, end, source, signal_ids, include_prior, origin, *, point_in_time=False):
        clause, args = _selectors(source, signal_ids)
        if origin is not None:
            clause += " AND origin = ?"
            args.append(origin)
        fields = ("events.data, (SELECT group_concat(sha256) FROM event_inputs "
                  "WHERE event_id=events.event_id) hashes")
        # Binding-index lookups without an origin and evidence stream cannot seek
        # by timestamp. Prefer the window index for interactive and forecast reads.
        use_window = point_in_time or instant(end) - instant(start) <= timedelta(days=2)
        index = " INDEXED BY events_by_window" if use_window else ""
        current = db.execute(f"SELECT {fields} FROM events{index} WHERE event_at >= ? AND event_at < ? {clause}",
                             (start, end, *args)).fetchall()
        prior = []
        if include_prior:
            # The indexed lookup covers just the last timestamp per
            # stream and preserves every observation tied at that instant.
            prior = db.execute(f"""
                WITH streams AS (SELECT * FROM event_streams WHERE 1 {clause})
                SELECT {fields}, events.source, events.signal_id, events.event_at, events.evidence_stream FROM streams
                JOIN events ON events.source = streams.source AND events.signal_id = streams.signal_id
                    AND events.origin = streams.origin AND events.evidence_stream = streams.evidence_stream
                    AND events.event_at = (
                        SELECT MAX(previous.event_at) FROM events AS previous
                        WHERE previous.source = streams.source AND previous.signal_id = streams.signal_id
                            AND previous.origin = streams.origin AND previous.evidence_stream = streams.evidence_stream
                            AND previous.event_at < ?
                    )
            """, (*args, start)).fetchall()
        return current, prior

    def _decode_events(self, current, prior):
        result = [self._decode_event(row) for row in current]
        result.extend(self._decode_event(row, prior=True) for row in prior)
        return sorted(result, key=lambda event: (event["event_at"], event["source"], event["signal_id"],
                                                 not event["boundary"], event["source_order"], event["received_at"],
                                                 event["event_id"]))

    def raw_event(self, event_id: str) -> dict | None:
        with self._connection() as db:
            row = db.execute("SELECT raw FROM events WHERE event_id=?", (event_id,)).fetchone()
            return json.loads(row[0]) if row else None

    def additional_observations(self, event_id: str) -> list[dict]:
        with self._connection() as db:
            return [{"received_at": row["received_at"], "source_kind": row["source_kind"], **json.loads(row["raw"])}
                    for row in db.execute("""
                        SELECT received_at, source_kind, raw FROM additional_observations
                        WHERE event_id = ? ORDER BY received_at, sha256
                    """, (event_id,))]

    def raw_input(self, sha256: str) -> bytes | None:
        with self._connection() as db:
            row = db.execute("SELECT data FROM raw_inputs WHERE sha256=?", (sha256,)).fetchone()
            return row[0] if row else None

    def has_block(self, block_id: str) -> bool:
        with self._connection() as db:
            return db.execute("SELECT 1 FROM import_blocks WHERE block_id=?", (block_id,)).fetchone() is not None

    def inventory_snapshot(self, inventory_key: str) -> dict | None:
        with self._connection() as db:
            row = db.execute("SELECT data FROM inventories WHERE inventory_key=? ORDER BY captured_at DESC LIMIT 1",
                             (inventory_key,)).fetchone()
            return json.loads(row[0]) if row else None

    def record_inventory(self, inventory_key: str, report: dict, raw: dict[str, bytes]) -> None:
        source = _required_text(report, "source")
        captured_at = utc_text(report["captured_at"])
        hashes = {kind: hashlib.sha256(data).hexdigest() for kind, data in raw.items()}
        with self._connection(write=True) as db:
            db.executemany("INSERT OR IGNORE INTO raw_inputs VALUES (?, ?)",
                           ((hashes[kind], data) for kind, data in raw.items()))
            detail = dict(report, captured_at=captured_at, sha256=hashes)
            db.execute("INSERT OR IGNORE INTO inventories VALUES (?, ?, ?, ?)",
                       (inventory_key, captured_at, source, _json(detail)))

    def record_block(self, block_id: str, block: dict, raw: bytes, events: Iterable[dict] = (),
                     coverage: Iterable[dict] = ()) -> bool:
        """Commit original response, decoded events, and cursor in one transaction."""
        digest = hashlib.sha256(raw).hexdigest()
        received_at = utc_text(block.get("received_at", utc_now()))
        source = _required_text(block, "source")
        with self._connection(write=True) as db:
            if db.execute("SELECT 1 FROM import_blocks WHERE block_id=?", (block_id,)).fetchone():
                return False
            db.execute("INSERT OR IGNORE INTO raw_inputs VALUES (?, ?)", (digest, raw))
            counts = {}
            ids = self._append_events(db, events, received_at, digest, source, counts)
            normalization = [
                {"signal_id": signal, "config_version": version, **signal_counts}
                for (signal, version), signal_counts in counts.items()
            ]
            report = dict(block, sha256=digest, received_at=received_at, event_count=len(set(ids)), block_id=block_id,
                          normalization=normalization)
            db.execute("INSERT INTO import_blocks VALUES (?, ?, ?, ?, ?)",
                       (block_id, source, received_at, digest, _json(report)))
            self._put_coverage(db, coverage, received_at=received_at)
        return True

    @staticmethod
    def _put_coverage(db: sqlite3.Connection, values: Iterable[dict], *, received_at: str | None = None) -> None:
        for value in values:
            start, end = _window(value["start"], value["end"])
            source, signal = _required_text(value, "source"), _required_text(value, "signal_id")
            if type(value.get("complete")) is not bool or value.get("origin") not in _ORIGINS:
                raise ValueError("coverage requires explicit completeness and origin")
            receipt = utc_text(value["received_at"]) if value.get("received_at") else received_at or utc_now()
            if received_at is not None:
                receipt = max(received_at, receipt)
            row = dict(value, start=start, end=end, received_at=receipt)
            db.execute("INSERT OR IGNORE INTO coverage VALUES (?, ?, ?, ?, ?)",
                       (source, signal, start, end, _json(row)))

    def put_coverage(self, values: Iterable[dict]) -> None:
        with self._connection(write=True) as db:
            self._put_coverage(db, values)

    def coverage(self, start: str, end: str, *, source: str | None = None, signal_ids=None) -> list[dict]:
        start, end = _window(start, end)
        with self._connection() as db:
            return self._coverage(db, start, end, source, signal_ids)

    @staticmethod
    def _coverage(db, start, end, source, signal_ids) -> list[dict]:
        clause, args = _selectors(source, signal_ids)
        return [json.loads(row[0]) for row in db.execute(
            f"SELECT data FROM coverage WHERE end > ? AND start < ? {clause} ORDER BY start, source, signal_id, data",
            (start, end, *args))]

    def _received_priors(self, db, start, end, source, signals):
        """Keep the last known predecessor and all later arrivals that could replace it.

        Legacy rows store receipt time in compressed evidence. Seek per stream on the
        existing timestamp index and stop at the first already-known timestamp, including ties.
        """
        clause, args = _selectors(source, signals)
        streams = db.execute(f"SELECT * FROM event_streams WHERE evidence_stream='state' {clause}", args)
        result = []
        for stream in streams:
            identity = tuple(stream[key] for key in ("source", "signal_id", "origin", "evidence_stream"))
            rows = db.execute("""
                SELECT data, event_at, (SELECT group_concat(sha256) FROM event_inputs
                    WHERE event_id=events.event_id) hashes FROM events
                WHERE source=? AND signal_id=? AND origin=? AND evidence_stream=? AND event_at<?
                ORDER BY event_at DESC
            """, (*identity, start))
            known_at = None
            for row in rows:
                if known_at is not None and row["event_at"] < known_at:
                    break
                event = self._decode_event(row, prior=True)
                if event["received_at"] < end:
                    result.append(event)
                if event["received_at"] <= start:
                    known_at = row["event_at"]
        return result

    @staticmethod
    def _report_coverage_rows(db, start, end, source, signals, prior_bounds):
        clause, args = _selectors(source, signals)
        bounds = _json([(*key, since) for key, since in prior_bounds.items()])
        earliest = min(prior_bounds.values(), default=start)
        # Scan the existing coverage index once, including coverage overlapping
        # each selected stream's predecessor. Joining the bounds avoids scanning
        # the same source's history separately for every carried state.
        return db.execute(f"""
            WITH bounds AS MATERIALIZED (
                SELECT json_extract(value, '$[0]') AS prior_source,
                       json_extract(value, '$[1]') AS prior_signal,
                       json_extract(value, '$[2]') AS since
                FROM json_each(?)
            )
            SELECT coverage.start, coverage.end, coverage.source, coverage.signal_id, coverage.data
            FROM coverage
            LEFT JOIN bounds ON coverage.source = bounds.prior_source AND coverage.signal_id = bounds.prior_signal
            WHERE coverage.start < ? AND coverage.end > ? {clause}
                AND coverage.end > coalesce(bounds.since, ?)
        """, (bounds, end, earliest, *args, start)).fetchall()

    def report_inputs(self, start: str, end: str, *, source: str | None = None,
                      signal_ids=None, point_in_time=False) -> tuple[list[dict], list[dict], list[dict]]:
        """Return mappings, events and coverage from one committed SQLite snapshot."""
        start, end = _window(start, end)
        signals = tuple(signal_ids) if signal_ids is not None else None
        with self._connection() as db:
            db.execute("BEGIN")
            mappings = self._mappings(db, source, signals, with_history=True)
            current, prior = self._event_rows(
                db, start, end, source, signals, not point_in_time, None, point_in_time=point_in_time,
            )
            if point_in_time:
                received_priors = self._received_priors(db, start, end, source, signals)
                state_priors = (e for e in received_priors if e["source_kind"] != "ha_csv")
            else:
                received_priors = []
                state_priors = (e for e in prior if e["evidence_stream"] != "csv")
            prior_bounds = {}
            for event in state_priors:
                key = event["source"], event["signal_id"]
                prior_bounds[key] = min(prior_bounds.get(key, start), event["event_at"])
            coverage_rows = self._report_coverage_rows(db, start, end, source, signals, prior_bounds)

        events = received_priors + self._decode_events(current, prior)
        known_versions = {
            (mapping["source"], mapping["signal_id"], version["config_version"])
            for mapping in mappings for version in mapping["config_history"]
        }
        for event in events:
            if (event["source"], event["signal_id"], event["config_version"]) not in known_versions:
                event["binding_version_unverified"] = True
        # Preserve the prior API order, including window rows before
        # predecessor-only rows with the same start, source, and signal.
        coverage_rows.sort(key=lambda row: (
            row["start"], row["source"], row["signal_id"], row["end"] <= start, row["data"],
        ))
        coverage = {}
        for row in coverage_rows:
            item = json.loads(row["data"])
            coverage[_json(item)] = item
        return mappings, events, list(coverage.values())

    def inventory(self, *, source: str | None = None) -> dict:
        """Return a JSON-ready import journal and mapping export."""
        source_filter, args = _selectors(source, None)
        with self._connection() as db:
            db.execute("BEGIN")
            inventories = [json.loads(row[0]) for row in db.execute(
                f"SELECT data FROM inventories WHERE 1 {source_filter} ORDER BY captured_at, inventory_key", args)]
            blocks = [json.loads(row[0]) for row in db.execute(
                f"SELECT data FROM import_blocks WHERE 1 {source_filter} ORDER BY received_at, block_id", args)]
            signals = [dict(row) for row in db.execute(f"""
                SELECT source, signal_id, origin, COUNT(*) AS events, MIN(event_at) AS first_at, MAX(event_at) AS last_at
                FROM events WHERE 1 {source_filter} GROUP BY source, signal_id, origin ORDER BY source, signal_id, origin
            """, args)]
            mappings = self._mappings(db, source, None)
        return {"version": 1, "mappings": mappings,
                "inventories": inventories, "blocks": blocks, "signals": signals}
