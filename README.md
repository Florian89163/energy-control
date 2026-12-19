# Energy-control

Custom Integration für Home Assistant (`custom_components/energy_control`). Liest die 3 Phasen des
Zählers und regelt die Wallbox:

- **Normal:** Wallbox lädt mit **10 A**.
- **Bei Bedarf:** Liegt eine Phase länger als die Überschreitungsdauer über dem Phasen-Limit, wird auf **6 A** reduziert. Kurze Spitzen werden ignoriert.
- Sobald wieder genug Luft ist, geht es zurück auf 10 A.

Erste Zielwallbox: Webasto. Die Integration spricht die Wallbox nicht selbst an, sondern schreibt in eine
vorhandene `number`-Entität für den Ladestrom.

## Installation
HACS → Benutzerdefiniertes Repository `https://github.com/Florian89163/energy-control` (Integration),
oder `custom_components/energy_control` nach `config/custom_components/` kopieren. HA neu starten,
dann *Einstellungen → Geräte & Dienste → Integration hinzufügen → Energy-control*.

## Einrichtung
| Feld | Standard | Bedeutung |
|---|---|---|
| Zähler Phase L1/L2/L3 | – | Sensor je Phase, Strom in A (W/kW wird mit 230 V umgerechnet) |
| Wallbox-Ladestrom | – | `number`-Entität in A, in die geschrieben wird |
| Phasen-Limit | 25 A | darüber wird reduziert (Vorschlag, bitte an den Hausanschluss anpassen) |
| Überschreitungsdauer | 30 s | so lange muss eine Phase über dem Limit liegen |
| Normalstrom | 10 A | |
| Reduzierter Strom | 6 A | |
| Hysterese | 2 A | Luft, die nach dem Hochschalten noch bleiben muss |
| Abfrageintervall | 10 s | |

Alle Werte sind nachträglich über *Konfigurieren* änderbar.

## Entitäten
- `switch.energy_control_regelung` – Regelung ein/aus. **Startet aus.**
- `sensor.energy_control_soll_ladestrom` – 10 oder 6 A (auch bei ausgeschalteter Regelung).

## Regelung
- Reduzieren, wenn die höchste Phase > Limit, und zwar länger als die Überschreitungsdauer.
- Zurück auf normal, wenn höchste Phase + (10 − 6) A ≤ Limit − Hysterese, damit die Wallbox nicht pendelt.
- Geschrieben wird nur bei Änderung.

## Sicherheit
- Fehlt ein Phasenwert: reduzierter Strom.
- Regelung aus oder Integration entladen: zurück auf Normalstrom (nur wenn vorher geregelt wurde).

## Tests
```
python3 tests/logic_test.py
```
Noch nicht gegen ein echtes Home Assistant gelaufen.
