"""Conservative event loss and optional heat budget on the existing thermal graph."""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
from math import fsum, isfinite

from .energy import THERMAL_PROXY_UNIT
from .observe_store import utc_text
from .thermal_model import ThermalControls, ThermalEvent


@dataclass(frozen=True)
class AnticipationBudget:
    starts_at: datetime
    opening_at: datetime
    rooms: tuple[str, ...]
    duration_s: int | None
    budget: float
    unit: str
    probability: float
    confidence: float
    conditional_loss: float
    expected_loss: float
    source: str
    reason: str
    joint_scenarios: tuple[dict, ...] = ()
    uncertainty: float | None = None

    def __post_init__(self):
        if utc_text(self.opening_at) <= utc_text(self.starts_at) or self.unit not in {THERMAL_PROXY_UNIT, "kWh"}:
            raise ValueError("invalid ventilation budget time or unit")
        if not 0 <= self.probability <= 1 or not 0 <= self.confidence <= 1:
            raise ValueError("invalid ventilation budget probability or confidence")
        if not all(isfinite(value) and value >= 0 for value in (self.budget, self.expected_loss, self.conditional_loss)):
            raise ValueError("invalid ventilation budget losses")
        if (self.expected_loss > self.probability * self.conditional_loss + 1e-12
            or self.budget > 0.2 * self.confidence * self.expected_loss + 1e-12):
            raise ValueError("ventilation budget exceeds expected-loss limit")

    def to_dict(self):
        return dict(asdict(self), starts_at=utc_text(self.starts_at), opening_at=utc_text(self.opening_at))


def _stored_difference(model, no_opening, openings):
    return fsum([
        *(room.air_capacity_j_k * (no_opening.air_c[room.id] - openings.air_c[room.id])
          + room.mass_capacity_j_k * (no_opening.mass_c[room.id] - openings.mass_c[room.id])
          for room in model.rooms),
        *(floor.capacity_j_k * (no_opening.floors_c[floor.id] - openings.floors_c[floor.id])
          for floor in model.floors),
    ])


def _joint_loss(model, initial, disturbances, base, openings, horizon_s):
    # Reconstruct joint configurations from the observed offsets. Outdoor pathways are
    # solved by M4 once for the graph instead of adding independent per-room losses.
    changes = {0, horizon_s}
    for item in openings:
        changes.add(item.offset_s)
        changes.add(item.offset_s + item.duration_s)
    unknown_groups = set(initial.air_c) - set(model.room_ids)
    if unknown_groups or any(item.room not in initial.air_c for item in openings):
        raise ValueError("ventilation forecast room absent from thermal state")
    events = tuple(
        ThermalEvent(offset, disturbances=replace(disturbances, window_open={
            **disturbances.window_open,
            **{item.room: item.offset_s <= offset < item.offset_s + item.duration_s for item in openings},
        }))
        for offset in sorted(changes) if offset < horizon_s
    )
    opened = model.advance(initial, horizon_s, ThermalControls(), disturbances, events=events)
    signed = _stored_difference(model, base.state, opened.state)
    return max(0.0, signed), max(base.diagnostics.process_uncertainty_k, opened.diagnostics.process_uncertainty_k)


def ventilation_budget(forecast, settings, model, initial, disturbances, *,
                       short_active=False, model_qualified=False):
    """Evaluate paired no-input M4 scenarios. Active heat is zero until all gates pass."""
    if forecast.probability is None or not forecast.scenarios or initial is None:
        return None
    at = forecast.at
    window_start = forecast.window_start or at
    elapsed = (at - window_start).total_seconds()
    remaining = [(weight, openings) for weight, openings in forecast.scenarios
                 if all(elapsed < item.offset_s < forecast.window_s for item in openings)]
    if not remaining:
        return None
    lead = min(item.offset_s for _, openings in remaining for item in openings)
    opening_at = window_start + timedelta(seconds=lead)
    weight_total = fsum(weight for weight, _ in remaining)
    probability = forecast.probability * min(1.0, weight_total)
    scenarios = tuple(
        (weight / weight_total, tuple(replace(item, offset_s=item.offset_s - lead) for item in openings))
        for weight, openings in remaining
    )
    rooms = tuple(sorted({item.room for _, openings in scenarios for item in openings}))
    unit = "kWh" if model.energy_calibration is not None else THERMAL_PROXY_UNIT
    scale = 3_600_000 if unit == "kWh" else max((floor.capacity_j_k for floor in model.floors), default=None)
    if scale is None:
        return None
    source = model.energy_anchor or "m4_paired_joint_graph_max_floor_capacity_normalization"
    blocked = (
        "actual_ventilation_active" if short_active or any(disturbances.window_open.values()) else
        "no_predictive_model_approval" if not model_qualified else
        "forecast_not_qualified" if not forecast.active else None
    )
    if short_active or any(disturbances.window_open.values()) or disturbances.outdoor_c is None:
        return AnticipationBudget(at, opening_at, rooms, forecast.duration_s, 0, unit, probability,
                                  forecast.confidence, 0, 0, source, blocked or "outdoor_temperature_missing")

    # Limit the prospective physical model to two hours. Longer observed durations remain
    # visible in the learner, but cannot create heat budget beyond the validated scenario.
    setup_s = (opening_at - at).total_seconds()
    if not 0 < setup_s <= forecast.window_s:
        raise ValueError("anticipated ventilation must be inside the forecast window")
    baseline_state = model.advance(initial, setup_s, ThermalControls(), disturbances).state
    horizon_s = min(7200, max(
        item.offset_s + item.duration_s for _, openings in scenarios for item in openings
    ))
    baseline = model.advance(baseline_state, horizon_s, ThermalControls(), disturbances)
    values = []
    for weight, openings in scenarios:
        valid_openings = tuple(item for item in openings if item.offset_s < horizon_s)
        if not valid_openings:
            continue
        loss, uncertainty = _joint_loss(model, baseline_state, disturbances, baseline, valid_openings, horizon_s)
        values.append({"weight": weight, "rooms": sorted(item.room for item in valid_openings),
                       "openings": [asdict(item) for item in valid_openings], "conditional_loss": loss / scale,
                       "process_uncertainty_k": uncertainty})
    conditional = fsum(row["weight"] * row["conditional_loss"] for row in values)
    expected = probability * conditional
    fraction = settings.anticipation_fraction if settings.active_enabled and settings.learning_enabled else 0
    budget = 0 if blocked else fraction * forecast.confidence * expected
    return AnticipationBudget(at, opening_at, rooms, forecast.duration_s, budget, unit, probability,
                              forecast.confidence, conditional, expected, source,
                              blocked or ("qualified" if budget > 0 else "no_available_budget"),
                              tuple(values), max((row["process_uncertainty_k"] for row in values), default=None))
