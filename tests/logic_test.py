"""Tests der reinen Regellogik: python3 tests/logic_test.py"""
import importlib.util
import pathlib

p = pathlib.Path(__file__).parents[1] / "custom_components/energy_control/logic.py"
spec = importlib.util.spec_from_file_location("logic", p)
logic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logic)


def t(phases, reduced):
    return logic.target_current(phases, limit_a=25, normal_a=10, reduced_a=6, hyst_a=2, reduced=reduced)


assert t([12, 8, 9], reduced=False) == 10          # genug Luft → normal
assert t([25, 8, 9], reduced=False) == 10          # genau am Limit → noch normal
assert t([8, 26, 9], reduced=False) == 6           # eine Phase drüber → reduzieren
assert t([8, 22, 9], reduced=True) == 6            # 22 + 4 = 26 > 23 → bleibt reduziert
assert t([8, 19, 9], reduced=True) == 10           # 19 + 4 = 23 ≤ 23 → zurück auf normal
assert t([8, 19.5, 9], reduced=True) == 6          # knapp drüber → bleibt reduziert
print("logic_test OK")
