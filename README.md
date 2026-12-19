# Energy-control

Custom Integration für Home Assistant (`custom_components/energy_control`). Regelt den Ladestrom der
Wallbox so, dass der Netzbezug höchstens einen eingestellten Wert erreicht:

- **Erlaubter Netzbezug = 0 W** → Auto lädt nur mit PV-Überschuss.
- **Erlaubter Netzbezug = z. B. 11000 W** → Lastbegrenzung, der Hausanschluss wird nicht überlastet.

Erste Zielwallbox: Webasto (Unite/Next). Die Integration spricht die Wallbox nicht selbst an, sondern
schreibt in eine vorhandene `number`-Entität für den Ladestrom (z. B. aus einer Modbus-Integration).

## Installation
HACS → Benutzerdefiniertes Repository `https://github.com/Florian89163/energy-control` (Integration),
oder `custom_components/energy_control` nach `config/custom_components/` kopieren. HA neu starten,
dann *Einstellungen → Geräte & Dienste → Integration hinzufügen → Energy-control*.

## Einrichtung
| Feld | Bedeutung |
|---|---|
| Netzleistung | Sensor in W, Bezug positiv, Einspeisung negativ |
| Wallbox-Ladestrom | `number`-Entität in A, in die geschrieben wird |
| Wallbox-Ladeleistung | optional; ohne Sensor wird aus eingestelltem Strom × 230 V × Phasen geschätzt |
| Erlaubter Netzbezug | Ziel in W (0 = nur PV) |
| Phasen, Mindest-/Höchststrom | Standard 3 / 6 A / 16 A |
| Unter Mindeststrom pausieren | an: 0 A schreiben, aus: Mindeststrom halten |
| Regelintervall | Standard 30 s |

Alle Werte sind nachträglich über *Konfigurieren* änderbar.

## Entitäten
- `switch.energy_control_regelung` – Regelung ein/aus. **Startet aus.**
- `sensor.energy_control_soll_ladestrom` – berechneter Strom in A (auch bei ausgeschalteter Regelung).

## Regelung
`Strom = ⌊(erlaubter Bezug − Netz + Wallbox-Leistung) / (230 V × Phasen)⌋`, begrenzt auf den Höchststrom.
Unter dem Mindeststrom wird pausiert (oder Mindeststrom gehalten). Gestartet wird erst ab Mindeststrom + 1 A,
damit die Wallbox an der Schwelle nicht taktet. Geschrieben wird nur bei Änderung.

## Sicherheit
- Fehlt der Netzwert: Mindeststrom (schützt den Hausanschluss).
- Regelung aus oder Integration entladen: Höchststrom wieder freigeben (nur wenn vorher geregelt wurde).

## Zusammenspiel mit avocado_control
Der Avocado-Regler kann die Wallbox-Leistung aus seinem Netzwert herausrechnen, damit der Akku nicht ins
Auto entlädt. Dann regeln beide nebeneinander, ohne sich zu stören.

## Tests
```
python3 tests/logic_test.py
```
Noch nicht gegen ein echtes Home Assistant gelaufen.
