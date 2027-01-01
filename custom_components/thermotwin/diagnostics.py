"""Home Assistant's downloadable diagnostics for the simulated installation."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .observe_live import LiveObserver

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from . import SimulationConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: SimulationConfigEntry) -> dict:
    runtime = entry.runtime_data
    if isinstance(runtime, LiveObserver):
        return {"mode": "pilot" if runtime.pilot_mode else "observe", "bindings": len(runtime.bindings)}
    return await runtime.async_project_data("diagnostics", {})
