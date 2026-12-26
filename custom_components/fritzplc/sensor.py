from homeassistant.components.sensor import SensorEntity
from . import DeviceEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PowerlineSensor(entry, "firmware")])


class PowerlineSensor(DeviceEntity, SensorEntity):
    _attr_translation_key = "firmware"
    _attr_icon = "mdi:chip"

    @property
    def native_value(self):
        return self.coordinator.data
