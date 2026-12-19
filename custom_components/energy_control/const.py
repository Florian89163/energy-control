"""Konstanten."""
DOMAIN = "energy_control"
PLATFORMS = ["switch", "sensor"]

CONF_PHASES = ["phase_l1", "phase_l2", "phase_l3"]  # Zähler je Phase, in A (oder W, wird /230 umgerechnet)
CONF_CURRENT_NUMBER = "wallbox_current_number"  # number-Entität für den Ladestrom in A
CONF_LIMIT = "phase_limit"  # ab diesem Phasenstrom wird reduziert
CONF_NORMAL_A = "normal_current"
CONF_REDUCED_A = "reduced_current"
CONF_HYST = "hysteresis"
CONF_DELAY = "delay"  # so lange (s) muss eine Phase über dem Limit liegen, bevor reduziert wird
CONF_INTERVAL = "interval"

DEFAULTS = {
    CONF_LIMIT: 25,
    CONF_NORMAL_A: 10,
    CONF_REDUCED_A: 6,
    CONF_HYST: 2,
    CONF_DELAY: 30,
    CONF_INTERVAL: 10,
}
