from homeassistant.components.binary_sensor import BinarySensorEntity
from . import DeviceEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PowerlineBinarySensor(entry, "management")])


class PowerlineBinarySensor(DeviceEntity, BinarySensorEntity):
    _attr_translation_key = "management"
    _attr_device_class = "connectivity"

    @property
    def is_on(self):
        return bool(self.coordinator.data)
