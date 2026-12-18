import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
import logging

from .const import (
    DEFAULT_POLL_INTERVAL,
    DOMAIN,
    MAX_POLL_INTERVAL,
    MIN_POLL_INTERVAL,
)
from .api import AuthenticationRequired, MagisterAPI, normalize_school

_LOGGER = logging.getLogger(__name__)

async def validate_input(hass, data):
    """Valideer de gebruikersinvoer."""
    school = normalize_school(data.get("school"))
    user = (data.get("user") or "").strip()
    password = data.get("pass") or ""

    # A display name such as "School X & Omstreken" can never be a tenant slug;
    # report that separately so the form can explain what to fill in.
    if not school:
        raise ValueError("invalid_school")

    if not user or not password:
        raise ValueError("invalid_auth")

    totp_secret = data.get("totp_secret") or None

    api = MagisterAPI(school, user, password, totp_secret=totp_secret)
    try:
        await hass.async_add_executor_job(api.get_data)
    except AuthenticationRequired:
        raise ValueError("invalid_auth")
    except Exception as err:
        _LOGGER.error("Could not connect to Magister during validation: %s", err)
        raise ValueError("cannot_connect")

    return {
        "title": f"Magister - {school}",
        "school": school,
    }

class MagisterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow voor Magister integratie."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)

                entry_data = {**user_input, "school": info["school"]}

                await self.async_set_unique_id(
                    f"{entry_data['school']}_{entry_data['user']}"
                )
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=info["title"],
                    data=entry_data,
                )

            except ValueError as err:
                if str(err) == "invalid_auth":
                    errors["base"] = "invalid_auth"
                elif str(err) == "invalid_school":
                    errors["base"] = "invalid_school"
                elif str(err) == "cannot_connect":
                    errors["base"] = "cannot_connect"
                else:
                    errors["base"] = "unknown"
            except Exception as err:
                _LOGGER.exception("Onverwachte fout: %s", err)
                errors["base"] = "unknown"

        data_schema = vol.Schema(
            {
                vol.Required("school"): str,
                vol.Required("user"): str,
                vol.Required("pass"): str,
                vol.Optional("totp_secret"): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )

    async def async_step_reauth(self, entry_data=None):
        """Handel re-authenticatie af voor bestaande config entries."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        """Toon formulier voor re-authenticatie."""
        entry = self._get_reauth_entry()
        errors = {}

        if user_input is not None:
            try:
                totp_secret = user_input.get("totp_secret") or entry.data.get("totp_secret")
                await validate_input(self.hass, {
                    "school": entry.data["school"],
                    "user": entry.data["user"],
                    "pass": user_input["pass"],
                    "totp_secret": totp_secret,
                })
                new_data = {**entry.data, "pass": user_input["pass"]}
                if "totp_secret" in user_input:
                    new_data["totp_secret"] = user_input["totp_secret"] or None
                self.hass.config_entries.async_update_entry(entry, data=new_data)
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reauth_successful")
            except ValueError as err:
                if str(err) == "invalid_auth":
                    errors["base"] = "invalid_auth"
                else:
                    errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({
                vol.Required("pass"): str,
                vol.Optional("totp_secret"): str,
            }),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return MagisterOptionsFlow(config_entry)

class MagisterOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self._config_entry = config_entry

    async def async_step_init(self, user_input=None):
        return await self.async_step_user(user_input)

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options_schema = vol.Schema(
            {
                vol.Optional(
                    "poll_interval",
                    default=self._config_entry.options.get(
                        "poll_interval", DEFAULT_POLL_INTERVAL
                    ),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_POLL_INTERVAL, max=MAX_POLL_INTERVAL),
                ),
                vol.Optional("dagen_terug", default=self._config_entry.options.get("dagen_terug", 0)): vol.All(int, vol.Range(min=0)),
                vol.Optional("dagen_vooruit", default=self._config_entry.options.get("dagen_vooruit", 14)): vol.All(int, vol.Range(min=0)),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=options_schema,
            errors=errors,
        )
