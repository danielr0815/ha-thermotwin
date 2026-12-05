"""Append-only heat-meter readings with explicit physical boundaries and discontinuities."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from decimal import Decimal
from math import isfinite
from pathlib import Path

from .observe_store import utc_text

BOUNDARIES = ("dwelling_import", "circuit_heat", "room_emission")
ACTIONS = ("reading", "reset", "replacement", "confirm_reading")


class MeterJournal:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.touch(mode=0o600, exist_ok=True)
        with closing(sqlite3.connect(path)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS readings (
                meter TEXT NOT NULL, boundary TEXT NOT NULL, at TEXT NOT NULL, payload TEXT NOT NULL,
                PRIMARY KEY(meter, boundary, at))""")
            db.execute("""CREATE TABLE IF NOT EXISTS discontinuities (
                meter TEXT NOT NULL, boundary TEXT NOT NULL, at TEXT NOT NULL, payload TEXT NOT NULL,
                PRIMARY KEY(meter, boundary, at))""")

            db.execute("""CREATE TABLE IF NOT EXISTS alternatives (
                meter TEXT, boundary TEXT, at TEXT, payload TEXT,
                PRIMARY KEY(meter,boundary,at,payload))""")
            db.execute("""CREATE TABLE IF NOT EXISTS confirmations (
                meter TEXT, boundary TEXT, at TEXT, alternatives_count INTEGER, payload TEXT,
                PRIMARY KEY(meter,boundary,at,alternatives_count))""")

    def record(self, reading: dict) -> None:
        if not isinstance(reading.get("meter_id"), str):
            raise ValueError("Meter ID must be text")
        meter = reading["meter_id"].strip()
        boundary, action = reading["measurement_boundary"], reading.get("action", "reading")
        if not meter or boundary not in BOUNDARIES or action not in ACTIONS:
            raise ValueError("Invalid meter, boundary or reading type")
        at = utc_text(reading["timestamp"])
        data = {
            "meter_id": meter,
            "measurement_boundary": boundary,
            "timestamp": at,
            "action": action,
            "source": "manual",
            "unit": "kWh",
            "measured_or_estimated": "measured",
        }
        for field in ("cumulative_energy_kwh", "display_resolution"):
            val = reading[field]
            if (
                type(val) not in (int, float)
                or not isfinite(val)
                or val < 0
                or (field == "display_resolution" and val == 0)
            ):
                raise ValueError("Invalid cumulative energy or display resolution")
            data[field] = float(val)
        for key in ("note", "photo_reference"):
            if key in reading:
                if not isinstance(reading[key], str):
                    raise ValueError("Invalid reading annotation")
                if reading[key].strip():
                    data[key] = reading[key].strip()
        payload = json.dumps(data, sort_keys=True, allow_nan=False)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT payload FROM readings WHERE meter=? AND boundary=? AND at=?",
                (meter, boundary, at),
            ).fetchone()
            if not existing:
                if action == "confirm_reading":
                    raise ValueError("No conflicting reading to confirm")
                db.execute("INSERT INTO readings VALUES (?,?,?,?)", (meter, boundary, at, payload))
                return
            original = json.loads(existing[0])
            key = (meter, boundary, at)
            values = [
                original,
                *(
                    json.loads(r[0])
                    for r in db.execute(
                        "SELECT payload FROM alternatives WHERE meter=? AND boundary=? AND at=?",
                        key,
                    )
                ),
            ]

            def same_display(candidate):
                return all(
                    data[k] == candidate[k] for k in ("cumulative_energy_kwh", "display_resolution")
                )

            if action == "confirm_reading":
                if len(values) < 2 or not any(same_display(v) for v in values):
                    raise ValueError("Select one of the recorded readings and its resolution")
                prior = db.execute(
                    "SELECT payload FROM confirmations WHERE meter=? AND boundary=? AND at=? AND alternatives_count=?",
                    (*key, len(values) - 1),
                ).fetchone()
                if prior and not same_display(json.loads(prior[0])):
                    raise ValueError("A different reading was already confirmed")
                db.execute(
                    "INSERT OR IGNORE INTO confirmations VALUES (?,?,?,?,?)",
                    (*key, len(values) - 1, payload),
                )
                return
            if action == "reading":
                if not any(same_display(v) for v in values):
                    db.execute("INSERT INTO alternatives VALUES (?,?,?,?)", (*key, payload))
                return
            if existing[0] == payload:
                return
            if len(values) > 1:
                selected = db.execute(
                    "SELECT payload FROM confirmations WHERE meter=? AND boundary=? AND at=? AND alternatives_count=?",
                    (*key, len(values) - 1),
                ).fetchone()
                if not selected:
                    raise ValueError("Confirm the conflicting reading first")
                original = json.loads(selected[0])
            resolution = db.execute(
                "SELECT payload FROM discontinuities WHERE meter=? AND boundary=? AND at=?",
                (meter, boundary, at),
            ).fetchone()
            if resolution and resolution[0] == payload:
                return
            if (
                resolution
                or action == "reading"
                or original["action"] not in ("reading", "confirm_reading")
                or original["cumulative_energy_kwh"] != data["cumulative_energy_kwh"]
                or original["display_resolution"] != data["display_resolution"]
            ):
                raise ValueError("A different reading already exists at this time")
            db.execute(
                "INSERT INTO discontinuities VALUES (?,?,?,?)", (meter, boundary, at, payload)
            )

    def report(self) -> dict:
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN")
            rows = db.execute("""SELECT r.meter, r.boundary, r.at, r.payload, d.payload
                FROM readings r LEFT JOIN discontinuities d USING(meter,boundary,at)
                ORDER BY r.meter,r.boundary,r.at""")
            readings = []
            for meter, boundary, at, original, resolution in rows:
                key = (meter, boundary, at)
                others = [
                    json.loads(r[0])
                    for r in db.execute(
                        "SELECT payload FROM alternatives WHERE meter=? AND boundary=? AND at=? ORDER BY payload",
                        key,
                    )
                ]
                selected = None
                if others:
                    confirmed = db.execute(
                        "SELECT payload FROM confirmations WHERE meter=? AND boundary=? AND at=? AND alternatives_count=?",
                        (*key, len(others)),
                    ).fetchone()
                    selected = confirmed[0] if confirmed else None
                reading = json.loads(resolution or selected or original)
                if selected and not resolution:
                    reading["action"] = json.loads(original)["action"]
                if resolution or others:
                    reading["original"] = json.loads(original)
                if others:
                    candidates = [json.loads(original), *others]
                    reading["conflicting_values_kwh"] = sorted(
                        {v["cumulative_energy_kwh"] for v in candidates}
                    )
                    reading["conflicting_readings"] = [
                        {k: v[k] for k in ("cumulative_energy_kwh", "display_resolution")}
                        for v in candidates
                    ]
                    reading["conflict_resolved"] = bool(selected)
                readings.append(reading)
        intervals = []
        previous = None
        unresolved = False
        for reading in readings:
            if previous is None or any(
                reading[k] != previous[k] for k in ("meter_id", "measurement_boundary")
            ):
                unresolved = False
                reading["status"] = (
                    "needs_review" if reading.get("conflict_resolved") is False else "anchor"
                )
            else:
                delta = Decimal(str(reading["cumulative_energy_kwh"])) - Decimal(
                    str(previous["cumulative_energy_kwh"])
                )
                if (
                    reading.get("conflict_resolved") is False
                    or previous.get("conflict_resolved") is False
                ):
                    status = "needs_review"
                elif reading["action"] != "reading":
                    status = reading["action"]
                    unresolved = False
                elif delta < 0 or unresolved:
                    status = "needs_review"
                    unresolved = True
                else:
                    status = "measured"
                reading["status"] = status
                measured = status == "measured"
                resolution = (
                    Decimal(str(previous["display_resolution"]))
                    + Decimal(str(reading["display_resolution"]))
                ) / 2
                intervals.append(
                    {
                        "meter_id": reading["meter_id"],
                        "measurement_boundary": reading["measurement_boundary"],
                        "source": "manual",
                        "unit": "kWh",
                        "measured_or_estimated": "measured" if measured else "missing",
                        "start": previous["timestamp"],
                        "end": reading["timestamp"],
                        "status": status,
                        "energy_kwh": float(delta) if measured else None,
                        "uncertainty_kwh": float(resolution) if measured else None,
                        "uncertainty_basis": "rounded_displays" if measured else None,
                    }
                )
            previous = reading
        return {"readings": readings, "intervals": intervals}
