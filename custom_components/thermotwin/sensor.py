"""Read-only measurements and decisions from the virtual heating system."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature, UnitOfTime
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .entity import SimulationEntity
from .runtime import SimulationRuntime

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import SimulationConfigEntry

TEMPERATURES = (
    "room_temperature",
    "floor_temperature",
    "neighbor_temperature",
    "neighbor_floor_temperature",
    "target_min",
    "target_nominal",
    "target_max",
    "neighbor_target_nominal",
)
REASONS = (
    "window_setback",
    "window_reference",
    "warming_up_valve",
    "heating",
    "afterheat",
    "waiting_for_period",
    "target_reached",
    "upper_limit",
    "temperature_unavailable",
)
WINDOW_MODES = ("closed", "opening", "short", "long", "recovery", "unknown")
FRACTIONS = (
    "valve_opening",
    "effective_flow",
    "neighbor_valve_opening",
    "neighbor_effective_flow",
)
SENSORS = (
    *(
        SensorEntityDescription(
            key=key,
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            suggested_display_precision=2,
        )
        for key in TEMPERATURES
    ),
    *(
        SensorEntityDescription(
            key=key,
            native_unit_of_measurement=PERCENTAGE,
            suggested_display_precision=1,
        )
        for key in FRACTIONS
    ),
    *(
        SensorEntityDescription(key=key, device_class=SensorDeviceClass.TIMESTAMP)
        for key in (
            "time",
            "target_deadline",
            "pulse_started_at",
            "pulse_finished_at",
            "window_opened_at",
        )
    ),
    *(
        SensorEntityDescription(
            key=key,
            device_class=SensorDeviceClass.DURATION,
            native_unit_of_measurement=UnitOfTime.SECONDS,
        )
        for key in ("pulse_requested_seconds", "pulse_elapsed_seconds")
    ),
    *(
        SensorEntityDescription(key=key, device_class=SensorDeviceClass.ENUM, options=list(REASONS))
        for key in ("reason", "neighbor_reason")
    ),
    SensorEntityDescription(
        key="window_mode", device_class=SensorDeviceClass.ENUM, options=list(WINDOW_MODES)
    ),
    SensorEntityDescription(
        key="pulse_end_reason",
        # M3 records the specific safety, lease or hydraulics reason supplied by the sequencer.
    ),
    SensorEntityDescription(key="pulse_id"),
    SensorEntityDescription(
        key="afterheat", native_unit_of_measurement="K/h", suggested_display_precision=2
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimulationConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose the current snapshot as Home Assistant measurements."""
    async_add_entities(
        SimulationSensor(entry.runtime_data, entry.entry_id, description)
        for description in SENSORS
    )
    runtime = entry.runtime_data
    registry = er.async_get(hass)
    known: dict[tuple[str, str], str] = {}
    revision = -1

    @callback
    def sync_configured_entities() -> None:
        nonlocal revision
        if revision == runtime.revision:
            return
        revision = runtime.revision
        names = {
            (kind, key): row["name"] for kind, rows in runtime.rows.items()
            for key, row in rows.items()
        }
        added = []
        for kind, key in known.keys() - names.keys():
            uid = f"{entry.entry_id}_{kind}_{key}"
            if entity_id := registry.async_get_entity_id("sensor", entry.domain, uid):
                registry.async_remove(entity_id)
        for (kind, key), name in names.items():
            if (kind, key) not in known:
                added.append(ConfiguredSensor(runtime, entry.entry_id, kind, key))
            elif known[kind, key] != name:
                uid = f"{entry.entry_id}_{kind}_{key}"
                if entity_id := registry.async_get_entity_id("sensor", entry.domain, uid):
                    registry.async_update_entity(entity_id, original_name=name)
        known.clear()
        known.update(names)
        if added:
            async_add_entities(added)

    sync_configured_entities()
    entry.async_on_unload(runtime.async_add_listener(sync_configured_entities))


class ConfiguredSensor(SimulationEntity, SensorEntity):
    """Effective room setpoint or simulated circuit opening under its stable ID."""

    def __init__(self, runtime, entry_id: str, kind: str, key: str) -> None:
        super().__init__(runtime, entry_id, f"{kind}_{key}")
        self._kind, self._key = kind, key
        self._attr_translation_key = None
        self._attr_suggested_display_precision = 2 if kind == "rooms" else 1
        self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS if kind == "rooms" else PERCENTAGE
        self._attr_device_class = SensorDeviceClass.TEMPERATURE if kind == "rooms" else None

    @property
    def name(self):
        return self.coordinator.rows[self._kind].get(self._key, {}).get("name", self._key)

    @property
    def available(self):
        return super().available and self._key in self.coordinator.rows[self._kind]

    @property
    def native_value(self):
        row = self.coordinator.rows[self._kind].get(self._key)
        if row is None:
            return None
        return row["target_nominal"] if self._kind == "rooms" else row["valve_opening"] * 100

    @property
    def extra_state_attributes(self):
        return self.coordinator.rows[self._kind].get(self._key)


class SimulationSensor(SimulationEntity, SensorEntity):
    """Convert native simulator values to their Home Assistant representation."""

    def __init__(
        self, runtime: SimulationRuntime, entry_id: str, description: SensorEntityDescription
    ) -> None:
        super().__init__(runtime, entry_id, description.key)
        self.entity_description = description

    @property
    def available(self) -> bool:
        key = self.entity_description.key
        if key.startswith("neighbor_"):
            return super().available and "neighbor" in self.coordinator.rows["rooms"]
        if key in {*TEMPERATURES, *FRACTIONS, "reason", "afterheat", "window_mode", "window_opened_at", "target_deadline"}:
            return super().available and "main" in self.coordinator.rows["rooms"]
        return super().available

    @property
    def native_value(self) -> datetime | str | float | int | None:
        description = self.entity_description
        value = self.coordinator.data[description.key]
        if value is None:
            return None
        if description.device_class == SensorDeviceClass.TIMESTAMP:
            return datetime.fromisoformat(value)
        if description.native_unit_of_measurement == PERCENTAGE:
            return value * 100
        return value
