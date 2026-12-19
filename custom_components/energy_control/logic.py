"""Regellogik ohne Home-Assistant-Importe (testbar)."""
from __future__ import annotations


def target_current(
    phase_a: list[float], limit_a: float, normal_a: int, reduced_a: int, hyst_a: float, reduced: bool,
    over_s: float = 0, delay_s: float = 0,
) -> int:
    """Normal laden; reduzieren, wenn eine Phase delay_s lang über dem Limit liegt (over_s = bisherige Dauer).

    Zurück auf normal erst, wenn auch nach dem Hochschalten (+ normal−reduziert) noch hyst_a Luft bleibt,
    sonst würde die Wallbox zwischen beiden Werten pendeln.
    """
    peak = max(phase_a)
    if reduced:
        return normal_a if peak + (normal_a - reduced_a) <= limit_a - hyst_a else reduced_a
    # kurze Spitzen ignorieren: erst reduzieren, wenn das Limit delay_s lang überschritten ist
    return reduced_a if peak > limit_a and over_s >= delay_s else normal_a
