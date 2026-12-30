"""Set up the synthetic system through Home Assistant."""

from contextlib import nullcontext
from typing import Any
from uuid import uuid4

import probatio as vol
from homeassistant.config_entries import ConfigEntryState, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DEMO_ID, DOMAIN, MODE, MODE_OBSERVE, MODE_PILOT, MODE_SIMULATION, PRODUCT_NAME
from .runtime import RevisionConflict


class SimulationConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create one synthetic heating system."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return HeatingOptionsFlow()

    async def async_step_reconfigure(self, user_input=None) -> ConfigFlowResult:
        """Switch the existing entry to passive observation with its journals intact."""
        entry = self._get_reconfigure_entry()
        if entry.data.get(MODE) == MODE_OBSERVE and entry.state is ConfigEntryState.LOADED:
            from .pilot_site import load
            try:
                _, key, _ = await load(entry.runtime_data)
            except ValueError:
                return self.async_abort(reason="already_observing")
            self._pilot_key = key
            return await self.async_step_pilot()
        if user_input is None:
            return self.async_show_form(step_id="reconfigure")
        if entry.disabled_by or not entry.state.recoverable:
            return self.async_abort(reason="observe_unavailable")
        manager = self.hass.config_entries
        # HA navigates away if the current sidebar route disappears, even
        # briefly. Unloading still releases the entry and its writer as usual.
        panel = self.hass.data.get(DOMAIN)
        with panel.retain_route(self.hass) if panel is not None else nullcontext():
            if entry.data.get(MODE) != MODE_OBSERVE:
                if not await manager.async_unload(entry.entry_id):
                    return self.async_abort(reason="observe_unavailable")
                data = {**entry.data, MODE: MODE_OBSERVE}
                data.pop("pilot_key", None)
                manager.async_update_entry(entry, data=data)
            if not await manager.async_reload(entry.entry_id):
                return self.async_abort(reason="observe_unavailable")
        return self.async_abort(reason="reconfigure_successful", translation_domain="homeassistant")

    async def async_step_pilot(self, user_input=None):
        """Only available for an existing installation with a verified local file."""
        if user_input is None:
            return self.async_show_form(step_id="pilot", data_schema=vol.Schema({
                vol.Required("confirm", default=False): bool,
            }))
        entry = self._get_reconfigure_entry()
        if (user_input.get("confirm") is not True or entry.data.get(MODE) != MODE_OBSERVE
                or entry.state is not ConfigEntryState.LOADED):
            return self.async_abort(reason="observe_unavailable")
        from .pilot_site import load
        try:
            _, key, _ = await load(entry.runtime_data)
        except ValueError:
            return self.async_abort(reason="observe_unavailable")
        manager = self.hass.config_entries
        if key != self._pilot_key or not await manager.async_unload(entry.entry_id):
            return self.async_abort(reason="observe_unavailable")
        manager.async_update_entry(entry, data={**entry.data, MODE: MODE_PILOT, "pilot_key": key})
        if not await manager.async_reload(entry.entry_id):
            return self.async_abort(reason="observe_unavailable")
        return self.async_abort(reason="reconfigure_successful", translation_domain="homeassistant")

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Select passive observation or explicitly enable the demonstration."""
        await self.async_set_unique_id(DEMO_ID)
        self._abort_if_unique_id_configured()
        if user_input is None:
            schema = vol.Schema({
                vol.Required(MODE, default=MODE_OBSERVE): SelectSelector(
                    SelectSelectorConfig(
                        options=[MODE_OBSERVE, MODE_SIMULATION],
                        translation_key="operating_mode",
                        mode=SelectSelectorMode.LIST,
                    )
                ),
            })
            return self.async_show_form(step_id="user", data_schema=schema)
        if user_input[MODE] not in (MODE_OBSERVE, MODE_SIMULATION):
            return self.async_abort(reason="observe_unavailable")
        return self.async_create_entry(title=PRODUCT_NAME, data={MODE: user_input[MODE]})


class HeatingOptionsFlow(OptionsFlow):
    """Add rooms and circuits to the same draft store used by the panel."""

    def _simulation_loaded(self):
        return (
            self.config_entry.state is ConfigEntryState.LOADED
            and self.config_entry.data.get(MODE) not in (MODE_OBSERVE, MODE_PILOT)
        )

    async def async_step_init(self, user_input=None):
        if not self._simulation_loaded():
            return self.async_abort(reason="observe_in_panel")
        return self.async_show_menu(step_id="init", menu_options=["room", "circuit"])

    def _choices(self, items):
        return SelectSelector(
            SelectSelectorConfig(
                options=[{"value": item["id"], "label": item["name"]} for item in items],
                mode=SelectSelectorMode.DROPDOWN,
            )
        )

    async def async_step_room(self, user_input=None):
        if not self._simulation_loaded():
            return self.async_abort(reason="observe_in_panel")
        runtime = self.config_entry.runtime_data
        draft = runtime.configuration()
        error = {}
        if user_input is not None:
            room_id = uuid4().hex
            draft["rooms"].append(
                {
                    "id": room_id,
                    "name": user_input["name"].strip(),
                    "program_id": user_input["program_id"],
                }
            )
            if circuit := user_input.get("circuit_name", "").strip():
                draft["circuits"].append(
                    {
                        "id": uuid4().hex,
                        "name": circuit,
                        "room_id": room_id,
                        "valve_group": uuid4().hex,
                    }
                )
            error = await self._save(draft)
            if not error:
                return self.async_create_entry(title="", data=self.config_entry.options.copy())
        self._revision = runtime.revision
        return self.async_show_form(
            step_id="room",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required("name"): str,
                        vol.Required("program_id"): self._choices(draft["programs"]),
                        vol.Optional("circuit_name"): str,
                    }
                ),
                user_input,
            ),
            errors=error,
        )

    async def async_step_circuit(self, user_input=None):
        if not self._simulation_loaded():
            return self.async_abort(reason="observe_in_panel")
        runtime = self.config_entry.runtime_data
        draft = runtime.configuration()
        if not draft["rooms"]:
            return self.async_abort(reason="no_rooms")
        groups = {c["valve_group"]: c["name"] for c in draft["circuits"]}
        error = {}
        if user_input is not None:
            draft["circuits"].append(
                {
                    "id": uuid4().hex,
                    "name": user_input["name"].strip(),
                    "room_id": user_input["room_id"],
                    "valve_group": user_input.get("valve_group") or uuid4().hex,
                }
            )
            error = await self._save(draft)
            if not error:
                return self.async_create_entry(title="", data=self.config_entry.options.copy())
        self._revision = runtime.revision
        return self.async_show_form(
            step_id="circuit",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required("name"): str,
                        vol.Required("room_id"): self._choices(draft["rooms"]),
                        vol.Optional("valve_group"): self._choices(
                            [{"id": key, "name": name} for key, name in groups.items()]
                        ),
                    }
                ),
                user_input,
            ),
            errors=error,
        )

    async def _save(self, draft):
        try:
            await self.config_entry.runtime_data.async_configure(draft, self._revision, admin=True)
        except RevisionConflict:
            return {"base": "conflict"}
        except ValueError:
            return {"base": "invalid_input"}
        except HomeAssistantError:
            return {"base": "save_failed"}
        return {}
