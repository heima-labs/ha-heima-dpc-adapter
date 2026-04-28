from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import (
    ALL_PHENOMENA,
    CONF_PC_SENSOR_ENTITY,
    CONF_PHENOMENA_SUBSET,
    CONF_UPDATE_INTERVAL_MIN,
    DEFAULT_UPDATE_INTERVAL_MIN,
    DOMAIN,
)
from .coordinator import PCCoordinator

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = PCCoordinator(
        hass,
        pc_sensor_entity=entry.data[CONF_PC_SENSOR_ENTITY],
        phenomena_subset=entry.data.get(CONF_PHENOMENA_SUBSET, ALL_PHENOMENA),
        update_interval_min=entry.data.get(
            CONF_UPDATE_INTERVAL_MIN, DEFAULT_UPDATE_INTERVAL_MIN
        ),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unloaded
