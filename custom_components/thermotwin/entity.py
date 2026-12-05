"""Common identity and update handling for the simulation entities."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, PRODUCT_NAME
from .runtime import SimulationRuntime


class SimulationEntity(CoordinatorEntity[SimulationRuntime]):
    """Entity on the single virtual device created by a config entry."""

    _attr_has_entity_name = True

    def __init__(
        self, runtime: SimulationRuntime, entry_id: str, key: str
    ) -> None:
        super().__init__(runtime)
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=PRODUCT_NAME,
            configuration_url="homeassistant://thermotwin",
        )
