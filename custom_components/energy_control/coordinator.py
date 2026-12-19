"""Liest die 3 Zählerphasen und setzt den Wallbox-Ladestrom auf normal oder reduziert."""
from __future__ import annotations

import logging
from time import monotonic
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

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
from .logic import target_current

_LOGGER = logging.getLogger(__name__)
VOLTAGE = 230.0


class EnergyControlCoordinator(DataUpdateCoordinator[int]):
    """Daten = Soll-Ladestrom in A."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.conf: dict[str, Any] = {**DEFAULTS, **entry.data, **entry.options}
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=int(self.conf[CONF_INTERVAL])),
        )
        self.enabled = False  # startet aus, wird über den Schalter eingeschaltet
        self.reduced = True  # Sanftstart: erst mit dem reduzierten Strom, hoch nur bei genug Luft
        self.over_since: float | None = None  # seit wann liegt eine Phase über dem Limit
        self.last_written: float | None = None

    def _phase_amps(self, entity_id: str) -> float | None:
        state = self.hass.states.get(entity_id)
        try:
            value = float(state.state)
        except (AttributeError, ValueError):
            return None  # fehlt, unknown oder unavailable
        unit = state.attributes.get("unit_of_measurement")
        if unit == "W":
            return abs(value) / VOLTAGE
        if unit == "kW":
            return abs(value) * 1000 / VOLTAGE
        return abs(value)

    async def _write(self, amps: float) -> None:
        if amps == self.last_written:
            return
        await self.hass.services.async_call(
            "number", "set_value",
            {"entity_id": self.conf[CONF_CURRENT_NUMBER], "value": amps},
            blocking=True,
        )
        self.last_written = amps

    async def _async_update_data(self) -> int:
        c = self.conf
        normal, reduced = int(c[CONF_NORMAL_A]), int(c[CONF_REDUCED_A])
        phases = [self._phase_amps(c[k]) for k in CONF_PHASES]
        if None in phases:
            amps = reduced  # Failsafe: ohne Messwert vorsichtshalber reduzieren
        else:
            if max(phases) > c[CONF_LIMIT]:
                self.over_since = self.over_since or monotonic()
            else:
                self.over_since = None
            over_s = monotonic() - self.over_since if self.over_since else 0
            amps = target_current(
                phases, c[CONF_LIMIT], normal, reduced, c[CONF_HYST], self.reduced, over_s, c[CONF_DELAY])
        self.reduced = amps == reduced
        if self.enabled:
            await self._write(amps)
        return amps

    async def async_set_enabled(self, on: bool) -> None:
        if not on:
            await self.async_release()
        self.enabled = on
        self.reduced = True  # Start immer mit dem reduzierten Strom
        self.over_since = None
        self.last_written = None
        await self.async_request_refresh()

    async def async_release(self) -> None:
        """Regelung aus/entladen: auf reduzierten Strom (sicher für den Hausanschluss), nur wenn wir geregelt haben."""
        if not self.enabled:
            return
        try:
            await self._write(int(self.conf[CONF_REDUCED_A]))
        except Exception:  # noqa: BLE001 – Entladen darf nicht scheitern
            _LOGGER.warning("Absenken des Wallbox-Stroms fehlgeschlagen", exc_info=True)
