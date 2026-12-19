"""Tests der reinen Regellogik: python3 tests/logic_test.py"""
import importlib.util
import pathlib

p = pathlib.Path(__file__).parents[1] / "custom_components/energy_control/logic.py"
spec = importlib.util.spec_from_file_location("logic", p)
logic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logic)
t = logic.target_current

# PV-Überschuss (max_import 0), 3 Phasen: 6000 W Einspeisung, Auto lädt noch nicht → 8 A
assert t(-6000, 0, 0, 3, 6, 16, True, charging=False) == 8
# Auto lädt mit 8 A (5520 W), Netz bei 0 → bleibt 8 A
assert t(0, 5520, 0, 3, 6, 16, True, charging=True) == 8
# Wolke: 2000 W Bezug → runter auf 5 A < 6 → Pause
assert t(2000, 5520, 0, 3, 6, 16, True, charging=True) == 0
# ohne Pause: Mindeststrom halten
assert t(2000, 5520, 0, 3, 6, 16, False, charging=True) == 6
# Start-Hysterese: genau 6 A verfügbar, lädt nicht → noch nicht starten
assert t(-4140, 0, 0, 3, 6, 16, True, charging=False) == 0
assert t(-4140, 0, 0, 3, 6, 16, True, charging=True) == 6
# Lastbegrenzung: 11 kW Hausanschluss-Limit, Haus zieht 4 kW ohne Auto → 10 A
assert t(4000, 0, 11000, 3, 6, 16, True, charging=False) == 10
# Höchststrom wird nie überschritten
assert t(-20000, 0, 0, 3, 6, 16, True, charging=True) == 16
# 1 Phase: 2000 W Überschuss → 8 A
assert t(-2000, 0, 0, 1, 6, 16, True, charging=False) == 8
print("logic_test OK")
