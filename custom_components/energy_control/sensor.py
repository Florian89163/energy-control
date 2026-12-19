"""Sensor: Soll-Ladestrom (normal oder reduziert, auch bei ausgeschalteter Regelung sichtbar)."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    add([TargetCurrentSensor(entry.runtime_data)])


class TargetCurrentSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    # Gerät nötig, damit die Entity-IDs mit energy_control_ beginnen
    _attr_device_info = DeviceInfo(identifiers={("energy_control", "main")}, name="Energy-control")
    _attr_translation_key = "target_current"
    _attr_unique_id = "energy_control_target_current"
    _attr_device_class = SensorDeviceClass.CURRENT
    _attr_native_unit_of_measurement = UnitOfElectricCurrent.AMPERE

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data
