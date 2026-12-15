# ESPHome-Firmware

> ⚠️ Netzspannung, nicht normgeprüft: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

Konfiguration für das ESP32-S3-Modul (ESP32-S3-WROOM-1U-N8) auf der Hauptplatine v1.0. Sie ist in Pakete aufgeteilt, damit sich einzelne
Teile leicht austauschen lassen:

| Datei | Inhalt |
|---|---|
| `avent-p300.yaml` | Hauptdatei, bindet die Pakete ein |
| `inbetriebnahme-druck.yaml` | Testfirmware für die Drucksensorplatine, ohne WLAN, Log über USB |
| `packages/basis.yaml` | ESP32-S3, WLAN mit Notfall-Hotspot, Home-Assistant-API, OTA, Log über USB, Status-LEDs |
| `packages/luefter.yaml` | 2 Lüfter (PWM IO4/IO5), Tacho (IO6/IO7), Störungserkennung |
| `packages/temperatur.yaml` | NTC T1–T4 über MCP3208 (SPI IO12–IO15), Fühlerstörung |
| `packages/druck.yaml` | 2 × SDP810 über TCA9548A an J7 (I²C-Bus 2, IO10/IO11): Druckverlust über den Wärmetauscher, Zu- und Abluft, in Pa |
| `packages/abluft.yaml` | Abluft-Sensorplatine an J13 (I²C-Bus 1, IO8/IO9): SHT40, SGP41, SCD41 |
| `packages/relais.yaml` | Bypass (K1/K2 IO16/IO17, gegenseitig verriegelt) als Klappe, K3/K4 (IO18/IO21) als Schalter |
| `packages/regelung.yaml` | Lüfterstufen, Bypass-Automatik, Frostschutz, Fehler-LED |

**Stand:** Die Firmware läuft seit Dezember 2026 auf der Anlage des Autors (ESPHome 2026.11): Lüfter, Drehzahlen,
Temperaturen und Druckverlust über den Wärmetauscher funktionieren. Werte mit `PRÜFEN` (PWM-Frequenz, Basis-Tastgrad,
Laufzeit des Bypass-Motors) sind weiterhin Annahmen.
Noch nicht umgesetzt: Konstantvolumenstrom über den Differenzdruck, Kalibrierung, Vorheizregister.

<p align="center">
  <img src="../../docs/bilder/esphome-weboberflaeche.png" width="360"
       alt="Weboberfläche der ESPHome-Firmware mit allen Sensoren, Lüftern, Bypass und Einstellungen">
  <br><em>Weboberfläche unter http://avent-p300.local (Abluft-Sensorplatine nicht angeschlossen, daher „NA“)</em>
</p>

## Erste Inbetriebnahme

1. `secrets.yaml.example` nach `secrets.yaml` kopieren und ausfüllen (WLAN, Passwörter, API-Schlüssel).
2. USB-C-Buchse J14 der Platine mit dem PC verbinden und flashen: `esphome run avent-p300.yaml`.
   Ein fabrikneues Modul startet meist direkt im Download-Modus. Sonst **BOOT** (SW1) gedrückt halten,
   **RESET** (SW2) kurz drücken, BOOT loslassen.
   Die 230-V-Seite muss dafür nicht angeschlossen sein; sie darf es aber (D1 trennt USB- und Netzteil-5-V).
   Log-Ausgabe kommt ebenfalls über USB (`esphome logs`); UART0 liegt zusätzlich an J16.
3. Danach geht jedes Update per WLAN (OTA).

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
