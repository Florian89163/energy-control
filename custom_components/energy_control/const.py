"""Konstanten."""
DOMAIN = "energy_control"
PLATFORMS = ["switch", "sensor"]

CONF_GRID = "grid_sensor"  # Netzleistung in W, Bezug positiv, Einspeisung negativ
CONF_WALLBOX_POWER = "wallbox_power_sensor"  # optional, Ladeleistung der Wallbox in W
CONF_CURRENT_NUMBER = "wallbox_current_number"  # number-Entität für den Ladestrom in A
CONF_MAX_IMPORT = "max_import_w"
CONF_PHASES = "phases"
CONF_MIN_A = "min_current"
CONF_MAX_A = "max_current"
CONF_PAUSE = "pause_below_min"
CONF_INTERVAL = "interval"

DEFAULTS = {
    CONF_MAX_IMPORT: 0,
    CONF_PHASES: 3,
    CONF_MIN_A: 6,
    CONF_MAX_A: 16,
    CONF_PAUSE: True,
    CONF_INTERVAL: 30,
}
