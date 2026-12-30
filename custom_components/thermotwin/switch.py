"""Virtual simulation controls and timed, zone-scoped SHADOW programs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.switch import SwitchEntity

from .comfort_switch import register_programs
from .entity import SimulationEntity
from .observe_live import LiveObserver

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import SimulationConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimulationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register only local program signals in an OBSERVE installation."""
    if isinstance(entry.runtime_data, LiveObserver):
        register_programs(hass, entry, async_add_entities)
        return
    async_add_entities(
        (
            VirtualWindow(entry.runtime_data, entry.entry_id, "window_open"),
            AutomaticSimulation(entry.runtime_data, entry.entry_id, "automatic"),
        )
    )


class VirtualWindow(SimulationEntity, SwitchEntity):
    """Set the synthetic window input for the simulated main room."""

    @property
    def available(self) -> bool:
        return super().available and "main" in self.coordinator.rows["rooms"]

    @property
    def is_on(self) -> bool:
        return self.coordinator.data["window_open"]

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_window(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_window(False)


class AutomaticSimulation(SimulationEntity, SwitchEntity):
    """Run or pause the accelerated simulation clock."""

    @property
    def is_on(self) -> bool:
        return self.coordinator.automatic

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_automatic(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_automatic(False)
