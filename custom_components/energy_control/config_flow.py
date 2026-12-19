"""Einrichtung (ein Schritt) und Options-Flow mit denselben Feldern."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CURRENT_NUMBER,
    CONF_GRID,
    CONF_INTERVAL,
    CONF_MAX_A,
    CONF_MAX_IMPORT,
    CONF_MIN_A,
    CONF_PAUSE,
    CONF_PHASES,
    CONF_WALLBOX_POWER,
    DEFAULTS,
    DOMAIN,
)


def _num(lo: int, hi: int, step: int = 1, unit: str | None = None) -> selector.NumberSelector:
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=lo, max=hi, step=step, unit_of_measurement=unit, mode=selector.NumberSelectorMode.BOX))


def _schema(d: dict[str, Any]) -> vol.Schema:
    def sug(key: str) -> dict[str, Any]:
        return {"suggested_value": d.get(key, DEFAULTS.get(key))}

    power = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="power"))
    return vol.Schema({
        vol.Required(CONF_GRID, description=sug(CONF_GRID)): power,
        vol.Required(CONF_CURRENT_NUMBER, description=sug(CONF_CURRENT_NUMBER)):
            selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
        vol.Optional(CONF_WALLBOX_POWER, description=sug(CONF_WALLBOX_POWER)): power,
        vol.Required(CONF_MAX_IMPORT, description=sug(CONF_MAX_IMPORT)): _num(0, 50000, 100, "W"),
        vol.Required(CONF_PHASES, description=sug(CONF_PHASES)): _num(1, 3, 2),
        vol.Required(CONF_MIN_A, description=sug(CONF_MIN_A)): _num(6, 32, 1, "A"),
        vol.Required(CONF_MAX_A, description=sug(CONF_MAX_A)): _num(6, 32, 1, "A"),
        vol.Required(CONF_PAUSE, description=sug(CONF_PAUSE)): selector.BooleanSelector(),
        vol.Required(CONF_INTERVAL, description=sug(CONF_INTERVAL)): _num(10, 300, 5, "s"),
    })


def _errors(user_input: dict[str, Any]) -> dict[str, str]:
    return {"base": "min_above_max"} if user_input[CONF_MIN_A] > user_input[CONF_MAX_A] else {}


class EnergyControlConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _errors(user_input)
            if not errors:
                return self.async_create_entry(title="Energy-control", data=user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(user_input or {}), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EnergyControlOptionsFlow()


class EnergyControlOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _errors(user_input)
            if not errors:
                return self.async_create_entry(data=user_input)
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(step_id="init", data_schema=_schema(user_input or current), errors=errors)
