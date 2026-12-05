"""Read-only command and pump states for the virtual heating system."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import BinarySensorEntity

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
    """Expose only the simulated actuator states."""
    async_add_entities(
        SimulationBinarySensor(entry.runtime_data, entry.entry_id, key)
        for key in ("pump_on", "valve_command", "neighbor_valve_command")
    )


class SimulationBinarySensor(SimulationEntity, BinarySensorEntity):
    """Display a boolean from the latest virtual snapshot."""

    @property
    def available(self) -> bool:
        if self._attr_translation_key == "pump_on":
            return super().available
        room = "main" if self._attr_translation_key == "valve_command" else "neighbor"
        return super().available and room in self.coordinator.rows["rooms"]

    @property
    def is_on(self) -> bool:
        return self.coordinator.data[self._attr_translation_key]
