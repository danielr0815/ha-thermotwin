"""Home Assistant actions for resident schedules and the simulated installation."""

from uuid import uuid4

import probatio as vol
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN
from .observe_live import LiveObserver
from .planning_api import training_job


def register(hass):
    async def execute(call):
        from .panel import _allowed
        entry_id = call.data["installation_id"]
        entry = hass.config_entries.async_get_entry(entry_id)
        if hass.data[DOMAIN].entry_id != entry_id or not entry or entry.state is not ConfigEntryState.LOADED:
            raise HomeAssistantError("Unknown heating installation")
        runtime = entry.runtime_data
        if isinstance(runtime, LiveObserver):
            raise HomeAssistantError("Only observation is available")
        user_id = call.context.user_id
        if user_id:
            user = await hass.auth.async_get_user(user_id)
            entities = er.async_entries_for_config_entry(er.async_get(hass), entry_id)
            if user is None or not _allowed(user, POLICY_CONTROL, entities):
                raise Unauthorized
        try:
            if call.service in ("create_override", "cancel_override"):
                config = runtime.configuration()
                items = config["overrides"]
                if call.service == "create_override":
                    value = call.data["override"]
                    if not isinstance(value, dict) or any(row["id"] == value.get("id") for row in items):
                        raise ValueError("override_id_conflict")
                    if not {"room_ids", "starts_at", "ends_at", "priority", "reason", "targets"} <= value.keys():
                        raise ValueError("incomplete_override")
                    targets = value["targets"]
                    if not isinstance(targets, dict) or set(targets) != set(value["room_ids"]) or not all(
                        isinstance(target, dict) and (target.get("nominal_c") is not None) != (target.get("nominal_delta_k") is not None)
                        and target.get("minimum_offset_k") is not None and target.get("maximum_offset_k") is not None
                        for target in targets.values()
                    ):
                        raise ValueError("per_room_target_and_both_offsets_required")
                    items.append(value)
                else:
                    config["overrides"] = [row for row in items if row["id"] != call.data["override_id"]]
                    if len(config["overrides"]) == len(items):
                        raise ValueError("unknown_override")
                await runtime.async_configure(config, call.data["revision"], admin=False)
            elif call.service == "set_manual_supply":
                await runtime.async_model("supply", {"setpoint_c": call.data["setpoint_c"]}, call.data["revision"])
            elif call.service == "set_operating_mode":
                payload = {key: call.data[key] for key in ("mode", "duration_s") if key in call.data}
                await runtime.async_controller("mode", payload, call.data["revision"], entry_id)
            else:
                training_job(runtime, call.data["mode"], call.data.get("request_id") or uuid4().hex)
        except (ValueError, KeyError, TypeError) as exc:
            raise HomeAssistantError(str(exc)) from exc

    for name, fields in {
        "create_override": {vol.Required("override"): dict, vol.Required("revision"): int},
        "cancel_override": {vol.Required("override_id"): str, vol.Required("revision"): int},
        "set_manual_supply": {vol.Required("setpoint_c"): vol.Any(int, float), vol.Required("revision"): int},
        "set_operating_mode": {vol.Required("mode"): vol.In(["OFF", "OBSERVE", "READY", "CONTROL", "FALLBACK", "MANUAL"]),
                               vol.Optional("duration_s"): int, vol.Required("revision"): int},
        "request_training": {vol.Optional("mode", default="incremental"): vol.In(["full", "incremental"]),
                             vol.Optional("request_id"): str},
    }.items():
        schema = vol.Schema({vol.Required("installation_id"): str, **fields})
        if name in ("create_override", "cancel_override"):
            hass.services.async_register(DOMAIN, name, execute, schema)
        else:
            async_register_admin_service(hass, DOMAIN, name, execute, schema)
