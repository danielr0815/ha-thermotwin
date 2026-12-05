"""Explicit JSON snapshots for the detached planning and learning kernels."""
from dataclasses import asdict
from datetime import datetime

from ..actuation import Sequencer
from ..anticipation_budget import AnticipationBudget
from ..configuration import Configuration
from ..learning_data import LearningBlock, LearningManifest, LearningProfile, ROLES, decode_sample
from ..model_site import _Geometry, _SiteModel
from ..planner_types import DisturbanceStep, PlannerInput, RoomPlanningContext
from ..targets import Target, TargetResolver
from ..thermal_air import RoomLink, RoomVolume
from ..thermal_model import (
    EnergyCalibration, FloorThermal, RoomThermal, SolarGain, ThermalBoundary, ThermalDisturbances,
    ThermalModel, ThermalState,
)
from ..thermal_water import HeatingCircuit, PipeSensor

_TARGET_TIMES = ("deadline", "starts_at", "ends_at", "next_lower_at", "nominal_since", "minimum_since", "minimum_required_at")
_PLANNER_VALUES = ("circuit_groups", "permitted", "active_model_version", "horizon_s", "nominal_tolerance_k",
                   "coast_max_s", "pump_power_w", "valve_power_w", "ventilation_pulse_caps",
                   "air_uncertainty_k", "floor_uncertainty_k", "mass_uncertainty_k")


def _time(value):
    if value is None:
        return None
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError("snapshot timestamps require an offset")
    return instant



def restore_model(raw):
    model = dict(raw)
    model["rooms"] = tuple(RoomThermal(**(row | {"volume": RoomVolume(**row["volume"]),
                            "solar": SolarGain(**row["solar"]) if row["solar"] is not None else None}))
                           for row in model["rooms"])
    model["circuits"] = tuple(HeatingCircuit(**(row | {"floor_shares": tuple(map(tuple, row["floor_shares"])),
                           "sensor": PipeSensor(**row["sensor"])})) for row in model["circuits"])
    model["floors"] = tuple(FloorThermal(**row) for row in model["floors"])
    model["links"] = tuple(RoomLink(**row) for row in model["links"])
    model["boundaries"] = tuple(ThermalBoundary(**row) for row in model["boundaries"])
    calibration = model["energy_calibration"]
    if calibration is not None:
        model["energy_calibration"] = EnergyCalibration(**(calibration | {"circuit_ids": tuple(calibration["circuit_ids"])}))
    if "entered_geometry" in model:
        model["entered_geometry"] = tuple(_Geometry(**row) for row in model["entered_geometry"])
        return _SiteModel(**model)
    return ThermalModel(**model)


def plan_snapshot(source, configuration):
    return {
        "model": asdict(source.model), "state": source.state.to_dict(), "configuration": configuration.to_dict(),
        "sequence": source.sequence.serialize(), "now": source.now, "disturbances": source.disturbances.to_dict(),
        "forecast": [{"at": step.at, "disturbances": step.disturbances.to_dict()} for step in source.forecast],
        "conservative_disturbances": (source.conservative_disturbances.to_dict() if source.conservative_disturbances else None),
        "nominal_achieved": dict(source.nominal_achieved),
        "anticipation": source.anticipation.to_dict() if source.anticipation else None,
        "room_context": {room: asdict(context) for room, context in source.room_context.items()},
        "demand_state": source.demand_state.to_dict() if source.demand_state else None,
        "short_openings": sorted(source.short_openings),
        "ventilation_protected_groups": sorted(source.ventilation_protected_groups),
        **{key: dict(value) if hasattr(value, "keys") else value for key in _PLANNER_VALUES
           if (value := getattr(source, key)) is not None},
    }


def _target(raw):
    return Target(**(raw | {name: _time(raw[name]) for name in _TARGET_TIMES}
                        | {"displaced_override_ids": tuple(raw["displaced_override_ids"])}))


def restore_plan(data):
    anticipation = data["anticipation"]
    if anticipation is not None:
        anticipation = AnticipationBudget(**(anticipation | {
            "starts_at": _time(anticipation["starts_at"]), "opening_at": _time(anticipation["opening_at"]),
            "rooms": tuple(anticipation["rooms"]), "joint_scenarios": tuple(anticipation["joint_scenarios"]),
        }))
    conservative = data["conservative_disturbances"]
    demand_state = data["demand_state"]
    return PlannerInput(
        model=restore_model(data["model"]), state=ThermalState.from_dict(data["state"]),
        resolver=TargetResolver(Configuration.from_dict(data["configuration"])),
        sequence=Sequencer.restore(data["sequence"], restart=False), now=_time(data["now"]),
        disturbances=ThermalDisturbances.from_dict(data["disturbances"]),
        forecast=tuple(DisturbanceStep(_time(row["at"]), ThermalDisturbances.from_dict(row["disturbances"]))
                       for row in data["forecast"]),
        conservative_disturbances=ThermalDisturbances.from_dict(conservative) if conservative else None,
        nominal_achieved={room: _time(stamp) for room, stamp in data["nominal_achieved"].items()},
        anticipation=anticipation,
        room_context={room: RoomPlanningContext(**(row | {"target": _target(row["target"]),
                      "anchored_target": _target(row["anchored_target"])})) for room, row in data["room_context"].items()},
        demand_state=ThermalState.from_dict(demand_state) if demand_state else None,
        short_openings=frozenset(data["short_openings"]),
        ventilation_protected_groups=frozenset(data["ventilation_protected_groups"]),
        **{key: data.get(key) for key in _PLANNER_VALUES},
    )


def fit_snapshot(learning, active_model, manifest, full):
    return {"base": asdict(learning.base), "active_model": asdict(active_model),
            "profile": manifest.profile.as_dict(), "blocks": [
                block.interval() | {"samples": [sample.as_dict() for sample in block.samples]}
                for block in (getattr(manifest, phase) for phase in ROLES[:4])],
            "manifest_id": manifest.manifest_id, "priors": {key: prior.as_dict() for key, prior in learning.priors().items()},
            "active_parameters": learning.registry.active_learned_parameters,
            "actuator_profile": learning.actuator_profile, "full": full}


def restore_manifest(data):
    blocks = [LearningBlock(**(block | {"samples": tuple(map(decode_sample, block["samples"]))}))
              for block in data["blocks"]]
    result = LearningManifest(LearningProfile(**data["profile"]), *blocks)
    if result.manifest_id != data["manifest_id"]:
        raise ValueError("learning_manifest_digest_mismatch")
    return result
