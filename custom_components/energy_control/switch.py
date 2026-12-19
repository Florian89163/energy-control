"""Schalter: Regelung ein/aus (startet aus)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    add([EnabledSwitch(entry.runtime_data)])


class EnabledSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True
    # Gerät nötig, damit die Entity-IDs mit energy_control_ beginnen
    _attr_device_info = DeviceInfo(identifiers={("energy_control", "main")}, name="Energy-control")
    _attr_translation_key = "enabled"
    _attr_unique_id = "energy_control_enabled"

    @property
    def is_on(self) -> bool:
        return self.coordinator.enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_enabled(False)
