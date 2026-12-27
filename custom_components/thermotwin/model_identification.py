"""Bounded diagnostics and candidate fitting on controlled thermal data."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from math import exp, isfinite, sqrt

from .observe_quality import utc, utc_text
from .thermal_model import ThermalControls, ThermalDisturbances, ThermalModel, ThermalState, default_model

_IDENTIFIED = "identifiable"
_WEAK = "weakly_identifiable"
_UNIDENTIFIED = "not_identifiable"


@dataclass(frozen=True)
class ParameterPrior:
    value: float
    lower: float
    upper: float
    source: str = "conservative_prior"
    fixed: bool = False

    def __post_init__(self):
        if (not self.source or type(self.fixed) is not bool
                or not all(isfinite(x) for x in (self.value, self.lower, self.upper))
                or not 0 <= self.lower <= self.value <= self.upper):
            raise ValueError("a finite, nonnegative prior with an explicit source is required")

    def as_dict(self):
        return {"value": self.value, "lower": self.lower, "upper": self.upper, "source": self.source, "fixed": self.fixed}


def resolve_priors(defaults: Mapping[str, ParameterPrior], measurements: Mapping[str, ParameterPrior] | None = None,
                   configured: Mapping[str, ParameterPrior] | None = None) -> dict[str, ParameterPrior]:
    own = configured or {}
    measured = measurements or {}
    if (own.keys() | measured.keys()) - defaults.keys():
        raise ValueError("prior references an unknown parameter group")
    return {name: own[name] if name in own and own[name].fixed else measured.get(name, own.get(name, prior))
            for name, prior in defaults.items()}


@dataclass(frozen=True)
class ExcitationSample:
    at: datetime | str
    response_k: float
    effective_flow: Mapping[str, float] = field(default_factory=dict)
    heating_delta_k: Mapping[str, float] = field(default_factory=dict)
    outdoor_delta_k: float | None = None
    known_disturbance_k: float = 0.0
    unknown_neighbor_heat: bool = False


@dataclass(frozen=True)
class ThermalFitSample:
    at: datetime | str
    seconds: float
    controls: ThermalControls
    disturbances: ThermalDisturbances
    observed_air_c: Mapping[str, float]


def _dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def _rms(values):
    return sqrt(_dot(values, values) / len(values)) if values else 0.0


def _correlation(left, right):
    def centered(values):
        center = sum(values) / len(values)
        return [value - center for value in values]

    if not left:
        return None
    a, b = centered(left), centered(right)
    normalizer = sqrt(_dot(a, a) * _dot(b, b))
    return max(-1, min(1, _dot(a, b) / normalizer)) if normalizer > 1e-12 else None


def _column_basis(columns):
    basis = []
    for column in columns:
        norm = sqrt(_dot(column, column))
        if norm <= 1e-12:
            continue
        remaining = _remove_span([value / norm for value in column], basis)
        remaining = _remove_span(remaining, basis)
        length = sqrt(_dot(remaining, remaining))
        if length > 1e-8:
            basis.append([value / length for value in remaining])
    return basis


def _remove_span(values, basis):
    remaining = list(values)
    for vector in basis:
        projection = _dot(vector, remaining)
        remaining = [value - projection * axis for value, axis in zip(remaining, vector, strict=True)]
    return remaining


def _range(values):
    return [min(values), max(values)] if values else None


def _chronological(samples):
    timestamps = [utc(row.at) for row in samples]
    if any(left >= right for left, right in zip(timestamps, timestamps[1:])):
        raise ValueError("identification requires strictly chronological samples")
    return timestamps


def _diagnostics(columns, errors, prior, *, neighbors_unknown=False, grouped=None, excitation=None):
    grouped = grouped or {}
    free = {key: items for key, items in columns.items() if not prior[key].fixed}
    rank = len(_column_basis(free.values()))
    data = {}
    for key, values in columns.items():
        correlations = {other: _correlation(values, series) for other, series in columns.items() if other != key}
        correlated = max((abs(value) for other, value in correlations.items() if other in free and value is not None),
                         default=0)
        rank_contribution = key in free and rank > len(_column_basis(
            series for other, series in free.items() if other != key
        ))
        sensitivity = _rms(values)
        span = max(values, default=0) - min(values, default=0)
        excited = span > 1e-4 if excitation is None else excitation[key] > 1e-4
        if (len(values) < 3 or sensitivity < 1e-5 or not excited or key in grouped
                or not rank_contribution or correlated >= .999):
            label = _UNIDENTIFIED
        elif len(values) < 10 or neighbors_unknown or correlated >= .90 or sensitivity < .035:
            label = _WEAK
        else:
            label = _IDENTIFIED
        uncertainty = _rms(errors) / max(sensitivity * sqrt(len(values)) * sqrt(max(.01, 1 - correlated ** 2)), 1e-9)
        if label == _WEAK:
            uncertainty = max(uncertainty, (prior[key].upper - prior[key].lower) / 4)
        data[key] = {
            "class": label, "normalized_sensitivity": sensitivity, "correlations": correlations,
            "independent_excitation": label != _UNIDENTIFIED,
            "independent_rank_contribution": int(rank_contribution),
            "samples": len(values), "regressor_range": _range(values),
            "uncertainty_multiplier": uncertainty if label != _UNIDENTIFIED else None,
            "prior": prior[key].as_dict(), "combined_group": grouped.get(key),
        }
    return data


def _collapse_columns(columns, priors):
    """Use a joint direction when measurements cannot separate proportional effects."""
    remaining, ownership, collapsed, combined_priors = dict(columns), {}, {}, {}
    while remaining:
        reference, values = remaining.popitem()
        base_norm = sqrt(_dot(values, values))
        matches = [(reference, 1.0)]
        if base_norm > 1e-10 and not priors[reference].fixed:
            for key, candidate in list(remaining.items()):
                multiplier = _dot(values, candidate) / base_norm ** 2
                difference = [value * multiplier - other for value, other in zip(values, candidate, strict=True)]
                if not priors[key].fixed and multiplier > 1e-10 and _rms(difference) <= 1e-9 * max(1, _rms(candidate)):
                    matches.append((key, multiplier))
                    remaining.pop(key)
        if len(matches) == 1:
            combined_priors[reference], collapsed[reference] = priors[reference], values
            continue
        # A joint coefficient is expressed against the lexicographically first member's regressor.
        first = min(matches)[0]
        anchor = dict(matches)[first]
        group_name = "joint:" + "+".join(sorted(key for key, _ in matches))
        scaled = {key: scale / anchor for key, scale in matches}
        collapsed[group_name] = columns[first]
        combined_priors[group_name] = ParameterPrior(
            sum(priors[key].value * scale for key, scale in scaled.items()),
            sum(priors[key].lower * scale for key, scale in scaled.items()),
            sum(priors[key].upper * scale for key, scale in scaled.items()), "combined_group_prior",
        )
        ownership.update({key: group_name for key in scaled})
    return collapsed, combined_priors, ownership


def _bounded_linear_fit(columns, responses, priors, frozen):
    fixed = {key: prior.value for key, prior in priors.items() if prior.fixed}
    nuisance = _column_basis(series for key, series in columns.items() if key in frozen and key not in fixed)
    candidates = {key: _remove_span(series, nuisance) for key, series in columns.items()
                  if key not in fixed and key not in frozen}
    values = {key: priors[key].value for key in candidates}
    residuals = _remove_span([
        target - sum(columns[key][row] * value for key, value in fixed.items())
        for row, target in enumerate(responses)
    ], nuisance)
    residuals = [target - sum(candidates[key][row] * value for key, value in values.items())
                 for row, target in enumerate(residuals)]
    for _ in range(160):
        max_move = 0.0
        for key, series in candidates.items():
            prior = priors[key]
            norm = _dot(series, series)
            if norm <= 1e-12:
                continue
            step = _dot(residuals, series) / norm
            fitted = max(prior.lower, min(prior.upper, values[key] + step))
            move = fitted - values[key]
            max_move = max(max_move, abs(move))
            values[key] = fitted
            residuals = [value - move * axis for value, axis in zip(residuals, series, strict=True)]
        if max_move < 1e-8:
            break
    return fixed | values, residuals, bool(nuisance)


def fit_group_effects(samples: Iterable[ExcitationSample], *, priors: Mapping[str, ParameterPrior] | None = None,
                      energy_anchor: str | None = None) -> dict:
    """Fit relative temperature effects from normalized flow × supply lift and signed outdoor lift."""
    rows = tuple(samples)
    if not rows:
        raise ValueError("identification requires excitation samples")
    timestamps = _chronological(rows)
    groups = sorted({key for row in rows for key in row.effective_flow})
    columns = {key: [] for key in groups}
    if any(row.outdoor_delta_k is not None for row in rows):
        columns["outdoor_loss"] = []
    ranges = {key: [] for key in columns}
    responses = []
    if any(key == "outdoor_loss" or key.startswith("joint:") for key in groups):
        raise ValueError("reserved heat group name")
    for row in rows:
        if not isfinite(row.response_k) or not isfinite(row.known_disturbance_k):
            raise ValueError("finite response and disturbance required")
        responses.append(row.response_k - row.known_disturbance_k)
        for key in groups:
            flow = row.effective_flow.get(key, 0.0)
            delta = row.heating_delta_k.get(key)
            if not isfinite(flow) or not 0 <= flow <= 1 or (flow and delta is None) or (delta is not None and not isfinite(delta)):
                raise ValueError("flow fractions and aligned heating lift are required")
            columns[key].append(flow * max(0, delta or 0) / 10)
            ranges[key].append(flow)
        if "outdoor_loss" in columns:
            if row.outdoor_delta_k is None or not isfinite(row.outdoor_delta_k):
                raise ValueError("outdoor lift must be available throughout the selected block")
            columns["outdoor_loss"].append(row.outdoor_delta_k / 10)
            ranges["outdoor_loss"].append(row.outdoor_delta_k)
    resolved = resolve_priors({key: ParameterPrior(.1, 0, 3) for key in columns}, configured=priors)
    collapsed, effective_priors, ownership = _collapse_columns(columns, resolved)
    neighbor_uncertainty = any(row.unknown_neighbor_heat for row in rows)
    initial = _diagnostics(collapsed, responses, effective_priors, neighbors_unknown=neighbor_uncertainty)
    fitted, residuals, adjusted = _bounded_linear_fit(
        collapsed, responses, effective_priors, {key for key, row in initial.items() if row["class"] == _UNIDENTIFIED},
    )
    original = _diagnostics(columns, residuals, resolved, neighbors_unknown=neighbor_uncertainty, grouped=ownership)
    pooled = _diagnostics(collapsed, residuals, effective_priors, neighbors_unknown=neighbor_uncertainty)
    report = {}
    for key, record in (original | pooled | {group: original[group] for group in ownership}).items():
        prior = (effective_priors | resolved)[key]
        independent = record["class"] != _UNIDENTIFIED
        report[key] = record | {"candidate": fitted.get(key) if independent else prior.value if prior.fixed else None,
                                "range": _range(ranges.get(key, collapsed.get(key, []))),
                                "fixed_or_fitted": "fixed" if prior.fixed else "fitted" if independent else "unresolved"}
    return {
        "groups": report, "rank": len(_column_basis(
            values for key, values in collapsed.items() if not effective_priors[key].fixed
        )), "sample_count": len(rows),
        "residual_basis": "orthogonal_to_unresolved_regressors" if adjusted else "full_response",
        "training_rmse_k": _rms(residuals), "time_start": utc_text(timestamps[0]), "time_end": utc_text(timestamps[-1]),
        "energy_scale": "relative_temperature_effect_only", "energy_anchor": energy_anchor,
        "unknown_neighbor_heat": neighbor_uncertainty,
    }


def _rollout(model, state, samples):
    predictions, residuals = [], []
    for row in samples:
        if row.seconds <= 0 or not isfinite(row.seconds):
            raise ValueError("a positive, finite integration interval is required")
        state = model.advance(state, row.seconds, row.controls, row.disturbances).state
        for room, observation in sorted(row.observed_air_c.items()):
            if room not in state.air_c or not isfinite(observation):
                raise ValueError("invalid room observation for fitting")
            predictions.append(state.air_c[room])
            residuals.append(state.air_c[room] - observation)
    return predictions, residuals, state


def _metrics(residuals):
    if not residuals:
        return {"samples": 0, "status": "no_model_targets"}
    absolute = sorted(abs(error) for error in residuals)
    return {"samples": len(residuals), "status": "available", "rmse_k": _rms(residuals),
            "mae_k": sum(absolute) / len(absolute), "bias_k": sum(residuals) / len(residuals),
            "p90_absolute_error_k": absolute[(9 * len(absolute) - 1) // 10]}


def fit_thermal_candidate(model: ThermalModel, initial_state: ThermalState, training: Sequence[ThermalFitSample],
                          validation: Sequence[ThermalFitSample], *, priors: Mapping[str, ParameterPrior] | None = None,
                          measured_priors: Mapping[str, ParameterPrior] | None = None) -> dict:
    """Tune only common heat and loss multipliers on a frozen, strictly earlier trajectory."""
    train_at, validate_at = _chronological(training), _chronological(validation)
    if not train_at or not validate_at or train_at[-1] >= validate_at[0]:
        raise ValueError("fit and validation blocks must be nonempty and temporally disjoint")
    resolved = resolve_priors({key: ParameterPrior(1, .2, 2.5) for key in ("heat", "loss")}, measured_priors, priors)
    parameters = {key: prior.value for key, prior in resolved.items()}

    def trajectory(values):
        candidate = model.with_multipliers(**values)
        return _rollout(candidate, candidate.transfer_state(initial_state, from_model=model), training)

    central, initial_residuals, _ = trajectory(parameters)
    if not central:
        raise ValueError("training block contains no target measurements")
    columns, excitation = {}, {}
    for key in parameters:
        other = dict(parameters)
        step = .05
        other[key] += step
        prediction, _, _ = trajectory(other)
        columns[key] = [(changed - normal) / step for changed, normal in zip(prediction, central, strict=True)]
        if key == "heat":
            inputs = [sum(row.controls.effective_flow.values()) if row.controls.pump_on and row.disturbances.supply_c is not None
                      else 0 for row in training]
        else:
            inputs = [row.disturbances.outdoor_c for row in training if row.disturbances.outdoor_c is not None]
        excitation[key] = max(inputs) - min(inputs) if inputs else 0
    group_classes = _diagnostics(columns, initial_residuals, resolved, excitation=excitation)

    free = [key for key, prior in resolved.items() if not prior.fixed and group_classes[key]["class"] != _UNIDENTIFIED]
    for _ in range(12):
        _, residuals, _ = trajectory(parameters)
        derivatives = []
        for key in free:
            probe = parameters | {key: parameters[key] + .002}
            _, changed, _ = trajectory(probe)
            derivatives.append([(new - old) / .002 for old, new in zip(residuals, changed, strict=True)])
        if not derivatives or _rms(residuals) < 1e-8:
            break
        norms = [_dot(series, series) + 1e-8 for series in derivatives]
        gradients = [-_dot(series, residuals) for series in derivatives]
        if len(derivatives) == 1:
            moves = [gradients[0] / norms[0]]
        else:
            cross = _dot(*derivatives)
            determinant = norms[0] * norms[1] - cross ** 2
            if determinant < 1e-16:
                break
            moves = [(norms[1] * gradients[0] - cross * gradients[1]) / determinant,
                     (norms[0] * gradients[1] - cross * gradients[0]) / determinant]
        best_error = _rms(residuals)
        for fraction in (1, .5, .25, .1):
            trial = parameters | {key: max(resolved[key].lower, min(resolved[key].upper, parameters[key] + move * fraction))
                                  for key, move in zip(free, moves, strict=True)}
            _, errors, _ = trajectory(trial)
            if _rms(errors) < best_error - 1e-10:
                parameters = trial
                break
        else:
            break
    _, fit_residuals, trained_state = trajectory(parameters)
    fitted_model = model.with_multipliers(**parameters)
    _, fitted_holdout, _ = _rollout(fitted_model, trained_state, validation)
    _, _, initial_train_end = trajectory({key: prior.value for key, prior in resolved.items()})
    _, baseline_holdout, _ = _rollout(model.with_multipliers(**{key: prior.value for key, prior in resolved.items()}),
                                      initial_train_end, validation)
    groups = _diagnostics(columns, fit_residuals, resolved, excitation=excitation)
    for key, record in groups.items():
        record["candidate"] = parameters[key] if resolved[key].fixed or record["class"] != _UNIDENTIFIED else None
    ranges = thermal_operating_range(training)
    evaluations = [operating_support(ranges, row.controls, row.disturbances) for row in validation]
    return {"candidate_kind": "offline_restricted_multipliers", "model_version": model.version,
            "candidate_model_version": fitted_model.version, "groups": groups,
            "relative_multipliers": parameters, "training": _metrics(fit_residuals), "validation": _metrics(fitted_holdout),
            "reference_validation": _metrics(baseline_holdout), "validation_start": utc_text(validate_at[0]),
            "training_end": utc_text(train_at[-1]), "operating_range": ranges,
            "validation_outside_training_range": sum(not report["supported"] for report in evaluations),
            "energy_scale": model.energy_anchor or "unanchored_model_prior"}


def _flow_regime(controls):
    if controls.pump_on:
        source, shares = "pump", controls.effective_flow
    else:
        return "off", {}
    positive = {key: value for key, value in shares.items() if value > 0}
    return (source, positive) if positive else ("idle_pump" if controls.pump_on else "off", {})


def thermal_operating_range(samples):
    samples = list(samples)
    patterns = {}
    totals = []
    for row in samples:
        source, shares = _flow_regime(row.controls)
        key = source, tuple(sorted(shares))
        patterns.setdefault(key, []).append(shares)
        totals.append(sum(shares.values()))
    limits = [
        {"source": source, "groups": list(pattern),
         "total": _range([sum(row.values()) for row in rows]),
         "shares": {key: _range([row[key] for row in rows]) for key in pattern}}
        for (source, pattern), rows in sorted(patterns.items())
    ]
    return {"flow_fraction_sum": _range(totals), "flow_patterns": [list(p) for p in sorted({p for _, p in patterns})],
            "flow_regimes": limits,
            "outdoor_c": _range([row.disturbances.outdoor_c for row in samples if row.disturbances.outdoor_c is not None]),
            "supply_c": _range([row.disturbances.supply_c for row in samples if row.disturbances.supply_c is not None])}


def operating_support(ranges, controls, disturbances):
    source, shares = _flow_regime(controls)
    flow = sum(shares.values())
    pattern = sorted(shares)
    limits = next((record for record in ranges.get("flow_regimes", ())
                   if record["source"] == source and list(record["groups"]) == pattern), None)
    issues = []
    if limits is None:
        issues.append("unseen_group_combination")
    else:
        low, high = limits["total"]
        if not low <= flow <= high:
            issues.append("pattern_total")
        for key in pattern:
            low, high = limits["shares"][key]
            if not low <= shares[key] <= high:
                issues.append("flow_share:" + key)
    inputs = {"flow_fraction_sum": flow, "outdoor_c": disturbances.outdoor_c, "supply_c": disturbances.supply_c}
    for key, value in inputs.items():
        bounds = ranges[key]
        if bounds is None or value is None or not bounds[0] <= value <= bounds[1]:
            issues.append(key)
    return {"supported": not issues, "issues": issues, "quality": "within_observed_range" if not issues else "out_of_range",
            "parameter_uncertainty_multiplier": 1 if not issues else 2, "qualified_plan": False}


def screen_thermal_scenarios(ranges, scenarios):
    """Filter hypothetical model inputs only. Never return an actuator plan.

    The validated weather, supply and flow envelope must all hold. A smaller
    total flow does not make an unseen combination of circuits identifiable.
    Unsupported scenarios remain in the report for uncertainty diagnostics.
    """
    checks = [operating_support(ranges, controls, weather) for controls, weather in scenarios]
    return {"assessments": checks,
            "comparable_indices": [i for i, check in enumerate(checks) if check["supported"]],
            "qualified_plan": False}


def compare_model_structure(reference: ThermalModel, candidate: ThermalModel, reference_state: ThermalState,
                            candidate_state: ThermalState, holdout: Sequence[ThermalFitSample], *,
                            training_end: datetime | str, minimum_mae_improvement_k: float = .03) -> dict:
    """Evaluate a predeclared candidate hierarchy on the same independent temperatures and inputs."""
    timestamps = _chronological(holdout)
    if not timestamps or utc(training_end) >= timestamps[0] or minimum_mae_improvement_k <= 0:
        raise ValueError("structure comparison requires a later validation block and a positive gain threshold")
    _, baseline, _ = _rollout(reference, reference_state, holdout)
    _, alternative, _ = _rollout(candidate, candidate_state, holdout)
    if len(baseline) < 10:
        return {"decision": "insufficient_holdout", "samples": len(baseline)}
    previous, current = _metrics(baseline), _metrics(alternative)
    gain = previous["mae_k"] - current["mae_k"]
    # ThermalModel construction has already checked all physical bounds and positive heat capacities.
    return {"decision": "proposal" if gain >= minimum_mae_improvement_k else "retain_reference",
            "mae_improvement_k": gain, "reference": previous, "candidate": current,
            "physically_bounded_model": True, "validation_start": utc_text(timestamps[0])}


def _independent_single_zone(state, row):
    """Closed-form scalar slab response followed by the air response to its mean."""
    room, (air, slab) = next(iter(state.items()))
    flow = row.controls.effective_flow.get(room, 0) if row.controls.pump_on else 0
    outside, supply = row.disturbances.outdoor_c, row.disturbances.supply_c
    slab_weight = 100 * flow + 17
    slab_target = (100 * flow * supply + 15 * air + 2 * outside) / slab_weight
    slab_decay = exp(-slab_weight * row.seconds / 200_000)
    slab_next = slab_target + (slab - slab_target) * slab_decay
    air_target = (15 * (slab + slab_next) / 2 + 2.4 * outside + 9) / 17.4
    air_next = air_target + (air - air_target) * exp(-17.4 * row.seconds / 131_000)
    return {room: (air_next, slab_next)}


def _independent_coupled_zones(state, row):
    """Explicit independent integration with nonlinear radiator and room exchange."""
    outside, supply = row.disturbances.outdoor_c, row.disturbances.supply_c
    step_count = 30
    seconds = row.seconds / step_count
    rooms = tuple(state)
    for _ in range(step_count):
        previous = state
        state = {}
        for room, other in (rooms, rooms[::-1]):
            air, slab = previous[room]
            other_air = previous[other][0]
            flow = row.controls.effective_flow.get(room, 0) if row.controls.pump_on else 0
            exchange = (other_air - air) * (19 + 1.8 * abs(other_air - air))
            air_w = 12 * (slab - air) + 1.9 * (outside - air) + exchange + (8 if room == rooms[0] else 4)
            supply_lift = max(0, supply - slab)
            slab_w = 12 * (air - slab) + 88 * flow ** .85 * supply_lift / (1 + supply_lift / 100)
            state[room] = air + seconds * air_w / 153_000, slab + seconds * slab_w / 256_000
    return state


def _independent_validation(model, initial, samples, step):
    state = {room: (initial.air_c[room], initial.floor_c[room]) for room in model.room_ids}
    rows = []
    for row in samples:
        state = step(state, row)
        rows.append(replace(row, observed_air_c={room: values[0] for room, values in state.items()}))
    return fit_thermal_candidate(model, initial, rows[:24], rows[24:])


def synthetic_identification_report() -> dict:
    """Two virtual plants exercise free validation, relative group fit and structure comparison."""
    from datetime import UTC, timedelta

    from .thermal_model import RoomLink

    start = datetime(2026, 1, 1, tzinfo=UTC)
    plants, systems = {}, {}
    layouts = (
        ("single_room", ("office",), 1.28, .72),
        ("coupled_rooms", ("east", "west"), .77, 1.42),
    )
    for name, rooms, heat, loss in layouts:
        model = default_model({"rooms": [{"id": room} for room in rooms],
                               "circuits": [{"id": room, "room_id": room, "valve_group": room} for room in rooms]})
        if len(rooms) > 1:
            model = replace(model, links=(RoomLink(rooms[0], rooms[1], thermal_conductance_w_k=24.0),),
                            rooms=tuple(replace(room, air_capacity_j_k=180_000) for room in model.rooms))
        true = model.with_multipliers(heat=heat, loss=loss)
        air = {room: 19 + index for index, room in enumerate(rooms)}
        floors = {room: 22 - index for index, room in enumerate(rooms)}
        initial = model.initial_state(air, floors)
        state = true.transfer_state(initial, from_model=model)
        samples = []
        for index in range(36):
            flow = {room: (.44 if (index + offset * 3) % 8 < 4 else 0) for offset, room in enumerate(rooms)}
            controls = ThermalControls(any(flow.values()), flow, source="synthetic_truth")
            weather = ThermalDisturbances(outdoor_c=3 + (index // 4) % 5, supply_c=32 + index % 4)
            state = true.advance(state, 300, controls, weather).state
            samples.append(ThermalFitSample(start + timedelta(seconds=300 * (index + 1)), 300, controls, weather, state.air_c))
        report = fit_thermal_candidate(model, initial, samples[:24], samples[24:])
        independent_step = _independent_single_zone if len(rooms) == 1 else _independent_coupled_zones
        plants[name] = {
            "truth": {"heat": heat, "loss": loss}, "fit": report,
            "scenario_screen": screen_thermal_scenarios(
                report["operating_range"], [(row.controls, row.disturbances) for row in samples[24:]]
            ),
            "independent_dynamics": {"method": "scalar_analytic_response" if len(rooms) == 1 else "explicit_nonlinear_coupled_rooms",
                                     "fit": _independent_validation(model, initial, samples, independent_step)},
        }
        systems[name] = model, initial

    def group_data(coupled):
        rows = []
        for index in range(20):
            left = float(index % 4 in (1, 3))
            right = left if coupled else float(index % 4 in (2, 3))
            delta = -8.0 - float(index % 5)
            response = .17 * left + .22 * right + .095 * delta / 10
            rows.append(ExcitationSample(start + timedelta(minutes=index), response, {"circuit_a": left, "circuit_b": right},
                                         {"circuit_a": 10.0, "circuit_b": 10.0}, delta, unknown_neighbor_heat=coupled))
        return fit_group_effects(rows)

    mass, initial = systems["single_room"]
    mass = replace(mass, rooms=tuple(replace(room, mass_conductance_w_k=50) for room in mass.rooms))
    simple = replace(mass, rooms=tuple(replace(room, mass_conductance_w_k=0) for room in mass.rooms))
    air = dict(initial.air_c)
    hot_mass = {room: 24 for room in air}
    initial = mass.initial_state(air, initial.floor_c, mass_c=hot_mass)
    structure = {}
    for case, truth in (("beneficial", mass), ("unnecessary", simple)):
        later = []
        simple_state = simple.transfer_state(initial, from_model=mass)
        state = initial if truth is mass else simple_state
        for index in range(16):
            controls = ThermalControls(False, {}, source="synthetic_truth")
            context = ThermalDisturbances(outdoor_c=4, supply_c=34)
            state = truth.advance(state, 600, controls, context).state
            later.append(ThermalFitSample(start + timedelta(seconds=600 * (index + 1)), 600, controls, context, state.air_c))
        structure[case] = compare_model_structure(simple, mass, simple_state, initial, later, training_end=start)

    generic = {"heat": ParameterPrior(1, .2, 2.5)}
    measured = {"heat": ParameterPrior(1.2, 1.0, 1.4, "synthetic_reference_measurement")}
    fixed = {"heat": ParameterPrior(.8, .8, .8, "user_fixed", True)}
    return {"source": "controlled_synthetic_experiments", "origin": "synthetic", "plants": plants,
            "independent_groups": group_data(False), "coupled_groups": group_data(True), "structure": structure,
            "prior_precedence": {"measured": resolve_priors(generic, measured)["heat"].as_dict(),
                                 "fixed": resolve_priors(generic, measured, fixed)["heat"].as_dict()}}
