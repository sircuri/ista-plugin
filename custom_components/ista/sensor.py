"""Sensor platform for Ista integration."""
from datetime import timedelta
import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import IstaApiClient
from .const import (
    CONF_PASSWORD,
    CONF_USERNAME,
    DOMAIN,
    SENSOR_TYPE_ROOM,
    SENSOR_TYPE_TOTAL,
    UPDATE_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Ista sensor based on a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    # Create sensors
    sensors = []

    # Add total consumption sensor
    sensors.append(IstaTotalSensor(coordinator))

    # Add room sensors
    if coordinator.data and "rooms" in coordinator.data:
        for room in coordinator.data["rooms"]:
            sensors.append(IstaRoomSensor(coordinator, room))

    async_add_entities(sensors, True)


class IstaTotalSensor(CoordinatorEntity, SensorEntity):
    """Representation of an Ista total consumption sensor."""

    def __init__(self, coordinator: DataUpdateCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_name = "Ista Total Consumption"
        self._attr_unique_id = f"{DOMAIN}_total_consumption"
        self._attr_native_unit_of_measurement = "units"
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._attr_icon = "mdi:heat-wave"

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        if self.coordinator.data:
            return self.coordinator.data.get("total_consumption")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        if self.coordinator.data:
            return {
                "unit": self.coordinator.data.get("unit", "units"),
                "room_count": len(self.coordinator.data.get("rooms", [])),
            }
        return {}


class IstaRoomSensor(CoordinatorEntity, SensorEntity):
    """Representation of an Ista room consumption sensor."""

    def __init__(self, coordinator: DataUpdateCoordinator, room: dict) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._room_name = room["name"]
        self._room_meter = room.get("meter_number", "N/A")
        self._attr_name = f"Ista {self._room_name}"
        self._attr_unique_id = f"{DOMAIN}_{self._room_name}_{self._room_meter}"
        self._attr_native_unit_of_measurement = "units"
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._attr_icon = "mdi:radiator"

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        if self.coordinator.data and "rooms" in self.coordinator.data:
            for room in self.coordinator.data["rooms"]:
                if (
                    room["name"] == self._room_name
                    and room.get("meter_number") == self._room_meter
                ):
                    return room.get("consumption")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        if self.coordinator.data and "rooms" in self.coordinator.data:
            for room in self.coordinator.data["rooms"]:
                if (
                    room["name"] == self._room_name
                    and room.get("meter_number") == self._room_meter
                ):
                    return {
                        "meter_number": room.get("meter_number", "N/A"),
                        "unit": self.coordinator.data.get("unit", "units"),
                    }
        return {}
