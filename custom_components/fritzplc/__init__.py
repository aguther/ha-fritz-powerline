"""FRITZ!Powerline Local."""
import asyncio
from datetime import timedelta
import logging
import time

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed, CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from . import plc

DOMAIN = "fritzplc"
PLATFORMS = ["binary_sensor", "sensor", "button"]


class Coordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, logging.getLogger(__name__), name=DOMAIN,
                         config_entry=entry, update_interval=timedelta(seconds=30))
        self.args = (entry.data["interface"], entry.data["mac"])
        self.lock = asyncio.Lock()
        self.next_reset = 0

    async def _async_update_data(self):
        async with self.lock:
            try:
                return await self.hass.async_add_executor_job(plc.firmware, *self.args)
            except OSError as err:
                raise UpdateFailed(str(err)) from err

    async def reset(self):
        async with self.lock:
            if time.monotonic() < self.next_reset:
                raise HomeAssistantError("Neustartsperre aktiv (120 Sekunden).")
            self.next_reset = time.monotonic() + 120
            try:
                await self.hass.async_add_executor_job(plc.reboot, *self.args)
            except OSError as err:
                raise HomeAssistantError(str(err)) from err


class DeviceEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry, key):
        super().__init__(entry.runtime_data)
        mac = entry.data["mac"]
        self._attr_unique_id = f"{mac}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)}, name=entry.title,
            manufacturer="AVM", model="FRITZ!Powerline 1220E",
            sw_version=self.coordinator.data,
        )


async def async_setup_entry(hass, entry):
    entry.runtime_data = coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
