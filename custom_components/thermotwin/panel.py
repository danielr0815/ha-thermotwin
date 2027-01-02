"""Serve the local weekly editor and its authenticated Home Assistant commands."""

import asyncio
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import probatio as vol
from homeassistant import loader
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_when_setup

from .const import DOMAIN, PRODUCT_NAME
from .observe_live import LiveObserver
from .runtime import RevisionConflict

PANEL_PATH = "thermotwin"
ASSET_ROOT = "/thermotwin_ui"
PANEL_ASSET = "heating-panel.js"
FORECAST_ASSET = "room-forecast-card.js"
ASSETS = (PANEL_ASSET, FORECAST_ASSET, "planning-configuration.js", "installation-dialog.js")


class HeatingPanel:
    """Keep the shared frontend route across config entry reloads."""

    def __init__(self) -> None:
        self.entry_id: str | None = None
        self._versioned_asset_root: str | None = None
        self._panel_registered = False
        self._route_holds = 0
        self._lock = asyncio.Lock()

    async def async_register(self, hass: HomeAssistant, _domain: str = "frontend") -> None:
        async with self._lock:
            if self.entry_id is None or "frontend" not in hass.config.components:
                return
            if self._versioned_asset_root is None:
                integration = await loader.async_get_integration(hass, DOMAIN)
                version = integration.version
                if version is None:
                    raise HomeAssistantError("ThermoTwin's manifest must specify a version")
                versioned_root = f"{ASSET_ROOT}/{version}"
                frontend_path = Path(__file__).parent / "frontend"
                await hass.http.async_register_static_paths(
                    [
                        StaticPathConfig(f"{root}/{name}", str(frontend_path / name), False)
                        for root in (versioned_root, ASSET_ROOT)
                        for name in ASSETS
                    ]
                )
                frontend.add_extra_js_url(hass, f"{versioned_root}/{FORECAST_ASSET}")
                self._versioned_asset_root = versioned_root
            if self.entry_id is not None and not self._panel_registered:
                await panel_custom.async_register_panel(
                    hass,
                    webcomponent_name="thermotwin-panel",
                    frontend_url_path=PANEL_PATH,
                    sidebar_title=PRODUCT_NAME,
                    sidebar_icon="mdi:heating-coil",
                    module_url=f"{self._versioned_asset_root}/{PANEL_ASSET}",
                    require_admin=False,
                    config_panel_domain=DOMAIN,
                )
                self._panel_registered = True

    @contextmanager
    def retain_route(self, hass: HomeAssistant):
        """Keep HA on this page during reconfiguration, never retain a runtime."""
        self._route_holds += 1
        try:
            yield
        finally:
            self._route_holds -= 1
            if self.entry_id is None:
                self.detach(hass)

    def detach(self, hass: HomeAssistant) -> None:
        self.entry_id = None
        if self._panel_registered and not self._route_holds:
            frontend.async_remove_panel(hass, PANEL_PATH)
            self._panel_registered = False


def register(hass: HomeAssistant) -> None:
    panel = hass.data[DOMAIN] = HeatingPanel()
    async_when_setup(hass, "frontend", panel.async_register)
    from .planning_actions import register as register_actions
    from .planning_api import register_views
    async_when_setup(hass, "http", register_views)
    register_actions(hass)
    schemas = {
        "pilot": {
            vol.Required("action"): vol.In(["status", "template", "arm_test", "arm_heat", "stop", "resume_automatic"]),
            vol.Optional("zone"): str, vol.Optional("confirmed"): bool, vol.Optional("duration_s"): int,
        },
        "installation": {
            vol.Required("action"): vol.In(["get", "suggest", "enroll", "start", "pause", "resume", "discard", "apply", "revert", "stop_learning", "relearn_air", "air_limit", "relearn_physics", "calibration", "rehearse"]),
            vol.Optional("revision"): int, vol.Optional("payload", default={}): dict,
        },
        "comfort": {vol.Required("action"): vol.In(["get", "save", "start", "stop", "override"]),
                    vol.Optional("revision"): int, vol.Optional("payload", default={}): dict},
        "operations": {vol.Required("action"): vol.In(["status", "diagnostics", "retention"]),
                       vol.Optional("payload", default={}): dict},
        "config_export": {vol.Optional("payload", default={}): dict},
        "config_import": {vol.Required("payload"): dict},
        "planning": {vol.Required("action"): vol.In(["status", "preview", "apply", "settings", "observations"]),
                     vol.Optional("revision"): int, vol.Optional("settings_revision"): int, vol.Optional("payload", default={}): dict},
        "model": {vol.Required("action"): str, vol.Optional("revision", default=0): int,
                  vol.Optional("payload", default={}): dict},
        "observe": {},
        "room_forecast": {
            vol.Optional("profile"): vol.Any(dict, None), vol.Optional("preview"): dict,
            vol.Optional("expected_profile"): vol.Any(dict, None), vol.Optional("confirm_program_loss"): bool,
        },
        "observe_bind": {vol.Required("binding"): dict},
        "observe_meter": {vol.Required("reading"): dict},
        "controller": {
            vol.Required("api_version"): vol.In([1]),
            vol.Required("revision"): int,
            vol.Required("action"): str,
            vol.Required("payload"): dict,
        },
        "get": {vol.Optional("revision"): int, vol.Optional("runtime_id"): str},
        "save": {vol.Required("revision"): int, vol.Required("config"): dict},
        "preview": {vol.Required("at"): str},
        "week": {vol.Required("at"): str, vol.Required("room_id"): str},
        "advance": {vol.Required("seconds"): vol.In((1, 60, 900, 3600))},
        "automatic": {vol.Required("enabled"): bool},
    }
    for action, fields in schemas.items():
        handler = websocket_api.async_response(handle_message)
        handler = websocket_api.websocket_command(
            {vol.Required("type"): f"{DOMAIN}/{action}", **fields}
        )(handler)
        websocket_api.async_register_command(hass, handler)


def _allowed(user, key: str, entities: list) -> bool:
    if user.is_admin or user.permissions.access_all_entities(key):
        return True
    return bool(entities) and all(user.permissions.check_entity(e.entity_id, key) for e in entities)


async def handle_message(hass, connection, msg: dict) -> None:
    entry_id = hass.data[DOMAIN].entry_id
    entry = hass.config_entries.async_get_entry(entry_id) if entry_id else None
    action = msg["type"].split("/", 1)[1]
    # HA keeps the entry and its writer after a refused unload. Allow passive reads and
    # repair of the simulated feedback until the user can restart the local instance.
    repair = (
        entry is not None
        and entry.state is ConfigEntryState.FAILED_UNLOAD
        and connection.user.is_admin
        and (
            action == "get"
            or action == "pilot" and msg.get("action") in {"status", "stop"}
            or action == "controller"
            and msg.get("action") in {"transport", "external_change", "instruments"}
        )
    )
    if entry is None or entry.state is not ConfigEntryState.LOADED and not repair:
        connection.send_error(msg["id"], "not_loaded", "ThermoTwin is unavailable")
        return
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    user = connection.user
    runtime = entry.runtime_data
    try:
        if action == "pilot":
            if not user.is_admin:
                raise Unauthorized
            if not isinstance(runtime, LiveObserver):
                raise ValueError("No real output in simulation")
            from . import pilot_live
            result = await pilot_live.request(runtime, msg)
            connection.send_result(msg["id"], result)
            return
        if isinstance(runtime, LiveObserver) and runtime.pilot_mode and (
            action == "observe_bind" or action == "room_forecast" and "profile" in msg
            or action == "installation" and msg["action"] not in {"get", "suggest", "pause", "rehearse"}
        ):
            raise ValueError("Disarm and switch to OBSERVE to change the installation")
        if action in {"comfort", "installation"}:
            if not user.is_admin:
                raise Unauthorized
            if not isinstance(runtime, LiveObserver):
                raise ValueError("Programs require OBSERVE mode")
            handler = runtime.comfort if action == "comfort" else runtime.installation
            result = await handler.async_request(msg["action"], msg.get("payload", {}), msg.get("revision"))
            if not user.is_admin:
                raise Unauthorized
            connection.send_result(msg["id"], result)
            return
        if isinstance(runtime, LiveObserver):
            if action == "get":
                connection.send_result(msg["id"], {"mode": "pilot" if runtime.pilot_mode else "observe", "can_admin": user.is_admin})
                return
            if action not in {"observe", "observe_bind", "observe_meter", "room_forecast"}:
                connection.send_error(msg["id"], "observe_only", "Only observation is available")
                return
        if action == "room_forecast":
            if not user.is_admin:
                raise Unauthorized
            if not isinstance(runtime, LiveObserver):
                connection.send_error(msg["id"], "observe_only", "Room forecasts require OBSERVE mode")
                return
            if ("profile" in msg) != ("expected_profile" in msg) or (
                "confirm_program_loss" in msg and "profile" not in msg
            ):
                raise ValueError("Profile edits require the originally loaded profile")
            if "preview" in msg:
                if "profile" in msg or runtime.pilot_mode:
                    raise ValueError("Isolated previews require passive OBSERVE")
                result = await runtime.async_room_forecast(preview=msg["preview"])
            else:
                result = await runtime.async_room_forecast(
                    change="profile" in msg, profile=msg.get("profile"), expected_profile=msg.get("expected_profile"),
                    confirm_program_loss=msg.get("confirm_program_loss", False),
                )
            if not user.is_admin:
                raise Unauthorized
            connection.send_result(msg["id"], result)
            return
        if not _allowed(user, POLICY_READ, entities):
            raise Unauthorized
        can_control = _allowed(user, POLICY_CONTROL, entities)
        if action == "operations":
            if not user.is_admin:
                raise Unauthorized
            result = await runtime.async_project_data(msg["action"], msg["payload"])
            if not user.is_admin:
                raise Unauthorized
            connection.send_result(msg["id"], result)
            return
        if action in ("config_export", "config_import"):
            if not user.is_admin or action == "config_import" and not can_control:
                raise Unauthorized
            from .planning_configuration import configuration_request
            result = await configuration_request(runtime, action, msg["payload"])
            if not user.is_admin or not _allowed(user, POLICY_READ, entities):
                raise Unauthorized
            connection.send_result(msg["id"], result)
            return
        if action == "planning":
            if not user.is_admin:
                raise Unauthorized
            service = runtime.planning
            op, payload = msg["action"], msg["payload"]
            if op == "status" and not payload:
                result = await service.status()
            elif op == "preview" and not payload:
                result = await service.preview()
            elif op == "apply" and payload.keys() == {"plan_id"} and can_control:
                result = await service.apply(payload["plan_id"])
            elif op == "settings" and can_control:
                result = await service.change(op, payload, msg.get("revision"), settings_revision=msg.get("settings_revision"))
            elif op == "observations" and can_control and payload.keys() == {"events"}:
                result = await service.change(op, payload["events"], msg.get("revision"))
            else:
                raise ValueError("Invalid planning request")
            if not user.is_admin or not _allowed(user, POLICY_READ, entities):
                raise Unauthorized
            connection.send_result(msg["id"], result)
            return
        if action == "model":
            if not can_control or (msg["action"] != "cancel" and not user.is_admin):
                raise Unauthorized
            result = await runtime.async_model(msg["action"], msg["payload"], msg["revision"])
            can_control = _allowed(user, POLICY_CONTROL, entities)
            if not _allowed(user, POLICY_READ, entities) or not can_control or (
                msg["action"] != "cancel" and not user.is_admin
            ):
                raise Unauthorized
            connection.send_result(msg["id"], result | {"can_control": can_control, "can_admin": user.is_admin})
            return
        if action in {"observe", "observe_bind", "observe_meter"}:
            if not user.is_admin:
                raise Unauthorized
            observer = runtime if isinstance(runtime, LiveObserver) else runtime.observer
            if action == "observe_bind":
                await observer.async_bind(msg["binding"])
            elif action == "observe_meter":
                await observer.async_record_meter(msg["reading"])
            connection.send_result(msg["id"], await observer.async_report())
            return
        if action in {"preview", "week"}:
            instant = datetime.fromisoformat(msg["at"])
            if instant.utcoffset() is None:
                raise ValueError("An explicit time zone offset is required")
            if action == "week":
                result = await runtime.async_preview_week(msg["room_id"], instant)
            else:
                result = {
                    "time": instant.isoformat(),
                    "rooms": await runtime.async_preview(instant),
                }
            connection.send_result(msg["id"], result)
            return
        if action != "get" and not can_control:
            raise Unauthorized
        if action == "controller":
            if not user.is_admin:
                raise Unauthorized
            if type(msg["api_version"]) is not int:
                raise ValueError("Invalid protocol version")
            await runtime.async_controller(
                msg["action"], msg["payload"], msg["revision"], entry.entry_id
            )
        elif action == "save":
            await runtime.async_configure(msg["config"], msg["revision"], admin=user.is_admin)
        elif action == "advance":
            await runtime.async_advance(msg["seconds"])
        elif action == "automatic":
            await runtime.async_set_automatic(msg["enabled"])
        result = {
            "snapshot": runtime.data,
            "revision": runtime.revision,
            "automatic": runtime.automatic,
            "can_control": can_control,
            "can_admin": user.is_admin,
        }
        if action != "get" or msg.get("revision") != runtime.revision or (
            "runtime_id" in msg and msg["runtime_id"] != result["snapshot"]["publication"]["runtime_id"]
        ):
            result["config"] = runtime.configuration()
        connection.send_result(msg["id"], result)
    except Unauthorized:
        connection.send_error(msg["id"], "unauthorized", "Insufficient permissions")
    except RevisionConflict as error:
        connection.send_error(msg["id"], "conflict", str(error))
    except (ValueError, KeyError, TypeError, OverflowError) as error:
        connection.send_error(msg["id"], "invalid_input", str(error))
    except HomeAssistantError as error:
        connection.send_error(msg["id"], "save_failed", str(error))
