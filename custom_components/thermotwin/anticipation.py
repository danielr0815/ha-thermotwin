"""Chronological, local forecasts of confirmed ventilation episodes."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from math import cos, exp, fsum, isfinite, log, pi, sin, sqrt
from statistics import median
from zoneinfo import ZoneInfo

from .observe_store import utc_text

_FEATURES = {
    "co2_ppm": (900, 600),
    "co2_rise_ppm": (0, 250),
    "relative_humidity_pct": (55, 20),
    "presence": (0.5, 0.5),
    "outdoor_temperature_c": (12, 12),
}
_MAX_SCENARIOS = 12


@dataclass(frozen=True)
class AnticipationSettings:
    learning_enabled: bool = True
    active_enabled: bool = False
    window_s: int = 900
    min_days: int = 28
    min_episodes: int = 10
    history_days: int = 56
    anticipation_fraction: float = 0.2
    minimum_coverage: float = 0.75
    drift_tolerance: float = 0.15

    def __post_init__(self):
        if any(type(value) is not bool for value in (self.learning_enabled, self.active_enabled)):
            raise ValueError("invalid ventilation learning switches")
        if type(self.window_s) is not int or not 300 <= self.window_s <= 3600 or 86400 % self.window_s:
            raise ValueError("prediction window must divide a UTC day and be 5–60 minutes long")
        if (type(self.min_days) is not int or type(self.history_days) is not int
            or not 7 <= self.min_days <= self.history_days <= 90):
            raise ValueError("invalid learning history limits")
        if type(self.min_episodes) is not int or not 5 <= self.min_episodes <= 10000:
            raise ValueError("invalid minimum episode count")
        for value, maximum in (
            (self.anticipation_fraction, 0.2), (self.minimum_coverage, 1), (self.drift_tolerance, 0.5),
        ):
            if type(value) not in (int, float) or not 0 <= value <= maximum:
                raise ValueError("invalid ventilation learning fraction")
        if self.minimum_coverage < 0.5 or self.drift_tolerance == 0:
            raise ValueError("minimum coverage or drift tolerance too small")


@dataclass(frozen=True)
class Opening:
    room: str
    duration_s: int
    offset_s: int = 0

    def __post_init__(self):
        if (not isinstance(self.room, str) or not self.room
            or type(self.duration_s) is not int or not 1 <= self.duration_s <= 86400
            or type(self.offset_s) is not int or self.offset_s < 0):
            raise ValueError("invalid confirmed opening")


@dataclass(frozen=True)
class VentilationBin:
    at: datetime
    openings: tuple[Opening, ...] = ()
    features: dict = field(default_factory=dict)
    covered: bool = True
    available_at: datetime | None = None

    def __post_init__(self):
        date = _instant(self.at)
        if self.available_at is not None and _instant(self.available_at) < date:
            raise ValueError("target availability precedes feature time")
        if type(self.covered) is not bool or not isinstance(self.features, dict):
            raise ValueError("invalid ventilation feature observation")
        if len({opening.room for opening in self.openings}) != len(self.openings):
            raise ValueError("one confirmed start per room and prediction window is supported")


@dataclass(frozen=True)
class VentilationForecast:
    at: datetime
    window_s: int
    probability: float | None = None
    confidence: float = 0
    status: str = "insufficient_history"
    method: str | None = None
    episode_count: int = 0
    history_days: float = 0
    duration_s: int | None = None
    duration_quantiles_s: dict = field(default_factory=dict)
    scenarios: tuple[tuple[float, tuple[Opening, ...]], ...] = ()
    metrics: dict = field(default_factory=dict)
    window_start: datetime | None = None

    @property
    def active(self):
        return self.status == "qualified"

    def to_dict(self):
        data = asdict(self)
        data["at"] = utc_text(self.at)
        data["window_start"] = utc_text(self.window_start or self.at)
        age = (self.at - (self.window_start or self.at)).total_seconds()
        data["remaining_opening_probability"] = (
            self.probability * min(1.0, fsum(weight for weight, openings in self.scenarios
                                            if all(age < opening.offset_s for opening in openings)))
            if self.probability is not None and self.scenarios else None
        )
        data["active"] = self.active
        data["uncertainty"] = 1 - self.confidence
        data["scenarios"] = [
            {"weight": weight, "rooms": sorted(opening.room for opening in openings),
             "openings": [asdict(opening) for opening in openings]}
            for weight, openings in self.scenarios
        ]
        return data


def _instant(value):
    return datetime.fromisoformat(utc_text(value))


def _known(features, key):
    value = features.get(key)
    if type(value) is bool and key == "presence":
        return float(value)
    if type(value) in (float, int) and isfinite(value):
        return value
    return None


def _vector(at, features):
    day_angle = 2 * pi * (at.hour * 60 + at.minute) / 1440
    week_angle = 2 * pi * at.weekday() / 7
    values = [1.0, sin(day_angle), cos(day_angle), sin(week_angle), cos(week_angle)]
    for name, (center, spread) in _FEATURES.items():
        value = _known(features, name)
        values.extend((0.0, 0.0) if value is None else (max(-4.0, min(4.0, (value - center) / spread)), 1.0))
    return values


def _key(at, window_s):
    return at.weekday(), (at.hour * 3600 + at.minute * 60 + at.second) // window_s


def _baseline(items, window_s):
    same_slot, same_weekday = defaultdict(Counter), defaultdict(Counter)
    count = sum(bool(row.openings) for row in items)
    prior = (count + 1) / (len(items) + 2)
    for row in items:
        key = _key(row.at, window_s)
        for bucket in (same_slot[key[1]], same_weekday[key]):
            bucket["samples"] += 1
            bucket["events"] += bool(row.openings)

    def predict(at, _features):
        day, slot = _key(at, window_s)
        daily, weekly = same_slot[slot], same_weekday[day, slot]
        pooled = (daily["events"] + 8 * prior) / (daily["samples"] + 8)
        return (weekly["events"] + 3 * pooled) / (weekly["samples"] + 3)

    return predict


def _sigmoid(value):
    return 1 / (1 + exp(-max(-40, min(40, value))))


def _candidate(items):
    vectors = [(_vector(row.at, row.features), int(bool(row.openings))) for row in items]
    size = len(vectors[0][0])
    positive = sum(flag for _, flag in vectors)
    weights = [log((positive + 1) / (len(vectors) - positive + 1)), *([0.0] * (size - 1))]
    # A monotone diagonal Hessian majorizer keeps batch fitting deterministic and regularized.
    ridge = 0.0007
    curvature = [0.25 * size * fsum(vector[i] ** 2 for vector, _ in vectors) / len(vectors)
                 + (ridge if i else 0) for i in range(size)]
    for _ in range(120):
        errors = [(vector, _sigmoid(fsum(w * v for w, v in zip(weights, vector, strict=True))) - flag)
                  for vector, flag in vectors]
        for i in range(size):
            if curvature[i]:
                gradient = fsum(vector[i] * err for vector, err in errors) / len(errors)
                weights[i] -= (gradient + (ridge * weights[i] if i else 0)) / curvature[i]

    def predict(at, features):
        return _sigmoid(fsum(w * x for w, x in zip(weights, _vector(at, features), strict=True)))

    return predict


def _quantile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    low = int(position)
    fraction = position - low
    return int(round(ordered[low] + fraction * (ordered[min(low + 1, len(ordered) - 1)] - ordered[low])))


def _event_end(row):
    return max((opening.offset_s + opening.duration_s for opening in row.openings), default=0)


def _duration(row):
    return _event_end(row) - min((opening.offset_s for opening in row.openings), default=0)


def _similar_episodes(items, at, features):
    episodes = [row for row in items if row.openings]
    if not episodes:
        return []
    vector = _vector(at, features)
    return sorted(episodes, key=lambda row: (
        fsum((a - b) ** 2 for a, b in zip(vector, _vector(row.at, row.features), strict=True)),
        -row.at.timestamp(),
    ))[:_MAX_SCENARIOS]


def _metrics(model, rows, train):
    if not rows:
        return None
    samples = [(model(row.at, row.features), bool(row.openings)) for row in rows]
    groups = [[] for _ in range(5)]
    for predicted, event in samples:
        groups[min(4, int(predicted * 5))].append((predicted, event))
    calibration = [
        {"count": len(group), "predicted": fsum(p for p, _ in group) / len(group),
         "observed": sum(flag for _, flag in group) / len(group)}
        for group in groups if group
    ]
    error = fsum((probability - flag) ** 2 for probability, flag in samples) / len(rows)
    ece = fsum(row["count"] * abs(row["predicted"] - row["observed"]) for row in calibration) / len(rows)
    errors = []
    for row in rows:
        if row.openings:
            similar = _similar_episodes(train, row.at, row.features)
            if similar:
                errors.append(abs(_duration(row) - median(_duration(item) for item in similar)))
    return {"bins": len(rows), "events": sum(flag for _, flag in samples), "brier": error,
            "calibration": calibration, "calibration_error": ece,
            "duration_mae_s": fsum(errors) / len(errors) if errors else None}


def _available(row, window_s):
    end = _instant(row.at) + timedelta(seconds=max(window_s, _event_end(row)))
    return max(end, _instant(row.available_at)) if row.available_at is not None else end


def _usable(items, cutoff, window_s):
    return [row for row in items if _available(row, window_s) <= cutoff]


def _qualified(metrics, settings):
    for key in ("validation", "test"):
        baseline, candidate = metrics[key]["baseline"], metrics[key]["candidate"]
        if (candidate is None or not 2 <= candidate["events"] < candidate["bins"]
            or candidate["brier"] >= baseline["brier"] - 1e-8
            or candidate["calibration_error"] > settings.drift_tolerance
            or candidate["duration_mae_s"] is None):
            return False
    return True


def learn_ventilation(bins, at, features, settings=None, *, time_zone="UTC", routine_known=True, window_start=None):
    """Fit on an earlier block, compare on validation and a disjoint end test."""
    settings = settings or AnticipationSettings()
    at = _instant(at)
    window_start = at if window_start is None else _instant(window_start)
    if not window_start <= at < window_start + timedelta(seconds=settings.window_s):
        raise ValueError("ventilation forecast time is outside its observation window")
    forecast = VentilationForecast(at, settings.window_s, window_start=window_start)
    if not settings.learning_enabled:
        return replace(forecast, status="learning_disabled")
    local = ZoneInfo(time_zone)
    earliest = at - timedelta(days=settings.history_days)
    rows = []
    seen = set()
    for row in bins:
        date = _instant(row.at)
        if earliest <= date < at and row.covered and _available(row, settings.window_s) <= at:
            if date in seen:
                raise ValueError("duplicate ventilation prediction bins")
            if any(opening.offset_s >= settings.window_s for opening in row.openings):
                raise ValueError("confirmed opening outside prediction bin")
            seen.add(date)
            rows.append(VentilationBin(date.astimezone(local), row.openings, row.features,
                                       row.covered, row.available_at))
    rows.sort(key=lambda row: row.at.timestamp())
    if not rows:
        return forecast
    local_at = window_start.astimezone(local)
    history_days = (at - _instant(rows[0].at)).total_seconds() / 86400
    events = sum(bool(row.openings) for row in rows)
    # Rare events are learned as joint opening groups to avoid counting the same airflow twice.
    similar = _similar_episodes(rows, local_at, features)
    weights = Counter(row.openings for row in similar)
    scenarios = tuple((count / len(similar), openings) for openings, count in sorted(
        weights.items(), key=lambda item: tuple((op.room, op.duration_s, op.offset_s) for op in item[0])
    ))
    quantiles = {label: _quantile([_duration(row) for row in similar], q)
                 for label, q in (("p10", 0.1), ("p50", 0.5), ("p90", 0.9))} if similar else {}
    probability = _baseline(rows, settings.window_s)(local_at, features)
    static = {
        "at": at, "window_s": settings.window_s, "window_start": window_start,
        "episode_count": events, "history_days": history_days,
        "duration_s": quantiles.get("p50"), "duration_quantiles_s": quantiles, "scenarios": scenarios,
    }
    passive = dict(static, method="smoothed_time_weekday", probability=probability)
    observed = len(rows) * settings.window_s / max(settings.window_s, history_days * 86400)
    if history_days < settings.min_days or events < settings.min_episodes:
        return VentilationForecast(**passive)
    if not routine_known:
        return VentilationForecast(**passive, status="routine_unknown")
    if observed < settings.minimum_coverage or (at - _instant(rows[-1].at)).total_seconds() > 2 * settings.window_s:
        return VentilationForecast(**passive, status="incomplete_contact_coverage")

    # Cut by elapsed time, preserving chronological order across time-zone shifts.
    validation_start = at - timedelta(days=history_days * 0.4)
    test_start = at - timedelta(days=history_days * 0.2)
    train = _usable([row for row in rows if _instant(row.at) < validation_start], validation_start, settings.window_s)
    valid = _usable([row for row in rows if validation_start <= _instant(row.at) < test_start], test_start,
                    settings.window_s)
    test = [row for row in rows if _instant(row.at) >= test_start]
    if not train or not 2 <= sum(bool(row.openings) for row in train) < len(train):
        return VentilationForecast(**passive, status="insufficient_separated_blocks")
    candidate, baseline = _candidate(train), _baseline(train, settings.window_s)
    metrics = {name: {"baseline": _metrics(baseline, subset, train), "candidate": _metrics(candidate, subset, train)}
               for name, subset in (("validation", valid), ("test", test))}
    if not _qualified(metrics, settings):
        return VentilationForecast(**passive, metrics=metrics, status="candidate_not_qualified")
    recent_cutoff = at - timedelta(days=3)
    recent = [row for row in test if _instant(row.at) >= recent_cutoff]
    recent_metrics = _metrics(candidate, recent, train)
    metrics["recent"] = recent_metrics
    if (recent_metrics is None or len(recent) * settings.window_s < 2 * 86400 * settings.minimum_coverage
        or recent_metrics["calibration_error"] > min(
            settings.drift_tolerance, metrics["test"]["candidate"]["calibration_error"] + 0.025
        )):
        return VentilationForecast(**passive, metrics=metrics, status="routine_drift")
    p = candidate(local_at, features)
    # Missing a channel used by the training samples costs confidence. If none of those inputs
    # are available now, a time-only fallback stays purely passive.
    trained_features = {name for name in _FEATURES if any(_known(row.features, name) is not None for row in train)}
    current_features = {name for name in trained_features if _known(features, name) is not None}
    support = len(current_features) / len(trained_features) if trained_features else 0
    # Confidence is an evidence weight, not a statistical guarantee.
    confidence = support * min(1.0, observed) * (1 - sqrt(metrics["test"]["candidate"]["brier"]))
    return VentilationForecast(
        **static, method="regularized_logistic", probability=p, confidence=confidence,
        status=("qualified" if settings.active_enabled and confidence > 0 else
                "current_features_unavailable" if not support else "active_disabled"),
        metrics=metrics,
    )
