# OpenVent P300 – Steuerplatine (v1.0)

> ⚠️ Netzspannung, nicht normgeprüft: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

`AventP300.kicad_pro` öffnen (KiCad 10). Schaltplan: `AventP300.kicad_sch` (ERC: 0 Meldungen), ohne KiCad als PDF:
[`AventP300-Schaltplan.pdf`](AventP300-Schaltplan.pdf).
Leiterplatte `AventP300.kicad_pcb`: **80 × 128 mm wie das Original** (nachgemessen), 4 Bohrungen 3,5 mm für M3 in den Ecken, Lochraster 118 × 70 mm (Mittelpunkt 5 mm von
beiden Rändern). Im Editor quer liegend (128 × 80 mm, gegenüber dem Foto 90° gegen den Uhrzeigersinn gedreht:
230 V oben rechts, Stecker J4–J13 links).

**Stand 2026-12-03: v1.0 gefertigt (JLCPCB, 2026-11-26 bestellt), bestückt und im Gerät eingebaut – läuft.**
DRC ohne Fehler und ohne offene Verbindungen (nur die gewollte Courtyard-Überlappung J5/J6 und Siebdruck-Warnungen),
Luft- und Kriechstrecken nachgemessen (siehe unten).

Inbetriebnahme, wie sie gelaufen ist:
1. Nur JLCPCB-bestückt, per USB-C versorgt: ESP32-S3 meldet sich als COM-Port, ESPHome per USB geflasht.
2. WLAN, Home-Assistant-API (verschlüsselt) und OTA-Updates funktionieren; Pinbelegung der Firmware gegen das
   Modul-Symbol geprüft.
3. Relais-Ansteuerung (LEDs K1–K4 schalten mit) und Lüfter-PWM an J4 gemessen.
4. Handbestückung, Einbau ins Gerät, Betrieb.

Der WLAN-Pigtail wird mit dem 3D-gedruckten [Antennenhalter](../antennenhalter/README.md) an der Platinenkante neben
H1 befestigt.

Die neue Drucksensorplatine (2 × SDP810, I²C) liegt in [`../drucksensor/`](../drucksensor/README.md).
Fertigungsdaten für JLCPCB: [`../fertigung/`](#fertigung-bei-jlcpcb). Firmware: [`firmware/esphome/`](../../firmware/esphome/README.md).

## Was gegenüber dem ersten Entwurf geändert wurde

Der erste Entwurf (DevKit auf Buchsenleisten, HLK-PM01) wurde nie gefertigt; v1.0 ist die erste Fertigung.

- **ESP32-S3-Modul direkt auf der Platine** (ESP32-S3-WROOM-1U-N8, externe Antenne über u.FL) statt DevKit auf
  Buchsenleisten: flacher, keine Steckkontakte, Antenne außerhalb des Blechgehäuses möglich. JLCPCB bestückt es mit.
- **USB-C J14** mit Daten (Flashen und Log direkt am S3) und 5-V-Einspeisung; Taster BOOT/RESET; UART J16 (unbestückt).
- **Netzteil Mean Well IRM-05-5** (5 W / 1 A) statt HLK-PM01, C1 470 µF, D1 SS34, eigener 3,3-V-Regler AMS1117.
- **J13 5-polig** mit +5V für die Abluft-Sensorplatine (SHT40/SGP41/SCD41).
- **Frässchlitz endet 3 mm vor dem Rand**, Montagelöcher ohne Kupfer, H2 mit Kontakt über R‖C (unbestückt).
- J5/J6 lückenlos im 2,54-mm-Raster; Widerstandsfeld nach Funktion geordnet; JLCPCB-Regeldatei.
- Beschriftung: Projektname, „v1.0“, Lizenz und Datum unten links auf der Oberseite, Warnung „230 V~ LEBENSGEFAHR“
  im Netzteil-/Relaisbereich, Open-Source-Hardware-Logo auf der Unterseite, Platzhalter `JLCJLCJLCJLC` für die
  JLCPCB-Auftragsnummer.

## Anordnung (nach Foto der Originalplatine, [`docs/bilder/originalplatine-oben.jpeg`](../../docs/bilder/originalplatine-oben.jpeg))

Die Richtungsangaben beziehen sich auf den **KiCad-Editor** (Platine quer).

- **Linker Rand, Kleinspannung:** die KK-254-Stecker wie Original — J4 (Lüfter), J5 + J6 (NTC, ein durchgehendes
  2,54-mm-Raster), J7 (Drucksensor, jetzt I²C), J8 (Zusatz), J13 (Abluft-Sensorplatine); J12 = I²C-Erweiterung.
- **Oberkante links:** USB-C J14 mit D1, CC-Widerständen R38/R39 und (unbestückt) ESD-Schutz U5; daneben J15
  (KK 2-pol., unbestückt) als alternative 5-V-Einspeisung.
- **Mitte links:** ESP32-S3-Modul U1, die Antennenbuchse zeigt nach oben. Darüber MCP3208 (U3) mit NTC-Netzwerk
  (R17–R20, C4–C7) zwischen den NTC-Steckern und dem Wandler, UART J16 („UART GND TX RX“), 3,3-V-Regler U4.
  Links unten die Lüfteransteuerung (HEF4093 U2, Q1/Q2, R1–R14, C3), unter dem Modul die Taster BOOT (SW1) und
  RESET (SW2).
- **Mitte:** 4 × Finder 34.51 liegend nebeneinander — Spule unten (Treiber, Kleinspannung), Kontakte oben (230 V).
  K1/K2 = Bypass Sommer/Winter (an J2), K3/K4 = potentialfreie Ausgänge an J3 wie Original.
  **K3/K4 und J3 dürfen unbestückt bleiben**; ihre SMD-Treiber bestückt JLCPCB für Cent-Beträge mit.
- **Status-LEDs** (unten rechts, beschriftet): PWR grün (3,3 V), ST grün (IO1, ESPHome-Statusanzeige),
  FE rot (IO2, Störung), K1–K4 gelb parallel zu den Relaistreibern. Alle 0805, ca. 1 mA, JLCPCB-Basic.
- **230 V (rechts oben):** Mini-Fit Jr. am oberen Rand wie Original, Reihenfolge J3 (2×3) | J2 (2×4) | J1 (2×1),
  Rastnasen zum Platinenrand. Sicherung F1, Varistor RV1, darunter das Netzteil PS1 (AC oben, 5 V unten).
- **Trennung:** L-förmiger Frässchlitz (1,5 mm breit) zwischen Kleinspannung und dem Stecker-/Relaiskontaktbereich
  und unter allen vier Relais zwischen Spule und Kontakten. Er endet 3 mm vor der Oberkante (Steg für die
  Stabilität). Sperrflächen (keine Bahnen/Vias/Kupfer) entlang des Schlitzes, um das Schlitzende und unter dem
  Netzteil zwischen AC- und DC-Seite.
- **Montagelöcher:** GND-Fläche freigestellt. H2 (oben links) liegt im Gerät auf Metall/Schutzleiter und hat einen
  durchkontaktierten Ring, verbunden über R37 (1 MΩ 1206) ‖ C10 (Footprint 1808 für Y2, z. B. 4,7 nF) nach GND —
  beide auf der Rückseite und **standardmäßig unbestückt**.

### Pinbelegung ESP32-S3

| Funktion | GPIO | | Funktion | GPIO |
|---|---|---|---|---|
| PWM Lüfter 1 / 2 | IO4 / IO5 | | Relais K1 / K2 / K3 / K4 | IO16 / IO17 / IO18 / IO21 |
| Tacho 1 / 2 | IO6 / IO7 | | LED STATUS / FEHLER | IO1 / IO2 |
| I²C-Bus 1 SDA / SCL (J12, J13) | IO8 / IO9 | | USB D− / D+ (J14) | IO19 / IO20 |
| I²C-Bus 2 SDA / SCL (J7) | IO10 / IO11 | | UART TX / RX (J16) | IO43 / IO44 |
| SPI SCK / MISO / MOSI / CS (MCP3208) | IO12 / IO13 / IO14 / IO15 | | BOOT-Taster | IO0 |

Strapping-Pins IO0, IO3, IO45, IO46 sind nicht belegt. IO35–IO37 frei (die N8-Ausführung hat kein Octal-PSRAM).

### Steckerbelegung

| Stecker | Belegung |
|---|---|
| J7 Drucksensor | 1 3V3, 2 SDA2, 3 SCL2, 4 GND — Pull-ups auf der Sensorplatine. **Nie die Original-Drucksensorplatine anstecken** (die will 12 V an Pin 1). |
| J13 Abluft-Sensorplatine | 1 +5V, 2 SDA, 3 SCL, 4 GND, 5 3V3 (für einfache Module ohne eigenen Regler) |
| J14 USB-C | Versorgung 5 V und USB 2.0; 2 × 5,1 kΩ an CC1/CC2 → USB-Netzteile liefern nur 5 V |
| J15 (unbestückt) | 1 +5V, 2 GND — alternative Einspeisung, z. B. Hutschienennetzteil |
| J16 UART (unbestückt) | 1 GND, 2 TX, 3 RX (3,3 V) |

## Luft- und Kriechstrecken

Maßstab IEC 60664-1 / 60335-1, 250 V, Überspannungskategorie II, FR-4 (Werkstoffgruppe III) — Werte vor dem
Bestellen in der Norm gegenprüfen.

| Strecke | Ziel | Platine |
|---|---|---|
| Kleinspannung ↔ 230 V, Luftstrecke (verstärkt) | ≥ 3,0 mm | ≥ 5 mm (Sperrflächen) |
| Kleinspannung ↔ 230 V, Kriechstrecke (verstärkt) | ≥ 5,0 mm (VG 2), ≥ 8,0 mm (VG 3, Betauung) | um das Schlitzende am Steg ≈ 9 mm (Kleinspannungs-Kupfer bis x = 154,5, 230-V-Sperrfläche ab x = 163,5); sonst vom Schlitz unterbrochen |
| 230-V-Netze untereinander (L/N, Bypass, K3/K4) | Luftstrecke 1,5 mm (2,5 kV Stoßspannung); Kriechstrecke auf Leiterplatten-Material ≈ 1,25 mm (VG 2) | ≥ 1,5 mm überall (DRC-Regel), an den Mini-Fit-Steckern 1,5 mm in der Reihe / 2,2 mm zwischen den Reihen (wie Original) |

K3/K4 (J3) sind nur durch Grundisolierung von L/N getrennt: **nur Netzspannungskreise schalten, keine
Kleinspannungs-Signale** über J3 führen. Nachmessen nach dem 230-V-Routing: Netzklasse `Netz230V` in einer Kopie auf
8 mm setzen und DRC laufen lassen; alle Treffer zwischen Kleinspannung und 230 V müssen über den Schlitz laufen.

JLCPCB fräst nicht durchkontaktierte Schlitze ab 1,0 mm Breite in der Standardklasse (Kontur auf Edge.Cuts,
Ecken werden mit dem Fräserradius gerundet).

## Stromversorgung

Mean Well **IRM-05-5** (230 V AC → 5 V, 5 W / 1 A). 5-V-Bedarf:

| Verbraucher | typisch | Spitze |
|---|---|---|
| ESP32-S3 über AMS1117 (WLAN-Sendespitzen) | 120–150 mA | ≈ 500 mA |
| Finder 34.51, 5-V-Spule, je ≈ 34 mA (K1/K2 nie gleichzeitig) | 0–34 mA | ≈ 100 mA (3 Relais) |
| Abluft-Sensorplatine (SCD41 + SGP41 + SHT40) | ≈ 20 mA | ≈ 205 mA |
| SDP810 × 2, TCA9548A, MCP3208, HEF4093, LEDs | ≈ 30 mA | ≈ 30 mA |
| **Summe** | **≈ 200–250 mA** | **≈ 840 mA** — unter 1 A, eine Software-Sperre zwischen K3/K4 und K1/K2 ist nicht nötig |

C1 470 µF (Ø 8 mm) puffert die Spitzen. Weitere Stützkondensatoren: C13 10 µF am Reglereingang, C17 22 µF am
Reglerausgang, C15 10 µF + C18 100 nF am Modul, C11 100 nF an J13. Leer vorgesehen: C12 10 µF an J13,
C14 22 µF bei den Relais, C16 zweiter Elko parallel zu C1.

D1 (SS34) speist die 5 V von USB-C in +5V ein und verhindert, dass das Netzteil in den USB-Host zurückspeist —
Netzteil und USB dürfen gleichzeitig angeschlossen sein (Flashen am laufenden Gerät).

## 5-V-Variante (ohne 230-V-Teil)

Die Platine lässt sich ohne Netzspannung betreiben. Es fehlen nur die Relaisfunktionen, also die
**Sommerbypassklappe** und K3/K4.

- **Einspeisung:** USB-C J14 mit einem geprüften USB-C-Steckernetzteil (CE), ≥ 1,5 A, besser 3 A. Nicht an
  PC-USB-Ports (die liefern ohne Aushandlung nur 500 mA). Alternativ J15 (KK 2-pol.) bestücken.
  Über D1 liegen dann ≈ 4,6 V an +5V — für Regler, Sensoren und LEDs ausreichend.
- **Nicht bestücken:** PS1, F1 und Sicherung, RV1, J1, J2, J3, K1–K4. Die SMD-Teile bestückt JLCPCB wie gehabt;
  Relaistreiber und gelbe LEDs schaden ohne Relais nicht.
- **Firmware:** Paket `relais.yaml` und die Bypass-Automatik in `regelung.yaml` weglassen (Anpassung noch offen).

**Lüfterversorgung — Aufgabe einer Elektrofachkraft.** Im Original bekommen die Lüfter ihre 230 V über J2 von der
Steuerplatine. Ohne 230-V-Teil müssen sie im Gerät anders an Netzspannung angeschlossen werden. Das ist ein
Eingriff in die Netzverdrahtung des Geräts und nicht Teil dieses Projekts; es gibt dafür bewusst keinen Schaltplan.
Dabei gilt:

- Der **Türkontakt** muss die Lüfter weiterhin so abschalten wie im Original (er sitzt heute in der
  Zuleitung vor J1). Ohne ihn laufen die Lüfter bei geöffneter Tür weiter.
- Die Lüfter brauchen weiterhin eine passende Absicherung.
- Die Bypassklappe bleibt in ihrer letzten Stellung stehen; im Sommer also ggf. von Hand auf Winterbetrieb stellen
  oder abgeklemmt lassen.

Für die Weitergabe von Platinen ist diese Variante die bevorzugte: Leiterplatte mit JLCPCB-Bestückung, ohne
230-V-Bauteile, gekennzeichnet als „nur für 5-V-Betrieb“.

## 230-V-Leiterbahnen

**Von Hand geroutet** (nicht mit dem Autorouter), alle 1,0 mm breit, ohne Vias. Vorgaben: Breiten 2,5 mm (N und L_F an den Steckern), sonst 1,5–2,0 mm; Bypass-Motor (BYP_S/W) und
K3_NO 0,8 mm, K3/K4-Kontakte und die L-Zuführung zu den Relais 1,0 mm. Relais im 8,4-mm-Raster, damit zwischen den
Kontaktleitungen verschiedener Relais 2,5 mm bleiben. 1,0 mm bei 35 µm Kupfer trägt ≈ 3 A bei 10 °C Erwärmung;
die Lüfter ziehen je ≈ 0,75 A. Netzklassen: `Netz230V` 1,0 mm Bahn / 1,5 mm Abstand (gilt auch für K3/K4),
`Versorgung` 0,6 mm, Rest 0,2 mm / 0,27 mm.

**GND-Fläche:** auf F.Cu und B.Cu über den ganzen Kleinspannungsbereich; sie endet vor den Sperrflächen, im
230-V-Bereich liegt außer den Netzleitungen kein Kupfer. Nach Änderungen in KiCad Füllungen neu berechnen (Taste B).

## Fertigung bei JLCPCB

`hardware/fertigung/hauptplatine/` und `hardware/fertigung/drucksensor/` enthalten je:

- `*-gerber.zip` — Gerber + Bohrdaten (2 Lagen, 1,6 mm, HASL bleifrei).
- `*-JLCPCB-BOM.csv` und `*-JLCPCB-CPL.csv` — für „PCB Assembly“, **Economic, Top Side**.
- `*-bom.csv`, `*-pos.csv` — KiCad-Rohdaten (vollständige Stückliste inkl. Handlöt- und unbestückter Teile).

Im Schaltplan als **DNP** markierte Teile (C10, C12, C14, C16, J15, J16, R37, U5) bleiben leer und erscheinen nicht in
der JLCPCB-Stückliste. Bestückt werden die Teile mit LCSC-Nummer (Tabelle in `tools/kicadsch.py`):

| Teil | LCSC | Klasse |
|---|---|---|
| R 0805 470 / 1k / 2.7k / 4.7k / 5.1k / 10k / 47k / 100k | C17710 / C17513 / C17530 / C17673 / C27834 / C17414 / C17713 / C149504 | Basic |
| C 0805 100n 50 V / 1u / 10u / 22u | C49678 / C28323 / C15850 / C45783 | Basic |
| 1N4148W (SOD-123) | C81598 | Basic |
| SS34 (SMA) | C8678 | Basic |
| MMBT3904 (SOT-23) | C20526 | Basic |
| AMS1117-3.3 (SOT-223) | C6186 | Basic |
| Taster TS-1187A-B-A-B (BOOT, RESET) | C318884 | Basic |
| LED 0805 grün KT-0805G / rot NCD0805R1 / gelb KT-0805Y | C2297 / C84256 / C2296 | Basic |
| ESP32-S3-WROOM-1U-N8 | C2980297 | **Extended** (≈ 3 $ Rüstgebühr) |
| USB-C HRO TYPE-C-31-M-12 | C165948 | **Extended** (≈ 3 $) |
| HEF4093BT (SOIC-14) | C7867 | **Extended** (≈ 3 $) |
| MCP3208-CI/SL (SOIC-16) | C16939 | **Extended** (≈ 3 $) |
| TCA9548APWR (TSSOP-24, Sensorplatine) | C130026 | **Extended** (≈ 3 $) |

Vor dem Bestellen im JLCPCB-Vorschaufenster die **Drehung** prüfen (SOT-23, SOD-123, SOIC und das Modul haben bei
JLCPCB oft Versatz zur KiCad-Bibliothek) und Lagerbestand/Basic-Status nachsehen (LCSC-Nummern Stand 2026-11-22).

**Auftragsnummer:** Alle Platinen tragen den Platzhalter `JLCJLCJLCJLC` auf der Unterseite. JLCPCB druckt die Nummer
nur dann an diese Stelle, wenn im Bestellformular bei „Mark on PCB“ **„Order Number (Specify Position)“** gewählt ist.
Sonst setzt JLCPCB die Nummer an eine beliebige Stelle und der Platzhalter bleibt als Text stehen.

**Regeldatei:** `AventP300.kicad_dru` (erzeugt mit `tools/gen_jlcpcb_rules.py`) enthält die Grenzen der günstigen
JLCPCB-Standardklasse (Bahn/Abstand 0,127 mm, Bohrung ≥ 0,3 mm, Restring, Bohrabstände, Rand 0,3 mm, Siebdruck).
Der DRC prüft damit automatisch gegen die Fertigung. Zusätzlich: GND-Pads von J4, J6, J14, J16 und C2 sind voll
an die Fläche angebunden, weil dort keine zwei Wärmefallen-Stege Platz finden — beim Handlöten von J4/J6/J16 etwas
mehr Hitze geben. Das Modul nutzt den Projekt-Footprint `AventP300:ESP32-S3-WROOM-1U_Drill0.3`
(Thermalvias 0,3 statt 0,2 mm, erzeugt mit `tools/gen_esp32s3_footprint.py`).

Neu erzeugen: mit dem KiCad-MCP-Server `export_bom`, `export_positions`, `export_gerbers` nach
`hardware/fertigung/<platine>/` (bzw. `.../gerber`), dann `python -I tools/gen_jlcpcb.py`.

## Einkaufsliste: von Hand bestückte Teile

Diese Teile bestückt JLCPCB nicht; sie werden selbst gekauft und eingelötet. Die TME-Spalte ist eine erprobte
Bestellung (TME Germany, geliefert 2026-11-28, Preise netto pro Stück bei Kleinmenge); alles außer der Antenne kam
aus einer Hand. Die Warenkorb-Datei unten kostet rund 26 € netto plus Versand (7,90 €). DigiKey-Nummern als
Alternative, nachgesehen am 2026-11-21.
Vor dem Bestellen Datenblatt und Verfügbarkeit prüfen.

Für den Warenkorb bei TME: [`tme-warenkorb.csv`](tme-warenkorb.csv) (Symbol;Menge, nur die Pflichtteile), im
Warenkorb über den Import einer Liste bzw. Datei einfügen.

> **Nicht in der Warenkorb-Datei:** die **WLAN-Antenne** (wird gebraucht, Anschluss RP-SMA-Stecker, siehe
> Tabelle) und die **Verlängerung**. Ob und welche Länge, hängt davon ab, wo die Antenne hin soll (siehe Hinweis
> „Antenne“ unten). Beides passend dazubestellen.

| Ref. | Anz. | Teil | Hersteller-Nr. | TME | DigiKey | € (TME) |
|---|---|---|---|---|---|---|
| PS1 | 1 | AC/DC-Modul 230 V → 5 V, 5 W | Mean Well **IRM-05-5** | IRM-05-5 | – | 6,10 |
| K1, K2 | 2 | Relais 1 × UM, 6 A, Spule 5 V DC | Finder **34.51.7.005.0010** | 34.51.7.005.001 | 2066-34.51.7.005.0010-ND | 6,23 |
| K3, K4 | 0–2 | wie K1 (optional, nur für J3) | Finder 34.51.7.005.0010 | wie oben | wie oben | 6,23 |
| J1 | 1 | Mini-Fit Jr. Stiftleiste 2 × 1, gerade | Molex **39-28-1023** (alt 5566-02A) | MX-5566-02A | WM3800-ND | 0,47 |
| J2 | 1 | Mini-Fit Jr. Stiftleiste 2 × 4, gerade | Molex **39-28-1083** (alt 5566-08A) | MX-5566-08A | – | 0,44 |
| J3 | 0–1 | Mini-Fit Jr. Stiftleiste 2 × 3, gerade (optional) | Molex **39-28-1063** (alt 5566-06A) | MX-5566-06A | WM3802-ND | 0,88 |
| J5 | 1 | KK 254 Stiftleiste 2-pol., gerade, Friction Lock | Molex **22-27-2021** | MX-6410-02A | WM4111-ND | 0,16 |
| J7 | 1 | KK 254 Stiftleiste 4-pol. | Molex **22-27-2041** | MX-6410-04A | WM4113-ND | 0,24 |
| J13 | 1 | KK 254 Stiftleiste 5-pol. | Molex **22-27-2051** | MX-6410-05A | – | 0,35 |
| J6 | 1 | KK 254 Stiftleiste 6-pol. | Molex **22-27-2061** | MX-6410-06A | WM4115-ND | 0,43 |
| J4, J8 | 2 | KK 254 Stiftleiste 8-pol. | Molex **22-27-2081** | MX-6410-08A | WM4117-ND | 0,69 |
| J12 | 0–1 | Stiftleiste 1 × 4, RM 2,54 (optional, I²C-Erweiterung) | beliebig | – | – | – |
| F1 | 1 | Sicherungshalter 5 × 20 mm, offen, für Leiterplatte | Schurter **0031.8201** (OGN) | 0031.8201 | Schurter 0031.8201 | 0,74 |
| – | 0–1 | Schutzkappe für F1 (empfohlen, Berührschutz) | Schurter **0853.0551** | 0853.0551 | – | 0,74 |
| – | 1 | Feinsicherung 5 × 20 mm, träge, **T 2 A** 250 V (Ersatz gleich mitbestellen) | Schurter **0034.3120** (FST) | 0034.3120 | – | 0,41 |
| RV1 | 1 | Varistor 275 V AC, Scheibe 10 mm, RM 7,5 | TDK **S10K275** (B72210S0271K101) | B72210S0271K101 | 495-3786-ND | 0,23 |
| C1 | 1 | Elko 470 µF 10 V, low ESR, radial Ø 8 mm, RM 3,5 | Panasonic **EEU-FC1A471** | EEUFC1A471 | – | 0,38 |
| – | 1 | Pigtail u.FL (IPEX MHF1) → RP-SMA Buchse, 0,1 m, Gehäusedurchführung | Onteck **IPEX-RP-SMA-100** | IPEX-RP-SMA-100 | – | 1,45 |
| – | 0–1 | Verlängerung RP-SMA Stecker → RP-SMA Buchse, 0,5 m **oder** 1 m, je nach Antennenort (optional) | Onteck **SMA-05-0.5** / **SMA-05-1.0** | SMA-05-0.5 / SMA-05-1.0 | – | 2,24 / 2,49 |
| – | 1 | **WLAN-Antenne** 2,4 GHz, Anschluss RP-SMA **Stecker** (wird gebraucht, nicht im Warenkorb) | beliebig, z. B. Delock **12714** (kurz, 1,7–3,7 dBi) | DELOCK-12714 (nicht erprobt) | – | 3–5 |

Optional (unbestückt vorgesehen): J15 KK 254 2-pol. (22-27-2021, TME MX-6410-02A; für den Fernbedienungs-Adapter),
J16 Stiftleiste 1 × 3, C16 Elko wie C1,
R37/C10 auf der Rückseite, U5 USBLC6-2SC6.

Hinweise:

- **Mini-Fit Jr.:** Die Footprints haben keine Bohrungen für Positionierstifte („Pegs“) — eine Ausführung ohne
  Pegs bestellen oder die Stifte abkneifen. Rastnase zum Platinenrand.
- **KK 254:** Die Original-Stecker sind codiert (fehlende Pins, z. B. J8 Pin 6). Passenden Pin an der Stiftleiste
  vor dem Einlöten herausziehen, sonst passt der Kabelbaumstecker nicht.
- **Sicherung:** T 2 A ist ein Platzhalter (Original T 4 A); Wert nach dem tatsächlichen Strom der Lüfter wählen.
- **Antenne:** Die Antenne gehört außerhalb des Blechgehäuses. Kette: u.FL an der Platine → Pigtail (RP-SMA-Buchse
  in der Gehäusewand) → optional Verlängerung → Antenne. Sitzt die Antenne direkt an der Gehäusewand, entfällt die
  Verlängerung; soll sie weiter weg (z. B. aus dem Technikraum heraus), eine Länge wählen, nicht beide. Alles
  **RP-SMA**, nicht normales SMA — die Stecker lassen sich verschrauben, haben aber keinen Kontakt im Innenleiter.
  Das dünne u.FL-Kabel kurz halten; Verlängerungen aus dünnem Kabel (RG174/RG316, ca. 1,5–2 dB/m bei 2,4 GHz)
  höchstens 1–2 m, für mehr dickes Kabel (RG58, LMR-195).

Drucksensorplatine: siehe [`../drucksensor/README.md`](../drucksensor/README.md#einkaufsliste-von-hand-bestückte-teile).

## Entstehung

`tools/gen_kicad.py` erzeugt den Schaltplan aus den installierten KiCad-Bibliotheken (gemeinsamer Teil in
`tools/kicadsch.py`). Das Skript ist die Quelle, solange niemand in KiCad von Hand ändert. Nach der ersten
Handänderung im Schaltplan das Skript nicht mehr ausführen — es überschreibt ihn.

Leiterplatte: über den KiCad-MCP-Server aus dem Schaltplan aktualisiert und platziert. Kleinspannung mit
Freerouting (Java 25); vorher bekam jedes SMD-GND-Pad ein Via zur unteren GND-Fläche, danach wurden einzelne
abgeschnittene Masseinseln mit zusätzlichen Vias angebunden. Freerouting verschmälert an Engstellen auf 75 % und
hält die 230-V-Abstände nicht ein — deshalb **230 V nie automatisch routen**.

## Annahmen aus dem Entwurf

Die Platine läuft im Gerät. Die Punkte unten sind damit nicht automatisch alle einzeln bestätigt – wer nachbaut oder
eine neue Revision plant, sollte sie weiterhin prüfen. Abweichungen, die beim Einbau auffallen, bitte hier eintragen.
Erledigt: **Antenne** – Pigtail-Buchse sitzt im [Antennenhalter](../antennenhalter/README.md); **Platinenmaße** –
128 × 80 mm, Bohrungen 3,5 mm im Raster 118 × 70 mm (vor der Bestellung nachgemessen).

| Punkt | Warum |
|---|---|
| Mini-Fit-Ausrichtung J1/J2 | Rastnasen zum Rand. Lage von Pin 1 am Original vergleichen, sonst passt der Kabelbaum verdreht. |
| KK-Stecker J4–J8 | Pin 1 wie auf dem Foto. Codierung (z. B. fehlender Pin 6 an J8) ist im Footprint nicht abgebildet. |
| USB-C J14 | Lage am Platinenrand: die Buchse steht ≈ 0,15 mm über; im Gerät Zugänglichkeit prüfen. |
| Lüfter-Stufe | Schaltung nach Forum ([`docs/Konzept.md`](../../docs/Konzept.md)), nicht nachgemessen. PWM-Pegel/Frequenz offen. Rot (+10 V) < 1,1 mA prüfen. |
| NTC-Referenz | 2,7 kΩ nach Handbuch-Tabelle. Fühler am Gerät nachmessen. |
| Bypass-Motor | 230 V laut Handbuch (J2 Pin 3/4/7), Strom/Endlagen ungeprüft. K1/K2 nie gleichzeitig (Software). |
| Relais | 4 × Finder 34.51 (6 A / 250 V): 11 = COM, 14 = NO, 12 = NC, A1/A2 Spule. 5-V-Spule. J3: 1–4 = K3, 3–6 = K4 (Schließer); Original-Belegung am Kabelbaum prüfen. |
| 230-V-Abstände | Gemessen 2026-11-24 (siehe „Luft- und Kriechstrecken“); Normwerte vor dem Bestellen gegenprüfen. |
| Sicherung | T2A als Platzhalter (Original: T4A). |
| H2 am Gehäuse | Ob das Loch im Gerät wirklich auf Schutzleiter liegt; R37/C10 erst bestücken, wenn klar ist, ob die Verbindung gewünscht ist. |

## Ideen für Erweiterungen

| Idee | Stand |
|---|---|
| Abluft-Sensorplatine | In Betrieb seit 2026-12-28: [`../abluftsensor/`](../abluftsensor/README.md) (45 × 25 mm, SHT40/SGP41, SCD41 optional) an J13; Firmware-Paket `abluft.yaml`. |

## Nicht enthalten (Original-Funktionen)

J8: nur 0 V belegt — Luftqualität (2), Feuchte (4), 0–10 V Vorheizregister (5) und externer Volumenstrom (7)
nicht beschaltet. J9 (Funkmodul) entfällt; Weiterbetrieb der Original-Fernbedienung über J15/J16 siehe
[`docs/Fernbedienung.md`](../../docs/Fernbedienung.md) (Adapter v1.0 fehlerhaft, nicht verwenden). J3 ist vorhanden (K3/K4), die Funktion legt die Software/HA fest.
Türkontakt sitzt extern in der Zuleitung vor J1.
