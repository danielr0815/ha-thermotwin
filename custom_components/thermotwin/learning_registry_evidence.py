"""Frozen fit and prospective observation evidence for the learning registry."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from math import isfinite

from .observe_quality import utc, utc_text

HORIZONS = ("1", "3", "6", "24")
BLOCK_LENGTH = timedelta(hours=24)
TARGET_TOLERANCE = timedelta(seconds=60)
REQUIRED_DAYS = 7


def name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("learning evidence requires a nonempty identifier")
    return value


def number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError("learning evidence requires a finite number")
    return value


def keys(value, expected):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError("learning evidence has unexpected fields")
    return value


def binding(generation, profile, critical_zones):
    if not isinstance(critical_zones, (list, tuple)):
        raise ValueError("critical learning zones must be a sequence")
    zones = tuple(sorted(name(zone) for zone in critical_zones))
    if len(set(zones)) != len(zones):
        raise ValueError("critical learning zones must be unique")
    return name(generation), name(profile), zones


def _sealed(kind, report):
    from .learning_data import evidence_id

    identifier = name(report[kind + "_id"])
    payload = {key: value for key, value in report.items() if key != kind + "_id"}
    if identifier != evidence_id(kind, payload):
        raise ValueError("learning report identity does not match its contents")


def fit_evidence(fit, evaluations, *, profile, zones, data_end, active_model_version, base_model_version):
    """Check that the server generated both reports from the same frozen fit."""
    from .learning_data import LearningProfile, SCHEMA, evidence_id

    _sealed("candidate", fit)
    frozen = LearningProfile(**fit["profile"])
    if (fit["schema"] != SCHEMA or type(fit["eligible"]) is not bool or fit["profile_id"] != profile
            or frozen.profile_id != profile or frozen.critical_zones != zones
            or fit["base_model_version"] != base_model_version or not name(fit["candidate_model_version"])):
        raise ValueError("fit does not match the quality profile")
    manifest = fit["manifest"]
    blocks = keys(manifest["blocks"], ("training", "selection", "end", "reference"))
    if (manifest["profile_id"] != profile or fit["manifest_id"] != evidence_id("manifest", manifest)
            or fit["training"] != blocks["training"] or fit["selection"] != blocks["selection"]
            or utc(fit["calibration_frozen_at"]) != utc(blocks["selection"]["end"])
            or utc(blocks["training"]["end"]) >= utc(blocks["selection"]["start"])
            or utc(blocks["selection"]["end"]) >= utc(blocks["end"]["start"])
            or len({(block["source"], block["origin"]) for block in blocks.values()}) != 1):
        raise ValueError("fit does not match the frozen historical manifest")
    chronology = sorted((utc(block["start"]), utc(block["end"])) for block in blocks.values())
    if (any(start >= end or end > data_end for start, end in chronology)
            or any(left[1] >= right[0] for left, right in zip(chronology, chronology[1:]))):
        raise ValueError("fit includes overlapping data or exceeds its reserved cutoff")
    for factor in keys(fit["multipliers"], ("heat", "loss")).values():
        if not 0.2 <= number(factor) <= 2.5:
            raise ValueError("learned thermal multiplier is outside the physical bounds")
    if len(evaluations) != 2 or {report["role"] for report in evaluations} != {"end", "reference"}:
        raise ValueError("fit requires held-out end and frozen reference reports")
    for report in evaluations:
        _sealed("evaluation", report)
        if (report["schema"] != SCHEMA
                or report["candidate_id"] != fit["candidate_id"]
                or report["candidate_model_version"] != fit["candidate_model_version"]
                or report["profile_id"] != profile
                or report["manifest_id"] != fit["manifest_id"]
                or report["active_model_version"] != active_model_version
                or type(report["passed"]) is not bool
                or report["block"]["role"] != report["role"]
                or report["block"]["block_id"] != report["block_id"]
                or report["block"] != fit["manifest"]["blocks"][report["role"]]):
            raise ValueError("held-out assessment does not match the recorded fit")
    qualified = fit["eligible"] and all(report["passed"] for report in evaluations)
    if qualified:
        members = keys(fit["critical_zones"], zones)
        if any(not items for items in members.values()):
            raise ValueError("a qualified fit requires every critical thermal zone")
        rooms = {name(room) for group in members.values() for room in group}
        for bands in keys(fit["calibration_k"], rooms).values():
            if any(number(width) <= 0 for width in keys(bands, HORIZONS).values()):
                raise ValueError("qualified fit requires positive frozen band widths")
        for report in evaluations:
            for room_scores in keys(report["metrics"]["regular_rooms"], rooms).values():
                for scores in keys(room_scores, HORIZONS).values():
                    if number(scores["candidate"]["mae_k"]) < 0:
                        raise ValueError("invalid assessed prediction error")
                    number(scores["candidate"]["bias_k"])
    return qualified


def _forecast_cells(forecasts, zones):
    result = {}
    for zone, horizons in keys(forecasts, zones).items():
        cells = keys({str(k): v for k, v in horizons.items()}, HORIZONS)
        if len(horizons) != len(cells):
            raise ValueError("forecast horizons must be unique")
        result[zone] = {}
        for hour, cell in cells.items():
            point, lower, upper = [number(value) for value in cell]
            if not lower <= point <= upper:
                raise ValueError("forecast band must contain its point forecast")
            result[zone][hour] = [point, lower, upper]
    return result


@dataclass
class PredictionBlock:
    """One pre-issued prediction, with punctual target observations as they arrive."""

    model_id: str
    origin: datetime
    forecasts: dict
    targets: dict = field(default_factory=dict)
    issue: bool = False

    @classmethod
    def issue_at(cls, model_id, origin, forecasts, zones, widths):
        forecasts = _forecast_cells(forecasts, zones)
        for zone, horizons in widths.items():
            for hour, width in horizons.items():
                point, low, high = forecasts[zone][hour]
                if abs(point - low - width) > 1e-8 or abs(high - point - width) > 1e-8:
                    raise ValueError("shadow forecast does not use the frozen band calibration")
        return cls(model_id, origin, forecasts)

    def update(self, at, air_c, usable, technical_issue=False):
        if not self.origin < at <= self.end + TARGET_TOLERANCE:
            return False
        self.issue |= technical_issue
        for hour in HORIZONS:
            due = self.origin + timedelta(hours=int(hour))
            if hour not in self.targets and at >= due:
                values = {}
                if usable and at <= due + TARGET_TOLERANCE:
                    values = {zone: number(air_c[zone]) for zone in self.forecasts if zone in air_c}
                self.targets[hour] = {"at": utc_text(at), "air_c": values}
        return set(self.targets) == set(HORIZONS)

    @property
    def end(self):
        return self.origin + BLOCK_LENGTH

    @property
    def complete(self):
        return set(self.targets) == set(HORIZONS)

    def errors(self):
        if self.issue or not self.complete or not self.forecasts:
            return None
        if any(set(target["air_c"]) != set(self.forecasts) for target in self.targets.values()):
            return None
        return {zone: {hour: cells[0] - self.targets[hour]["air_c"][zone] for hour, cells in row.items()}
                for zone, row in self.forecasts.items()}

    def passed(self, limits, bias_limit):
        errors = self.errors()
        if errors is None:
            return False
        for row in errors.values():
            if abs(row["3"]) > bias_limit or any(abs(row[hour]) > limit for hour, limit in limits.items()):
                return False
        return True

    def export(self):
        return {"model_id": self.model_id, "origin": utc_text(self.origin), "forecasts": self.forecasts,
                "targets": self.targets, "issue": self.issue}

    @classmethod
    def restore(cls, data, *, zones, widths, model, after, now):
        keys(data, ("model_id", "origin", "forecasts", "targets", "issue"))
        origin = utc(data["origin"])
        if model != data["model_id"] or not after <= origin <= now or type(data["issue"]) is not bool:
            raise ValueError("observation block does not match its version or publication time")
        result = cls.issue_at(model, origin, data["forecasts"], zones, widths)
        if not isinstance(data["targets"], dict) or set(data["targets"]) - set(HORIZONS):
            raise ValueError("invalid outcome horizons")
        last = origin
        for hour in ("1", "3", "6", "24"):
            if hour not in data["targets"]:
                if any(int(future) > int(hour) for future in data["targets"]):
                    raise ValueError("learning observations skip a target")
                break
            target = keys(data["targets"][hour], ("at", "air_c"))
            at = utc(target["at"])
            due = origin + timedelta(hours=int(hour))
            if (not last <= at <= min(now, result.end + TARGET_TOLERANCE) or at < due
                    or not isinstance(target["air_c"], dict) or set(target["air_c"]) - set(zones)
                    or (target["air_c"] and at > due + TARGET_TOLERANCE)):
                raise ValueError("outcome does not correspond to its original target")
            for value in target["air_c"].values():
                number(value)
            last = at
        result.targets = data["targets"]
        result.issue = data["issue"]
        return result


def drift_failures(samples, limits, bias_limit, reference):
    """Compare valid daily errors with the frozen profile per zone."""
    failures = []
    for zone in samples[0]:
        bias = sum(sample[zone]["3"] for sample in samples) / len(samples)
        # Compare with the frozen reference plus a margin, bounded by the profile.
        def threshold(hour, metric, limit):
            measured = abs(reference[zone][hour]["candidate"][metric])
            return min(limit, max(0.5 * limit, 1.25 * measured))

        exceeded = [
            hour for hour, limit in limits.items()
            if sum(abs(sample[zone][hour]) for sample in samples) / len(samples) > threshold(hour, "mae_k", limit)
        ]
        if exceeded or abs(bias) > threshold("3", "bias_k", bias_limit):
            failures.append({"zone": zone, "mae_hours": exceeded, "bias_3h_k": bias})
    return failures
