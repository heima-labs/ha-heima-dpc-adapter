from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN, LEVEL_MAP

_LOGGER = logging.getLogger(__name__)


@dataclass
class PCData:
    alert_level: int | None = None          # 0-3, None = unavailable
    alert_phenomena: list[str] = field(default_factory=list)  # phenomena at max level
    last_updated: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source_entity: str = ""


class PCCoordinator(DataUpdateCoordinator[PCData]):
    def __init__(
        self,
        hass: HomeAssistant,
        pc_sensor_entity: str,
        phenomena_subset: list[str],
        update_interval_min: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=update_interval_min),
        )
        self._sensor_entity = pc_sensor_entity
        self._phenomena_subset = phenomena_subset

    async def _async_update_data(self) -> PCData:
        data = PCData(source_entity=self._sensor_entity)

        state = self.hass.states.get(self._sensor_entity)
        if state is None or state.state in ("unavailable", "unknown"):
            _LOGGER.debug("PC sensor %s unavailable", self._sensor_entity)
            data.last_updated = datetime.now(timezone.utc)
            return data

        level, phenomena = aggregate_alert_level(
            state.attributes, self._phenomena_subset
        )
        data.alert_level = level
        data.alert_phenomena = phenomena
        data.last_updated = datetime.now(timezone.utc)
        return data


def aggregate_alert_level(
    attributes: dict,
    phenomena_subset: list[str],
) -> tuple[int | None, list[str]]:
    """
    Return (max_level, phenomena_at_max_level).
    Returns (None, []) if all values are unavailable or subset is empty.
    """
    levels: dict[str, int] = {}

    for phenomenon in phenomena_subset:
        raw = attributes.get(phenomenon)
        if raw is None or raw == "Non Disponibile":
            continue
        level = LEVEL_MAP.get(raw)
        if level is None:
            _LOGGER.warning("Unknown alert value '%s' for phenomenon '%s'", raw, phenomenon)
            continue
        levels[phenomenon] = level

    if not levels:
        return None, []

    max_level = max(levels.values())
    # phenomena listed only when there is an actual alert (level > 0)
    active = sorted(p for p, l in levels.items() if l == max_level) if max_level > 0 else []
    return max_level, active
