# OpenVent P300 – ESP32-Ersatzsteuerung für die Pluggit Avent P300

**OpenVent P300** ist eine offene Ersatzsteuerung für die Lüftungsanlage **Pluggit Avent P300** (Wohnraumlüftung mit Wärmerückgewinnung).
Die Platine passt mechanisch und elektrisch an die Stelle der Original-Steuerung: gleiche Maße (80 × 128 mm),
gleiche Befestigung, gleiche Stecker (Molex Mini-Fit Jr. für 230 V, KK-254 für Kleinspannung) in gleicher Lage.
Gesteuert wird mit einem ESP32-S3 und [ESPHome](https://esphome.io), eingebunden in Home Assistant.

<p align="center">
  <img src="docs/bilder/PCB_komplett.jpeg" width="720"
       alt="Bestückte Hauptplatine v1.0: ESP32-S3-Modul mit externer Antenne, zwei Relais, Netzteilmodul und Status-LEDs">
</p>

> ⚠️ **Lebensgefahr durch Netzspannung.** Die Platine führt und schaltet 230 V. Bitte vor jeder Verwendung den
> Abschnitt [Sicherheitshinweise und Haftungsausschluss](#sicherheitshinweise-und-haftungsausschluss) lesen.
> Das Projekt ist ein **Hobby-Entwurf ohne Normprüfung** und kein fertiges Produkt.

<details>
<summary><b>🇬🇧 English summary</b></summary>

**OpenVent P300** is an open-source replacement controller for the **Pluggit Avent P300** heat recovery
ventilation unit (MVHR / HRV; German *KWL*, Dutch *WTW*, Italian *VMC*). The board is a drop-in replacement for
the original control board: same size (80 × 128 mm), same mounting holes, same connectors in the same positions.
It runs on an ESP32-S3 with [ESPHome](https://esphome.io) and integrates with Home Assistant.

- **Status:** main board v1.0 is manufactured, installed and running in the author's unit (December 2026).
  The pressure sensor board is manufactured, installed and working.
  The exhaust air sensor board (humidity, VOC, CO₂) and the adapter for the original radio remote are designed
  but not yet manufactured.
- **What's included:** KiCad 10 projects, JLCPCB manufacturing files (Gerber, BOM, CPL), a
  [PDF schematic](hardware/hauptplatine/AventP300-Schaltplan.pdf), ESPHome configuration, 3D-printable parts
  and a reverse-engineering analysis of the original controller in [`docs/`](docs/).
- **Language:** the documentation is in German. Machine translation works well; questions in English are
  welcome in GitHub Discussions.
- **Related project:** [d00616/P300](https://github.com/d00616/P300), developed at almost the same time, is another
  open controller for the P300. It also offers a gateway that adds Wi-Fi while keeping the original control board.
- **Compatibility:** built and tested only on the Pluggit Avent P300. The original manual also covers the
  P300N, P300D and P450, but the P450 is **untested**. This is **not** for the Brink Renovent Excellent
  P300, which is a different unit, nor for the newer Pluggit AP series (AP190/AP310/AP460).

> ⚠️ **Mains voltage (230 V).** This is a hobby design without any safety certification and no CE marking.
> Installation must be done by a qualified electrician. Use entirely at your own risk; see the
> [safety notice and disclaimer](#sicherheitshinweise-und-haftungsausschluss) (German) and the licences.
> Not affiliated with Pluggit GmbH.

</details>

## Was ist drin

| Ordner | Inhalt |
|---|---|
| [`hardware/hauptplatine/`](hardware/hauptplatine/README.md) | KiCad-Projekt der Steuerplatine: ESP32-S3-Modul (externe Antenne), USB-C, 2 Lüfter (PWM/Tacho), 4 NTC über MCP3208, Bypass-Relais, 2 potentialfreie Relais, Mean-Well-Netzteil, Status-LEDs |
| [`hardware/drucksensor/`](hardware/drucksensor/README.md) | Ersatz für die Drucksensorplatine: 2 × Sensirion SDP810 an I²C, ohne Mikrocontroller |
| [`hardware/abluftsensor/`](hardware/abluftsensor/README.md) | optionale Sensorplatine für die Abluft an J13: SHT40 (Feuchte), SGP41 (VOC/NOx), SCD41 (CO₂), jeder Sensor optional |
| [`hardware/fernbedienung/`](hardware/fernbedienung/README.md) | optionaler Adapter für die Original-Funkfernbedienung: steckt auf J15/J16, Step-up 5 → 12 V, Wannenstecker für das alte J9-Kabel. **🛑 v1.0 falsch belegt, nicht nachbauen (kann Schäden verursachen)** |
| [`hardware/nutzen/`](hardware/nutzen/README.md) | Fertigungsnutzen: Drucksensor, Abluftsensor und Fernbedienungs-Adapter als eine JLCPCB-Bestellung (erzeugt mit KiKit). **🛑 Enthält den fehlerhaften Adapter v1.0, so nicht bestellen** |
| [`hardware/bodenwanne/`](hardware/bodenwanne/README.md) | optionale 3D-gedruckte Bodenwanne für den Betrieb auf dem Tisch |
| [`hardware/antennenhalter/`](hardware/antennenhalter/README.md) | 3D-gedruckter Halter für die WLAN-Antennenbuchse (waagerecht, mit Mutterntasche), wird neben H1 auf die Platinenkante geklemmt |
| [`hardware/fertigung/`](hardware/hauptplatine/README.md#fertigung-bei-jlcpcb) | Gerber, Stückliste und Bestückungsdaten für JLCPCB |
| [`firmware/esphome/`](firmware/esphome/README.md) | ESPHome-Konfiguration |
| [`firmware/homeassistant/`](firmware/homeassistant/) | Blueprints für Home Assistant: [Zeitprogramm](firmware/esphome/README.md#zeitprogramm-in-home-assistant), [Wäsche trocknen](firmware/esphome/README.md#optional-wäsche-trocknen) |
| [`docs/`](docs/) | Analyse der Original-Steuerung, Lüfter, Fehlersuche, Konzept |
| [`tools/`](tools/) | Python-Skripte, die Schaltpläne, den SDP810-Footprint und die JLCPCB-Dateien erzeugen |

## Stand

- **Hauptplatine v1.0 ist gefertigt, im Gerät eingebaut und läuft** (Stand 2026-12-03); Inbetriebnahme im
  [README der Hauptplatine](hardware/hauptplatine/README.md). Firmware-Updates gehen per WLAN (OTA).
- Drucksensorplatine: gefertigt, eingebaut und in Betrieb (Druckverlust über den Wärmetauscher je Luftweg);
  Befestigungslöcher ab 2026-12-15 für M3 statt M4; Testfirmware ohne WLAN: [`firmware/esphome/inbetriebnahme-druck.yaml`](firmware/esphome/README.md#testfirmware-drucksensorplatine-ohne-wlan).
- Abluftsensorplatine: gefertigt und seit 2026-12-28 im Gerät in Betrieb (SHT40 und SGP41, ohne SCD41);
  [erste Messwerte und offene Punkte](hardware/abluftsensor/README.md#stand). Ein Sensor für die Zuluft ist geplant,
  aber noch nicht angeschlossen.
- Fernbedienungs-Adapter: **v1.0 ist fehlerhaft** (12 V und 0 V an J3 vertauscht, kann Funkmodul und ESP32 beschädigen),
  die Platine muss geändert werden; Firmware dafür fehlt
  ([docs/Fernbedienung.md](docs/Fernbedienung.md)).
- Weiterhin **kein geprüftes Produkt** (keine Normprüfung, siehe Sicherheitshinweise). Offene Punkte stehen in den
  READMEs der Platinen („Annahmen aus dem Entwurf“).
- Firmware: Grundfunktionen und [Filterwarnung](firmware/esphome/README.md#filterwarnung) vorhanden, Regelung über Differenzdruck fehlt noch.

<p align="center">
  <img src="docs/bilder/eingebaut.jpeg" width="480"
       alt="Hauptplatine und darunter die Drucksensorplatine, eingebaut in der Pluggit Avent P300; die Messschläuche zum Wärmetauscher sind angeschlossen">
  <br><em>Eingebaut in der Pluggit Avent P300: oben die Hauptplatine, darunter die Drucksensorplatine</em>
</p>

<p align="center">
  <img src="docs/bilder/esphome-weboberflaeche.png" width="360"
       alt="Weboberfläche der ESPHome-Firmware: Drehzahlen, Druckverlust über den Wärmetauscher, Temperaturen T1–T4, Lüfterstufe, Bypass und Einstellungen">
  <br><em>Weboberfläche der Firmware im Betrieb (Stufe 1; Aufnahme noch ohne Abluft-Sensorplatine, daher „NA“)</em>
</p>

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

## Passende Geräte und verwandte Projekte

- **Gebaut und erprobt für die Pluggit Avent P300.** Die Betriebsanleitung gilt auch für P300N, P300D und
  P450; ob die Platine in die **P450** passt, ist **nicht geprüft**. Rückmeldungen dazu gern in den
  Discussions.
- **Nicht passend:** die *Brink Renovent Excellent P300* ist trotz des gleichen Namensteils ein anderes Gerät.
  Auch die neuere Pluggit-AP-Reihe (AP190/AP310/AP460, Modbus TCP) hat eine andere Steuerung.
- **Fast zeitgleich entstanden:** [d00616/P300](https://github.com/d00616/P300) ist ebenfalls eine offene Steuerung
  für die P300, mit eigener Platine (AVR und ESP32-C6), eigener Weboberfläche und Zeitprogrammen. Dort gibt es auch ein
  **Gateway**, das die Original-Steuerung behält und nur um WLAN und Home Assistant ergänzt, dazu eine ausführliche
  Beschreibung des [Fernbedienungs-Protokolls](https://github.com/d00616/P300/blob/HEAD/docs/modbus.md).
- **Vorgänger:** [herrfrei/pluggit-ctrl](https://github.com/herrfrei/pluggit-ctrl) ist eine ältere
  Ersatzsteuerung auf Arduino-Mega-Basis für P300/P450.
- **Diskussionen:** FHEM-Forum „Steuerung Pluggit Avent P300 / P450“
  ([Thread 85116](https://forum.fhem.de/index.php?topic=85116)),
  mikrocontroller.net [Thread 477458](https://www.mikrocontroller.net/topic/477458) (Drucksensorplatine).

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
