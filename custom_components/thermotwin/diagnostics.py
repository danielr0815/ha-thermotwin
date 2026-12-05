"""Home Assistant's downloadable diagnostics for the simulated installation."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from . import SimulationConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: SimulationConfigEntry) -> dict:
    return await entry.runtime_data.async_project_data("diagnostics", {})
