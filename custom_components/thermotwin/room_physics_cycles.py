"""Causal daily boundary scenarios. All alternate inputs keep their physical units."""
from datetime import timedelta
from statistics import median

from .installation_fit_solver import check
from .room_physics_opt import _advance, _coefficients, _initialize, _scenario
from .room_physics_opt_search import _mean, _weights, _cells, _CELLS

MODES = ("weather", "airing", "heat")


def _recent(data, i, h):
    # Compare completed UTC hours only, including across daylight-saving changes.
    rows = []
    for day in range(1, 15):
        j = i + h - day * 24
        if j > i:
            continue
        if j < 1:
            break
        if data.run[j] < 2 or data.starts[i]-data.starts[j] != timedelta(hours=day*24-h):
            continue
        rows.append((data.frames[j], data.measured[j], data.measured[j-1]))
    return rows


def prepare(data, i, length, p):
    history, dynamic, held = _scenario(data, i, length, p["area_m2"])
    state = _initialize(history, _coefficients(p), p)
    rows = []
    current = data.frames[i]
    previous = _recent(data, i, 0)
    for h, base in enumerate(dynamic if p["dynamic"] else held, 1):
        examples = _recent(data, i, h)
        weather, airing, load = base[0], base[3], 0.
        if len(examples) >= 5 and len(previous) >= 5:
            change = median(r[0]["outdoor"] for r in examples) - median(r[0]["outdoor"] for r in previous)
            weather = current["outdoor"] + change
            # Probability-weighted exposure; never count a still-open contact twice.
            pool = [r for r in examples if r[0]["opened"] is not None]
            ppm = current.get("ppm")
            if ppm is not None and h <= 3:
                near = [r for r in pool if r[0].get("ppm") is not None and abs(r[0]["ppm"] - ppm) <= 300]
                if len(near) >= 5:
                    pool = near
            if pool:
                airing = max(airing, sum(r[0]["opened"] for r in pool)/len(pool))
            # Historical hydraulic input when the circuit was previously off.
            # Only supply the fraction not already explained by pulse survival.
            starts = [q for _, q, past in examples if not past]
            if len(starts) >= 5:
                load = sum(starts)/len(starts)
        rows.append((base, weather, airing, load))
    return state, rows, data.measured[i]


def path(prepared, p, modes):
    state, steps, initial = prepared
    c = _coefficients(p)
    result = []
    survival = 1. if initial else 0.
    for boundary, weather, airing, start in steps:
        survival *= p["continuation"]
        power = initial * survival
        out, hall, neighbor, window, pv, electric = boundary
        if "weather" in modes:
            out = weather
        if "airing" in modes:
            window = airing
        if "heat" in modes:
            power += (1 - survival) * start
        state = _advance(state, power, (out, hall, neighbor, window, pv, electric), c)
        result.append(state[0])
    return result


def compare(data, params, cancelled):
    """Exhaustive selection of three boundary switches before the test block."""
    from .room_physics_fit import _origins
    variants = [tuple(k for j, k in enumerate(MODES) if mask & (1 << j)) for mask in range(8)]
    totals = {m: [0.] * len(_CELLS) for m in variants}
    counts = [0] * len(_CELLS)
    for i, length in _origins(data, 1, cancelled):
        check(cancelled)
        labels = []
        for j, (phase, h) in enumerate(_CELLS):
            if h > length:
                continue
            heated = any(data.nominal[i+1:i+h+1])
            if (heated if phase == "heating" else not heated and any(data.nominal[i-11:i+1])):
                labels.append((j, h, data.frames[i+h]["indoor"]))
                counts[j] += 1
        if labels:
            prepared = prepare(data, i, length, params)
            for modes, total in totals.items():
                values = path(prepared, params, modes)
                for j, h, target in labels:
                    total[j] += abs(values[h-1]-target)
    weights = _weights(counts)
    if weights is None:
        return [], {}
    scores = {}
    for modes, total in totals.items():
        errors = [v/n if n else None for v, n in zip(total, counts, strict=True)]
        scores["+".join(modes) or "base"] = dict(mae_k=_mean(errors, weights), cells=_cells(errors))
    best = min(scores, key=lambda mode: scores[mode]["mae_k"])
    return ([] if best == "base" else best.split("+")), scores


def _samples(data, p, phase, limit, cancelled):
    from .room_physics_fit import _origins
    groups = [[] for _ in _CELLS]
    for i, length in _origins(data, phase, cancelled):
        for j, (kind, h) in enumerate(_CELLS):
            if h > length:
                continue
            active = any(data.nominal[i+1:i+h+1])
            if (active if kind == "heating" else not active and any(data.nominal[i-11:i+1])):
                groups[j].append(i)
    targets = {}
    for j, group in enumerate(groups):
        if limit and len(group) > limit:
            group = [group[(2*k+1)*len(group)//(2*limit)] for k in range(limit)]
        h = _CELLS[j][1]
        for i in group:
            targets.setdefault(i, []).append((j, h, data.frames[i+h]["indoor"]))
    rows = []
    for i, labels in targets.items():
        check(cancelled)
        n = max(h for _, h, _ in labels)
        _, steps, load = prepare(data, i, n, p)
        history = _scenario(data, i, 1, p["area_m2"])[0]
        rows.append((history, steps, load, labels))
    return rows, _weights([len(g) for g in groups])


def _score(sample, p, cancelled):
    rows, weights = sample
    sums, counts = [0.] * len(_CELLS), [0] * len(_CELLS)
    c = _coefficients(p)
    for i, (history, steps, load, labels) in enumerate(rows):
        if not i % 64:
            check(cancelled)
        values = path((_initialize(history, c, p), steps, load), p, p["cycles"])
        for j, h, actual in labels:
            sums[j] += abs(values[h-1] - actual)
            counts[j] += 1
    return _mean([s/n if n else None for s, n in zip(sums, counts, strict=True)], weights)


def refine(data, p, facade, cancelled):
    """Refit the whole balance after choosing boundary scenarios, before holdout."""
    from .room_physics_opt_search import _BOX, _DISABLED
    train = _samples(data, p, 0, 24, cancelled)
    selection = _samples(data, p, 1, None, cancelled)
    if train[1] is None or selection[1] is None:
        return p, {}
    best = initial = _score(selection, p, cancelled)
    winner = p
    variants = [p, dict(p, continuation=0.), dict(p, continuation=.9)]
    # An effective whole facade includes glazing. Its area alone cannot identify U.
    # Test explicit construction scenarios without adding the old exterior loss twice.
    envelope = []
    if facade is not None:
        for u in ((.25, .5, 1., 1.5, 2.) if facade else (0.,)):
            go = u * facade / p["area_m2"]
            if go > _BOX["exterior"][1]:
                continue
            trial = dict(p, exterior=go)
            envelope.append(dict(u=u, conductance_w_k=go*p["area_m2"],
                                 score=_score(selection, trial, cancelled)))
        if envelope:
            option = min(envelope, key=lambda a: a["score"])
            candidate = dict(p, exterior=option["conductance_w_k"]/p["area_m2"])
            variants[-1] = candidate
            if option["score"] < best:
                best, winner = option["score"], candidate
    stale, rounds = 0, []
    while stale < 5:
        scale = .5 * .65 ** len(rounds)
        previous, scores = best, []
        for j, base in enumerate(variants):
            loss = _score(train, base, cancelled)
            for key, (low, high, width, *_) in _BOX.items():
                if key == "exterior" and j == 2 and envelope:
                    continue
                start = base[key]
                for value in (max(low, start-width*scale), min(high, start+width*scale)):
                    if value == start:
                        continue
                    candidate = dict(base, **{key: value})
                    candidate_loss = _score(train, candidate, cancelled)
                    if candidate_loss < loss:
                        loss, base = candidate_loss, candidate
            variants[j] = base
            score = _score(selection, base, cancelled)
            scores.append(score)
            if score < best:
                winner, best = base, score
        gain = previous-best
        stale = stale+1 if gain < .005 else 0
        rounds.append(dict(scores=scores, improvement_k=gain, best_mae_k=best))
    disabled = {name: _score(selection, dict(winner, **{key: off}), cancelled)-best
                for name, (key, off) in _DISABLED.items() if key != "dynamic"}
    for mode in p["cycles"]:
        disabled["daily_" + mode] = _score(selection, dict(winner, cycles=[
            key for key in p["cycles"] if key != mode]), cancelled)-best
    return winner, dict(initial_mae_k=initial, final_mae_k=best, facade_m2=facade,
                        envelope=envelope, rounds=rounds, removed_delta_k=disabled)
