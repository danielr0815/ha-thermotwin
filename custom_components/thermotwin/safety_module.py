"""Safety evidence and critical-channel selection for the virtual heating plant."""

from dataclasses import dataclass
from math import isfinite

PROFILE_REQUIREMENTS = {
    "supply_limit_proven": "supply_limit_unproven",
    "surface_limit_proven": "surface_limit_unproven",
    "interlock_proven": "interlock_unproven",
    "pump_data_proven": "pump_data_unproven",
    "pump_failure_state_proven": "pump_failure_state_unproven",
    "valve_failure_state_proven": "valve_failure_state_unproven",
    "ha_outage_strategy_proven": "ha_outage_strategy_unproven",
}
SAFETY_PROFILE = dict.fromkeys(PROFILE_REQUIREMENTS, True) | {
    "surface_sensor_installed": True,
    "independent_supply_limit_c": None,
    "covering_supply_limit_c": None,
    "backup_supply_independent": False,
    "backup_supply_qualified": False,
    "backup_surface_independent": False,
    "backup_surface_qualified": False,
}
ADDITIONAL_SIGNALS = {
    "backup_supply_c": 33.0,
    "backup_supply_online": False,
    "backup_surface_c": 23.0,
    "backup_surface_online": False,
    "interlock_online": True,
}
CHANNELS = ("supply", "surface", "backup_supply", "backup_surface")


def validate_safety_profile(profile: dict) -> None:
    if profile.keys() != SAFETY_PROFILE.keys():
        raise ValueError("Unknown virtual safety profile field")
    for field in SAFETY_PROFILE:
        value = profile[field]
        if field.endswith("_c"):
            if value is not None and (type(value) not in (int, float) or not isfinite(value) or not 1 <= value <= 100):
                raise ValueError("Invalid virtual safety temperature evidence")
        elif type(value) is not bool:
            raise ValueError("Virtual safety evidence flags must be boolean")


@dataclass(frozen=True)
class SafetyAssessment:
    causes: set[str]
    channels: dict[str, dict]
    seen: dict[str, int | None]
    readings: dict[str, float | None]


def assess_safety(
    now: int, profile: dict, environment: dict, signals: dict, observed: dict[str, int | None],
    last_readings: dict[str, float | None], evidence_at: dict[str, int], *, refresh: bool = True,
) -> SafetyAssessment:
    seen = dict(observed)
    readings = dict(last_readings)
    if refresh:
        for channel in CHANNELS:
            if signals[f"{channel}_online"] and (channel != "surface" or profile["surface_sensor_installed"]):
                seen[channel] = now
                readings[channel] = signals[f"{channel}_c"]
    causes = {reason for field, reason in PROFILE_REQUIREMENTS.items() if not profile[field]}
    limits = {channel: environment[f"{channel}_limit_c"] for channel in ("supply", "surface")}
    if not profile["surface_sensor_installed"]:
        independent = profile["independent_supply_limit_c"]
        compatible = profile["covering_supply_limit_c"]
        if independent is None:
            causes.add("independent_supply_limit_missing")
        else:
            limits["supply"] = min(limits["supply"], independent)
        if compatible is None:
            causes.add("covering_supply_limit_missing")
        if independent is not None and compatible is not None and independent > compatible:
            causes.add("covering_incompatible_supply_limit")
    if signals["interlock"]:
        causes.add("hardware_interlock")
    if not signals["interlock_online"]:
        causes.add("hardware_interlock_unavailable")

    channels = {
        key: _channel_status(key, now, limits[key], profile, environment, signals, seen, readings, evidence_at, causes)
        for key in ("supply", "surface")
    }
    return SafetyAssessment(causes, channels, seen, readings)


def _channel_status(key, now, limit, profile, environment, signals, seen, readings, evidence_at, causes):
    backup = f"backup_{key}"
    primary_at, last_backup_at = seen[key], seen[backup]
    primary_age = None if primary_at is None else now - primary_at
    backup_age = None if last_backup_at is None else now - last_backup_at
    primary_installed = key == "supply" or profile["surface_sensor_installed"]
    independent = profile[f"{backup}_independent"]
    qualified = profile[f"{backup}_qualified"]
    valid_backup = independent and qualified
    max_age = environment["critical_age_s"]
    primary_fresh = primary_age is not None and primary_age < max_age
    backup_fresh = backup_age is not None and backup_age < max_age
    if primary_installed and _hot(key, limit, signals, readings):
        causes.add(f"{key}_overtemperature")
    if valid_backup and last_backup_at is not None and _hot(backup, limit, signals, readings):
        causes.add(f"{backup}_overtemperature")

    if not primary_installed:
        independent_limit = profile["independent_supply_limit_c"]
        covering_limit = profile["covering_supply_limit_c"]
        evidence_valid = independent_limit is not None and covering_limit is not None and independent_limit <= covering_limit
        source = "independent_limit" if evidence_valid else None
        reason = "surface_protected_by_independent_supply_limit" if evidence_valid else "surface_independent_evidence_missing"
    elif primary_fresh and signals[f"{key}_online"]:
        source, reason = "primary", "primary_available"
    elif valid_backup and backup_fresh:
        source, reason = "backup", "qualified_backup_available"
    elif primary_fresh:
        source, reason = "primary_last_seen", "primary_within_loss_timeout"
    else:
        source, reason = None, f"{key}_stale"
        causes.add(reason)

    if not independent:
        backup_reason = "backup_independence_unproven"
    elif not qualified:
        backup_reason = "backup_qualification_unproven"
    elif not backup_fresh:
        backup_reason = "backup_stale"
    else:
        backup_reason = "qualified_backup_available"
    return {
        "source": source, "reason_code": reason, "limit_c": limit,
        "primary_seen_at": primary_at if primary_installed else None,
        "backup_seen_at": last_backup_at, "backup_reason_code": backup_reason,
        "backup_online": signals[f"{backup}_online"],
        "backup_evidence_at": max(evidence_at[f"{backup}_independent"], evidence_at[f"{backup}_qualified"])
        if valid_backup else None,
    }


def _hot(key, limit, signals, readings):
    observed = readings[key]
    return signals[f"{key}_c"] >= limit or (observed is not None and observed >= limit)
