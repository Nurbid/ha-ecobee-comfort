"""Select entity that follows one Ecobee thermostat's comfort presets."""

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import ATTR_PRESET_MODE, ATTR_PRESET_MODES, DOMAIN
from .mapping import RESUME_OPTION, action_for_option, comfort_options, option_for_preset


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the comfort select for this config entry."""
    climate_entity_id = entry.data["climate_entity_id"]
    registry_entry = er.async_get(hass).async_get(climate_entity_id)
    unique_id = climate_entity_id
    via_device = None
    if registry_entry is not None:
        unique_id = registry_entry.unique_id or registry_entry.id
        via_device = _via_device(hass, registry_entry.device_id)

    async_add_entities(
        [
            ComfortSelect(
                climate_entity_id=climate_entity_id,
                unique_id=unique_id,
                name=_comfort_name(hass, climate_entity_id),
                via_device=via_device,
            )
        ]
    )


def _comfort_name(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    if state is not None and state.name:
        return f"{state.name} Comfort"
    registry_entry = er.async_get(hass).async_get(entity_id)
    if registry_entry is not None:
        original = registry_entry.name or registry_entry.original_name
        if original:
            return f"{original} Comfort"
    return f"{entity_id} Comfort"


def _via_device(hass: HomeAssistant, device_id: str | None) -> tuple[str, str] | None:
    if not device_id:
        return None
    device = dr.async_get(hass).async_get(device_id)
    if device is None or not device.identifiers:
        return None
    for identifier in device.identifiers:
        if identifier[0] == "ecobee":
            return identifier
    return next(iter(device.identifiers))


class ComfortSelect(SelectEntity):
    """One option per comfort preset, plus Resume."""

    _attr_should_poll = False
    _attr_icon = "mdi:thermostat"
    _attr_has_entity_name = False

    def __init__(
        self,
        *,
        climate_entity_id: str,
        unique_id: str,
        name: str,
        via_device: tuple[str, str] | None,
    ) -> None:
        """Create a select bound to one climate entity."""
        self._climate_entity_id = climate_entity_id
        self._attr_unique_id = unique_id
        self._attr_name = name
        self._attr_options = comfort_options([])
        self._attr_current_option = None
        self._attr_available = True
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, unique_id)},
            name=name,
            via_device=via_device,
        )

    async def async_added_to_hass(self) -> None:
        """Match the thermostat once, then follow its state."""
        await super().async_added_to_hass()
        self._apply(self.hass.states.get(self._climate_entity_id))
        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                [self._climate_entity_id],
                self._handle_climate_event,
            )
        )

    async def async_select_option(self, option: str) -> None:
        """Set a comfort preset, or resume the Ecobee schedule."""
        action = action_for_option(option)
        data: dict[str, Any] = {
            ATTR_ENTITY_ID: self._climate_entity_id,
            **action.data,
        }
        await self.hass.services.async_call(
            action.domain,
            action.service,
            data,
            blocking=True,
        )
        if option == RESUME_OPTION:
            self._apply(self.hass.states.get(self._climate_entity_id))
        else:
            self._attr_current_option = option
        self.async_write_ha_state()

    @callback
    def _handle_climate_event(self, event: Event) -> None:
        self._apply(event.data.get("new_state"))
        self.async_write_ha_state()

    def _apply(self, state: Any) -> None:
        if state is None or state.state in {STATE_UNAVAILABLE, STATE_UNKNOWN}:
            self._attr_available = False
            return
        self._attr_available = True
        preset_modes = state.attributes.get(ATTR_PRESET_MODES)
        if not isinstance(preset_modes, list):
            preset_modes = []
        self._attr_options = comfort_options(preset_modes)
        self._attr_current_option = option_for_preset(
            state.attributes.get(ATTR_PRESET_MODE),
            self._attr_options,
        )
