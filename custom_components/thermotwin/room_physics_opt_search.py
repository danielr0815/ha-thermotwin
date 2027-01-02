"""Deterministic bounded multistart calibration of a passive three-node model."""
from .installation_fit_solver import check
from .room_physics_opt import _coefficients, _path, _scenario
from .room_physics_storage import MEMORY
from .room_shadow import HORIZONS

_LIMIT = 64
_CELLS = tuple((phase, int(h)) for phase in ("heating", "tail") for h in HORIZONS)
# Lower and upper physical search limits, initial step, three distinct starts.
# Conversion fractions cap solar/electric gains at 10 and 6 W/m² respectively.
_BOX = {
    "room_capacity": (8., 240., 35., 36., 80., 150.),
    "floor_capacity": (8., 160., 22., 20., 45., 80.),
    "mass_capacity": (25., 400., 65., 80., 150., 270.),
    "floor_exchange": (1., 25., 4., 10., 8., 6.),
    "mass_exchange": (.25, 30., 5., 3., 9., 16.),
    "exterior": (.04, 4., .35, .35, .75, 1.2),
    "hall": (0., 15., 3., 2., 6., 10.),
    "neighbor": (0., 15., 3., 3., 1., 6.),
    "window": (0., 18., 3., 2., 5., 8.),
    "background": (0., 8., 1.5, 1., 3., 5.),
    "solar": (0., .25, .06, .06, .1, .02),
    "electric": (0., .2, .05, .06, .1, .02),
    "continuation": (0., .98, .24, .12, .5, .82),
}
_DISABLED = {"floor": ("floor_exchange", 0.), "building": ("mass_exchange", 0.),
             **{k: (k, 0.) for k in ("exterior", "hall", "neighbor", "window", "background",
                                    "solar", "electric", "continuation")},
             "warm_start": ("warm_start", False), "dynamic": ("dynamic", False), "observer": ("observer", 0.)}


def _weights(counts):
    """Preserve both 50% per phase and 20% per horizon with empty cells.

    A horizon observed in one phase only has to assign its entire share
    there. Distribute the residual phase weights over the paired horizons.
    """
    n = len(HORIZONS)
    pairs = list(zip(counts[:n], counts[n:], strict=True))
    shared = sum(bool(a and b) for a, b in pairs)
    single = sum(bool(a and not b) for a, b in pairs)
    if not shared or any(not (a or b) for a, b in pairs):
        return None
    share = (n / 2 - single) / shared
    if not 0 < share < 1:
        return None
    heating = [share if a and b else float(bool(a)) for a, b in pairs]
    return [v / n for v in heating] + [(1 - v) / n for v in heating]


def _cases(data, phase, area, cancelled, *, limit=None):
    """Only later labels and targets see the future, never scenario inputs."""
    groups = [[] for _ in _CELLS]
    for i in range(MEMORY - 1, len(data.run) - 1):
        if not i % 256:
            check(cancelled)
        if data.phases[i+1] != phase or data.run[i] < MEMORY:
            continue
        past = any(data.measured[i-MEMORY+1:i+1])
        for k, h in enumerate(HORIZONS):
            end = i + int(h)
            if end >= len(data.run) or data.phases[end] != phase or data.run[end] < MEMORY + int(h):
                break
            if any(data.nominal[i+1:end+1]):
                groups[k].append(i)
            elif past:
                groups[k + len(HORIZONS)].append(i)
    counts = [len(g) for g in groups]
    if _weights(counts) is None:
        return [], counts
    # Deterministic time-stratified subsampling only in the inner search.
    # All selection origins contribute. A single trajectory serves every h.
    targets = {}
    for k, group in enumerate(groups):
        h = _CELLS[k][1]
        if limit and len(group) > limit:
            group = [group[(2*j + 1) * len(group) // (2 * limit)] for j in range(limit)]
        for i in group:
            targets.setdefault(i, []).append((k, h, data.frames[i+h]["indoor"]))
    rows = []
    for j, (i, labels) in enumerate(targets.items()):
        if not j % 128:
            check(cancelled)
        scenario = _scenario(data, i, max(h for _, h, _ in labels), area)
        rows.append((scenario, labels))
    return rows, counts


def _errors(rows, p, cancelled):
    c = _coefficients(p)
    totals, counts = [0.] * len(_CELLS), [0] * len(_CELLS)
    for i, (scenario, labels) in enumerate(rows):
        if not i % 128:
            check(cancelled)
        path = _path(scenario, p, c)
        for k, h, target in labels:
            totals[k] += abs(path[h-1] - target)
            counts[k] += 1
    return [s / n if n else None for s, n in zip(totals, counts, strict=True)]


def _mean(values, weights):
    return sum(v * w for v, w in zip(values, weights, strict=True) if v is not None)


def _sweep(rows, p, scale, weights, cancelled):
    """One full coordinate sweep, robust absolute error in every cell."""
    best = _mean(_errors(rows, p, cancelled), weights)
    for key, (low, high, width, *_) in _BOX.items():
        start = p[key]
        for x in (max(low, start - width * scale), min(high, start + width * scale)):
            if x == start:
                continue
            trial = dict(p, **{key: x})
            score = _mean(_errors(rows, trial, cancelled), weights)
            if score < best:
                best, p = score, trial
    trial = dict(p, dynamic=not p["dynamic"])
    score = _mean(_errors(rows, trial, cancelled), weights)
    return (score, trial) if score < best else (best, p)


def _cells(values):
    return {f"{phase}_{h}h": v for (phase, h), v in zip(_CELLS, values, strict=True)}


def _validate(p, train, selection, train_weights, weights, cancelled):
    """Choose observer strength on complete training, then require a separate gain."""
    baseline = _mean(_errors(train, p, cancelled), train_weights)
    validation = _mean(_errors(selection, p, cancelled), weights)
    loss, observed = baseline, p
    for fraction in (.5, 1.):
        trial = dict(p, observer=fraction)
        score = _mean(_errors(train, trial, cancelled), train_weights)
        if score < loss:
            loss, observed = score, trial
    if observed is not p:
        alternative = _mean(_errors(selection, observed, cancelled), weights)
        if alternative < validation:
            return loss, alternative, observed
    return baseline, validation, p


def optimize(data, area, cancelled):
    check(cancelled)
    training = [i for i, run in enumerate(data.run) if not data.phases[i] and run > MEMORY]
    active_days = {data.starts[i].date() for i in training if data.measured[i]}
    if len(training) < 96 or len(active_days) < 5:
        return None, dict(train=len(training), heating_days=len(active_days)), ["insufficient_training"]
    train, training_counts = _cases(data, 0, area, cancelled)
    selection, selection_counts = _cases(data, 1, area, cancelled)
    evidence = dict(training_counts=_cells(training_counts), selection_counts=_cells(selection_counts))
    if not train or not selection:
        return None, evidence, ["insufficient_training" if not train else "insufficient_selection"]

    train_weights, weights = _weights(training_counts), _weights(selection_counts)
    evidence.update(training_weights=_cells(train_weights), selection_weights=_cells(weights))
    sample, _ = _cases(data, 0, area, cancelled, limit=_LIMIT)
    starts = [dict(area_m2=area, warm_start=True, dynamic=True, observer=0.,
                   **{key: bounds[3+j] for key, bounds in _BOX.items()}) for j in range(3)]
    # Missing optional sensors must not leave unidentifiable default gains.
    for key, index in (("hall", 1), ("neighbor", 2), ("window", 3), ("solar", 4), ("electric", 5)):
        if not any(boundaries[0][index] for (_, boundaries, _), _ in train):
            for p in starts:
                p[key] = 0.
    best, winner, rounds, stale = None, None, [], 0
    while stale < 5:
        scale = .65 ** len(rounds)
        scores = []
        previous = best
        for j, start in enumerate(starts):
            sampled, trial = _sweep(sample, start, scale, train_weights, cancelled)
            starts[j] = trial
            loss, validation, candidate = _validate(trial, train, selection, train_weights, weights, cancelled)
            scores.append(dict(training_mae_k=loss, selection_mae_k=validation,
                               sample_mae_k=sampled, observer=candidate["observer"]))
            if best is None or validation < best:
                best, winner = validation, candidate
        gain = None if previous is None else previous - best
        stale = stale + 1 if gain is not None and gain < .005 else 0
        rounds.append(dict(starts=scores, best_mae_k=best, improvement_k=gain))

    ablation = {}
    for name, (key, off) in _DISABLED.items():
        errors = _errors(selection, dict(winner, **{key: off}), cancelled)
        ablation[name] = dict(mae_k=_mean(errors, weights), delta_k=_mean(errors, weights) - best, cells=_cells(errors))
    trend = _errors(selection, dict(winner, dynamic=True), cancelled)
    evidence.update(dynamic_enabled_mae_k=_mean(trend, weights), rounds=rounds, selection_mae_k=best, selection_cells=_cells(_errors(selection, winner, cancelled)),
                    ablation=ablation, training_limit_per_cell=_LIMIT)
    return winner, evidence, []
