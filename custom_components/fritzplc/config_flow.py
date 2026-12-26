"""Check connectivity before creating an entry."""
import socket
import voluptuous as vol
from homeassistant import config_entries
from . import DOMAIN, plc


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if not hasattr(socket, "AF_PACKET"):
            return self.async_abort(reason="linux_only")
        names = await self.hass.async_add_executor_job(plc.interfaces)
        if not names:
            return self.async_abort(reason="no_interface")
        errors = {}
        if user_input:
            try:
                mac = plc.target(user_input["mac"].strip()).hex(":")
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured()
                result = await self.hass.async_add_executor_job(
                    plc.firmware, user_input["interface"], mac)
                if result:
                    return self.async_create_entry(
                        title=user_input["name"].strip() or "Powerline",
                        data={**user_input, "mac": mac})
                errors["base"] = "cannot_connect"
            except ValueError:
                errors["mac"] = "invalid_mac"
            except PermissionError:
                errors["base"] = "permission"
            except OSError:
                errors["base"] = "network"
        values = user_input or {}
        schema = vol.Schema({
            vol.Required("name", default=values.get("name", "Powerline")): str,
            vol.Required("mac", default=values.get("mac", "")): str,
            vol.Required("interface", default=values.get("interface", names[0])): vol.In(names),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
