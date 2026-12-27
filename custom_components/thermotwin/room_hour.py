"""Small bounded search for a passive, aligned one-hour pump proposal."""


from collections import Counter


def _counts(plan):
    return Counter(key for groups in plan.slots for key in groups)


def _score(plan, prior):
    current = plan.slots[plan.first:plan.first + 4]
    return (sum(bool(a) != bool(b) for a, b in zip(current, prior, strict=True)),
            sum(a != b for a, b in zip(current, prior, strict=True)),
            sum(len(a ^ b) for a, b in zip(current, prior, strict=True)))


def _options(slots, first, prior, current):
    """Retry the old assignments, or match just pump times using current demand."""
    eligible = set().union(*slots[first:])
    old, pump = slots.copy(), slots.copy()
    for q, suggested in enumerate(prior, first):
        old[q] = suggested & eligible
        if not suggested:
            pump[q] = set()
        elif not slots[q]:
            pump[q] = old[q] or next((s for s in slots[q + 1:] if s), set())
    # Keep feasible current demands first. Move a later selected group to
    # bridge a proposed pump gap, or let an earlier start cover a later stop.
    moved = [groups & eligible for groups in current]
    for q, suggested in enumerate(prior, first):
        if suggested and not moved[q]:
            later = next((i for i in range(q + 1, 96) if moved[i]), None)
            if later is not None:
                moved[q], moved[later] = moved[later], set()
        elif not suggested and moved[q]:
            for key in sorted(moved[q]):
                dst = next((i for i in range(first, 96) if key not in moved[i]
                            and (i >= first + 4 or prior[i - first])), None)
                if dst is not None:
                    moved[dst] = moved[dst] | {key}
            moved[q] = set()
    yield moved
    yield old
    # Hold a continuous run instead of splitting it when old groups are
    # no longer requested but another zone still needs warmth.
    keep = slots.copy()
    for q, suggested in enumerate(prior, first):
        if suggested and not current[q]:
            keep[q] = slots[q] | (eligible & (suggested | (current[q - 1] if q > first else set())))
    yield keep
    if pump != old:
        yield pump
    # If exact retention was infeasible, a single revised block may still fit.
    for q in range(first, first + 4):
        if bool(pump[q]) != bool(slots[q]):
            trial = slots.copy()
            trial[q] = pump[q]
            yield trial


def stabilize(plan, requested, prior, rebuild, acceptable):
    """Only keep a feasible improvement over the selected immediate proposal."""
    first = plan.first
    before = best = _score(plan, prior) if prior is not None else (0, 0, 0)
    if best[0]:
        seen = set()
        budget = _counts(plan)
        for trial in _options(requested, first, prior, plan.slots):
            key = tuple(map(frozenset, trial[first:]))
            if key in seen:
                continue
            seen.add(key)
            candidate = rebuild(trial)
            score = _score(candidate, prior)
            if score < best and _counts(candidate) <= budget and acceptable(candidate):
                plan, best = candidate, score
                if best == (0, 0, 0):
                    break
    return plan, dict(compared=4 if prior is not None else 0,
                      before_changes=before[0], pump_changes=best[0], group_changes=best[1],
                      pump_slots=list(map(bool, plan.slots[first:first + 4])),
                      previous_slots=list(map(bool, prior)) if prior is not None else [None] * 4)
