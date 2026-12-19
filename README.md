# Energy-control

Custom Integration für [Home Assistant](https://www.home-assistant.io/), die den **Ladestrom einer Wallbox
nach der Last am Hausanschluss regelt**. Sie liest die drei Phasenströme des Zählers und schützt so den
Hausanschluss, ohne das Laden bei jeder Kleinigkeit zu unterbrechen.

![Energy-control im Home-Assistant-Dashboard](docs/dashboard.png)

*Screenshot: Abschnitt „Energy-control“ in einem Wallbox-Dashboard (Schalter, Soll-Ladestrom, Zähler-Phasen, Verlauf).*

## So funktioniert es

| Zustand | Wallbox-Strom |
|---|---|
| Start der Regelung | 6 A (Sanftstart) |
| Genug Luft bis zum Phasen-Limit | 10 A |
| Eine Phase liegt länger als die **Überschreitungsdauer** über dem **Phasen-Limit** | 6 A |
| Phasenwert fehlt oder ist `unavailable` | 6 A (sofort) |
| Regelung aus / Integration entladen | 10 A (nur wenn vorher geregelt wurde) |

- **Reduzieren:** höchste Phase > Limit, und zwar länger als die Überschreitungsdauer. Kurze Spitzen werden ignoriert.
- **Wieder hochschalten:** höchste Phase + (Normal − Reduziert) ≤ Limit − Hysterese. Damit pendelt die Wallbox nicht.
- Geschrieben wird nur bei Änderung des Sollwerts.
- Die Regelung **startet ausgeschaltet** (Schalter `switch.energy_control_regelung`).

Die Integration spricht die Wallbox nicht selbst an. Sie schreibt in eine vorhandene `number`-Entität für den
Ladestrom. Erste Zielwallbox ist die Webasto Next (Modbus-Integration), andere Wallboxen mit einer
`number`-Entität in Ampere funktionieren genauso.

## Installation

**HACS:** *HACS → ⋮ → Benutzerdefinierte Repositories* → `https://github.com/Florian89163/energy-control`,
Kategorie *Integration* → installieren → Home Assistant neu starten.

**Manuell:** Ordner `custom_components/energy_control` nach `config/custom_components/` kopieren und neu starten.

Danach: *Einstellungen → Geräte & Dienste → Integration hinzufügen → Energy-control*.

## Einrichtung

| Feld | Standard | Bedeutung |
|---|---|---|
| Zähler Phase L1 / L2 / L3 | – | Sensor je Phase, Strom in A (W oder kW wird mit 230 V umgerechnet) |
| Wallbox-Ladestrom | – | `number`-Entität in A, in die geschrieben wird |
| Phasen-Limit | 25 A | darüber wird reduziert (an den Hausanschluss anpassen) |
| Normalstrom | 10 A | |
| Reduzierter Strom | 6 A | muss kleiner als der Normalstrom sein |
| Überschreitungsdauer | 30 s | so lange muss eine Phase über dem Limit liegen |
| Hysterese | 2 A | Luft, die nach dem Hochschalten noch bleiben muss |
| Abfrageintervall | 10 s | |

Alle Werte lassen sich später unter *Konfigurieren* ändern.

## Entitäten

| Entität | Beschreibung |
|---|---|
| `switch.energy_control_regelung` | Regelung ein/aus, startet aus |
| `sensor.energy_control_soll_ladestrom` | berechneter Strom in A, auch bei ausgeschalteter Regelung sichtbar |

Tipp für den ersten Test: Schalter aus lassen und beobachten, ob der Soll-Ladestrom zu den Phasenströmen passt.

## Dashboard

`dashboards/energy_control_dashboard.yaml` zeigt Schalter, Soll- und gesetzten Ladestrom, drei Phasen-Gauges und
einen 6-Stunden-Verlauf. Es nutzt nur eingebaute Karten. Einfügen: *Einstellungen → Dashboards → Dashboard
hinzufügen → ⋮ → Raw-Konfigurationseditor*. Die Entity-IDs der Zähler-Sensoren (Tasmota) und der Webasto im
Beispiel an die eigenen anpassen.

## Entwicklung

```
python3 tests/logic_test.py
```

Die Regellogik (`custom_components/energy_control/logic.py`) hat keine Home-Assistant-Importe und ist getestet.
Config-Flow, Coordinator und Entitäten sind noch **nicht gegen ein echtes Home Assistant gelaufen**.
Fehler bitte als Issue melden.
