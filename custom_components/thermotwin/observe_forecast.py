"""Local weather forecast archive with point-in-time selection for replay."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

from .observe_quality import _bounds, _normalize, utc, utc_text

_LOCAL_SOURCE = "ha-local"


def hourly_weather(archive, bindings, hour, now) -> dict[int, float]:
    """Read usable forecasts for the next 24 UTC hour boundaries."""
    if archive is None:
        return {}
    hour, now = utc(hour), utc(now)
    signals = [
        binding["signal_id"] for binding in bindings
        if binding.get("kind") == "weather_forecast"
        and binding.get("source") == _LOCAL_SOURCE
        and binding.get("origin") == "observed"
        and binding.get("enabled") is True
        and (binding.get("effective_from") is None or utc(binding["effective_from"]) <= now)
    ]
    if len(signals) != 1:
        return {}
    targets = {offset: hour + timedelta(hours=offset) for offset in range(1, 25)}
    targets = {offset: valid for offset, valid in targets.items() if valid >= now}
    if not targets:
        return {}
    try:
        rows = archive._as_of_many(signals[0], now, targets.values(), source=_LOCAL_SOURCE, origin="observed")
    except (OSError, sqlite3.Error, ValueError):
        return {}
    values = {}
    for (offset, valid), row in zip(targets.items(), rows):
        if row["status"] == "available":
            sample = _normalize(
                {"event_at": valid, "value": row["value"], "unit": row["unit"]},
                {"kind": "outdoor_temperature"},
            )
            if sample.value is not None and -100 <= sample.value <= 60:
                values[offset] = sample.value
    return values


class ForecastArchive:
    """Store revisions immutably with both source issue time and local receipt time."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS forecasts (
                    signal_id TEXT NOT NULL, source TEXT NOT NULL, origin TEXT NOT NULL,
                    issued_at TEXT NOT NULL, valid_at TEXT NOT NULL, received_at TEXT NOT NULL,
                    value_json TEXT NOT NULL, unit TEXT,
                    PRIMARY KEY (signal_id, source, origin, issued_at, valid_at, received_at, value_json, unit)
                ) WITHOUT ROWID
                """)
            db.execute("CREATE INDEX IF NOT EXISTS forecasts_by_valid_time ON forecasts (valid_at)")
            db.execute("""CREATE TABLE IF NOT EXISTS forecast_rejections (
                signal_id TEXT, received_at TEXT, reason TEXT, raw TEXT, source TEXT,
                PRIMARY KEY(signal_id, received_at, reason, raw))""")
            if "source" not in {r[1] for r in db.execute("PRAGMA table_info(forecast_rejections)")}:
                db.execute("ALTER TABLE forecast_rejections ADD COLUMN source TEXT")

    @staticmethod
    def _time(value: str | datetime) -> str:
        # Fixed width is required for SQLite lexicographic timestamp comparisons.
        return utc(value).isoformat(timespec="microseconds")

    def append(self, point: dict) -> bool:
        """Append a forecast and return whether this exact delivery was new."""
        return self.append_many((point,)) == 1

    def append_many(self, points) -> int:
        """Append one provider delivery atomically and return the new point count."""
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor = db.executemany(
                "INSERT OR IGNORE INTO forecasts VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (self._point(point) for point in points),
            )
            return cursor.rowcount

    def append_delivery(self, points) -> int:
        """Keep valid provider values and journal malformed points from the same delivery."""
        accepted, rejected = [], []
        for point in points:
            try:
                accepted.append(self._point(point))
            except (TypeError, ValueError, OverflowError, KeyError) as error:
                # The raw text may itself contain a non-standard JSON number such as NaN.
                metadata = point if isinstance(point, dict) else {}
                rejected.append(
                    (
                        str(metadata.get("signal_id")),
                        str(metadata.get("received_at")),
                        str(error),
                        json.dumps(point, default=str),
                        str(metadata.get("source")),
                    )
                )
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany(
                "INSERT OR IGNORE INTO forecasts VALUES (?, ?, ?, ?, ?, ?, ?, ?)", accepted
            )
            if rejected:
                db.executemany(
                    "INSERT OR IGNORE INTO forecast_rejections VALUES (?,?,?,?,?)", rejected
                )
        return len(rejected)

    def _point(self, point: dict) -> tuple:
        signal_id, source = point["signal_id"], point["source"]
        origin = point.get("origin", "observed")
        if (
            not isinstance(signal_id, str)
            or not signal_id
            or not isinstance(source, str)
            or not source
            or origin not in ("observed", "synthetic")
            or point.get("kind", "forecast") != "forecast"
        ):
            raise ValueError("a forecast with explicit source and origin is required")
        issued = self._time(point["issued_at"]) if point.get("issued_at") is not None else ""
        received = self._time(point["received_at"])
        valid = self._time(point["valid_at"])
        if issued and (issued > received or issued > valid):
            raise ValueError("issue time must precede or equal receipt and validity")
        unit = point.get("unit")
        if unit is not None and not isinstance(unit, str):
            raise ValueError("forecast unit must be text")
        value = json.dumps(point["value"], allow_nan=False, sort_keys=True, separators=(",", ":"))
        return signal_id, source, origin, issued, valid, received, value, unit or ""

    def as_of(self, signal_id, decision_at, valid_at, *, source=None, origin="observed") -> dict:
        """Find the newest eligible issue and revision for an exact valid instant."""
        decision, valid = self._time(decision_at), self._time(valid_at)
        if decision > valid or origin not in ("observed", "synthetic"):
            raise ValueError("forecast selection requires a nonpast target and a known origin")
        with closing(sqlite3.connect(self.path)) as db:
            return self._as_of(db, signal_id, decision, valid, source, origin)

    def _as_of_many(self, signal_id, decision_at, valid_times, *, source, origin) -> list[dict]:
        """Select all targets from one read snapshot with a short lock timeout."""
        decision = self._time(decision_at)
        uri = self.path.absolute().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True, timeout=0.1)) as db:
            db.execute("BEGIN")
            return [
                self._as_of(db, signal_id, decision, self._time(valid), source, origin)
                for valid in valid_times
            ]

    def _as_of(self, db, signal_id, decision, valid, source, origin) -> dict:
        rows = db.execute(
            """
            SELECT source, issued_at, received_at, value_json, unit,
                   CASE WHEN issued_at = '' THEN received_at ELSE issued_at END issue_order
            FROM forecasts
            WHERE signal_id = ? AND origin = ? AND valid_at = ? AND issued_at <= ? AND received_at <= ?
                  AND (? IS NULL OR source = ?)
            ORDER BY issue_order DESC, received_at DESC LIMIT 2
            """,
            (signal_id, origin, valid, decision, decision, source, source),
        ).fetchall()
        result = {
            "status": "missing",
            "signal_id": signal_id,
            "decision_at": utc_text(utc(decision)),
            "valid_at": utc_text(utc(valid)),
            "origin": origin,
        }
        if not rows:
            return result
        selected = rows[0]
        if len(rows) == 2 and (selected[5], selected[2]) == (rows[1][5], rows[1][2]):
            return result | {"status": "ambiguous"}
        selected_source, issued, received, value, unit, _ = selected
        return result | {
            "status": "available",
            "source": selected_source,
            "issued_at": utc_text(utc(issued)) if issued else None,
            "issue_time_basis": "source_issue_time" if issued else "receipt_only",
            "received_at": utc_text(utc(received)),
            "value": json.loads(value),
            "unit": unit or None,
        }

    def status(self, start, end, *, source=None, signal_ids=None) -> dict:
        """Count eligible points only for the requested source and signal selection."""
        start, end = _bounds(start, end)
        clauses, args = [], []
        if source is not None:
            clauses.append("source = ?")
            args.append(source)
        if signal_ids is not None:
            ids = tuple(signal_ids)
            clauses.append("signal_id IN (" + ",".join("?" for _ in ids) + ")")
            args.extend(ids)
        selection = "".join(" AND " + clause for clause in clauses)
        with closing(sqlite3.connect(self.path)) as db:
            counts = dict(
                db.execute(
                    "SELECT origin, COUNT(*) FROM forecasts WHERE ? <= valid_at AND valid_at < ? "
                    "AND received_at <= valid_at" + selection + " GROUP BY origin",
                    (self._time(start), self._time(end), *args),
                )
            )
            rejected = db.execute(
                "SELECT COUNT(*) FROM forecast_rejections WHERE 1" + selection,
                args,
            ).fetchone()[0]
        return {
            "status": "archived_points" if counts.get("observed") else "missing",
            "rejected_points_total": rejected,
            "eligible_observed_points": counts.get("observed", 0),
            "eligible_synthetic_points": counts.get("synthetic", 0),
        }
