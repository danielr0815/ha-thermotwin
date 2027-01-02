"""Small, bounded per-room classifiers for one- and three-hour opening risks."""

from bisect import bisect_left
from datetime import timedelta

STEP = timedelta(minutes=15)
DEPTH = 6
LEAF = 18
WEIGHT = 0.47


def _vector(slot, weekend, features):
    level, home, active, peers, recent, *context = features
    values = (slot, weekend, level[0] if level else None, home, active,
              None if peers is None else bool(peers), recent, *context)
    # Reserve one bin for a missing reading. Never use a future measurement.
    return tuple(-1000 if value is None else float(value) for value in values)


def _grow(rows, depth):
    """CART with binary targets, leaf smoothing and deterministic tie breaking."""
    n = len(rows)
    total = sum(y for x, y in rows)
    best = total * total / n
    column = None
    if depth and n >= 2 * LEAF and 0 < total < n:
        for i in range(len(rows[0][0])):
            pairs = sorted((x[i], y) for x, y in rows)
            a = 0
            for j, (value, y) in enumerate(pairs[:-1], 1):
                a += y
                if j < LEAF or n - j < LEAF or pairs[j][0] == value:
                    continue
                score = a * a / j + (total - a) ** 2 / (n - j)
                if score > best + 1e-10:
                    best, column, split = score, i, value
    if column is None:
        return (total + 0.5) / (n + 1)
    left = [(x, y) for x, y in rows if x[column] <= split]
    right = [(x, y) for x, y in rows if x[column] > split]
    return column, split, _grow(left, depth - 1), _grow(right, depth - 1)


def _cases(rows, now):
    """A missing quarter invalidates later negatives. A known opening suffices."""
    samples = ([], [])
    begin = bisect_left(rows, now - timedelta(days=28), key=lambda r: r[0])
    for j in range(begin, len(rows)):
        t, slot, weekend, features, _ = rows[j]
        if t + 12 * STEP > now:
            break
        vector = _vector(slot, weekend, features)
        for i in range(12):
            if j + i >= len(rows) or rows[j + i][0] != t + i * STEP:
                break
            if rows[j + i][-1]:
                if i < 4:
                    samples[0].append((vector, 1))
                samples[1].append((vector, 1))
                break
            if i == 3:
                samples[0].append((vector, 0))
            if i == 11:
                samples[1].append((vector, 0))
    return samples


def fit(rows, now):
    """Bound refresh cost independently of the length of the Recorder archive."""
    cases = _cases(rows, now)
    if any(len(group) < 2 * LEAF or not any(y for x, y in group) for group in cases):
        return None
    return tuple(_grow(group, DEPTH) for group in cases)


def combine(trees, local, features, p1, p3):
    """Pool correlated risks and enforce nested forecast horizons."""
    vector = _vector(local.hour * 4 + local.minute // 15, local.weekday() >= 5, features)

    def evaluate(node):
        while isinstance(node, tuple):
            column, split, left, right = node
            node = left if vector[column] <= split else right
        return node

    a, b = map(evaluate, trees)
    if a > b:
        a = b = (a + b) / 2
    return (1 - WEIGHT) * p1 + WEIGHT * a, (1 - WEIGHT) * p3 + WEIGHT * b


def blend(trees, local, features, masses):
    """Adjust both horizon totals while retaining within-hour timing evidence."""
    first = sum(masses[:4])
    a, b = combine(trees, local, features, first, sum(masses))

    def scaled(values, target):
        total = sum(values)
        if not total:
            return [target / len(values)] * len(values)
        return [v / total * target for v in values]

    return scaled(masses[:4], a) + scaled(masses[4:], b - a)
