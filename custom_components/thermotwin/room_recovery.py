"""Conditional, passive return to the lower band after zone ventilation."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import fsum
from zoneinfo import ZoneInfo

from .observe_quality import utc_text
from .room_heat_plan import _band, _opening
from .room_shadow import instantaneous_response


@dataclass(frozen=True)
class Recovery:
    """One current or anticipated airing, with a separate point-in-time check."""

    status: str
    deadline: datetime | None = None
    required_k: float | None = None
    weights: tuple = ()
    allowance: tuple = ()
    at_h: float = 0.

    def gap(self, zone, plan):
        if self.required_k is None:
            return None
        added = fsum(
            weight * plan.mean_until(q, key, self.at_h) * zone.gains.get(key, 0.)
            for q, weight in enumerate(self.weights) if weight
            for key in plan.opening[q]
        )
        return max(0., self.required_k - added)

    def report(self, zone, plan):
        allowed = fsum(
            min(relief, max(0., zone.targets[0][i] + relief - (zone.base[i] + zone.added[i])))
            for i, relief in enumerate(self.allowance)
        )
        return dict(status=self.status, deadline=utc_text(self.deadline) if self.deadline else None,
                    gap_k=self.gap(zone, plan), allowed_kh=max(0., allowed))


def _point_baseline(hourly, indoor, elapsed, due):
    """Approximate the dry baseline with the current reading and hourly midpoints."""
    left, start = indoor, elapsed
    for i, right in enumerate(hourly):
        end = i + .5
        if end <= elapsed:
            continue
        if due <= end:
            return left + (right - left) * (due - start) / (end - start)
        left, start = right, end
    return left


def recovery_target(zone, snapshot, schedule, hour, now, minutes):
    """Temporarily waive only the ventilation component, never an old deficit."""
    if snapshot["window"] == "open":
        return Recovery("open")
    grace = timedelta(minutes=minutes)
    closed = snapshot.get("last_window_closed_at")
    indoor = snapshot["vent_indoor_c"]
    observed = closed is not None and closed <= now <= closed + grace
    vent = snapshot["vent"]
    status, opening, forecast_close, losses = _opening(hour, vent)
    drop = 0.
    if observed:
        # A confirmed close takes priority over an additional hypothetical airing.
        # The dry model already contains the measured dip. No second loss is added.
        deadline = closed + grace
    elif status == "unquantified":
        return Recovery("unknown")
    elif forecast_close is not None and losses is not None:
        deadline = forecast_close + grace
        decline = vent["drop_k"]
        regained = min(decline, vent["recovery_k"])
        drop = (decline - regained * min(1., minutes / 60)) * 2 ** (-max(0., minutes / 60 - 1) / 12)
    else:
        return None

    allowed = []
    for i in range(24):
        end = hour + timedelta(hours=i + 1)
        relief = 0.
        if end < deadline:
            if observed:
                dip = snapshot["vent_dip_k"] or 0.
                relief = min(dip, max(0., indoor + dip - zone.base[i]))
            elif end > opening:
                relief = losses[i]
        # Removing the same cooling contribution from the nominal target
        # prevents the secondary objective undoing the temporary relaxation.
        for targets in zone.targets:
            targets[i] -= relief
        allowed.append(relief)
    due = (deadline - hour).total_seconds() / 3600
    elapsed = (now - hour).total_seconds() / 3600
    local = deadline.astimezone(ZoneInfo(schedule["timezone"]))
    band, _ = _band(schedule["periods"], local)
    estimate = _point_baseline(zone.base, indoor, elapsed, due) - drop
    weights = tuple(instantaneous_response(q / 4, (q + 1) / 4, due) for q in range(96))
    return Recovery("observed" if observed else "expected", deadline,
                    band["minimum_c"] - estimate, weights, tuple(allowed), due)
