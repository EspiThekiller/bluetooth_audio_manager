import logging
import subprocess
import re

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, SIGNAL_STRENGTH_DECIBELS_MILLIWATT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    mac_address = entry.data.get("mac_address")
    name = entry.data.get("name", "Bluetooth Device")

    async_add_entities(
        [
            BluetoothBatterySensor(mac_address, name, entry.entry_id),
            BluetoothRSSISensor(mac_address, name, entry.entry_id),
        ]
    )


class BluetoothBatterySensor(SensorEntity):
    """Representation of a Bluetooth Battery Sensor."""

    def __init__(self, mac_address: str, name: str, entry_id: str) -> None:
        """Initialize the sensor."""
        self._mac_address = mac_address
        self._attr_name = f"{name} Battery"
        self._attr_unique_id = f"{mac_address}_battery"
        self._attr_device_class = SensorDeviceClass.BATTERY
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_native_unit_of_measurement = PERCENTAGE
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=name,
            manufacturer="Bluetooth Device",
        )
        self._attr_native_value = None

    def update(self) -> None:
        """Fetch new state data for the sensor."""
        try:
            result = subprocess.run(
                ["bluetoothctl", "info", self._mac_address],
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            # Format: Battery Percentage: 0x64 (100)
            battery_match = re.search(r"Battery Percentage:.*?\(([\d]+)\)", result.stdout)
            if battery_match:
                self._attr_native_value = int(battery_match.group(1))
            else:
                self._attr_native_value = None
        except Exception as e:
            _LOGGER.error(f"Error checking bluetooth battery for {self._mac_address}: {e}")
            self._attr_native_value = None


class BluetoothRSSISensor(SensorEntity):
    """Representation of a Bluetooth RSSI Sensor."""

    def __init__(self, mac_address: str, name: str, entry_id: str) -> None:
        """Initialize the sensor."""
        self._mac_address = mac_address
        self._attr_name = f"{name} Signal Strength"
        self._attr_unique_id = f"{mac_address}_rssi"
        self._attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=name,
            manufacturer="Bluetooth Device",
        )
        self._attr_native_value = None

    def update(self) -> None:
        """Fetch new state data for the sensor."""
        try:
            result = subprocess.run(
                ["bluetoothctl", "info", self._mac_address],
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            # Format: RSSI: -50
            rssi_match = re.search(r"RSSI:\s*([-\d]+)", result.stdout)
            if rssi_match:
                self._attr_native_value = int(rssi_match.group(1))
            else:
                self._attr_native_value = None
        except Exception as e:
            _LOGGER.error(f"Error checking bluetooth RSSI for {self._mac_address}: {e}")
            self._attr_native_value = None
