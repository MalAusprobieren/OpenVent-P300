# OpenVent P300 – Drucksensorplatine (v1.1, digital, I²C)

> ⚠️ Netzspannung, nicht normgeprüft: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

Ersatz für das Drucksensorboard V4 aus <https://www.mikrocontroller.net/topic/477458> (die V4-Unterlagen selbst
liegen nicht im Repository). Gleiche Maße **80 × 40 mm**, gleiche Lage der Sensoren, von K1 und der Befestigungslöcher für M3 (Ø 3,2 mm)
(H1/H2 in den Ecken einer Längsseite, Mitte 4 mm von beiden Rändern; H3 mittig auf der anderen Längsseite, 4 mm vom Rand).

**Kein Mikrocontroller, kein Analogteil mehr:** die zwei Sensirion SDP810-500Pa hängen über einen I²C-Umschalter
TCA9548A direkt am ESP32 der neuen Steuerung (beide Sensoren haben die feste Adresse 0x25).

Schaltplan `Drucksensor.kicad_sch` (ERC 0, erzeugt mit `tools/gen_drucksensor.py`), Leiterplatte
`Drucksensor.kicad_pcb` (DRC 0 Fehler, 0 offen, 2 Silkscreen-Warnungen), GND-Fläche auf beiden Lagen, um die Befestigungslöcher Ø ≈ 10 mm
kupferfrei (Schraubenkopf/Scheibe). Footprint der Sensoren:
`lib/Drucksensor.pretty/Sensirion_SDP81x` (aus Datenblatt Fig. 3, erzeugt mit `tools/gen_sdp81x_footprint.py`).

Beschriftung: „OpenVent P300 / Drucksensor v1.1 / CERN-OHL-S-2.0 2026-11“ am linken Rand, Platzhalter
`JLCJLCJLCJLC` für die JLCPCB-Auftragsnummer, Open-Source-Hardware-Logo auf der Unterseite.

**Stand (2026-12-14):** gefertigt und am Tisch an der Hauptplatine getestet: TCA9548A und beide SDP810
antworten, Nullpunkt ±0,05 Pa, beide Sensoren reagieren auf Druck. Im Gerät eingebaut und in Betrieb.
Die Befestigungslöcher waren in v1.0 für M4 (Ø 4,3 mm) ausgelegt, die Gewindebolzen im Gehäuse sind aber M3; seit
2026-12-15 sind sie auf Ø 3,2 mm geändert (v1.1, Lage unverändert).

> **Achtung:** Die Fertigungsdateien in `../fertigung/drucksensor/` und `../fertigung/nutzen/` sind noch von v1.0
> (Befestigungslöcher Ø 4,3 mm), die Dateien für v1.1 folgen.

## K1 — ACHTUNG neue Belegung

| Pin | V4 (Original-Steuerung) | neu |
|---|---|---|
| 1 | +12 V | +3V3 |
| 2 | Signal 1 (0–10 V) | SDA |
| 3 | Signal 2 (0–10 V) | SCL |
| 4 | 0 V | GND |

Nur mit der neuen Hauptplatine (J7) verwenden — an der Original-Steuerung lägen 12 V an 3,3-V-Bauteilen.
Auf der Platine steht der Hinweis im Bestückungsdruck.

## ESPHome

Fertige Konfiguration: [`firmware/esphome/packages/druck.yaml`](../../firmware/esphome/packages/druck.yaml)
(I²C-Bus 2 an J7: GPIO10 SDA, GPIO11 SCL; TCA9548A 0x70, Kanal 0 = S1, Kanal 1 = S2; Ausgabe in Pa).
Zur Inbetriebnahme ohne WLAN, mit Log über USB: [`inbetriebnahme-druck.yaml`](../../firmware/esphome/README.md#testfirmware-drucksensorplatine-ohne-wlan).

Das V4-Programm teilte den Rohwert durch 56 statt 60 (Korrektur für ≈ 1 m 4-mm-Schlauch) — bei Bedarf mit
`filters: - multiply: 1.07` nachbilden. Zeigt ein Druck negativ, sind die Schläuche P+/P- vertauscht: umstecken oder
`multiply: -1`.

## Fertigung

Siehe [`../hauptplatine/README.md`](../hauptplatine/README.md#fertigung-bei-jlcpcb), Abschnitt „Fertigung bei JLCPCB" — Dateien in `../fertigung/drucksensor/`.
JLCPCB bestückt C1–C4, R1–R7 (Basic) und U1 TCA9548APWR (Extended). Von Hand: K1 und die beiden SDP810.
S1/S2 sind im Schaltplan als „nicht bestücken“ markiert: die SDP810 werden von der bisherigen Drucksensorplatine
(V4) übernommen. Wer keine hat, kauft sie neu (Einkaufsliste).

## Einkaufsliste: von Hand bestückte Teile

| Ref. | Anz. | Teil | Hersteller-Nr. | Bezug (Beispiel) | ca. € |
|---|---|---|---|---|---|
| S1, S2 | 2 | Differenzdrucksensor ±500 Pa, I²C (entfällt, wenn von der V4-Platine übernommen) | Sensirion **SDP810-500PA** (1-101532-01) | TME SDP810-500PA, DigiKey 1649-1074-ND | 22–29 |
| K1 | 1 | Stiftleiste 1 × 4, RM 2,54 (z. B. TE 640456-4 wie V4) | beliebig | TME 640456-4 | 0,30 |

Preis/Verfügbarkeit: DigiKey Stand 2026-11-21 (netto, 1 Stück); TME Stand 2026-12-03 (SDP810-500PA ab Lager,
netto ca. 23 USD ab 20 Stück, bei 1 Stück etwas mehr). Die SMD-Teile bestückt JLCPCB.

## Vor dem Bestellen prüfen

| Punkt | Warum |
|---|---|
| Schraublöcher der SDP810 | Im Footprint Ø 3,0 mm bei ±12 mm. Mit der V4-Platine vergleichen (Schrauben oder nur Clips?). |
| Lage K1/Sensoren | Aus den Platinenausdrucken V4 übernommen; mit einer V4-Platine oder dem Gehäuse abgleichen. |
| Schlauchanschlüsse | Ausrichtung High/Low der Sensoren wie V4 (Footprint: Pins oben, gedreht 270°). |
