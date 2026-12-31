# ESPHome-Firmware

> ⚠️ Netzspannung, nicht normgeprüft: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

Konfiguration für das ESP32-S3-Modul (ESP32-S3-WROOM-1U-N8) auf der Hauptplatine v1.0. Sie ist in Pakete aufgeteilt, damit sich einzelne
Teile leicht austauschen lassen:

| Datei | Inhalt |
|---|---|
| `avent-p300.yaml` | Hauptdatei, bindet die Pakete ein |
| `inbetriebnahme-druck.yaml` | Testfirmware für die Drucksensorplatine, ohne WLAN, Log über USB |
| `inbetriebnahme-abluft.yaml` | Testfirmware für die Abluft-Sensorplatine, ohne WLAN, Log über USB |
| `packages/basis.yaml` | ESP32-S3, WLAN mit Notfall-Hotspot, Home-Assistant-API, OTA, Log über USB, Status-LEDs |
| `packages/luefter.yaml` | 2 Lüfter (PWM IO4/IO5), Tacho (IO6/IO7), Störungserkennung |
| `packages/temperatur.yaml` | NTC T1–T4 über MCP3208 (SPI IO12–IO15), Fühlerstörung |
| `packages/druck.yaml` | 2 × SDP810 über TCA9548A an J7 (I²C-Bus 2, IO10/IO11): Druckverlust über den Wärmetauscher, Zu- und Abluft, in Pa |
| `packages/abluft.yaml` | Abluft-Sensorplatine an J13 (I²C-Bus 1, IO8/IO9): SHT40, SGP41, SCD41 |
| `packages/relais.yaml` | Bypass (K1/K2 IO16/IO17, gegenseitig verriegelt) als Klappe, K3/K4 (IO18/IO21) als Schalter |
| `packages/regelung.yaml` | Lüfterstufen 0–5, Bypass-Automatik, Frostschutz, Fehler-LED |
| `packages/filter.yaml`, `packages/filterpruefung.h` | [Filterwarnung](#filterwarnung) über den Druckverlust am Wärmetauscher |
| `avent-p300-waesche.yaml`, `optional/waesche.yaml` | Optional: [Wäsche trocknen](#optional-wäsche-trocknen), zwei Klappen zum Trockenraum an K3 |

**Stand:** Die Firmware läuft seit Dezember 2026 auf der Anlage des Autors (ESPHome 2026.11): Lüfter, Drehzahlen,
Temperaturen, Druckverlust über den Wärmetauscher und die Abluft-Sensorplatine (SHT40, SGP41) funktionieren. Werte mit `PRÜFEN` (PWM-Frequenz, Basis-Tastgrad,
Laufzeit des Bypass-Motors) sind weiterhin Annahmen.
Filterwarnung: Die Referenzmessung ist an der Anlage durchgelaufen, die Prüfung ist aktiv (2026-12-28: Außenluft 104 %,
Abluft 101 %). Ob die Warnung bei einem vollen Filter rechtzeitig kommt, muss sich noch zeigen.
Noch nicht umgesetzt: Konstantvolumenstrom über den Differenzdruck, Vorheizregister.

<p align="center">
  <img src="../../docs/bilder/esphome-weboberflaeche.png" width="360"
       alt="Weboberfläche der ESPHome-Firmware mit allen Sensoren, Lüftern, Bypass und Einstellungen">
  <br><em>Weboberfläche unter http://avent-p300.local (Aufnahme noch ohne Abluft-Sensorplatine, daher „NA“)</em>
</p>

## Erste Inbetriebnahme

1. `secrets.yaml.example` nach `secrets.yaml` kopieren und ausfüllen (WLAN, Passwörter, API-Schlüssel).
2. USB-C-Buchse J14 der Platine mit dem PC verbinden und flashen: `esphome run avent-p300.yaml`.
   Ein fabrikneues Modul startet meist direkt im Download-Modus. Sonst **BOOT** (SW1) gedrückt halten,
   **RESET** (SW2) kurz drücken, BOOT loslassen.
   Die 230-V-Seite muss dafür nicht angeschlossen sein; sie darf es aber (D1 trennt USB- und Netzteil-5-V).
   Log-Ausgabe kommt ebenfalls über USB (`esphome logs`); UART0 liegt zusätzlich an J16.
3. Danach geht jedes Update per WLAN (OTA).

## Lüfterstufen

Schieberegler „Lüfterstufe“ von 0 bis 5. Die Prozentwerte beziehen sich auf „Basis-Tastgrad Stufe 3“ (Voreinstellung 50 %):

| Stufe | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Tastgrad in % der Basis | aus | 70 | 85 | 100 | 115 | 130 |
| Stufe des Originals | – | 1 | – | 2 | – | 3 |

## Lüfterstörung

Soll ein Lüfter laufen, dreht aber 60 Sekunden lang nicht (unter 200 min⁻¹), schaltet die Firmware beide Lüfter ab.
„Störung Lüfter“ und die rote LED bleiben an, auch ein Wechsel der Lüfterstufe startet die Lüfter dann nicht. Nach dem
Beheben **„Lüfterstörung quittieren“** drücken, die Anlage läuft auf der eingestellten Stufe weiter. Ein Neustart
quittiert ebenfalls. Steht der Lüfter immer noch, kommt die Störung nach einer Minute wieder.

## Luftqualität

„Luftqualität“ übersetzt die Indizes des SGP41 (Abluft-Sensorplatine) in Worte. Es zählt der schlechtere der beiden
Werte; ist es der NOx-Index, steht „(Verbrennungsgase)“ dabei. In der ersten Stunde nach dem Start steht dort „lernt noch“.

| Anzeige | VOC-Index | NOx-Index |
|---|---|---|
| gut | unter 80 | 1–19 |
| normal | 80–149 | 1–19 |
| erhöht | 150–249 | 20–149 |
| schlecht | ab 250 | ab 150 |

Die Grenzen sind Annahmen (**PRÜFEN**). Beide Indizes vergleichen nur mit den letzten Tagen und ersetzen keine
CO₂-Messung.

## Filterwarnung

Braucht die Drucksensorplatine. Der Wärmetauscher dient als Messblende: Setzt sich ein Filter zu, strömt bei gleicher
Drehzahl weniger Luft, und der Druckverlust über den Wärmetauscher sinkt. Die Firmware vergleicht ihn je Luftweg mit
einer Referenz, die mit frischen Filtern gemessen wurde.

1. Beide Filter durch neue ersetzen, Gerät schließen, Bypass geschlossen lassen.
2. **„Neue Filter eingesetzt“** drücken. Die Anlage fährt 15 Minuten lang die Stufen 1, 3 und 5 ab und kehrt dann
   zur eingestellten Stufe zurück. Eine Stufe von Hand zu wählen bricht die Messung ab, die alte Referenz bleibt erhalten.
3. „Filterprüfung“ zeigt danach „aktiv“. „Filter Außenluft“ und „Filter Abluft“ zeigen den Druckverlust in Prozent der
   Referenz (100 % = wie neu, Mittelwert über etwa 30 Minuten).

**Nach dem Reinigen den Taster nicht drücken.** Der Wert steigt dann von selbst wieder und zeigt, wie viel das Reinigen
gebracht hat. Eine neue Referenz würde den gebrauchten Filter zu 100 % erklären, und die Warnung käme zu spät.

Liegt ein Wert eine Stunde lang unter „Filterwarnung unter“ (Voreinstellung 70 %, **PRÜFEN**), meldet „Filter … prüfen“
ein Problem. Die rote LED bleibt aus, weil es keine Störung ist. Der Prozentwert ist der Druckverlust, nicht die
Luftmenge; diese sinkt meist weniger stark.

Die Prüfung pausiert bei abgeschalteter Anlage, Frostschutz, nicht geschlossenem Bypass, offenen Zusatzklappen (Erweiterungen),
Lüfterstörung und Drucksensorfehler. Verstellte Ventile verändern den Wert ebenfalls, danach die Referenz neu messen.

## Zeitprogramm in Home Assistant

Der Blueprint [`zeitprogramm.yaml`](../homeassistant/zeitprogramm.yaml) stellt die Lüfterstufe nach einem Wochenplan.
Er läuft in Home Assistant, weil die Hauptplatine v1.0 keine gepufferte Uhr hat. Fällt Home Assistant aus, bleibt die
zuletzt gestellte Stufe. **Noch nicht an der Anlage erprobt.**

1. Einstellungen → Geräte & Dienste → Helfer: einen **Zeitplan** anlegen und die Blöcke in die Wochenansicht ziehen.
   Block anklicken und unter „Zusätzliche Daten“ die Stufe eintragen, zum Beispiel `stufe: 1`.
2. Datei nach `<config>/blueprints/automation/openvent/` kopieren, dann unter Entwicklerwerkzeuge → YAML die
   Automationen neu laden.
3. Einstellungen → Automationen & Szenen → Blueprints: daraus eine Automation erstellen, Zeitplan und „Lüfterstufe“ auswählen.

- Außerhalb der Blöcke gilt die „Normale Stufe“ (3).
- Eine Wahl von Hand gilt bis zum nächsten Umschaltpunkt. Auch ein Neustart von Home Assistant oder eine Änderung am
  Zeitplan stellt die geplante Stufe wieder her.
- Stufe 0 bleibt aus, bis jemand die Anlage von Hand einschaltet. Das Zeitprogramm selbst schaltet nie aus.
- Optional „Wäsche trocknen“ und „Filterprüfung“ auswählen: Das Umschalten wartet dann, bis das Trocknen oder die
  Referenzmessung beendet ist.

## Eigene Erweiterungen

`avent-p300.yaml` enthält nur, was für jede Anlage gilt; K3 und K4 sind dort freie Schalter. Besonderheiten der eigenen
Anlage gehören in ein Paket unter `optional/` und eine eigene Hauptdatei, die `avent-p300.yaml` einbindet. Dafür gibt es
zwei Anknüpfungspunkte in `regelung.yaml`:

- `stufe_mindestens`: vorübergehende Mindeststufe der Lüfter (0 = keine); nach dem Setzen `stufe_anwenden` ausführen.
- `zusatzklappen_offen`: auf `true` setzen, solange zusätzliche Klappen offen sind; die Filterprüfung pausiert dann.

## Optional: Wäsche trocknen

Beispiel für eine Erweiterung: zwei zusätzliche Klappen (Zu- und Abluft) zu einem Raum, in dem Wäsche trocknet.
Geflasht wird dann `esphome run avent-p300-waesche.yaml` statt `avent-p300.yaml`.

**Noch nicht an der Anlage erprobt.**

Anschluss von zwei Belimo LM230A (230 V, Auf/Zu) parallel an J3; Relais K3 muss bestückt sein. Aderfarben und Schaltbild
am eigenen Antrieb prüfen:

| Ader | Anschluss |
|---|---|
| 1 blau | N |
| 2 braun | L dauerhaft (abgesichert) |
| 3 weiß | L über K3, J3 Pin 1–4 |

K3 an öffnet, K3 aus schließt; die Drehrichtung wird am Antrieb eingestellt. Bei Stromausfall bleiben die Klappen stehen
und fahren zu, sobald die Anlage wieder Strom hat.

- **„Wäsche trocknen“** öffnet die Klappen und hebt die Anlage mindestens auf „Lüfterstufe beim Trocknen“ (4). Der
  Schieberegler zeigt weiter die normale Stufe. Wer ihn verstellt, hat Vorrang.
- **Ende** nach „Trocknen höchstens“ (12 h) oder durch Ausschalten, danach gilt wieder die normale Stufe.
- **Pause** mit geschlossenen Klappen bei Frostschutz (die Zuluft ist gedrosselt, im Raum entstünde Unterdruck; weiter
  geht es 15 Minuten danach), stehenden Lüftern und während der Referenzmessung der Filterprüfung.
- „Trocknungsklappen“ zeigt den Sollzustand, die Antriebe melden ihre Stellung nicht zurück.

> ⚠️ Steht im Raum eine **raumluftabhängige** Feuerstätte, kann Unterdruck Abgas in den Raum ziehen (Kohlenmonoxid).
> Dann vorher mit dem Schornsteinfeger klären.

### Automatik in Home Assistant

Der Blueprint [`waesche-trocknen.yaml`](../homeassistant/waesche-trocknen.yaml) vergleicht die **absolute** Feuchte, weil
Außenluft im Sommer einen kühlen Keller auch feuchter machen kann. Er braucht Temperatur und Feuchte im Trockenraum und
von der Außen- oder Zuluft (Sensor oder Wetterdienst).

1. Datei nach `<config>/blueprints/automation/openvent/` kopieren, dann unter Entwicklerwerkzeuge → YAML die
   Automationen neu laden.
2. Einstellungen → Automationen & Szenen → Blueprints: daraus eine Automation erstellen und die Entitäten auswählen.

| | Bedingung (Voreinstellung, **PRÜFEN**) |
|---|---|
| Ein | Raum 10 Minuten über 60 % **und** Außenluft mindestens 1,5 g/m³ trockener |
| Aus | Raum 15 Minuten unter 52 % **oder** Außenluft weniger als 0,5 g/m³ trockener |

Nach Ablauf der Höchstlaufzeit oder dem Ausschalten von Hand startet die Automatik erst wieder, wenn eine der beiden
Einschaltbedingungen neu eintritt.

Ein Ventilator an einer smarten Steckdose (optional) läuft mit, solange die Klappen offen sind. Den Feuchtesensor nicht
direkt neben die Wäsche oder in den Luftstrom hängen.

## Testfirmware Drucksensorplatine (ohne WLAN)

`inbetriebnahme-druck.yaml` prüft die Drucksensorplatine an J7, ohne WLAN, API und OTA. Sie braucht weder
Antenne noch `secrets.yaml` und läuft komplett über USB-C J14:

```
esphome run inbetriebnahme-druck.yaml
```

Alle 2 s steht im Log eine Zeile `[pruefung]`: ob TCA9548A (0x70) und beide SDP810 (0x25, Kanal 0/1) antworten,
ob die ESPHome-Komponente läuft, und die Drücke in Pa (Messung jede Sekunde). Sanft in einen Schlauch pusten:
an P+ muss der Wert positiv werden. FE (rot) leuchtet, solange ein Teil nicht antwortet. Danach wieder
`avent-p300.yaml` per USB aufspielen (die Testfirmware hat kein OTA).

## Testfirmware Abluft-Sensorplatine (ohne WLAN)

`inbetriebnahme-abluft.yaml` prüft auf dieselbe Weise die Abluft-Sensorplatine an J13:

```
esphome run inbetriebnahme-abluft.yaml
```

Die Zeile `[pruefung]` zeigt, ob SHT40 (0x44), SGP41 (0x59) und SCD41 (0x62, normalerweise nicht bestückt) antworten,
und die Messwerte. Beim Anhauchen müssen Feuchte und Temperatur steigen. FE (rot) leuchtet, solange SHT40 oder SGP41
nicht antwortet.

## WLAN nachträglich einrichten oder ändern

Ein Taster ist nicht nötig:

- **Notfall-Hotspot:** Findet der ESP32 das eingestellte WLAN eine Minute lang nicht, öffnet er das Netz
  „Avent P300 Setup“ (Passwort `hotspot_passwort` aus `secrets.yaml`). Mit dem Handy verbinden, auf der
  Einrichtungsseite das neue WLAN eintragen.
- **USB:** Im Browser unter <https://web.esphome.io> „Connect“ → WLAN-Daten eingeben (Improv über USB).
- **Werkseinstellungen:** Schaltfläche „Werkseinstellungen“ in Home Assistant oder im Webinterface.

## Status-LEDs (unten rechts auf der Platine)

| LED | Bedeutung |
|---|---|
| PWR (grün) | 3,3 V vorhanden |
| ST (grün, IO1) | blinkt bei Warnung/Fehler (kein WLAN, keine API-Verbindung), aus = alles gut |
| FE (rot, IO2) | Störung: Lüfter dreht nicht oder Temperaturfühler defekt |
| K1–K4 (gelb) | Relaistreiber eingeschaltet (leuchtet auch bei unbestücktem K3/K4) |
