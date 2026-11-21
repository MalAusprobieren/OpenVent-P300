# Avent P300 – Ersatzsteuerung mit ESP32

Offene Ersatzsteuerung für die Lüftungsanlage **Pluggit Avent P300** (Wohnraumlüftung mit Wärmerückgewinnung).
Die Platine passt mechanisch und elektrisch an die Stelle der Original-Steuerung: gleiche Maße (80 × 127 mm),
gleiche Befestigung, gleiche Stecker (Molex Mini-Fit Jr. für 230 V, KK-254 für Kleinspannung) in gleicher Lage.
Gesteuert wird mit einem ESP32 und [ESPHome](https://esphome.io), eingebunden in Home Assistant.

> ⚠️ **Netzspannung.** Die Platine schaltet 230 V. Aufbau, Prüfung und Einbau nur durch Personen, die das dürfen
> und können. Das Projekt ist ein **ungetesteter Entwurf** — benutzen auf eigene Gefahr, ohne Gewähr.
>
> Kein offizielles Produkt: Dieses Projekt steht in keiner Verbindung zu Pluggit. Markennamen werden nur zur
> Beschreibung der Kompatibilität genannt.

## Was ist drin

| Ordner | Inhalt |
|---|---|
| [`hardware/hauptplatine/`](hardware/hauptplatine/README.md) | KiCad-Projekt der Steuerplatine: ESP32-DevKitC, 2 Lüfter (PWM/Tacho), 4 NTC über MCP3208, Bypass-Relais, 2 potentialfreie Relais, HLK-PM01, Status-LEDs |
| [`hardware/drucksensor/`](hardware/drucksensor/README.md) | Ersatz für die Drucksensorplatine: 2 × Sensirion SDP810 an I²C, ohne Mikrocontroller |
| [`hardware/bodenwanne/`](hardware/bodenwanne/README.md) | optionale 3D-gedruckte Bodenwanne für den Betrieb auf dem Tisch |
| [`hardware/fertigung/`](hardware/hauptplatine/README.md#fertigung-bei-jlcpcb) | Gerber, Stückliste und Bestückungsdaten für JLCPCB |
| [`firmware/esphome/`](firmware/esphome/README.md) | ESPHome-Konfiguration |
| [`docs/`](docs/) | Analyse der Original-Steuerung, Lüfter, Fehlersuche, Konzept |
| [`tools/`](tools/) | Python-Skripte, die Schaltpläne, den SDP810-Footprint und die JLCPCB-Dateien erzeugen |

## Stand

- Schaltpläne fertig (ERC ohne Fehler), Leiterplatten geroutet (DRC ohne Fehler), Fertigungsdaten erzeugt.
- **Noch nicht gefertigt und nicht am Gerät getestet.** Offene Punkte stehen in den READMEs der Platinen
  („Annahmen, die vor dem Bestellen geprüft werden müssen“).
- Firmware: Grundfunktionen vorhanden, Regelung über Differenzdruck fehlt noch.

## Werkzeuge

- KiCad 10
- Python 3 (nur für die Generator-Skripte in `tools/`)
- ESPHome 2026.11 oder neuer
- OpenSCAD (Bodenwanne)

## Lizenzen

| Teil | Lizenz |
|---|---|
| Hardware (`hardware/`) | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Firmware und Skripte (`firmware/`, `tools/`) | [MIT](LICENSES/MIT.txt) |
| Dokumentation und Bilder (`docs/`, READMEs) | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

Die Ersatz-Drucksensorplatine baut auf der Idee aus dem Thread
[477458 auf mikrocontroller.net](https://www.mikrocontroller.net/topic/477458) auf
(Board V4, Daniel F.). Dessen Unterlagen sind nicht Teil dieses Repositories.
