"""Home Assistant integration for observation, simulation and a separately commissioned pilot."""

from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from .const import DOMAIN, MODE, MODE_OBSERVE, MODE_PILOT

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .observe_live import LiveObserver
    from .runtime import SimulationRuntime

    SimulationConfigEntry = ConfigEntry[SimulationRuntime | LiveObserver]

PLATFORMS = ("sensor", "binary_sensor", "switch", "select", "button")
OBSERVE_PLATFORMS = ("sensor", "switch")


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    from .panel import register

    register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SimulationConfigEntry) -> bool:
    """Open the entry in its configured operating mode."""
    from homeassistant.const import EVENT_HOMEASSISTANT_CLOSE, EVENT_HOMEASSISTANT_STOP
    from homeassistant.core import callback
    from homeassistant.helpers.start import async_at_started

    from .observe_live import LiveObserver
    from .project_data import ProjectData
    from .runtime import SimulationCheckpoint, SimulationRuntime

    # Claim the single installation before opening its project journals.
    panel = hass.data[DOMAIN]
    if panel.entry_id is not None:
        from homeassistant.exceptions import ConfigEntryError
        raise ConfigEntryError("ThermoTwin already has a loaded installation")
    panel.entry_id = entry.entry_id
    entry.async_on_unload(lambda: panel.detach(hass))
    project = ProjectData(Path(hass.config.path(".storage")), entry.entry_id)
    observe_only = entry.data.get(MODE) in (MODE_OBSERVE, MODE_PILOT)
    lease = await hass.async_add_executor_job(
        partial(project.acquire, active=True, observe_only=observe_only)
    )
    entry.async_on_unload(lease.close)
    # HA shutdown does not unload config entries. Keep the lease through the
    # stop listeners and final storage writes, then release it on final close.
    @callback
    def close_project(_event):
        lease.close()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_CLOSE, close_project))
    observer = LiveObserver(hass, entry.entry_id, project=project, observe_only=observe_only)
    if observe_only:
        entry.runtime_data = observer
        await panel.async_register(hass)
        try:
            await hass.config_entries.async_forward_entry_setups(entry, OBSERVE_PLATFORMS)
            await observer.async_start()
            if entry.data.get(MODE) == MODE_PILOT:
                from . import pilot_live
                await pilot_live.setup(observer, entry)
            else:
                @callback
                def start_physics(_hass):
                    observer.installation.physics.schedule()

                entry.async_on_unload(async_at_started(hass, start_physics))
        except BaseException:
            await hass.config_entries.async_unload_platforms(entry, OBSERVE_PLATFORMS)
            raise
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, observer.async_stop))
        _remove_simulation_entities(hass, entry.entry_id)
        return True
    # All simulated valve groups share one pump. Reserve the complete manifold,
    # including future topology edits, before restoring even the first virtual tick.
    from .actuator_registry import ActuatorConflict, ActuatorRegistry

    try:
        actuators = await hass.async_add_executor_job(
            ActuatorRegistry(project.storage).claim, ("pump", "valve:*")
        )
    except ActuatorConflict as error:
        from homeassistant.exceptions import ConfigEntryError
        raise ConfigEntryError(str(error)) from error
    entry.async_on_unload(actuators.close)

    @callback
    def close_actuators(_event):
        actuators.close()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_CLOSE, close_actuators))
    runtime = entry.runtime_data = await SimulationRuntime.async_restore(
        hass, SimulationCheckpoint(hass, entry.entry_id, project=project),
        prepare_storage=observer.async_prepare_storage, instance_key=actuators.instance_key,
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


def _remove_simulation_entities(hass: HomeAssistant, entry_id: str) -> None:
    """Remove only registry records owned by this entry's virtual device."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    simulation_identifier = (DOMAIN, entry_id)
    for device in dr.async_entries_for_config_entry(devices, entry_id):
        if simulation_identifier not in device.identifiers:
            continue
        entities = er.async_entries_for_device(registry, device.id, include_disabled_entities=True)
        for entity in entities:
            if (
                entity.config_entry_id == entry_id
                and entity.platform == DOMAIN
                and entity.unique_id.startswith(f"{entry_id}_")
            ):
                registry.async_remove(entity.entity_id)
        remaining_identifiers = device.identifiers - {simulation_identifier}
        if remaining_identifiers or device.connections:
            devices.async_update_device(device.id, new_identifiers=remaining_identifiers)
        elif not er.async_entries_for_device(registry, device.id, include_disabled_entities=True):
            devices.async_remove_device(device.id)


async def async_unload_entry(hass: HomeAssistant, entry: SimulationConfigEntry) -> bool:
    """Cancel ticking and save the exact current state before reload."""
    from .observe_live import LiveObserver

    runtime = entry.runtime_data
    if isinstance(runtime, LiveObserver):
        if runtime.pilot and not await runtime.pilot.retire():
            return False
        runtime.async_pause_shadow_diagnostics()
        try:
            unloaded = await hass.config_entries.async_unload_platforms(entry, OBSERVE_PLATFORMS)
        except BaseException:
            runtime.async_resume_shadow_diagnostics()
            raise
        if not unloaded:
            runtime.async_resume_shadow_diagnostics()
            return False
        await runtime.async_stop()
        return True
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
        from .room_calibration import storage
        await storage(hass, entry.entry_id).async_remove()
