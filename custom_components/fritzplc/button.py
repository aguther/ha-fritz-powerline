from homeassistant.components.button import ButtonEntity
from . import DeviceEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PowerlineButton(entry, "restart")])


class PowerlineButton(DeviceEntity, ButtonEntity):
    _attr_translation_key = "restart"
    _attr_device_class = "restart"

    async def async_press(self):
        await self.coordinator.reset()
