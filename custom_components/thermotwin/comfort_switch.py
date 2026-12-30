"""Home Assistant binary controls for passive zone programs only."""

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .comfort import running
from .comfort_live import switch_uid
from .const import DOMAIN


def register_programs(hass, entry, async_add_entities):
    programs = entry.runtime_data.comfort
    entities = {}

    @callback
    def sync():
        wanted = {
            (zone, p["id"]): f"ThermoTwin {programs.names[zone]} · {p['name']}"
            for zone, data in programs.state["config"]["zones"].items() for p in data["presets"]
        }
        registry = er.async_get(hass)
        for key in entities.keys() - wanted.keys():
            entity = entities.pop(key)
            entity_id = registry.async_get_entity_id("switch", DOMAIN, entity.unique_id)
            if entity_id and registry.async_get(entity_id).config_entry_id == entry.entry_id:
                registry.async_remove(entity_id)
        new = []
        for key, name in wanted.items():
            if key not in entities:
                entities[key] = ProgramSwitch(programs, *key, name)
                new.append(entities[key])
            elif entities[key].hass is not None:
                entities[key].update_program(name)
        if new:
            async_add_entities(new)

    programs.listeners.add(sync)
    entry.async_on_unload(lambda: programs.listeners.discard(sync))
    if programs.state is not None:
        sync()


class ProgramSwitch(SwitchEntity):
    """The program is the sole source of truth. No relay or service forwarding."""

    _attr_should_poll = False
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, programs, zone, preset, name):
        self.programs, self.zone, self.preset = programs, zone, preset
        self._attr_unique_id = switch_uid(programs.observer.entry_id, zone, preset)
        self._attr_name = name

    @callback
    def update_program(self, name):
        self._attr_name = name
        self.async_write_ha_state()

    @property
    def is_on(self):
        active = running(self.programs.state, self.zone, self.programs.now())
        return active is not None and active["preset"] == self.preset

    async def async_turn_on(self, **kwargs):
        await self.programs.async_request("start", dict(zone=self.zone, preset=self.preset), signal=True)

    async def async_turn_off(self, **kwargs):
        await self.programs.async_request("stop", dict(zone=self.zone, preset=self.preset), signal=True)
