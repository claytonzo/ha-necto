from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import NectoApi, NectoAuthError, NectoError
from .const import DOMAIN

SCHEMA = vol.Schema({vol.Required(CONF_EMAIL): str, vol.Required(CONF_PASSWORD): str})


class NectoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input:
            await self.async_set_unique_id(user_input[CONF_EMAIL].lower())
            self._abort_if_unique_id_configured()
            try:
                await NectoApi(
                    async_get_clientsession(self.hass), user_input[CONF_EMAIL], user_input[CONF_PASSWORD]
                ).login()
            except NectoAuthError:
                errors["base"] = "invalid_auth"
            except NectoError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=f"Necto ({user_input[CONF_EMAIL]})", data=user_input)
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_user()
