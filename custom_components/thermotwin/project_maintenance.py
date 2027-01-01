"""Limit raw project storage and derive a small, private operations report."""

import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone

from .learning_history import LearningJournal
from .observe_store import QUALITIES, ObserveStore, utc_text
from .project_checkpoint import decode_checkpoint, read_checkpoint
from .project_data import ensure_regular

# Static table and column names. Wall-clock records and the accelerated virtual
# model have separate retention clocks.
_WALL_TABLES = {
    "forecasts.sqlite3": (("forecasts", "received_at"), ("forecast_rejections", "received_at")),
    "meters.sqlite3": tuple((name, "at") for name in
                            ("readings", "discontinuities", "alternatives", "confirmations")),
}
_VIRTUAL_TABLES = {"model_forecasts.sqlite3": (("model_forecasts", "issued_at"),)}


def _sqlite_prune(path, tables, cutoff, *, discard_unknown_timestamps=False):
    if not ensure_regular(path):
        return
    with closing(sqlite3.connect(f"{path.absolute().as_uri()}?mode=rw", uri=True, timeout=5)) as db, db:
        db.execute("PRAGMA secure_delete = ON")
        for table, field in tables:
            # UTC comparison accommodates both historical encodings (+00:00 and Z).
            # A rejected forecast may carry malformed receipt metadata. Its raw
            # payload must still expire even when it has no usable receipt instant.
            comparison = f"julianday({field}) < julianday(?)"
            if discard_unknown_timestamps:
                comparison += f" OR julianday({field}) IS NULL"
            db.execute(f"DELETE FROM {table} WHERE {comparison}", (cutoff,))


def maintain_wall(directory, policy, now):
    """Expire only real-time project journals, never Recorder or virtual history."""
    wall_cutoff = utc_text(now - timedelta(days=policy.raw_days))
    observe = directory / "observe.sqlite3"
    if ensure_regular(observe):
        ObserveStore(observe).prune(now, raw_days=policy.raw_days, quality_days=policy.quality_days)
    for name, tables in _WALL_TABLES.items():
        _sqlite_prune(directory / name, tables, wall_cutoff,
                      discard_unknown_timestamps=name == "forecasts.sqlite3")


def maintain(project, model_now, *, now=None):
    """Prune outside the actuator lock, using one transaction per project database."""
    now = datetime.now(timezone.utc) if now is None else now
    policy = project.policy()
    maintain_wall(project.observations, policy, now)
    virtual_cutoff = utc_text(model_now - timedelta(days=policy.raw_days))
    for name, tables in _VIRTUAL_TABLES.items():
        _sqlite_prune(project.observations / name, tables, virtual_cutoff)
    if ensure_regular(project.learning):
        LearningJournal(project.learning).prune(virtual_cutoff)


def diagnostics(project, simulation=None, revision=None) -> dict:
    """Export a fixed projection of counts, flags and pseudonyms without source strings."""
    if simulation is None:
        saved = read_checkpoint(project.project_files()["checkpoint.json"], project.key)
        simulation, _, revision, _, _ = decode_checkpoint(saved, restart=False)
    config = simulation.configuration()
    path = project.observations / "observe.sqlite3"
    count = 0
    quality = dict.fromkeys(sorted(QUALITIES), 0)
    if ensure_regular(path):
        with closing(sqlite3.connect(f"{path.absolute().as_uri()}?mode=ro", uri=True, timeout=5)) as db:
            count = db.execute("SELECT COUNT(*) FROM mappings").fetchone()[0]
            aggregate_exists = db.execute(
                "SELECT 1 FROM sqlite_schema WHERE name = 'observation_daily_counts'"
            ).fetchone()
            if aggregate_exists:
                for key, rows in db.execute(
                    "SELECT quality, SUM(samples) FROM observation_daily_counts GROUP BY quality"
                ):
                    if key in quality and type(rows) is int:
                        quality[key] = rows
    return {
        "version": 1,
        "revision": revision,
        "rooms": [{"id": f"room-{index}"} for index in range(1, len(config["rooms"]) + 1)],
        "circuits": len(config["circuits"]),
        "programs": len(config["programs"]),
        "observed_bindings": count,
        "archived_observation_quality": quality,
        "model_configured": simulation._model_lab is not None,
        "virtual_controller_configured": simulation._local_control is not None,
        "storage": project.status(),
    }
