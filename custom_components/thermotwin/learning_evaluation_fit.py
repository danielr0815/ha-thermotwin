"""Weighted, bounded multistart optimization with assignment frozen on training data."""

from __future__ import annotations

from dataclasses import replace
from math import fsum, hypot, sqrt

from .learning_evaluation_replay import (
    assessment_windows,
    causal_states,
    check_cancelled,
    inertial_predictions,
    thermal_predictions,
)
from .model_identification import ParameterPrior, _diagnostics, _dot, resolve_priors, thermal_operating_range

_TRAIN_HORIZONS = (1, 3, 6)


def _starting_points(priors, free):
    initial = {key: prior.value for key, prior in priors.items()}
    yield initial
    for fraction in (.25, .75):
        yield initial | {key: priors[key].lower + fraction * (priors[key].upper - priors[key].lower)
                         for key in free}


def _bounded_probe(key, values, priors, step):
    delta = min(step, priors[key].upper - values[key]) if values[key] < priors[key].upper else -step
    proposed = max(priors[key].lower, values[key] + delta)
    delta = proposed - values[key]
    return values | {key: proposed}, delta


def _fit_baseline(model, profile, windows, cancel):
    grid = ({"kind": "first_order_heating_cooling", "tau_h": tau, "gain": gain}
            for tau in (8, 16, 24, 36, 48, 72, 120) for gain in (0, .5, 1, 1.5, 2, 3))
    weights = dict(zip(_TRAIN_HORIZONS, profile.weights, strict=True))

    def error(baseline):
        squared = []
        for window in windows:
            check_cancelled(cancel)
            projected = inertial_predictions(model, baseline, window)
            squared.extend(weights[target.horizon_h] * (projected[target.horizon_h][target.room] - target.actual_c) ** 2
                           for target in window.targets)
        return fsum(squared)

    return min(grid, key=error)


def _direction(derivatives, residuals):
    norms = [_dot(series, series) + 1e-8 for series in derivatives]
    gradients = [-_dot(series, residuals) for series in derivatives]
    if len(derivatives) == 1:
        return [gradients[0] / norms[0]]
    cross = _dot(*derivatives)
    determinant = norms[0] * norms[1] - cross ** 2
    if determinant < 1e-16:
        return [0.0, 0.0]
    return [(norms[1] * gradients[0] - cross * gradients[1]) / determinant,
            (norms[0] * gradients[1] - cross * gradients[0]) / determinant]


def _bounded_optimize(residuals, starts, priors, free):
    def objective(values):
        errors = residuals(values)
        return _dot(errors, errors)

    reports = []
    results = []
    for initial in starts:
        values = initial
        moves = 0
        for _ in range(7):
            current = residuals(values)
            at = objective(values)
            derivatives = []
            for key in free:
                probe, delta = _bounded_probe(key, values, priors, .005)
                derivatives.append([(test - normal) / delta for test, normal in zip(residuals(probe), current, strict=True)])
            if not derivatives or not at:
                break
            direction = _direction(derivatives, current)
            for fraction in (1, .5, .25, .1):
                proposal = values | {key: max(priors[key].lower, min(priors[key].upper, values[key] + fraction * step))
                                     for key, step in zip(free, direction, strict=True)}
                if objective(proposal) < at - 1e-9:
                    values = proposal
                    moves += 1
                    break
            else:
                break
        final = objective(values)
        reports.append({"start": initial, "result": values, "accepted_steps": moves, "weighted_objective": final})
        results.append((final, values))
    _, result = min(results, key=lambda item: item[0])
    return result, reports


def fit_parameters(model, profile, block, priors, *, cancel=None):
    windows, exclusions, _ = assessment_windows(model, profile, block, _TRAIN_HORIZONS, cancel=cancel)
    stripped = (replace(window, targets=tuple(target for target in window.targets if target.stratum == "regular"))
                for window in windows)
    windows = tuple(window for window in stripped if window.targets)
    resolved = resolve_priors({key: ParameterPrior(1, .2, 2.5) for key in ("heat", "loss")}, configured=priors)
    if any(not .2 <= prior.lower <= prior.upper <= 2.5 for prior in resolved.values()):
        raise ValueError("learning multiplier priors must be inside the model approval bounds")
    central = {key: prior.value for key, prior in resolved.items()}
    baseline = _fit_baseline(model, profile, windows, cancel) if windows else {"kind": "first_order_heating_cooling",
                                                                        "tau_h": 36, "gain": 1.0}
    ranges = thermal_operating_range([row for row in block.samples if row.source_status in ("measured", "synthetic")])
    profile_weights = dict(zip(_TRAIN_HORIZONS, profile.weights, strict=True))
    causal = causal_states(model, profile, block, windows, cancel=cancel)
    windows = tuple(window for window in windows if causal[window.at] is not None)
    if not windows:
        groups = {key: {"class": "not_identifiable", "candidate": value, "prior": resolved[key].as_dict(),
                        "source_status": "configured_fixed" if resolved[key].fixed else "frozen_prior"}
                  for key, value in central.items()}
        return central, groups, baseline, ranges, [], ["training_no_covered_windows"], exclusions

    def heat_lift(sample):
        return sum(sample.controls.effective_flow.values()) if (
            sample.controls.pump_on and sample.disturbances.supply_c is not None
        ) else 0

    known = tuple(row for row in block.samples if row.source_status in ("measured", "synthetic")
                  and not row.observation.has_unknown_disturbance and not any(row.disturbances.window_open.values()))
    flows = tuple(heat_lift(row) for row in known)
    outdoor = tuple(row.disturbances.outdoor_c for row in known if row.disturbances.outdoor_c is not None)
    # Normalize the sensor contribution to avoid a dominant high-frequency or low-noise room.
    targets = tuple(target for window in windows for target in window.targets)
    weights = tuple(sqrt(profile_weights[target.horizon_h]) / hypot(target.sigma_k, .15) for target in targets)
    cache = {}

    def prediction(values):
        check_cancelled(cancel)
        key = tuple(values.items())
        if key not in cache:
            candidate = model.with_multipliers(**values)
            predictions = []
            for window in windows:
                state = candidate.transfer_state(causal[window.at], from_model=model)
                issued = thermal_predictions(candidate, state, window, max(_TRAIN_HORIZONS), cancel=cancel)
                predictions.extend(issued[target.horizon_h][target.room] for target in window.targets)
            cache[key] = tuple(predictions)
        return cache[key]

    nominal = prediction(central)
    columns = {}
    for key in central:
        probe, delta = _bounded_probe(key, central, resolved, .05)
        if delta:
            columns[key] = [(changed - normal) * weight / delta
                            for normal, changed, weight in zip(nominal, prediction(probe), weights, strict=True)]
        else:
            columns[key] = [0.0] * len(targets)
    initial = [(forecast - target.actual_c) * weight
               for forecast, target, weight in zip(nominal, targets, weights, strict=True)]
    spans = {"heat": max(flows, default=0) - min(flows, default=0),
             "loss": max(outdoor, default=0) - min(outdoor, default=0)}
    thresholds = {"heat": profile.minimum_flow_change, "loss": profile.minimum_outdoor_change_k}
    excitation = {key: span if span >= thresholds[key] else 0 for key, span in spans.items()}
    groups = _diagnostics(columns, initial, resolved, excitation=excitation)
    free = tuple(key for key, prior in resolved.items() if not prior.fixed and prior.lower < prior.upper
                 and groups[key]["class"] == "identifiable")
    regularization = sqrt(len(targets) * profile.prior_regularization)

    def residuals(values):
        projected = prediction(values)
        errors = [(forecast - target.actual_c) * weight
                  for forecast, target, weight in zip(projected, targets, weights, strict=True)]
        return errors + [regularization * (values[key] - central[key]) / (resolved[key].upper - resolved[key].lower)
                         for key in free]

    multipliers, optimization = _bounded_optimize(
        residuals, _starting_points(resolved, free) if free else (central,), resolved, free,
    )
    for key, record in groups.items():
        record.update(candidate=multipliers[key], excitation_range=spans[key], excitation_threshold=thresholds[key],
                      source_status="training_fitted" if key in free else
                      "configured_fixed" if resolved[key].fixed else "frozen_prior")
    reasons = []
    if not free:
        reasons.append("training_no_identifiable_groups")
    if not any(target.heating and target.excited for target in targets):
        reasons.append("training_no_heating_excitation")
    if not any(target.cooling for target in targets):
        reasons.append("training_no_cooling_phase")
    return multipliers, groups, baseline, ranges, optimization, reasons, exclusions
