"""Einrichtung (ein Schritt) und Options-Flow mit denselben Feldern."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CURRENT_NUMBER,
    CONF_DELAY,
    CONF_HYST,
    CONF_INTERVAL,
    CONF_LIMIT,
    CONF_NORMAL_A,
    CONF_PHASES,
    CONF_REDUCED_A,
    DEFAULTS,
    DOMAIN,
)


def _num(lo: float, hi: float, step: float, unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=lo, max=hi, step=step, unit_of_measurement=unit, mode=selector.NumberSelectorMode.BOX))


def _schema(d: dict[str, Any]) -> vol.Schema:
    def req(key: str) -> vol.Required:
        return vol.Required(key, description={"suggested_value": d.get(key, DEFAULTS.get(key))})

    sensor = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
    return vol.Schema({
        **{req(k): sensor for k in CONF_PHASES},
        req(CONF_CURRENT_NUMBER): selector.EntitySelector(selector.EntitySelectorConfig(domain="number")),
        req(CONF_LIMIT): _num(6, 100, 1, "A"),
        req(CONF_NORMAL_A): _num(6, 32, 1, "A"),
        req(CONF_REDUCED_A): _num(6, 32, 1, "A"),
        req(CONF_DELAY): _num(0, 600, 5, "s"),
        req(CONF_HYST): _num(0, 10, 0.5, "A"),
        req(CONF_INTERVAL): _num(5, 300, 5, "s"),
    })


def _errors(user_input: dict[str, Any]) -> dict[str, str]:
    return {"base": "reduced_above_normal"} if user_input[CONF_REDUCED_A] >= user_input[CONF_NORMAL_A] else {}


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
