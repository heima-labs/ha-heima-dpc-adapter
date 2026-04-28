from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ADAPTER_ID, CONTRACT_VERSION, CONF_PHENOMENA_SUBSET, DOMAIN
from .coordinator import PCCoordinator, PCData


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PCCoordinator = hass.data[DOMAIN][entry.entry_id]
    phenomena = entry.data.get(CONF_PHENOMENA_SUBSET, [])
    async_add_entities([
        HeimaAlertLevelSensor(coordinator, phenomena),
        HeimaAlertPhenomenaSensor(coordinator, phenomena),
    ])


class _PCBaseSensor(CoordinatorEntity[PCCoordinator], SensorEntity):
    _attr_has_entity_name = False
    _attr_should_poll = False

    def __init__(self, coordinator: PCCoordinator, phenomena: list[str]) -> None:
        super().__init__(coordinator)
        self._phenomena = phenomena

    def _base_attributes(self) -> dict:
        data: PCData | None = self.coordinator.data
        return {
            "heima_contract_version": CONTRACT_VERSION,
            "adapter_id": ADAPTER_ID,
            "source_entity": data.source_entity if data else "unknown",
            "phenomena_subset": self._phenomena,
            "last_updated": data.last_updated.isoformat() if data else None,
        }


class HeimaAlertLevelSensor(_PCBaseSensor):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:alert"

    def __init__(self, coordinator: PCCoordinator, phenomena: list[str]) -> None:
        super().__init__(coordinator, phenomena)
        self._attr_unique_id = f"{DOMAIN}_alert_level"
        self._attr_name = "Heima Ext Weather Alert Level"
        self.entity_id = "sensor.heima_ext_weather_alert_level"

    @property
    def native_value(self) -> int | None:
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.alert_level

    @property
    def available(self) -> bool:
        return (
            self.coordinator.last_update_success
            and self.coordinator.data is not None
            and self.coordinator.data.alert_level is not None
        )

    @property
    def extra_state_attributes(self) -> dict:
        return self._base_attributes()


class HeimaAlertPhenomenaSensor(_PCBaseSensor):
    _attr_icon = "mdi:weather-lightning-rainy"

    def __init__(self, coordinator: PCCoordinator, phenomena: list[str]) -> None:
        super().__init__(coordinator, phenomena)
        self._attr_unique_id = f"{DOMAIN}_alert_phenomena"
        self._attr_name = "Heima Ext Weather Alert Phenomena"
        self.entity_id = "sensor.heima_ext_weather_alert_phenomena"

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data is None:
            return None
        data = self.coordinator.data
        if data.alert_level is None:
            return None
        return ",".join(data.alert_phenomena)  # "" when level=0

    @property
    def available(self) -> bool:
        return (
            self.coordinator.last_update_success
            and self.coordinator.data is not None
            and self.coordinator.data.alert_level is not None
        )

    @property
    def extra_state_attributes(self) -> dict:
        return self._base_attributes()
