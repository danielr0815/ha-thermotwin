"""Home Assistant bridge for a synthetic heating cycle."""

from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .runtime import SimulationRuntime

    SimulationConfigEntry = ConfigEntry[SimulationRuntime]

PLATFORMS = ("sensor", "binary_sensor", "switch", "select", "button")


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    from .panel import register

    register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SimulationConfigEntry) -> bool:
    """Restore the simulation and load its virtual entities."""
    from homeassistant.const import EVENT_HOMEASSISTANT_CLOSE, EVENT_HOMEASSISTANT_STOP
    from homeassistant.core import callback
    from homeassistant.helpers.start import async_at_started

    from .observe_live import LiveObserver
    from .project_data import ProjectData
    from .runtime import SimulationCheckpoint, SimulationRuntime

    # All demo entities share one virtual pump. Claim its writer before the first await.
    panel = hass.data[DOMAIN]
    if panel.entry_id is not None:
        from homeassistant.exceptions import ConfigEntryError
        raise ConfigEntryError("The simulated pump already has a controller")
    panel.entry_id = entry.entry_id
    entry.async_on_unload(lambda: panel.detach(hass))
    project = ProjectData(Path(hass.config.path(".storage")), entry.entry_id)
    lease = await hass.async_add_executor_job(partial(project.acquire, active=True))
    entry.async_on_unload(lease.close)
    # HA shutdown does not unload config entries. Keep the lease through the
    # stop listeners and final storage writes, then release it on final close.
    @callback
    def close_project(_event):
        lease.close()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_CLOSE, close_project))
    observer = LiveObserver(hass, entry.entry_id, project=project)
    runtime = entry.runtime_data = await SimulationRuntime.async_restore(
        hass, SimulationCheckpoint(hass, entry.entry_id, project=project),
        prepare_storage=observer.async_prepare_storage,
    )
    entry.async_on_unload(runtime.async_stop_timer)
    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, runtime.async_on_stop)
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    runtime.observer = observer
    await runtime.observer.async_start()
    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, runtime.observer.async_stop)
    )
    await panel.async_register(hass)
    entry.async_on_unload(async_at_started(hass, runtime.async_on_started))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SimulationConfigEntry) -> bool:
    """Cancel ticking and save the exact current state before reload."""
    runtime = entry.runtime_data
    runtime.async_stop_timer()
    if not await runtime.async_quiesce(retire=True):
        runtime.async_start_timer()
        return False
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        runtime.async_start_timer()
        return False
    # A control may have been used while the entity platforms were unloading.
    runtime.async_stop_timer()
    await runtime.observer.async_stop()
    await runtime.async_drain()
    runtime.async_stop_timer()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: SimulationConfigEntry) -> None:
    """Release controller state while keeping project history available for export."""
    from .project_data import ProjectData
    from .runtime import SimulationCheckpoint

    project = ProjectData(Path(hass.config.path(".storage")), entry.entry_id)
    with await hass.async_add_executor_job(partial(project.acquire, active=True)):
        await SimulationCheckpoint(hass, entry.entry_id, project=project).async_remove()
