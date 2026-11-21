# ESPHome-Firmware

> ⚠️ Netzspannung, ungeprüfter Entwurf: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

Konfiguration für das ESP32-DevKitC auf der Hauptplatine. Sie ist in Pakete aufgeteilt, damit sich einzelne
Teile leicht austauschen lassen:

| Datei | Inhalt |
|---|---|
| `avent-p300.yaml` | Hauptdatei, bindet die Pakete ein |
| `packages/basis.yaml` | ESP32, WLAN mit Notfall-Hotspot, Home-Assistant-API, OTA, Status-LEDs |
| `packages/luefter.yaml` | 2 Lüfter (PWM IO25/IO26), Tacho (IO27/IO13), Störungserkennung |
| `packages/temperatur.yaml` | NTC T1–T4 über MCP3208 (SPI), Fühlerstörung |
| `packages/druck.yaml` | 2 × SDP810 über TCA9548A an J7 (I²C-Bus 2) |
| `packages/feuchte.yaml` | SHT31 an J13 (I²C-Bus 1) |
| `packages/relais.yaml` | Bypass (K1/K2, gegenseitig verriegelt) als Klappe, K3/K4 als Schalter |
| `packages/regelung.yaml` | Lüfterstufen, Bypass-Automatik, Frostschutz, Fehler-LED |

**Stand: Entwurf.** Die Konfiguration ist mit ESPHome 2026.11 geprüft (`esphome config`), aber noch nicht am
Gerät getestet. Werte mit `PRÜFEN` (PWM-Frequenz, Basis-Tastgrad, Laufzeit des Bypass-Motors) sind Annahmen.
Noch nicht umgesetzt: Konstantvolumenstrom über den Differenzdruck, Kalibrierung, Vorheizregister.

## Erste Inbetriebnahme

1. `secrets.yaml.example` nach `secrets.yaml` kopieren und ausfüllen (WLAN, Passwörter, API-Schlüssel).
2. DevKit per USB anschließen und flashen: `esphome run avent-p300.yaml`.
   Die 230-V-Seite muss dafür nicht angeschlossen sein (D1 trennt USB- und Platinen-5-V).
3. Danach geht jedes Update per WLAN (OTA).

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
| ST (grün, IO14) | blinkt bei Warnung/Fehler (kein WLAN, keine API-Verbindung), aus = alles gut |
| FE (rot, IO12) | Störung: Lüfter dreht nicht oder Temperaturfühler defekt |
| K1–K4 (gelb) | Relaistreiber eingeschaltet (leuchtet auch bei unbestücktem K3/K4) |
