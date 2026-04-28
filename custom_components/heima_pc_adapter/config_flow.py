from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import selector

from .const import (
    ALL_PHENOMENA,
    CONF_PC_SENSOR_ENTITY,
    CONF_PHENOMENA_SUBSET,
    CONF_UPDATE_INTERVAL_MIN,
    DEFAULT_UPDATE_INTERVAL_MIN,
    DOMAIN,
    PHENOMENA_LABELS,
)


class HeimaPC_ConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title="Heima Protezione Civile Adapter",
                data={
                    CONF_PC_SENSOR_ENTITY: user_input[CONF_PC_SENSOR_ENTITY],
                    CONF_PHENOMENA_SUBSET: user_input[CONF_PHENOMENA_SUBSET],
                    CONF_UPDATE_INTERVAL_MIN: user_input[CONF_UPDATE_INTERVAL_MIN],
                },
            )

        phenomena_options = [
            selector.SelectOptionDict(value=p, label=PHENOMENA_LABELS[p])
            for p in ALL_PHENOMENA
        ]

        schema = vol.Schema(
            {
                vol.Required(CONF_PC_SENSOR_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        integration="protezione_civile",
                        domain="sensor",
                    )
                ),
                vol.Required(
                    CONF_PHENOMENA_SUBSET, default=ALL_PHENOMENA
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=phenomena_options,
                        multiple=True,
                        mode=selector.SelectSelectorMode.LIST,
                    )
                ),
                vol.Required(
                    CONF_UPDATE_INTERVAL_MIN, default=DEFAULT_UPDATE_INTERVAL_MIN
                ): vol.All(int, vol.Range(min=5, max=60)),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)
