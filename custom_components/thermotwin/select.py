"""Week program controls for the two synthetic rooms."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError

from .entity import SimulationEntity

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import SimulationConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimulationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add separate program selectors for the two simulated rooms."""
    from homeassistant.core import callback

    runtime = entry.runtime_data
    async_add_entities([VirtualPumpMode(runtime, entry.entry_id, "pump_mode")])
    known = {"main", "neighbor"}
    async_add_entities([VirtualProgram(runtime, entry.entry_id, "program", "main"),
                        VirtualProgram(runtime, entry.entry_id, "neighbor_program", "neighbor")])

    @callback
    def add_rooms():
        new = sorted(runtime.rows["rooms"].keys() - known)
        if new:
            known.update(new)
            async_add_entities([VirtualProgram(runtime, entry.entry_id, "room_program_" + room, room) for room in new])

    add_rooms()
    entry.async_on_unload(runtime.async_add_listener(add_rooms))


class VirtualProgram(SimulationEntity, SelectEntity):
    """Select the synthetic weekly program or a constant setback."""

    def __init__(self, runtime, entry_id, key, room):
        super().__init__(runtime, entry_id, key)
        self._room = room
        if room not in ("main", "neighbor"):
            self._attr_translation_key = "room_program"

    @property
    def translation_placeholders(self):
        return {"room": self.coordinator.rows["rooms"].get(self._room, {}).get("name", self._room)}

    def _choices(self) -> dict[str, str]:
        choices = {program: program for program in self.coordinator.program_ids}
        if self._room == "neighbor" and {"comfort", "comfort_neighbor"} <= choices.keys():
            # Existing M0 automations use "comfort" for the neighbor's staggered schedule.
            # Expose the main schedule as a separate choice even if a user owns that label.
            label = "comfort (main)"
            while label in choices:
                label += "*"
            choices[label] = "comfort"
            choices["comfort"] = "comfort_neighbor"
            del choices["comfort_neighbor"]
        return choices

    @property
    def options(self) -> list[str]:
        return list(self._choices())

    @property
    def available(self) -> bool:
        return super().available and self._room in self.coordinator.rows["rooms"]

    @property
    def current_option(self) -> str | None:
        program = self.coordinator.rows["rooms"].get(self._room, {}).get("program_id")
        return next((label for label, item in self._choices().items() if item == program), None)

    async def async_select_option(self, option: str) -> None:
        if option not in (choices := self._choices()):
            raise HomeAssistantError("Unknown heating simulation program")
        await self.coordinator.async_set_program(choices[option], room=self._room)

class VirtualPumpMode(SimulationEntity, SelectEntity):
    """Select the configured virtual pump interface after commissioning."""

    _attr_options = ["INTERNAL_PWM", "EXTERNAL_DUTY"]

    @property
    def available(self):
        return super().available and self.coordinator.data["local_control"]["started"]

    @property
    def current_option(self):
        local = self.coordinator.data["local_control"]
        profile = local.get("pending_profile") or local.get("profile") or {}
        return profile.get("mode")

    async def async_select_option(self, option):
        from homeassistant.exceptions import Unauthorized
        if self._context and self._context.user_id:
            user = await self.hass.auth.async_get_user(self._context.user_id)
            if not user or not user.is_admin:
                raise Unauthorized
        local = self.coordinator.data["local_control"]
        if option not in self.options or not self.available:
            raise HomeAssistantError("Unknown mode or uncommissioned virtual pump")
        await self.coordinator.async_controller("configure", {"settings": {"pump": {"mode": option}}},
                                                local["revision"], local["instance_id"])
