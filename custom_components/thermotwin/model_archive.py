"""Immutable room forecasts and verification against independent target readings."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
import json
from math import ceil, isfinite
from pathlib import Path
import sqlite3

from .observe_quality import utc, utc_text

HORIZON_SECONDS = (1800, 3600, 10800, 21600, 43200, 86400)


@dataclass(frozen=True)
class ModelForecast:
    issued_at: datetime
    target_at: datetime
    data_through: datetime
    model_version: str
    source: str
    origin: str
    plan: Mapping
    weather: Mapping
    regimes: Mapping[str, str]
    air_c: Mapping[str, float]
    lower_c: Mapping[str, float]
    upper_c: Mapping[str, float]
    uncertainty_components: Mapping
    band_basis: str
    issue_id: str = ""

    @property
    def horizon_seconds(self) -> int:
        return int((self.target_at - self.issued_at).total_seconds())

    def as_dict(self) -> dict:
        return {
            "issued_at": utc_text(self.issued_at), "target_at": utc_text(self.target_at),
            "horizon_seconds": self.horizon_seconds, "data_through": utc_text(self.data_through),
            "model_version": self.model_version, "source": self.source, "origin": self.origin, "issue_id": self.issue_id,
            "model_revision": self.model_version,
            "plan": dict(self.plan), "weather": dict(self.weather), "regimes": dict(self.regimes),
            "air_c": dict(self.air_c), "lower_c": dict(self.lower_c), "upper_c": dict(self.upper_c),
            "uncertainty_components": dict(self.uncertainty_components), "band_basis": self.band_basis,
            "temperature_unit": "°C", "uncertainty_unit": "K",
        }


@dataclass(frozen=True)
class ForecastActual:
    at: datetime
    room_id: str
    air_c: float
    source: str
    origin: str
    regime: str | None = None
    available_at: datetime | None = None


class ModelForecastArchive:
    """Store complete issue deliveries locally and select only records known at a cutoff."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS model_forecasts (
                    sequence INTEGER PRIMARY KEY, source TEXT NOT NULL, origin TEXT NOT NULL, issued_at TEXT NOT NULL,
                    target_at TEXT NOT NULL, model_version TEXT NOT NULL, issue_id TEXT NOT NULL, payload TEXT NOT NULL,
                    UNIQUE (source, origin, issued_at, target_at, model_version, issue_id)
                )
                """)
            db.execute("""CREATE INDEX IF NOT EXISTS model_forecast_target
                       ON model_forecasts (source, origin, target_at, issued_at)""")

    @staticmethod
    def _time(value) -> str:
        return utc(value).isoformat(timespec="microseconds")

    def append(self, forecasts: Iterable[ModelForecast]) -> int:
        count = 0
        with closing(sqlite3.connect(self.path)) as db, db:
            for forecast in forecasts:
                row = forecast.as_dict()
                if (
                    utc(forecast.data_through) > utc(forecast.issued_at)
                    or (forecast.target_at - forecast.issued_at).total_seconds() not in HORIZON_SECONDS
                    or forecast.origin not in ("observed", "synthetic")
                    or not forecast.source or not forecast.model_version or not forecast.issue_id
                    or not (row["air_c"].keys() == row["lower_c"].keys() == row["upper_c"].keys()
                            == row["regimes"].keys())
                    or any(not row["lower_c"][room] <= central <= row["upper_c"][room]
                           for room, central in row["air_c"].items())
                ):
                    raise ValueError("invalid model forecast delivery")
                identity = (forecast.source, forecast.origin, self._time(forecast.issued_at),
                            self._time(forecast.target_at), forecast.model_version, forecast.issue_id)
                payload = json.dumps(row, allow_nan=False, sort_keys=True, separators=(",", ":"))
                cursor = db.execute("""INSERT OR IGNORE INTO model_forecasts
                                    (source, origin, issued_at, target_at, model_version, issue_id, payload)
                                    VALUES (?, ?, ?, ?, ?, ?, ?)""", (*identity, payload))
                if cursor.rowcount:
                    count += 1
                    continue
                current, = db.execute("""SELECT payload FROM model_forecasts WHERE source=? AND origin=?
                                        AND issued_at=? AND target_at=? AND model_version=? AND issue_id=?""", identity).fetchone()
                if current != payload:
                    raise ValueError("forecast already archived with different content")
        return count

    def select(
        self, target_at, *, known_at, source: str, origin: str = "observed", model_version: str | None = None,
    ) -> list[dict]:
        """Return all immutable issues for an exact target, newest issue first."""
        with closing(sqlite3.connect(self.path)) as db:
            return [json.loads(payload) for payload, in db.execute("""
                SELECT payload FROM model_forecasts
                WHERE source = ? AND origin = ? AND target_at = ? AND issued_at <= ?
                  AND (? IS NULL OR model_version = ?)
                ORDER BY issued_at DESC, sequence DESC
                """, (source, origin, self._time(target_at), self._time(known_at), model_version, model_version))]

    def latest(
        self, *, source: str, origin: str = "observed", model_version: str | None = None, known_at=None,
    ) -> list[dict]:
        """Return the six horizons of the most recently written issue at the newest instant."""
        cutoff = self._time(known_at) if known_at is not None else None
        with closing(sqlite3.connect(self.path)) as db:
            return [json.loads(payload) for payload, in db.execute("""
                WITH picked AS (
                    SELECT issued_at, model_version, issue_id FROM model_forecasts
                    WHERE source = ? AND origin = ? AND (? IS NULL OR model_version = ?)
                      AND (? IS NULL OR issued_at <= ?)
                    ORDER BY issued_at DESC, sequence DESC LIMIT 1
                )
                SELECT forecast.payload FROM model_forecasts AS forecast JOIN picked
                USING (issued_at, model_version, issue_id)
                WHERE forecast.source = ? AND forecast.origin = ? ORDER BY target_at
                """, (source, origin, model_version, model_version, cutoff, cutoff, source, origin))]


@dataclass(frozen=True)
class BandCalibration:
    source: str
    origin: str
    frozen_at: datetime
    widths_k: Mapping[tuple[str, int, str], float]
    sample_counts: Mapping[tuple[str, int, str], int]
    minimum_samples: int
    model_version: str

    def __post_init__(self) -> None:
        if not isinstance(self.model_version, str) or not self.model_version:
            raise ValueError("forecast calibration requires its thermal model revision")

    def as_dict(self):
        rows = []
        for (room, horizon, regime), count in sorted(self.sample_counts.items()):
            width = self.widths_k.get((room, horizon, regime))
            rows.append({"room_id": room, "horizon_seconds": horizon, "regime": regime,
                         "width_k": width, "samples": count,
                         "status": "calibrated" if width is not None else "insufficient_samples"})
        return {"source": self.source, "origin": self.origin, "model_version": self.model_version,
                "frozen_at": utc_text(self.frozen_at),
                "minimum_samples": self.minimum_samples, "groups": rows}

    @classmethod
    def from_dict(cls, data):
        counts, widths = {}, {}
        for row in data["groups"]:
            key = row["room_id"], row["horizon_seconds"], row["regime"]
            counts[key] = row["samples"]
            if row["width_k"] is not None:
                widths[key] = row["width_k"]
        return cls(data["source"], data["origin"], utc(data["frozen_at"]), widths, counts, data["minimum_samples"],
                   data.get("model_version"))


def _scoring_groups(forecasts, actuals, known_at=None):
    targets: dict[tuple, set] = defaultdict(set)
    for actual in actuals:
        measured = utc(actual.at)
        available = utc(actual.available_at) if actual.available_at is not None else measured
        if isfinite(actual.air_c) and measured <= available and (known_at is None or available <= known_at):
            targets[measured, actual.room_id, actual.source, actual.origin].add(actual.air_c)
    for forecast in forecasts:
        target = utc(forecast.target_at)
        if known_at is not None and target > known_at:
            continue
        for room, central in forecast.air_c.items():
            matches = targets.get((target, room, forecast.source, forecast.origin), ())
            actual = next(iter(matches)) if len(matches) == 1 else None
            # Use the regime available to the forecast at issuance, as in prediction.
            group = (forecast.source, forecast.origin, forecast.model_version,
                     room, forecast.horizon_seconds, forecast.regimes[room])
            if actual is None:
                yield group, None, None, "ambiguous_actual" if matches else "missing_exact_target"
            else:
                yield group, central - actual, forecast.lower_c[room] <= actual <= forecast.upper_c[room], None


def calibrate_bands(forecasts: Iterable[ModelForecast], actuals: Iterable[ForecastActual], *, source: str,
                    origin: str, frozen_at: datetime | str, minimum_samples: int = 10,
                    model_version: str | None = None) -> BandCalibration:
    """Freeze absolute error quantiles exclusively from resolved exact targets available at the cutoff."""
    cutoff = utc(frozen_at)
    if type(minimum_samples) is not int or minimum_samples < 5 or not source or origin not in ("observed", "synthetic"):
        raise ValueError("a stream and a minimum of five samples are required for calibration")
    eligible = [item for item in forecasts if item.source == source and item.origin == origin
                and utc(item.issued_at) <= cutoff and utc(item.target_at) <= cutoff]
    if model_version is None:
        revisions = {item.model_version for item in eligible}
        if len(revisions) != 1:
            raise ValueError("select one model revision for forecast calibration")
        model_version, = revisions
    candidates = defaultdict(dict)
    for item in eligible:
        if item.model_version == model_version:
            key = utc(item.issued_at), utc(item.target_at)
            candidates[key][item.issue_id] = item
    selected = (next(iter(variants.values())) for variants in candidates.values() if len(variants) == 1)
    grouped = defaultdict(list)
    for (_, _, _, room, horizon, regime), error, _, _ in _scoring_groups(selected, actuals, cutoff):
        values = grouped[room, horizon, regime]
        if error is not None:
            values.append(abs(error))
    widths = {key: sorted(values)[ceil(.9 * len(values)) - 1] for key, values in grouped.items()
              if len(values) >= minimum_samples}
    return BandCalibration(source, origin, cutoff, widths, {key: len(samples) for key, samples in grouped.items()},
                           minimum_samples, model_version)


def forecast_metrics(forecasts: Iterable[ModelForecast], actuals: Iterable[ForecastActual]) -> list[dict]:
    """Verify exact-target readings; conflicting duplicate readings stay unscored."""
    grouped, missing = defaultdict(list), defaultdict(lambda: defaultdict(int))
    for key, error, covered, reason in _scoring_groups(forecasts, actuals):
        residuals = grouped[key]
        if reason is None:
            residuals.append((error, covered))
        else:
            missing[key][reason] += 1
    report = []
    for key, residuals in sorted(grouped.items()):
        source, origin, model_version, room, horizon, regime = key
        count = len(residuals)
        magnitudes = sorted(abs(error) for error, _ in residuals)
        report.append({
            "source": source, "origin": origin, "model_version": model_version,
            "room_id": room, "horizon_seconds": horizon, "regime": regime,
            "samples": count, "missing": dict(missing[key]),
            "status": "available" if count >= 5 else "insufficient_samples" if count else "no_eligible_actuals",
            "mae_k": sum(magnitudes) / count if count else None,
            "bias_k": sum(error for error, _ in residuals) / count if count else None,
            "p90_absolute_error_k": magnitudes[ceil(.9 * count) - 1] if count else None,
            "band_coverage": sum(covered for _, covered in residuals) / count if count else None,
        })
    return report
