"""Small Huber regressions with separate baselines and shared valve gains.

Exploit the block structure instead of materialising one sparse design with
five copies of the thermal features. Only the small gain system spans hours.
"""

from collections import defaultdict
from math import isfinite, sqrt, sumprod

from . import room_thermal as thermal

FEATURES = (thermal.BASE + thermal.FAST + thermal.SLOW + thermal.HYDRAULIC
            + thermal.AIR + thermal.POWER + thermal.EXTRA + thermal.STORAGE)
_SIZE = len(FEATURES)
_PENALTIES = (0.004, 0.04)


def check(cancelled):
    if cancelled is not None and cancelled():
        raise InterruptedError("Installation fit cancelled")


def _eliminate(matrix, size):
    """Eliminate the leading positive definite block in place."""
    for i in range(size):
        pivot = matrix[i][i]
        if not isfinite(pivot) or pivot <= 1e-10:
            raise ArithmeticError("Singular training design")
        row = matrix[i] = [value / pivot for value in matrix[i]]
        for j, other in enumerate(matrix):
            if i != j and (factor := other[i]):
                matrix[j] = [x - factor * y for x, y in zip(other, row, strict=True)]


def _project(rows, weights, groups, penalty, cancelled):
    """Eliminate horizon-specific coefficients, leaving gains and response."""
    columns = list(zip(*(r.x for r in rows), strict=True))
    if groups:
        columns.extend(zip(*(r.dose for r in rows), strict=True))
    columns.append([r.y for r in rows])
    # Missing optional sensors produce entire zero columns. Avoid scanning
    # every such column for each covariance and each reweighting iteration.
    empty = [not any(column) for column in columns]
    matrix = []
    for i, column in enumerate(columns[:-1]):
        check(cancelled)
        if empty[i]:
            row = [0.] * len(columns)
        else:
            scaled = [w * x for w, x in zip(weights, column, strict=True)]
            row = [old[i] for old in matrix] + [
                0. if empty[j] else sumprod(scaled, columns[j]) for j in range(i, len(columns))]
        if 0 < i < _SIZE:  # no shrinkage of the intercept or the gain estimates
            row[i] += len(rows) * penalty
        matrix.append(row)
    _eliminate(matrix, _SIZE)
    return [row[_SIZE:] for row in matrix]


def _aggregate(blocks, groups):
    return [[sum(block[_SIZE + i][j] for block in blocks.values())
             for j in range(groups + 1)] for i in range(groups)]


def _inverse(matrix):
    n = len(matrix)
    augmented = [row[:-1] + [float(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    _eliminate(augmented, n)
    return [row[n:] for row in augmented]


def independent_variation(training, groups, cancelled):
    """RMS response-hours left after accounting for *all* other predictors.

    Check without the fitting penalty: ridge must not create spurious
    identifiability. A tiny diagonal stabilises duplicate nuisance columns.
    """
    blocks = {}
    count = 0
    for h, rows in training.items():
        check(cancelled)
        blocks[h] = _project(rows, [1.] * len(rows), groups, 1e-10, cancelled)
        count += len(rows)
    matrix = _aggregate(blocks, groups)
    for i, row in enumerate(matrix):
        row[i] += count * 1e-10
    inverse = _inverse(matrix)
    return [sqrt(max(0., 1 / (row[i] * count))) for i, row in enumerate(inverse)]


def _sensitivity(training, blocks, inverse, weighted_errors, cancelled):
    """Linearised sensitivity to leaving out UTC days, clustered by target.

    The root sum of squared day contributions is descriptive. Overlapping
    responses, serial correlation and confounding preclude a confidence claim.
    """
    scores = defaultdict(lambda: [0.] * len(inverse))
    for h, rows in training.items():
        adjustments = list(zip(*blocks[h][:_SIZE], strict=True))[:-1]
        for j, (sample, value) in enumerate(zip(rows, weighted_errors[h], strict=True)):
            if not j % 256:
                check(cancelled)
            day = scores[sample.day]
            for i, adjustment in enumerate(adjustments):
                day[i] += value * (sample.dose[i] - sumprod(sample.x, adjustment))
    return [sqrt(sum(sumprod(row, score) ** 2 for score in scores.values())) for row in inverse]


def _estimate(training, groups, penalty, cancelled):
    weights = {h: [1.] * len(rows) for h, rows in training.items()}
    for _ in range(6):
        blocks = {}
        for h, rows in training.items():
            check(cancelled)
            blocks[h] = _project(rows, weights[h], groups, penalty, cancelled)
        matrix = _aggregate(blocks, groups)
        inverse = _inverse(matrix)
        gains = [sumprod(row, [r[-1] for r in matrix]) for row in inverse]
        models = {}
        weighted = {}
        change = 0.
        for h, rows in training.items():
            coef = models[h] = tuple(row[-1] - sumprod(row[:-1], gains) for row in blocks[h][:_SIZE])
            errors = [sumprod(r.x, coef) + (sumprod(r.dose, gains) if groups else 0.) - r.y for r in rows]
            threshold = 0.3 if h == "1" else 0.6
            new = [threshold / max(abs(e), threshold) for e in errors]
            weighted[h] = [w * e for w, e in zip(weights[h], errors, strict=True)]
            change = max(change, max(abs(a - b) for a, b in zip(new, weights[h], strict=True)))
            weights[h] = new
        if change < 0.001:
            break
    if (not all(isfinite(g) for g in gains)
            or any(not -20 <= v <= 20 for model in models.values() for v in model)):
        raise ArithmeticError("Out-of-range installation fit")
    sensitivity = _sensitivity(training, blocks, inverse, weighted, cancelled) if groups else []
    return models, gains, sensitivity


def select(training, selection, groups, cancelled):
    """Choose one shrinkage factor, weighting each horizon equally. No refit."""
    trials = []
    for penalty in _PENALTIES:
        try:
            models, gains, sensitivity = _estimate(training, groups, penalty, cancelled)
        except ArithmeticError:
            continue
        scores = {}
        for h, rows in selection.items():
            check(cancelled)
            scores[h] = sum(abs(sumprod(r.x, models[h]) + (sumprod(r.dose, gains) if groups else 0.) - r.y)
                            for r in rows) / len(rows)
        trials.append((sum(scores.values()), penalty, models, gains, sensitivity, scores))
    if not trials:
        raise ArithmeticError("No usable installation fit")
    _, penalty, models, gains, sensitivity, scores = min(trials)
    return models, gains, sensitivity, penalty, scores
