# OpenVent P300 – ESP32-Ersatzsteuerung für die Pluggit Avent P300

**OpenVent P300** ist eine offene Ersatzsteuerung für die Lüftungsanlage **Pluggit Avent P300** (Wohnraumlüftung mit Wärmerückgewinnung).
Die Platine passt mechanisch und elektrisch an die Stelle der Original-Steuerung: gleiche Maße (80 × 128 mm),
gleiche Befestigung, gleiche Stecker (Molex Mini-Fit Jr. für 230 V, KK-254 für Kleinspannung) in gleicher Lage.
Gesteuert wird mit einem ESP32-S3 und [ESPHome](https://esphome.io), eingebunden in Home Assistant.

> ⚠️ **Lebensgefahr durch Netzspannung.** Die Platine führt und schaltet 230 V. Bitte vor jeder Verwendung den
> Abschnitt [Sicherheitshinweise und Haftungsausschluss](#sicherheitshinweise-und-haftungsausschluss) lesen.
> Das Projekt ist ein **Hobby-Entwurf ohne Normprüfung** und kein fertiges Produkt.

## Was ist drin

| Ordner | Inhalt |
|---|---|
| [`hardware/hauptplatine/`](hardware/hauptplatine/README.md) | KiCad-Projekt der Steuerplatine: ESP32-S3-Modul (externe Antenne), USB-C, 2 Lüfter (PWM/Tacho), 4 NTC über MCP3208, Bypass-Relais, 2 potentialfreie Relais, Mean-Well-Netzteil, Status-LEDs |
| [`hardware/drucksensor/`](hardware/drucksensor/README.md) | Ersatz für die Drucksensorplatine: 2 × Sensirion SDP810 an I²C, ohne Mikrocontroller |
| [`hardware/abluftsensor/`](hardware/abluftsensor/README.md) | optionale Sensorplatine für die Abluft an J13: SHT40 (Feuchte), SGP41 (VOC/NOx), SCD41 (CO₂), jeder Sensor optional |
| [`hardware/fernbedienung/`](hardware/fernbedienung/README.md) | optionaler Adapter für die Original-Funkfernbedienung: steckt auf J15/J16, Step-up 5 → 12 V, Wannenstecker für das alte J9-Kabel |
| [`hardware/nutzen/`](hardware/nutzen/README.md) | Fertigungsnutzen: Drucksensor, Abluftsensor und Fernbedienungs-Adapter als eine JLCPCB-Bestellung (erzeugt mit KiKit) |
| [`hardware/bodenwanne/`](hardware/bodenwanne/README.md) | optionale 3D-gedruckte Bodenwanne für den Betrieb auf dem Tisch |
| [`hardware/antennenhalter/`](hardware/antennenhalter/README.md) | 3D-gedruckter Halter für die WLAN-Antennenbuchse (waagerecht, mit Mutterntasche), wird neben H1 auf die Platinenkante geklemmt |
| [`hardware/fertigung/`](hardware/hauptplatine/README.md#fertigung-bei-jlcpcb) | Gerber, Stückliste und Bestückungsdaten für JLCPCB |
| [`firmware/esphome/`](firmware/esphome/README.md) | ESPHome-Konfiguration |
| [`docs/`](docs/) | Analyse der Original-Steuerung, Lüfter, Fehlersuche, Konzept |
| [`tools/`](tools/) | Python-Skripte, die Schaltpläne, den SDP810-Footprint und die JLCPCB-Dateien erzeugen |

## Stand

- **Hauptplatine v1.0 ist gefertigt, im Gerät eingebaut und läuft** (Stand 2026-12-03); Inbetriebnahme im
  [README der Hauptplatine](hardware/hauptplatine/README.md). Firmware-Updates gehen per WLAN (OTA).
- Drucksensor- und Abluftsensorplatine: entworfen und geroutet (DRC ohne Fehler), noch nicht gefertigt.
- Fernbedienungs-Adapter: entworfen und geroutet (DRC ohne Fehler), noch nicht gefertigt; Firmware dafür fehlt
  ([docs/Fernbedienung.md](docs/Fernbedienung.md)).
- Weiterhin **kein geprüftes Produkt** (keine Normprüfung, siehe Sicherheitshinweise). Offene Punkte stehen in den
  READMEs der Platinen („Annahmen aus dem Entwurf“).
- Firmware: Grundfunktionen vorhanden, Regelung über Differenzdruck fehlt noch.

## Nachbauen

1. Leiterplatten mit den Dateien aus [`hardware/fertigung/`](hardware/fertigung/) bei JLCPCB bestellen; die
   SMD-Kleinteile bestückt JLCPCB mit (Anleitung im README der Hauptplatine).
2. Die übrigen Teile selbst kaufen: [Einkaufsliste Hauptplatine](hardware/hauptplatine/README.md#einkaufsliste-von-hand-bestückte-teile),
   [Einkaufsliste Drucksensorplatine](hardware/drucksensor/README.md#einkaufsliste-von-hand-bestückte-teile).
3. Firmware flashen: [`firmware/esphome/`](firmware/esphome/README.md).
4. Einbau und Inbetriebnahme nur durch eine Elektrofachkraft (siehe Sicherheitshinweise).

**Ohne 230 V:** Die Platine kann auch nur mit 5 V aus einem Steckernetzteil laufen, dann ohne Netzteilmodul,
Sicherung und Relais. Die Sommerbypassklappe funktioniert dann nicht, und die Lüfter müssen im Gerät anders mit
Netzspannung versorgt werden. Details: [5-V-Variante](hardware/hauptplatine/README.md#5-v-variante-ohne-230-v-teil).

## Werkzeuge

- KiCad 10
- Python 3 (nur für die Generator-Skripte in `tools/`)
- ESPHome 2026.11 oder neuer
- OpenSCAD (Bodenwanne)

## Sicherheitshinweise und Haftungsausschluss

**Bitte vollständig lesen. Wer die Unterlagen nutzt, erkennt diese Bedingungen an.**

1. **Nur für Elektrofachkräfte.** Arbeiten an elektrischen Anlagen und Geräten mit Netzspannung dürfen nur
   Elektrofachkräfte (DIN VDE 1000-10) oder Personen unter deren Leitung und Aufsicht ausführen. Das gilt für den
   Aufbau der Platine, das Öffnen des Lüftungsgeräts, den Ein- und Ausbau, die Prüfung nach DIN VDE 0701-0702
   und jede Inbetriebnahme. Vor Arbeiten am Gerät: freischalten, gegen Wiedereinschalten sichern,
   Spannungsfreiheit feststellen.
2. **Kein geprüftes Produkt.** Die Unterlagen sind ein Hobby-Entwurf zu Informations- und Entwicklungszwecken.
   Schaltung, Leiterplatte und Firmware sind nur als Einzelstück aufgebaut und im eigenen Gerät erprobt, aber weder nach den
   einschlägigen Normen geprüft noch zertifiziert. Es gibt **keine CE-Kennzeichnung** und keine
   Konformitätserklärung. Wer daraus ein Gerät baut oder in Betrieb nimmt, ist selbst Hersteller bzw. Betreiber
   im Sinne der Gesetze und für Sicherheit, Normenkonformität (u. a. Niederspannungs- und EMV-Richtlinie) und
   ordnungsgemäßen Betrieb allein verantwortlich.
3. **Eingriff in das Lüftungsgerät.** Der Austausch der Steuerung verändert ein Seriengerät. Herstellergarantie,
   Gewährleistung und Prüfzeichen des Geräts können dadurch erlöschen. Fehlfunktionen der Ersatzsteuerung können
   zu Schäden führen, zum Beispiel durch fehlende Lüftung (Feuchte, Schimmel), einen vereisten Wärmetauscher,
   Überhitzung oder Brand. Das Gerät ist nach dem Umbau regelmäßig zu überwachen.
4. **Nutzung auf eigene Gefahr.** Die Nutzung der Unterlagen, der Firmware und daraus gefertigter Platinen
   erfolgt vollständig auf eigene Gefahr. Die Inhalte werden ohne jede Gewähr für Richtigkeit, Vollständigkeit,
   Funktion oder Eignung für einen bestimmten Zweck bereitgestellt („wie besehen“, siehe auch die Lizenzen).
5. **Haftungsausschluss.** Soweit gesetzlich zulässig, ist jede Haftung der Autoren für Schäden an Personen,
   Sachen oder Vermögen ausgeschlossen, die aus dem Nachbau, der Verwendung oder der Weitergabe der Unterlagen,
   der Firmware oder daraus gefertigter Platinen entstehen. Unberührt bleibt die Haftung, die gesetzlich nicht
   ausgeschlossen werden kann.
6. **Keine Verbindung zum Hersteller.** Dieses Projekt steht in keiner Verbindung zur Pluggit GmbH. Marken- und
   Produktnamen werden nur zur Beschreibung der Kompatibilität genannt und gehören ihren Inhabern.

## Lizenzen

| Teil | Lizenz |
|---|---|
| Hardware (`hardware/`) | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Firmware und Skripte (`firmware/`, `tools/`) | [MIT](LICENSES/MIT.txt) |
| Dokumentation und Bilder (`docs/`, READMEs) | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

Die Ersatz-Drucksensorplatine baut auf der Idee aus dem Thread
[477458 auf mikrocontroller.net](https://www.mikrocontroller.net/topic/477458) auf
(Board V4, Daniel F.). Dessen Unterlagen sind nicht Teil dieses Repositories.
