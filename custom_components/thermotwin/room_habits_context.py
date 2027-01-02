"""Contextual estimates from actual opening decisions, independent of thermal fits."""

from collections import Counter
from statistics import median


def neighbours(events, local, features):
    """Match the start of an opening. Missing observations give no matching bonus."""
    def distance(event):
        stamp = event.start.astimezone(local.tzinfo)
        minutes = abs(stamp.hour * 60 + stamp.minute - local.hour * 60 - local.minute)
        score = min(minutes, 1440 - minutes) / 660
        score += (stamp.weekday() >= 5) != (local.weekday() >= 5)
        for actual, other in zip(features, event.context):
            if actual is not None:
                score += 0.5 if other is None else float(actual != other)
        return score

    # Keep ties intact. Avoid basing a recommendation on a single unusual day.
    ranked = sorted(((distance(e), e) for e in events), key=lambda pair: pair[0])
    count = min(len(ranked), max(5, min(24, len(events) // 2), round(len(events) ** 0.5)))
    limit = ranked[count - 1][0]
    return [e for score, e in ranked if score <= limit]


def describe(result, events, keys, elapsed, completed):
    """Recommend a fixed local duration, even past the usual closing time.

    The conditional remaining time of a physical projection is a different
    quantity. Long survivors must not continuously postpone a recommendation.
    """
    result["sample_count"] = len(events)
    if len(events) < 3:
        return
    groups = [e for e in events if e.group_known]
    if len(groups) >= 3:
        counts = Counter(e.peers for e in groups)
        group, support = counts.most_common(1)[0]
        result["group_sample_count"] = len(groups)
        result["group_probability"] = counts[group] / len(groups)
        result["zone_probabilities"] = {
            k: sum(k in e.peers for e in groups) / len(groups) for k in keys
        }
        matched = [e for e in groups if e.peers == group]
        result["zones"].extend(group)
        result["lags_min"] = {k: median(dict(e.order)[k] for e in matched) for k in group}
        if support >= 10:
            events = matched
    typical = median(e.duration for e in events)
    result.update(typical_duration_min=typical, duration_sample_count=len(events))
    if elapsed is not None:
        result["remaining_min"] = max(0.0, typical - elapsed)
    # Keep the more robust room median for CO2. Neither this observation
    # nor a configured ppm threshold participates in the countdown.
    endings = [e.end_co2 for e in completed if e.end_co2 is not None]
    if len(endings) >= 3:
        result.update(end_co2_ppm=median(endings), end_co2_samples=len(endings))
