"""Set up the synthetic system through Home Assistant."""

from typing import Any
from uuid import uuid4

import probatio as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DEMO_ID, DOMAIN, PRODUCT_NAME
from .runtime import RevisionConflict


class SimulationConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create one synthetic heating system."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return HeatingOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the user to confirm installation of the simulation."""
        await self.async_set_unique_id(DEMO_ID)
        self._abort_if_unique_id_configured()
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title=PRODUCT_NAME, data={})


class HeatingOptionsFlow(OptionsFlow):
    """Add rooms and circuits to the same draft store used by the panel."""

    async def async_step_init(self, user_input=None):
        return self.async_show_menu(step_id="init", menu_options=["room", "circuit"])

    def _choices(self, items):
        return SelectSelector(
            SelectSelectorConfig(
                options=[{"value": item["id"], "label": item["name"]} for item in items],
                mode=SelectSelectorMode.DROPDOWN,
            )
        )

    async def async_step_room(self, user_input=None):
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
