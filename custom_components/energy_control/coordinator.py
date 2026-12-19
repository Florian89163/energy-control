"""Liest Netz-/Wallbox-Leistung, berechnet den Ladestrom und schreibt ihn in die Wallbox."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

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
from .logic import VOLTAGE, target_current

_LOGGER = logging.getLogger(__name__)


class EnergyControlCoordinator(DataUpdateCoordinator[int | None]):
    """Daten = zuletzt berechneter Ladestrom in A (None = keine Messwerte)."""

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
        self.last_written: float | None = None

    def _float(self, entity_id: str | None) -> float | None:
        state = self.hass.states.get(entity_id) if entity_id else None
        try:
            return float(state.state)
        except (AttributeError, ValueError):
            return None  # fehlt, unknown oder unavailable

    async def _write(self, amps: float) -> None:
        if amps == self.last_written:
            return
        await self.hass.services.async_call(
            "number", "set_value",
            {"entity_id": self.conf[CONF_CURRENT_NUMBER], "value": amps},
            blocking=True,
        )
        self.last_written = amps

    async def _async_update_data(self) -> int | None:
        c = self.conf
        grid = self._float(c[CONF_GRID])
        if grid is None:
            # Failsafe: ohne Netzwert auf Mindeststrom, damit der Hausanschluss sicher nicht überlastet
            if self.enabled:
                await self._write(c[CONF_MIN_A])
            return None
        current_a = self._float(c[CONF_CURRENT_NUMBER]) or 0.0
        wallbox = self._float(c.get(CONF_WALLBOX_POWER))
        if wallbox is None:
            # shortcut: ohne Leistungssensor Schätzung aus dem eingestellten Strom; zu hoch, wenn das Auto weniger zieht
            wallbox = current_a * VOLTAGE * c[CONF_PHASES]
        amps = target_current(
            grid, wallbox, c[CONF_MAX_IMPORT], int(c[CONF_PHASES]),
            int(c[CONF_MIN_A]), int(c[CONF_MAX_A]), bool(c[CONF_PAUSE]),
            charging=current_a >= c[CONF_MIN_A],
        )
        if self.enabled:
            await self._write(amps)
        return amps

    async def async_set_enabled(self, on: bool) -> None:
        if not on:
            await self.async_release()
        self.enabled = on
        self.last_written = None
        await self.async_request_refresh()

    async def async_release(self) -> None:
        """Regler aus/entladen: Wallbox wieder auf vollen Strom freigeben (nur wenn wir geregelt haben)."""
        if not self.enabled:
            return
        try:
            await self._write(self.conf[CONF_MAX_A])
        except Exception:  # noqa: BLE001 – Entladen darf nicht scheitern
            _LOGGER.warning("Freigabe des Wallbox-Stroms fehlgeschlagen", exc_info=True)
