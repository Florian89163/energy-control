"""Regellogik ohne Home-Assistant-Importe (testbar)."""
from __future__ import annotations


def target_current(
    phase_a: list[float], limit_a: float, normal_a: int, reduced_a: int, hyst_a: float, reduced: bool
) -> int:
    """Normal laden; reduzieren, sobald eine Phase über dem Limit liegt.

    Zurück auf normal erst, wenn auch nach dem Hochschalten (+ normal−reduziert) noch hyst_a Luft bleibt,
    sonst würde die Wallbox zwischen beiden Werten pendeln.
    """
    peak = max(phase_a)
    if reduced:
        return normal_a if peak + (normal_a - reduced_a) <= limit_a - hyst_a else reduced_a
    return reduced_a if peak > limit_a else normal_a
