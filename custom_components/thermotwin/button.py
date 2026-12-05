"""Deterministic manual controls for the virtual heating cycle."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.button import ButtonEntity

from .const import MINUTE
from .entity import SimulationEntity
from .runtime import SimulationRuntime

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import SimulationConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimulationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register manual forward and reset controls."""
    runtime = entry.runtime_data
    async_add_entities(
        (
            AdvanceSimulation(runtime, entry.entry_id, "advance_second", 1),
            AdvanceSimulation(runtime, entry.entry_id, "advance_minute", MINUTE),
            ResetSimulation(runtime, entry.entry_id, "reset"),
        )
    )


class AdvanceSimulation(SimulationEntity, ButtonEntity):
    """Advance the virtual clock by one exact increment."""

    def __init__(self, runtime: SimulationRuntime, entry_id: str, key: str, seconds: int) -> None:
        super().__init__(runtime, entry_id, key)
        self._seconds = seconds

    async def async_press(self) -> None:
        await self.coordinator.async_advance(self._seconds)


class ResetSimulation(SimulationEntity, ButtonEntity):
    """Return to the same paused, synthetic Monday morning every time."""

    async def async_press(self) -> None:
        await self.coordinator.async_reset()
