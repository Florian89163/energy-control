"""Regellogik ohne Home-Assistant-Importe (testbar)."""
from __future__ import annotations

import math

VOLTAGE = 230.0


def target_current(
    grid_w: float,
    wallbox_w: float,
    max_import_w: float,
    phases: int,
    min_a: int,
    max_a: int,
    pause_below_min: bool,
    charging: bool,
) -> int:
    """Ladestrom in A, damit der Netzbezug höchstens max_import_w beträgt.

    max_import_w = 0 → nur PV-Überschuss; z. B. 11000 → Lastbegrenzung am Hausanschluss.
    """
    available_w = max_import_w - grid_w + wallbox_w  # was das Auto haben darf
    amps = math.floor(available_w / (VOLTAGE * phases))
    # 1 A Hysterese beim Start, damit die Wallbox an der Schwelle nicht taktet
    start_a = min_a if charging else min_a + 1
    if amps < start_a:
        return 0 if pause_below_min else min_a
    return min(amps, max_a)
