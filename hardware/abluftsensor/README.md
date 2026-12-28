# OpenVent P300 – Abluftsensor (v1.0, I²C)

> ⚠️ Im eigenen Gerät erprobt, aber nicht normgeprüft: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Die Sensorplatine selbst führt nur 5 V / 3,3 V, wird aber im Lüftungsgerät eingebaut.

Kleine Sensorplatine (**45 × 25 mm**) für die Abluft, angeschlossen über ca. 30 cm Kabel an **J13** der Hauptplatine.
Alle drei Sensoren sind optional. **Standard: SHT40 und SGP41 bestückt, SCD41 (U4) nicht bestückt** – er kostet
allein ca. 40–65 € und war bei JLCPCB/LCSC zuletzt nicht am Lager. Footprint und Entkopplung bleiben auf der
Platine, der SCD41 kann später von Hand (Heißluft/Reflow) nachgerüstet werden.

| Ref. | Sensor | misst | I²C | Bemerkung |
|---|---|---|---|---|
| U2 | Sensirion **SHT40-AD1B** | Temperatur, Feuchte | 0x44 | hinter einem Frässchlitz, thermisch vom Rest getrennt |
| U3 | Sensirion **SGP41-D-R4** | VOC- und NOx-Index | 0x59 | nutzt Feuchte/Temperatur des SHT40 zur Kompensation |
| U4 | Sensirion **SCD41-D-R2** | CO₂ (photoakustisch) | 0x62 | **nicht bestückt** (DNP); zieht bei jeder Messung kurz ca. 205 mA, deutlich das teuerste Teil |

Schaltplan `Abluftsensor.kicad_sch` (ERC 0), Leiterplatte `Abluftsensor.kicad_pcb` (DRC 0 Fehler, 0 offen, nur
Silkscreen-Warnungen). Beide wurden direkt in KiCad (über den KiCad-MCP-Server) angelegt, nicht per Skript – Änderungen
also in KiCad machen. Footprint SGP41: `lib/Abluftsensor.pretty/Sensirion_SGP41_DFN-6_2.44x2.44mm_P0.8mm` nach
Datenblatt V1.0 Fig. 18 (erzeugt mit `tools/gen_sgp41_footprint.py`, KiCad 10 bringt keinen mit).

## Stand

**2026-12-28:** gefertigt, am Tisch an der Hauptplatine geprüft und danach im Gerät an J13 eingebaut. SHT40 und SGP41
antworten und liefern Werte, der SCD41 ist nicht bestückt. Messwerte etwa 30 min nach dem Start, Lüfterstufe 1:

| Messwert | Wert |
|---|---|
| Temperatur (SHT40) | 20,1 °C |
| Relative Feuchte (SHT40) | 55 % |
| VOC-Index / NOx-Index (SGP41) | 100 / 1 (Normalwerte) |

Offen:

- Der SHT40 zeigt 1,5 K mehr als der NTC T3 in der Abluft (18,6 °C). Die Ursache ist ungeklärt: Eigenerwärmung,
  Einbauort oder Toleranz des NTC. Falls T3 stimmt, liegt die relative Feuchte in der Abluft eher bei 60 %.
- Reaktion auf Feuchte und VOC (Duschen, Kochen) noch nicht geprüft.

## Schaltung

- **Versorgung:** eigener Regler U1 AMS1117-3.3 aus +5 V (J1 Pin 1), C1 10 µF am Eingang, C2 22 µF am Ausgang,
  C6 10 µF + C7 100 nF direkt am SCD41 für dessen Stromspitzen. Damit belasten die Spitzen nicht den 3,3-V-Regler
  des ESP32.
- **JP1 „3V3 extern“** (Lötbrücke, offen): nur schließen, wenn U1 nicht bestückt ist – dann kommen die 3,3 V von
  J13 Pin 5 der Hauptplatine. Nie beides, sonst arbeiten zwei Regler gegeneinander.
- **SGP41** nach Datenblatt Fig. 6: VDD über R3 4,7 Ω mit C4 1 µF, VDDH mit C5 1 µF, Pin 4 und Die-Pad an GND.
- **I²C-Pull-ups** R1/R2 10 kΩ; parallel zu den 4,7 kΩ auf der Hauptplatine ergibt das ca. 3,2 kΩ – passend für 30 cm Kabel
  bei 100 kHz.

## J1 — Anschluss an J13 der Hauptplatine

Molex KK 254, 5-polig, **1:1** verbunden (Pin 1 auf Pin 1):

| Pin | Signal |
|---|---|
| 1 | +5 V |
| 2 | SDA |
| 3 | SCL |
| 4 | GND |
| 5 | 3,3 V der Hauptplatine (nur über JP1 genutzt) |

Nicht an J7 (Drucksensor, 4-polig) stecken.

## Aufbau und Einbau

- **Layout:** links Befestigung (2 × M3) und zwei Schlitze für einen Kabelbinder als Zugentlastung, dann J1, Regler,
  SGP41 (oben) und SCD41. Rechts hinter dem 1-mm-Frässchlitz sitzen SHT40, C3 und die Pull-ups; über die Brücke oberhalb
  des Schlitzes laufen nur +3,3 V, SDA, SCL und GND (Unterseite unter dem Schlitzende kupferfrei).
- **Einbauort:** im Abluftstrom (Luft aus den Räumen, vor dem Wärmetauscher), Sensoröffnungen frei, nicht im direkten
  Licht (SGP41). Kein Kondenswasser: SGP41 und SHT40 vertragen keine Betauung (SGP41: max. 90 % r. F.).
- **Nicht lackieren** und nicht vergießen; Platine nach der Bestückung nicht waschen (SGP41-Datenblatt).
- Der SHT40 misst die Temperatur auf der Platine; Eigenerwärmung durch Regler und SCD41 ist durch den Schlitz klein,
  aber nicht null. Ggf. in ESPHome mit einem Offset gegen ein Referenzthermometer abgleichen.

## ESPHome

Paket [`firmware/esphome/packages/abluft.yaml`](../../firmware/esphome/packages/abluft.yaml) (I²C-Bus 1, IO8/IO9).
Nicht bestückte Sensoren dort auskommentieren.
Zur Inbetriebnahme ohne WLAN, mit Log über USB: [`inbetriebnahme-abluft.yaml`](../../firmware/esphome/README.md#testfirmware-abluft-sensorplatine-ohne-wlan).

## Fertigung

Dateien in `../fertigung/abluftsensor/`, Vorgehen wie bei der Hauptplatine
([Fertigung bei JLCPCB](../hauptplatine/README.md#fertigung-bei-jlcpcb)). JLCPCB bestückt 13 Teile:
C1–C7, R1–R3, U1 (Basic) und U2 SHT40, U3 SGP41 (Extended). U4 SCD41 ist als „nicht bestücken“ markiert und
steht nicht in der JLCPCB-Stückliste. Wer ihn doch will: DNP-Feld an U4 im Schaltplan entfernen, Stückliste neu
exportieren und `tools/gen_jlcpcb.py` laufen lassen (LCSC C3659294, vorher Bestand prüfen). DFN/LGA-Gehäuse sind
von Hand kaum lötbar – **wer einen Sensor nicht will, streicht ihn in der JLCPCB-Stückliste**, nicht nachträglich
auslöten. In der Bestückungsvorschau von JLCPCB die Drehlage von U1–U3 prüfen (Pin-1-Markierung).

Von Hand: J1, Kabel, Befestigung.

## Einkaufsliste: von Hand bestückte Teile

| Ref. | Anz. | Teil | Hersteller-Nr. |
|---|---|---|---|
| J1 | 1 | Stiftleiste KK 254, 5-polig, gerade | Molex 22-27-2051 |
| Kabel | 2 | Crimpgehäuse KK 254, 5-polig | Molex 22-01-3057 |
| Kabel | 10 | Crimpkontakte KK 254 | Molex 08-50-0114 |
| Kabel | ca. 30 cm | 5 Adern, z. B. AWG 24–26 | beliebig |
| H1, H2 | 2 | Abstandshalter/Schraube M3, Kunststoff | beliebig |

## Offen / vor dem Bestellen prüfen

- Montageort und Befestigung im Gerät sind noch nicht festgelegt (Lochabstand H1–H2 18 mm).
- Platine ist größer als ursprünglich geplant (45 statt 40 mm), damit der SHT40 thermisch abgesetzt werden kann.
