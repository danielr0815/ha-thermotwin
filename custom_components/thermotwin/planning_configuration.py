"""Portable, revision-checked configuration of the virtual heating system."""

from copy import deepcopy
from dataclasses import asdict, replace

from .actuation_profiles import ValveProfile
from .anticipation_runtime import PlanningAssistance
from .configuration import Configuration
from .learning_lab import settings_for
from .local_control import EDITABLE_PUMP_FIELDS, EDITABLE_VALVE_FIELDS, ENVIRONMENT, LocalControl
from .model_observer import ThermalObserver
from .model_site import build_site_model
from .model_ventilation import VentilationReference
from .planning_state import PlanningState, ensure_state
from .runtime import RevisionConflict

ARCHIVE_VERSION = 1
ARCHIVE_SCOPE = "virtual_heating_configuration"
_ARCHIVE_FIELDS = {"schema_version", "scope", "comfort", "controller", "site_model", "learning", "planning"}
_SAFETY_ENVIRONMENT = {"supply_limit_c", "surface_limit_c", "critical_age_s", "frost_min_c"}
_PORTABLE_PUMP_ENERGY = {"power_w", "power_source", "power_uncertainty_w"}


def _revisions(sim, revision):
    return {
        "configuration": revision,
        "controller": sim._local_control.revision if sim._local_control else 0,
        "model": sim._model_lab.revision if sim._model_lab else 0,
        "planning": sim._planning.revision if sim._planning else 0,
    }


def _values(obj, fields):
    return {name: getattr(obj, name) for name in sorted(fields)}


def _controller_settings(control):
    if control is None:
        return None
    return {
        "pump": _values(control.requested_pump, EDITABLE_PUMP_FIELDS),
        "valves": {group: _values(profile, EDITABLE_VALVE_FIELDS) for group, profile in control.valve_profiles.items()},
        "environment": dict(control.settings),
    }


def _planning_settings(sim):
    state = sim._planning or PlanningState(sim._configuration.timezone)
    assistance = state.assistance
    air = asdict(assistance.air.settings)
    air.pop("time_zone")
    pump = assistance.energy_settings.get("pump") or {}
    estimate = {key: value for key, value in pump.items() if key in _PORTABLE_PUMP_ENERGY}
    energy = {"pump": estimate} if "power_w" in estimate else {}
    return state.settings | {"assistance": {
        "air": air, "anticipation": asdict(assistance.anticipation), "energy": energy,
    }}


def export_configuration(sim, revision):
    """Export operator settings without runtime state, sensor observations or accreditation."""
    configuration = sim._configuration
    portable = replace(configuration, overrides=tuple(entry.request() for entry in configuration.overrides)).to_dict()
    model = sim._model_lab
    return {
        "revisions": _revisions(sim, revision),
        "archive": deepcopy({
            "schema_version": ARCHIVE_VERSION, "scope": ARCHIVE_SCOPE, "comfort": portable,
            "controller": _controller_settings(sim._local_control),
            "site_model": model.site if model is not None else None,
            "learning": model.learning.settings if model is not None and model.learning is not None else None,
            "planning": _planning_settings(sim),
        }),
    }


def _object(value, required, message):
    if not isinstance(value, dict) or set(value) != required:
        raise ValueError(message)
    return value


def _retain_current_overrides(candidate, current, now):
    active = {entry.id: entry for entry in current.overrides if entry.starts_at <= now < entry.ends_at}
    retained = {}
    skipped = []
    for entry in candidate.overrides:
        if entry.id in active:
            retained[entry.id] = active[entry.id]
        elif entry.starts_at <= now < entry.ends_at:
            skipped.append(entry.id)
        else:
            retained[entry.id] = entry
    retained.update(active)
    incoming = replace(candidate, overrides=tuple(retained.values()))
    incoming.validate()
    return incoming, sorted(skipped), sorted(active)


def _controller_patch(section, sim, groups):
    if section is None:
        return {}
    values = _object(section, {"pump", "valves", "environment"}, "invalid portable controller settings")
    _object(values["pump"], EDITABLE_PUMP_FIELDS, "invalid or nonportable pump fields")
    env = _object(values["environment"], set(ENVIRONMENT), "invalid controller environment")
    LocalControl.validate_environment(env)
    if not isinstance(values["valves"], dict) or values["valves"].keys() != groups:
        raise ValueError("portable valve profiles must match the imported valve groups")
    for profile in values["valves"].values():
        _object(profile, EDITABLE_VALVE_FIELDS, "invalid or nonportable valve fields")
    control = sim._local_control
    if control is None:
        raise ValueError("commission the destination's virtual controller before importing a controller profile")
    current = _controller_settings(control)
    if values != current and (
        control.sequence.operating_state not in {"OFF", "OBSERVE"} or control.sequence.active
        or not control.sequence.confirmed_off
    ):
        raise ValueError("switch the virtual controller off and wait for confirmed standstill before importing its profile")
    replace(control.requested_pump, **values["pump"])
    for group, profile in values["valves"].items():
        replace(control.valve_profiles.get(group, ValveProfile()), **profile)
    return values if values != current else {}


def _changed(old, new, fields):
    return {field: {"before": old.get(field), "after": new.get(field)} for field in sorted(fields)
            if old.get(field) != new.get(field)}


def _safety_delta(sim, comfort, controller_patch):
    result = {}
    if controller_patch:
        current = _controller_settings(sim._local_control)
        for group, fields in (("environment", _SAFETY_ENVIRONMENT), ("pump", EDITABLE_PUMP_FIELDS)):
            diff = _changed(current[group], controller_patch[group], fields)
            if diff:
                result[group] = diff
        defaults = _values(ValveProfile(), EDITABLE_VALVE_FIELDS)
        valve_changes = {group: diff for group, values in controller_patch["valves"].items()
                         if (diff := _changed(current["valves"].get(group, defaults), values, EDITABLE_VALVE_FIELDS))}
        if valve_changes:
            result["valves"] = valve_changes
    bounds = {"temperature_min_c", "temperature_max_c"}
    room_changes = {room.id: diff for room in comfort.rooms if room.id in sim._rooms
                    and (diff := _changed(_values(sim._rooms[room.id], bounds), _values(room, bounds), bounds))}
    if room_changes:
        result["rooms"] = room_changes
    return result


def _audit_values(changes, field):
    return {key: value[field] if set(value) == {"before", "after"} else _audit_values(value, field)
            for key, value in changes.items()}


def _configure_model(sim, profile, settings, installation):
    model = sim._model_lab
    if model is None and (profile is not None or settings is not None):
        sim.model_action("enable", {}, 0)
        model = sim._model_lab
    if model is None:
        return
    if profile is not None and profile != model.site:
        sim.model_action("site", {"profile": profile}, model.revision)
    if settings is None:
        return
    if model.learning is None:
        model.enable_learning(sim, installation)
        model.revision += 1
    learning = model.learning
    if settings == learning.settings:
        return
    learning.change_generation(sim, learning.base, settings=settings, reason="configuration_settings_import")
    learning.synchronize(sim, model)
    model.observer = ThermalObserver(model.model, source="virtual_plant", origin="synthetic")
    model.ventilation = VentilationReference()
    model.last_sample = -60
    model.observe(sim)
    model.revision += 1


def _site_for_sim(site, sim, rooms):
    if site is not None and not isinstance(site, dict):
        raise ValueError("invalid site model settings")
    if site is not None or sim._model_lab is None:
        return site
    current = sim._model_lab.site
    if not current:
        return current
    return current | {
        "rooms": {room: row for room, row in current.get("rooms", {}).items() if room in rooms},
        "links": [edge for edge in current.get("links", ()) if {edge["room_a"], edge["room_b"]} <= rooms],
    }


def import_configuration(sim, archive, *, installation, allow_safety_changes=False):
    """Apply validated settings on a detached runtime candidate."""
    if type(allow_safety_changes) is not bool:
        raise ValueError("invalid safety change confirmation")
    bundle = deepcopy(_object(archive, _ARCHIVE_FIELDS, "invalid virtual heating configuration archive"))
    if (type(bundle["schema_version"]) is not int or bundle["schema_version"] != ARCHIVE_VERSION
        or bundle["scope"] != ARCHIVE_SCOPE):
        raise ValueError("unsupported virtual heating configuration archive")
    try:
        archived = Configuration.from_dict(bundle["comfort"])
        # Never carry a stored revision or resolved temperature in the imported override.
        archived = replace(archived, overrides=tuple(entry.request() for entry in archived.overrides))
        comfort, skipped, preserved = _retain_current_overrides(archived, sim._configuration, sim._now)
        groups = {circuit.valve_group for circuit in comfort.circuits}
        controller_patch = _controller_patch(bundle["controller"], sim, groups)
        site = _site_for_sim(bundle["site_model"], sim, {room.id for room in comfort.rooms})
        candidate_model = build_site_model(comfort.to_dict(), site)
        settings = bundle["learning"]
        if settings is not None:
            settings = settings_for(candidate_model, settings)
        planning = _object(bundle["planning"], {"enabled", "horizon_h", "budget_s", "assistance"},
                           "invalid portable planning settings")
        energy = planning["assistance"].get("energy", {})
        if (not isinstance(energy, dict) or set(energy) - {"pump"}
            or not isinstance(energy.get("pump", {}), dict)
            or set(energy.get("pump", {})) - _PORTABLE_PUMP_ENERGY):
            raise ValueError("meter and comparison evidence belongs to the local observation journal")
        changes = _safety_delta(sim, comfort, controller_patch)
        if changes and not allow_safety_changes:
            raise ValueError("safety settings differ and need separate confirmation")
        if sim._model_lab and sim._model_lab.trial.current:
            raise ValueError("finish the active virtual model trial before importing configuration")

        sim.configure(comfort.to_dict())
        control = sim._local_control
        if controller_patch:
            sim.control_action("configure", {"settings": controller_patch}, installation=control.installation)
            if control.sequence.config_version != str(control.revision):
                raise ValueError("wait for the configured minimum stop time before importing the controller profile")
        _configure_model(sim, site, settings, installation)
        state = ensure_state(sim)
        local_energy = state.assistance.energy_settings
        if state.assistance.time_zone != comfort.timezone:
            state.assistance = PlanningAssistance(comfort.timezone)
            state.assistance.energy_settings = local_energy
        if "energy_kwh" in (local_energy.get("pump") or {}):
            planning["assistance"]["energy"] = {}
        state.configure(sim, planning)
        state.assistance.observe(sim, refresh_air=True)
        state.record(sim._now, "configuration_import", _audit_values(changes, "before"),
                     _audit_values(changes, "after"))
        return {"skipped_active_overrides": skipped, "retained_local_overrides": preserved,
                "safety_changes": changes}
    except (AttributeError, KeyError, TypeError, OverflowError) as error:
        raise ValueError("invalid portable configuration fields") from error


async def configuration_request(runtime, action, payload):
    """Authenticated route target. Use the same transaction and interlocks as normal edits."""
    if action == "config_export":
        if payload != {}:
            raise ValueError("configuration export expects an empty payload")
        sim, revision = runtime._simulation, runtime.revision
        return await runtime.hass.async_add_executor_job(export_configuration, sim, revision)
    if (action != "config_import" or not isinstance(payload, dict) or
        set(payload) - {"archive", "expected_revisions", "allow_safety_changes"} or
        not {"archive", "expected_revisions"} <= set(payload)):
        raise ValueError("invalid configuration import request")
    expected = _object(payload["expected_revisions"], {"configuration", "controller", "model", "planning"},
                       "configuration import requires all expected revisions")
    if any(type(value) is not int or value < 0 for value in expected.values()):
        raise ValueError("invalid expected configuration revisions")
    result = {}

    async def commit():
        await runtime._persist_trip_if_needed()
        async with runtime._lock:
            if expected != _revisions(runtime._simulation, runtime.revision):
                raise RevisionConflict("configuration_revision_conflict")

            def mutate(sim):
                result.update(import_configuration(
                    sim, payload["archive"], installation=runtime._checkpoint.entry_id,
                    allow_safety_changes=payload.get("allow_safety_changes", False),
                ))

            candidate = await runtime._async_candidate(mutate)
            await runtime._async_commit(candidate, runtime.automatic, reset_programs={})
            result.update(await runtime.hass.async_add_executor_job(export_configuration, candidate, runtime.revision))

    await runtime._async_submit(commit())
    return result
