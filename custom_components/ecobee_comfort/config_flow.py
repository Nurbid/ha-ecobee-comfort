"""Config flow for Ecobee Comfort Modes."""

from typing import Any, TypeGuard

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .const import (
    CLIMATE_DOMAIN,
    CONF_CLIMATE_ENTITY_ID,
    DOMAIN,
    ECOBEE_DOMAIN,
)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CLIMATE_ENTITY_ID): EntitySelector(
            EntitySelectorConfig(
                filter={
                    "domain": CLIMATE_DOMAIN,
                    "integration": ECOBEE_DOMAIN,
                }
            ),
        ),
    }
)


def ecobee_climate_entity_ids(hass: HomeAssistant) -> list[str]:
    """Return entity ids for climate entities from the official Ecobee integration."""
    registry = er.async_get(hass)
    return [
        entry.entity_id
        for entry in registry.entities.values()
        if entry.domain == CLIMATE_DOMAIN and entry.platform == ECOBEE_DOMAIN
    ]


class EcobeeComfortConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Pick one official Ecobee climate entity."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the thermostat picker."""
        if not ecobee_climate_entity_ids(self.hass):
            return self.async_abort(reason="no_ecobee_climate")

        errors: dict[str, str] = {}
        if user_input is not None:
            entity_id = user_input[CONF_CLIMATE_ENTITY_ID]
            registry_entry = er.async_get(self.hass).async_get(entity_id)
            if not _is_ecobee_climate(registry_entry):
                errors["base"] = "not_ecobee"
            else:
                await self.async_set_unique_id(registry_entry.unique_id or entity_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=_entry_title(self.hass, entity_id),
                    data={CONF_CLIMATE_ENTITY_ID: entity_id},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=USER_SCHEMA,
            errors=errors,
        )


def _is_ecobee_climate(
    registry_entry: er.RegistryEntry | None,
) -> TypeGuard[er.RegistryEntry]:
    return (
        registry_entry is not None
        and registry_entry.domain == CLIMATE_DOMAIN
        and registry_entry.platform == ECOBEE_DOMAIN
    )


@callback
def _entry_title(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    if state is not None and state.name:
        return f"{state.name} Comfort"
    return entity_id
