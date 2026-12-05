"""Fit and independently assess a frozen M4 thermal model candidate."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import timedelta
from importlib.resources import files
import json
from math import ceil, fsum
from zoneinfo import ZoneInfo

from .learning_data import HORIZONS_H, SCHEMA, SUPPLEMENTARY_HORIZONS_H, evidence_id, evidence_json
from .learning_evaluation_fit import fit_parameters
from .learning_evaluation_replay import (
    assessment_windows,
    check_cancelled,
    comparable_predictions,
    critical_rooms,
)
from .observe_quality import utc, utc_text
from .thermal_model import MODEL_SCHEMA, ThermalModel

_MODELS = ("candidate", "active", "persistence", "inertial")


@dataclass(frozen=True)
class CandidateFit:
    """Candidate thermal kernel plus immutable evidence for the registry."""

    model: ThermalModel
    _evidence: str

    def as_dict(self):
        return json.loads(self._evidence)

    @property
    def candidate_id(self):
        return self.as_dict()["candidate_id"]

    @property
    def calibration_k(self):
        return self.as_dict()["calibration_k"]

    @property
    def calibration_frozen_at(self):
        return self.as_dict()["calibration_frozen_at"]


def _fit_evidence(report):
    return evidence_json(report | {"candidate_id": evidence_id("candidate", report)})


def _issue_blocks(issues, horizon):
    """Assign overlapping origins to equally weighted blocks with disjoint anchor intervals."""
    anchor = None
    membership = {}
    for issue in sorted(set(issues)):
        if anchor is None or issue >= anchor + timedelta(hours=horizon):
            anchor = issue
        membership[issue] = anchor
    return membership


def _independent(issues, horizon):
    return len(set(_issue_blocks(issues, horizon).values()))


def _qualification_rows(rows, block, profile):
    """Use a fixed nonoverlapping origin schedule; missing origins are never replaced."""
    issue_step = timedelta(hours=profile.issue_step_h)
    return [row for row in rows
            if (row[0] - block.start) // issue_step % ceil(row[1].horizon_h / profile.issue_step_h) == 0]


def _grouped(rows, horizon):
    blocks = defaultdict(list)
    membership = _issue_blocks([row[0] for row in rows], horizon)
    for row in rows:
        blocks[membership[row[0]]].append(row)
    return list(blocks.values())


def _block_mean(blocks, value):
    return fsum(fsum(value(row) for row in block) / len(block) for block in blocks) / len(blocks)


def _block_quantile(blocks, value, fraction):
    if not blocks:
        return None
    samples = sorted((value(row), 1 / len(block)) for block in blocks for row in block)
    threshold = fraction * len(blocks)
    cumulative = 0.0
    for result, weight in samples:
        cumulative += weight
        if cumulative + 1e-12 >= threshold:
            return result
    return samples[-1][0]


def _error_metrics(rows, model_name, horizon, calibration):
    if not rows:
        return {"samples": 0, "issues": 0, "independent_blocks": 0, "mae_k": None, "bias_k": None,
                "band_coverage": None, "median_band_width_k": None, "p90_absolute_error_k": None}
    blocks = _grouped(rows, horizon)
    issues = {row[0] for row in rows}
    widths = {(target.room, horizon): calibration.get(target.room, {}).get(str(horizon))
              for _, target, _ in rows}
    has_bands = model_name == "candidate" and all(width is not None for width in widths.values())
    covered = _block_mean(blocks, lambda row: abs(row[2][model_name]) <= widths[row[1].room, horizon]) if has_bands else None
    full_widths = sorted(2 * widths[target.room, horizon] for _, target, _ in rows) if has_bands else []
    return {
        "samples": len(rows), "issues": len(issues), "independent_blocks": len(blocks),
        "mae_k": _block_mean(blocks, lambda row: abs(row[2][model_name])),
        "bias_k": _block_mean(blocks, lambda row: row[2][model_name]),
        "p90_absolute_error_k": _block_quantile(blocks, lambda row: abs(row[2][model_name]), .90),
        "band_coverage": covered,
        "median_band_width_k": full_widths[len(full_widths) // 2] if full_widths else None,
    }


def _metrics(rows, horizon, calibration):
    return {name: _error_metrics(rows, name, horizon, calibration) for name in _MODELS}


def _calibrate(rows, rooms):
    widths, counts = {}, {}
    for room in rooms:
        widths[room], counts[room] = {}, {}
        for horizon in HORIZONS_H:
            scored = [row for row in rows if row[1].room == room and row[1].horizon_h == horizon
                      and row[1].stratum == "regular"]
            blocks = _grouped(scored, horizon)
            width = _block_quantile(blocks, lambda row: abs(row[2]["candidate"]), .90)
            if width is not None:
                widths[room][str(horizon)] = max(.01, width)
            counts[room][str(horizon)] = {"samples": len(scored), "independent_blocks": len(blocks)}
    return widths, counts


def _learned_groups(groups, previous):
    retained = {key for key, record in groups.items() if record["source_status"] == "frozen_prior"
                and record["prior"]["source"] == "last_approved"}
    if retained and previous is None:
        return None
    newly_fitted = {key for key, record in groups.items() if record["source_status"] == "training_fitted"}
    return sorted(newly_fitted | (retained & set(previous or ())))


def _selection_simplification(base, profile, selection, windows, baseline, values, groups, previous, full_scores, cancel):
    """Offer one fewer previously learned factor using selection data only."""
    full = _qualification_rows([row for row in full_scores if row[1].stratum == "regular"], selection, profile)
    full_weighted, _ = _weighted_excited(full, profile)
    if not full_weighted:
        return None, []
    full_room_metrics, _ = _assessment_metrics(full, {}, critical_rooms(base, profile)[1], {})
    attempts = []
    accepted = []
    for key in previous:
        group = groups[key]
        if (group["source_status"] != "training_fitted" or not group["prior"]["lower"] <= 1 <= group["prior"]["upper"]):
            continue
        reduced_groups = groups | {key: group | {"candidate": 1.0, "source_status": "structural_base_after_selection"}}
        if len(_learned_groups(reduced_groups, previous)) >= len(previous):
            continue
        reduced = base.with_multipliers(**(values | {key: 1.0}))
        scored, technical = comparable_predictions(reduced, reduced, baseline, profile, selection, windows, cancel=cancel)
        regular = _qualification_rows([row for row in scored if row[1].stratum == "regular"], selection, profile)
        weighted, _ = _weighted_excited(regular, profile)
        distance = weighted["candidate"] - full_weighted["candidate"] if weighted else None
        metrics, _ = _assessment_metrics(regular, {}, critical_rooms(base, profile)[1], {})
        common = len(regular) == len(full)
        room_limits_met = common and all(
            item["candidate"]["mae_k"] <= (1 + profile.maximum_active_degradation) * old["candidate"]["mae_k"] + 1e-9
            for room, scores in metrics.items() for horizon, item in scores.items()
            if (old := full_room_metrics[room][horizon])["candidate"]["samples"] and item["candidate"]["samples"]
        )
        passed = (not technical and room_limits_met and distance is not None
                  and distance <= profile.active_equivalence_margin_k + 1e-12)
        attempts.append({"group": key, "physical_base_multiplier": 1.0, "accepted": passed,
                         "excess_selection_mae_k": distance, "per_room_limits_met": room_limits_met,
                         "common_scores": common, "technical_errors": len(technical)})
        if passed:
            accepted.append((distance, key, reduced, scored, reduced_groups))
    return min(accepted, key=lambda variant: variant[:2], default=None), attempts


def fit_candidate(model, profile, training, selection, *, manifest=None, priors=None, actuator_profile=None,
                  previously_learned_parameters=None, cancel=None):
    """Adapt only independently identifiable groups; use later selection solely for calibration."""
    check_cancelled(cancel)
    if (training.role != "training" or selection.role != "selection" or training.end >= selection.start
            or (training.source, training.origin) != (selection.source, selection.origin)):
        raise ValueError("the candidate requires separate chronological training and selection blocks")
    if manifest is not None and (manifest.profile.profile_id != profile.profile_id
                                 or manifest.training.block_id != training.block_id
                                 or manifest.selection.block_id != selection.block_id):
        raise ValueError("fit blocks and profile must match their frozen manifest")
    previous = None if previously_learned_parameters is None else tuple(sorted(previously_learned_parameters))
    if previous is not None and (len(set(previous)) != len(previous) or set(previous) - {"heat", "loss"}):
        raise ValueError("the previous learned groups must name unique thermal factors")
    zones, rooms = critical_rooms(model, profile)
    values, groups, baseline, ranges, starts, reasons, exclusions = fit_parameters(model, profile, training, priors, cancel=cancel)
    if manifest is None:
        reasons.append("historical_manifest_required")
    candidate = model.with_multipliers(**values)
    windows, selection_exclusions, _ = assessment_windows(candidate, profile, selection, cancel=cancel)
    scored, technical = comparable_predictions(candidate, candidate, baseline, profile, selection, windows, cancel=cancel)
    simplification = None
    attempts = []
    if previous and not reasons and not technical:
        simpler, attempts = _selection_simplification(model, profile, selection, windows, baseline, values, groups,
                                                      previous, scored, cancel)
        if simpler is not None:
            _, simplification, candidate, scored, groups = simpler
            values = values | {simplification: 1.0}
    widths, counts = _calibrate(_qualification_rows(scored, selection, profile), rooms)
    if technical:
        reasons.append("selection_technical_error")
    if any(value["independent_blocks"] < 2 for room in counts.values() for value in room.values()):
        reasons.append("selection_insufficient_calibration_blocks")
    learned = _learned_groups(groups, previous)
    report = {
        "schema": SCHEMA, "profile_id": profile.profile_id, "profile": profile.as_dict(),
        "previously_learned_parameters": previous, "learned_parameter_groups": learned,
        "learned_parameter_count": len(learned) if learned is not None else None,
        "selection_simplification": {"selected_group": simplification, "attempts": attempts,
                                     "equivalence_margin_k": profile.active_equivalence_margin_k},
        "software": {"integration_version": json.loads(files(__package__).joinpath("manifest.json").read_text())["version"],
                     "thermal_schema": MODEL_SCHEMA, "assessment_schema": SCHEMA},
        "model_structure": {"family": "thermal_room_mass_floor_and_water",
                            "rooms": model.room_ids, "floors": tuple(floor.id for floor in model.floors),
                            "circuits": model.circuit_ids, "adapted_groups": ("heat", "loss"),
                            "topology_revision": model.topology_revision},
        "manifest_id": manifest.manifest_id if manifest is not None else None,
        "manifest": manifest.as_dict() if manifest is not None else None,
        "actuator_profile": actuator_profile,
        "candidate_model_version": candidate.version, "base_model_version": model.version,
        "topology_revision": model.topology_revision, "training": training.as_dict(), "selection": selection.as_dict(),
        "training_exclusions": exclusions, "selection_exclusions": selection_exclusions,
        "selection_technical_errors": technical, "multipliers": values, "parameter_groups": groups,
        "baseline": baseline, "operating_range": ranges, "optimization_starts": starts,
        "calibration_k": widths, "calibration_counts": counts, "calibration_frozen_at": utc_text(selection.end),
        "critical_zones": zones, "data_cutoff": utc_text(selection.end), "eligible": not reasons, "reasons": reasons,
        "energy_scale": candidate.energy_anchor or "unanchored_model_prior",
    }
    return CandidateFit(candidate, _fit_evidence(report))


def _validate_assessment(fit, active, profile, block):
    evidence = fit.as_dict()
    if (evidence["profile_id"] != profile.profile_id or evidence["topology_revision"] != active.topology_revision
            or evidence["candidate_model_version"] != fit.model.version):
        raise ValueError("assessment profile and thermal topology must match the candidate")
    if block.role not in ("end", "reference", "shadow", "drift"):
        raise ValueError("assessment requires a held-out end, reference, shadow or drift block")
    selection = evidence["selection"]
    if (block.source, block.origin) != (selection["source"], selection["origin"]):
        raise ValueError("assessment data must match the candidate's source and origin")
    frozen = evidence["manifest"]["blocks"] if evidence["manifest"] is not None else {}
    if block.role in ("end", "reference"):
        if not frozen or frozen[block.role]["block_id"] != block.block_id:
            raise ValueError("test evidence differs from the frozen block manifest")
    elif not frozen or block.start <= max(utc(item["end"]) for item in frozen.values()):
        raise ValueError("post-selection assessment must follow every frozen historical block")
    return evidence


def _weighted_excited(rows, profile):
    horizon_weights = dict(zip(HORIZONS_H[:3], profile.weights, strict=True))
    timezone = ZoneInfo(profile.timezone)
    score = {}
    counts = {}
    for horizon, weight in horizon_weights.items():
        subset = [row for row in rows if row[1].horizon_h == horizon and row[1].excited]
        if subset:
            blocks = _grouped(subset, horizon)
            counts[str(horizon)] = {"samples": len(subset), "independent_blocks": len(blocks),
                                    "calendar_days": len({row[0].astimezone(timezone).date() for row in subset})}
            for name in _MODELS:
                score[name] = score.get(name, 0) + weight * _block_mean(blocks, lambda row: abs(row[2][name]))
    return ({name: value / sum(profile.weights) for name, value in score.items()} if len(counts) == 3 else {}), counts


def _day_counts(rows, rooms, cohorts, profile, step):
    tz = ZoneInfo(profile.timezone)
    full_issue_targets = {(room, horizon) for room in rooms for horizon in HORIZONS_H}
    covered = defaultdict(set)
    for issue, target, _ in rows:
        covered[issue].add((target.room, target.horizon_h))
    good = Counter(issue.astimezone(tz).date().isoformat()
                   for issue, targets in covered.items() if full_issue_targets <= targets)
    days = {}
    for day, expected in cohorts.items():
        days[day] = {"expected_issues": expected, "covered_issues": good[day],
                     "coverage": good[day] / expected,
                     "usable": good[day] >= ceil(24 / step * profile.coverage_min) and good[day] / expected >= profile.coverage_min}
    return days


def _assessment_metrics(rows, zones, rooms, calibration):
    strata = ("regular", "ventilation", "unknown_disturbance")
    rooms_report = {}
    for room in rooms:
        rooms_report[room] = {
            str(horizon): _metrics([row for row in rows if row[1].room == room and row[1].horizon_h == horizon],
                                   horizon, calibration)
            for horizon in HORIZONS_H
        }
    zones_report = {}
    for label, members in zones.items():
        by_zone = [row for row in rows if row[1].room in members]
        zones_report[label] = {
            str(horizon): {
                stratum: _metrics([row for row in by_zone if row[1].horizon_h == horizon and row[1].stratum == stratum],
                                  horizon, calibration) for stratum in strata
            } for horizon in HORIZONS_H
        }
    return rooms_report, zones_report


def _additional_metrics(rows, rooms):
    supplemental = {str(horizon): {
        "status": "available" if any(row[1].horizon_h == horizon for row in rows) else "unknown_no_punctual_targets",
        "rooms": {room: _metrics([row for row in rows if row[1].room == room and row[1].horizon_h == horizon],
                                  horizon, {}) for room in rooms},
    } for horizon in SUPPLEMENTARY_HORIZONS_H}
    regimes = {
        regime: {room: {
            str(horizon): _metrics([row for row in rows if row[1].room == room and row[1].horizon_h == horizon
                                    and row[1].stratum == "regular" and row[1].regime == regime], horizon, {})
            for horizon in HORIZONS_H
        } for room in rooms}
        for regime in ("heating", "afterheat", "cooling", "unknown")
    }
    return supplemental, regimes


def _compare_active(improvement_k, candidate_complexity, active_complexity, profile):
    less_complex = (candidate_complexity is not None and active_complexity is not None
                    and candidate_complexity < active_complexity)
    if improvement_k is not None and improvement_k + 1e-12 >= profile.minimum_active_improvement_k:
        return "material_improvement"
    if less_complex and improvement_k is not None and abs(improvement_k) <= profile.active_equivalence_margin_k + 1e-12:
        return "equivalent_with_fewer_learned_parameters"
    return "no_material_active_improvement"


def evaluate_candidate(fit, active_model, profile, block, *, active_complexity=None, cancel=None):
    """Score common free forecasts with frozen inputs and a single candidate-independent test mask."""
    check_cancelled(cancel)
    if active_complexity is not None and (type(active_complexity) is not int or not 0 <= active_complexity <= 2):
        raise ValueError("the active learned-parameter count must be between zero and two")
    evidence = _validate_assessment(fit, active_model, profile, block)
    zones, rooms = critical_rooms(fit.model, profile)
    windows, excluded, cohorts = assessment_windows(fit.model, profile, block,
                                                     (*HORIZONS_H, *SUPPLEMENTARY_HORIZONS_H), cancel=cancel)
    scored, technical = comparable_predictions(fit.model, active_model, evidence["baseline"], profile, block, windows, cancel=cancel)
    supplemental, regimes = _additional_metrics(scored, rooms)
    rows = [row for row in scored if row[1].horizon_h in HORIZONS_H]
    ordinary = [row for row in rows if row[1].stratum == "regular"]
    calibration = evidence["calibration_k"]
    rooms_report, zones_report = _assessment_metrics(rows, zones, rooms, calibration)
    regular_report, _ = _assessment_metrics(ordinary, {}, rooms, calibration)
    qualifying = _qualification_rows(ordinary, block, profile)
    qualification_report, _ = _assessment_metrics(qualifying, {}, rooms, calibration)
    weighted, excited_counts = _weighted_excited(qualifying, profile)
    days = _day_counts(ordinary, rooms, cohorts, profile, profile.issue_step_h)
    calendar_days = (block.end.astimezone(ZoneInfo(profile.timezone)).date()
                     - block.start.astimezone(ZoneInfo(profile.timezone)).date()).days + 1
    reasons = []
    minimum_days = {"end": profile.minimum_usable_days, "reference": profile.minimum_reference_days,
                    "shadow": profile.minimum_shadow_days, "drift": 1}[block.role]
    usable_days = sorted(day for day, status in days.items() if status["usable"])
    if block.role == "end" and calendar_days < profile.minimum_calendar_days:
        reasons.append("calendar_span")
    if len(usable_days) < minimum_days:
        reasons.append("insufficient_usable_days")
    independent_24h = len({row[0] for row in qualifying if row[1].horizon_h == 24})
    if independent_24h < minimum_days:
        reasons.append("insufficient_independent_24h_blocks")
    if technical:
        reasons.append("technical_prediction_error")
    heating = any(target.heating and target.excited for _, target, _ in ordinary)
    cooling = any(target.cooling for _, target, _ in ordinary)
    if block.role in ("end", "reference", "drift") and (not heating or not cooling):
        reasons.append("missing_heating_or_cooling_phase")
    if not evidence["eligible"]:
        reasons.append("fit_ineligible")
    band_goal_status = {}
    for room, scores in qualification_report.items():
        band_goal_status[room] = {}
        for horizon, limit in zip(HORIZONS_H, profile.mae_limits_k, strict=True):
            scored = scores[str(horizon)]
            candidate, active = scored["candidate"], scored["active"]
            if candidate["samples"] == 0:
                reasons.append(f"missing_scores:{room}:{horizon}")
                continue
            if candidate["mae_k"] > limit:
                reasons.append(f"mae:{room}:{horizon}")
            if horizon == 3 and abs(candidate["bias_k"]) > profile.bias_3h_limit_k:
                reasons.append(f"bias:{room}")
            if candidate["mae_k"] > (1 + profile.maximum_active_degradation) * active["mae_k"] + 1e-9:
                reasons.append(f"active_regression:{room}:{horizon}")
            coverage = candidate["band_coverage"]
            band_goal_status[room][str(horizon)] = (
                "unavailable" if coverage is None else "below_goal" if coverage < profile.band_coverage_goal[0]
                else "above_goal" if coverage > profile.band_coverage_goal[1] else "within_goal"
            )
    best = min((weighted[name], name) for name in ("inertial", "persistence")) if weighted else None
    improvement = None
    active_improvement = weighted["active"] - weighted["candidate"] if weighted else None
    candidate_complexity = evidence["learned_parameter_count"]
    active_comparison = _compare_active(active_improvement, candidate_complexity, active_complexity, profile)
    # In shadow, qualification relies on sustained data and prediction quality after the historical comparisons.
    if block.role in ("end", "reference"):
        if (best is None or best[0] < profile.minimum_excited_mae_k
                or any(min(item["independent_blocks"], item["calendar_days"]) < minimum_days
                       for item in excited_counts.values())):
            reasons.append("insufficient_excitation_for_baseline_gain")
        else:
            improvement = 1 - weighted["candidate"] / best[0]
            if improvement < profile.minimum_baseline_gain:
                reasons.append("baseline_gain")
        if active_comparison == "no_material_active_improvement":
            reasons.append(active_comparison)
    if block.role == "shadow" and not any(
        all((utc(day + "T00:00:00Z") + timedelta(days=index)).date().isoformat() in usable_days
            for index in range(profile.minimum_shadow_days)) for day in usable_days
    ):
        reasons.append("shadow_days_not_consecutive")
    report = {
        "schema": SCHEMA, "profile_id": profile.profile_id, "manifest_id": evidence["manifest_id"],
        "candidate_id": evidence["candidate_id"], "candidate_model_version": fit.model.version,
        "active_model_version": active_model.version, "role": block.role,
        "block_id": block.block_id, "block": block.as_dict(), "calendar_days": calendar_days,
        "usable_days": usable_days, "days": days, "weather_and_control_inputs": "as_known_at_forecast_issue",
        "source_status": dict(sorted(Counter(sample.source_status for sample in block.samples).items())),
        "exclusions": excluded, "technical_errors": technical, "heating_phase": heating, "cooling_phase": cooling,
        "metrics": {"rooms": rooms_report, "zones_by_stratum": zones_report, "regular_rooms": regular_report,
                    "qualification_rooms": qualification_report, "supplemental_horizons": supplemental,
                    "operating_regimes": regimes},
        "independent_24h_blocks": independent_24h,
        "score_count": len(rows), "excitation_counts": excited_counts, "weighted_excited_mae_k": weighted,
        "best_baseline": best[1] if best is not None else None, "relative_baseline_improvement": improvement,
        "active_improvement_k": active_improvement,
        "active_comparison": {"decision": active_comparison, "candidate_learned_parameters": candidate_complexity,
                              "active_learned_parameters": active_complexity,
                              "minimum_improvement_k": profile.minimum_active_improvement_k,
                              "equivalence_margin_k": profile.active_equivalence_margin_k},
        "overlap_weighting": "independent_fixed_schedule_for_gates_all_origins_descriptive",
        "band_goal_status": band_goal_status, "band_coverage_basis": "frozen_selection_residual_band",
        "passed": not reasons, "reasons": reasons,
    }
    return json.loads(evidence_json(report | {"evaluation_id": evidence_id("evaluation", report)}))
