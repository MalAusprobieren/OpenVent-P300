# KiCad-Projekt Ersatzplatine

> ⚠️ Netzspannung, ungeprüfter Entwurf: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

`AventP300.kicad_pro` öffnen (KiCad 10). Schaltplan: `AventP300.kicad_sch` (ERC: 0 Meldungen).
Leiterplatte `AventP300.kicad_pcb`: **80 × 127 mm wie das Original**, 4 × M4 in den Ecken (Mittelpunkt 5 mm von
beiden Rändern). Im Editor quer liegend (127 × 80 mm, gegenüber dem Foto 90° gegen den Uhrzeigersinn gedreht:
230 V oben rechts, Stecker J4–J13 links). DRC: 0 Fehler, 0 offene Verbindungen, nur Silkscreen-Warnungen
(Beschriftungen in den dichten SMD-Reihen). Stand 2026-11-21, Entwurf — vor dem Bestellen die Tabelle unten abarbeiten.

Die neue Drucksensorplatine (2 × SDP810, I²C) liegt in [`../drucksensor/`](../drucksensor/README.md).
Fertigungsdaten für JLCPCB: [`../fertigung/`](#fertigung-bei-jlcpcb). Firmware: [`firmware/esphome/`](../../firmware/esphome/README.md).

## Anordnung (nach Foto der Originalplatine, [`docs/bilder/originalplatine-oben.jpeg`](../../docs/bilder/originalplatine-oben.jpeg))

Die Richtungsangaben beziehen sich auf das Foto (Platine hochkant). Im KiCad-Editor ist „oben“ = links,
„rechts“ = oben.

- **Oben, Kleinspannung:** rechts die KK-254-Stecker wie Original — J4 (Lüfter), J5 + J6 (NTC), J7 (Drucksensor,
  jetzt I²C), J8 (Zusatz), darunter J13 (Feuchte SHT31/SHT40); J12 = I²C-Erweiterung (Stiftleiste). Links das
  ESP32-DevKitC auf zwei 1×19-Buchsenleisten (USB an der Oberkante), **darunter** die SMD-Bauteile
  (Lüfter-Ansteuerung mit HEF4093, NTC-Filter, MCP3208).
- **Mitte:** 4 × Finder 34.51 liegend nebeneinander — Spule links (Treiber, Kleinspannung), Kontakte rechts (230 V).
  K1/K2 = Bypass Sommer/Winter (an J2), K3/K4 = potentialfreie Ausgänge an J3 wie Original (Zusatz-/Störmeldeausgang).
  **K3/K4, J3 dürfen unbestückt bleiben**; ihre SMD-Treiber (Q5/Q6, R26–R29, D10/D11) bestückt JLCPCB für Cent-Beträge mit.
  Ansteuerung: K1 IO16, K2 IO17, K3 IO4, K4 IO2 (Strapping-Pin; der 10-k-Basis-Pulldown hält ihn beim Booten low).
- **A/D-Wandler:** MCP3208 (8 × 12 Bit, SPI, SOIC-16) unter dem DevKit, Vref = 3,3 V (ratiometrisch zu den
  NTC-Teilern). CH0–3 = NTC T1–T4, CH4–7 frei.
- **Drucksensor J7:** I²C auf eigenem Bus (IO32 SDA2, IO33 SCL2), Belegung 1 3V3, 2 SDA2, 3 SCL2, 4 GND.
  Pull-ups sitzen auf der Sensorplatine. **Nie die Original-Drucksensorplatine anstecken** (die will 12 V an Pin 1).
- **Schutz:** D6–D9 (1N4148W) klemmen die PWM-Ausgänge CTRL1/CTRL2 auf GND und die 10-V-Leitung des Lüfters.
- **Status-LEDs** (unten rechts, beschriftet): PWR grün (3,3 V), ST grün (IO14, ESPHome-Statusanzeige),
  FE rot (IO12, Störung), K1–K4 gelb parallel zu den Relaistreibern. Alle 0805, ca. 1 mA, JLCPCB-Basic.
- **230 V:** Mini-Fit Jr. am rechten Rand wie Original, Reihenfolge J3 (2×3) | J2 (2×4) | J1 (2×1), Rastnasen zum
  Platinenrand. Sicherung F1 (5×20) am Rand neben J1, Varistor RV1 und Netzteil HLK-PM01 darunter (AC oben, 5 V unten).
  HLK-PM01-Eingang ist ungepolt: Pin 1 = N, Pin 2 = L, damit sich die Zuleitungen nicht kreuzen.
- **Trennung:** L-förmiger Frässchlitz (1,5 mm breit, vom Platinenrand aus) zwischen Kleinspannung und dem
  Stecker-/Relaiskontaktbereich und unter allen vier Relais zwischen Spule und Kontakten. Darum eine Sperrfläche
  (keine Leiterbahnen/Vias/Kupfer, 4 mm breit) plus eine Sperrfläche unter dem HLK-PM01 zwischen AC- und DC-Seite.

## Luft- und Kriechstrecken (gemessen, Stand 2026-11-21)

Maßstab IEC 60664-1 / 60335-1, 250 V, Überspannungskategorie II, FR-4 (Werkstoffgruppe III) — Werte vor dem
Bestellen in der Norm gegenprüfen.

| Strecke | Ziel | Platine |
|---|---|---|
| Kleinspannung ↔ 230 V, Luftstrecke (verstärkt) | ≥ 3,0 mm | ≥ 5,6 mm |
| Kleinspannung ↔ 230 V, Kriechstrecke (verstärkt) | ≥ 5,0 mm (VG 2), ≥ 8,0 mm (VG 3, Betauung) | > 40 mm — jeder kürzere Weg ist vom Schlitz unterbrochen |
| 230-V-Netze untereinander (L/N, Bypass, K3/K4), Kriechstrecke | ≈ 2,5 mm | ≥ 2,5 mm, außer an den Mini-Fit-Steckern (1,5 mm in der Reihe, 2,2 mm zwischen den Reihen — durch den Stecker vorgegeben, wie Original; ein Schlitz hilft dort nicht, weil schon die Luftstrecke so kurz ist) |

K3/K4 (J3) sind nur durch Grundisolierung von L/N getrennt: **nur Netzspannungskreise schalten, keine
Kleinspannungs-Signale** über J3 führen. Nachmessen: Netzklasse `Netz230V` in einer Kopie auf 8 mm setzen und DRC
laufen lassen; alle Treffer zwischen Kleinspannung und 230 V müssen über den Schlitz laufen.

JLCPCB fräst nicht durchkontaktierte Schlitze ab 1,0 mm Breite in der Standardklasse (Kontur auf Edge.Cuts,
Ecken werden mit dem Fräserradius gerundet).

## Stromversorgung

HLK-PM01 (230 V AC → 5 V, 3 W / 600 mA) ersetzt HLK-10M12 + TSR 1-2450 — 12 V wird nicht mehr gebraucht
(die alte Drucksensorplatine fällt weg). 5 V-Bedarf:

| Verbraucher | Strom |
|---|---|
| ESP32-DevKitC (über dessen 3,3-V-Regler, WLAN-Sendespitzen) | ≈ 250 mA, kurz bis 450 mA |
| Finder 34.51, 5-V-Spule, je ≈ 35 mA (K1/K2 nie gleichzeitig, mit K3/K4 max. 3 an) | ≤ 105 mA |
| MCP3208, HEF4093, SHT, 2 × SDP810 + TCA9548A | < 15 mA |
| **Summe** | **≈ 300 mA typ., Spitze ≈ 570 mA (≈ 2,9 W)** — knapp am HLK-PM01 (600 mA); K3/K4 nur kurz oder nicht zusammen mit WLAN-Spitzen |

C1 (100 µF) puffert die WLAN-Spitzen. D1 (SS14) trennt 5 V vom USB des DevKits — beim Flashen über USB darf das
Netzteil angeschlossen bleiben.

## 5-V-Variante (ohne 230-V-Teil) — geplant

Die Platine lässt sich ohne Netzspannung betreiben. Alles auf der Kleinspannungsseite hängt an den 5 V des
DevKits: ESP32, MCP3208/NTC, Lüfter-PWM und Tacho, Drucksensoren, Feuchte und LEDs. Es fehlen nur die
Relaisfunktionen, also die **Sommerbypassklappe** und K3/K4.

- **Einspeisung (geplant, noch nicht im Schaltplan):** J14, USB-C (nur Versorgung) plus optionaler KK-254-2-pol.-Footprint, am Netz +5V
  **vor** D1 (dort, wo sonst das Netzteil einspeist), damit auch J13 und die gelben LEDs versorgt sind.
  J14 und Netzteil nicht gleichzeitig einspeisen. Bis J14 eingebaut ist, geht ein Notbetrieb über die USB-Buchse
  des DevKits (dann ohne J13-Versorgung).
- **Netzteil:** geprüftes USB-C-Steckernetzteil mit CE-Kennzeichnung, ≥ 1,5 A, besser 3 A (mit Sensorplatine
  Spitze ≈ 700 mA ohne Relais).
- **Nicht bestücken:** PS1 (HLK-PM01), F1 und Sicherung, RV1, J1, J2, J3, K1–K4. Die SMD-Teile bestückt JLCPCB
  wie gehabt mit; die Relaistreiber und gelben LEDs schaden ohne Relais nicht.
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

Von Hand geroutet, auf F.Cu und B.Cu verteilt wie beim Original. Breiten 2,5 mm (N und L_F an den Steckern),
sonst 1,5–2,0 mm. Bypass-Motor (BYP_S/W) und K3_NO 0,8 mm, K3/K4-Kontakte und die L-Zuführung zu den Relais 1,0 mm.
Relais im 8,4-mm-Raster, damit zwischen den Kontaktleitungen verschiedener Relais 2,5 mm bleiben. `Netz230V` gilt auch für K3/K4 (dort kann Netzspannung anliegen). 1,0 mm bei 35 µm Kupfer trägt ≈ 3 A
bei 10 °C Erwärmung; die Lüfter ziehen je ≈ 0,75 A, der Bypass-Motor deutlich weniger — Reserve ist da.
Netzklassen: `Netz230V` 1,0 mm Bahn / 1,5 mm Abstand, `Versorgung` 0,6 mm, Rest 0,27 mm (an Engstellen 0,2 mm).

**GND-Fläche:** auf F.Cu und B.Cu über den ganzen Kleinspannungsbereich (5 V / 3,3 V / Signale); sie endet vor den
Sperrflächen, im 230-V-Bereich liegt außer den Netzleitungen kein Kupfer. Abstand Fläche ↔ nächste 230-V-Leitung ≥ 6 mm.
Nach Änderungen in KiCad Füllungen neu berechnen (Taste B).

## Fertigung bei JLCPCB

`hardware/fertigung/hauptplatine/` und `hardware/fertigung/drucksensor/` enthalten je:

- `*-gerber.zip` — Gerber + Bohrdaten, so bei JLCPCB hochladen (2 Lagen, 1,6 mm, HASL bleifrei).
- `*-JLCPCB-BOM.csv` und `*-JLCPCB-CPL.csv` — für „PCB Assembly", **Economic, Top Side**.
- `*-bom.csv`, `*-pos.csv` — KiCad-Rohdaten (vollständige Stückliste inkl. Handlöt-Teile).

Bestückt werden nur die SMD-Kleinteile mit LCSC-Nummer (Feld „LCSC" im Schaltplan, Tabelle in
`tools/kicadsch.py`):

| Teil | LCSC | Klasse |
|---|---|---|
| R 0805 1k / 2.7k / 4.7k / 10k / 47k / 100k / 470 | C17513 / C17530 / C17673 / C17414 / C17713 / C149504 / C17710 | Basic |
| C 0805 100n 50 V / 1u | C49678 / C28323 | Basic |
| 1N4148W (SOD-123) | C81598 | Basic |
| SS14 (SMA) | C2480 | Basic |
| MMBT3904 (SOT-23) | C20526 | Basic |
| LED 0805 grün KT-0805G / rot NCD0805R1 / gelb KT-0805Y | C2297 / C84256 / C2296 | Basic |
| HEF4093BT (SOIC-14) | C7867 | **Extended** (≈ 3 $ Rüstgebühr) |
| MCP3208-CI/SL (SOIC-16) | C16939 | **Extended** (≈ 3 $) |
| TCA9548APWR (TSSOP-24, Sensorplatine) | C130026 | **Extended** (≈ 3 $) |

Von Hand: siehe [Einkaufsliste](#einkaufsliste-von-hand-bestückte-teile). Vor dem Bestellen im JLCPCB-Vorschau-Fenster die
**Drehung** prüfen (SOT-23, SOD-123 und SOIC haben bei JLCPCB oft 180° Versatz zur KiCad-Bibliothek) und die
Lagerbestände/Basic-Status nachsehen (Stand 2026-11-20).

Neu erzeugen: in KiCad bzw. mit dem KiCad-MCP-Server `export_bom`, `export_positions`, `export_gerbers` nach `hardware/fertigung/<platine>/`
(bzw. `.../gerber`), dann `python -I tools/gen_jlcpcb.py`.

## Einkaufsliste: von Hand bestückte Teile

Diese Teile bestückt JLCPCB nicht; sie werden selbst gekauft und eingelötet. Alle sind einzeln erhältlich.
DigiKey-Nummern und Preise (netto, Stückpreis bei 1 Stück) am 2026-11-21 auf digikey.de nachgesehen; Mouser
und Reichelt führen die meisten Teile ebenfalls. Vor dem Bestellen Datenblatt und Verfügbarkeit prüfen.

| Ref. | Anz. | Teil | Hersteller-Nr. | Bezug (Beispiel) | ca. € |
|---|---|---|---|---|---|
| PS1 | 1 | AC/DC-Modul 230 V → 5 V, 3 W | Hi-Link **HLK-PM01** | LCSC, Elektronik-Versandhandel (bei DigiKey nicht gelistet) | 3–5 |
| K1, K2 | 2 | Relais 1 × UM, 6 A, Spule 5 V DC | Finder **34.51.7.005.0010** | DigiKey 2066-34.51.7.005.0010-ND | 8,72 |
| K3, K4 | 0–2 | wie K1 (optional, nur für J3) | Finder 34.51.7.005.0010 | wie oben | 8,72 |
| J1 | 1 | Mini-Fit Jr. Stiftleiste 2 × 1, gerade | Molex **39-28-1023** (alt 5566-02A) | DigiKey WM3800-ND | 0,56 |
| J2 | 1 | Mini-Fit Jr. Stiftleiste 2 × 4, gerade | Molex **39-28-1083** (alt 5566-08A) | DigiKey, Mouser | 1,32 |
| J3 | 0–1 | Mini-Fit Jr. Stiftleiste 2 × 3, gerade (optional) | Molex **39-28-1063** (alt 5566-06A) | DigiKey WM3802-ND | 0,98 |
| J5 | 1 | KK 254 Stiftleiste 2-pol., gerade, Friction Lock | Molex **22-27-2021** | DigiKey WM4111-ND | 0,20 |
| J7, J13 | 2 | KK 254 Stiftleiste 4-pol. | Molex **22-27-2041** | DigiKey WM4113-ND | 0,33 |
| J6 | 1 | KK 254 Stiftleiste 6-pol. | Molex **22-27-2061** | DigiKey WM4115-ND | 0,38 |
| J4, J8 | 2 | KK 254 Stiftleiste 8-pol. | Molex **22-27-2081** | DigiKey WM4117-ND | 0,99 |
| J12 | 1 | Stiftleiste 1 × 4, RM 2,54 (optional, I²C-Erweiterung) | beliebig | Meterware/Restposten | – |
| J10, J11 | 2 | Buchsenleiste 1 × 19, RM 2,54, Bauhöhe ≥ 8,5 mm | beliebig | Elektronik-Versandhandel | 1 |
| – | 1 | ESP32-DevKitC V4 (WROOM-32E, oder -32UE mit Außenantenne) | Espressif ESP32-DevKitC-32E | Espressif-Distributoren, Versandhandel | 8–12 |
| F1 | 1 | Sicherungshalter 5 × 20 mm, offen, für Leiterplatte | Schurter **0031.8201** | DigiKey (Schurter 0031.8201) | 1,21 |
| – | 1 | Feinsicherung 5 × 20 mm, träge, **T 2 A** 250 V | beliebig (z. B. Schurter FST) | Versandhandel | 0,30 |
| RV1 | 1 | Varistor 275 V AC, Scheibe 10 mm, RM 7,5 | TDK **S10K275** (B72210S0271K101) | DigiKey 495-3786-ND | 0,31 |
| C1 | 1 | Elko 100 µF 16 V, radial Ø 6,3 mm, RM 2,5 | beliebig (z. B. Panasonic EEU-FR1C101) | Versandhandel | 0,20 |

Hinweise:

- **Mini-Fit Jr.:** Die Footprints haben keine Bohrungen für Positionierstifte („Pegs“) — eine Ausführung ohne
  Pegs bestellen oder die Stifte abkneifen. Rastnase zum Platinenrand.
- **KK 254:** Die Original-Stecker sind codiert (fehlende Pins, z. B. J8 Pin 6). Passenden Pin an der Stiftleiste
  vor dem Einlöten herausziehen, sonst passt der Kabelbaumstecker nicht.
- **Sicherung:** T 2 A ist ein Platzhalter (Original T 4 A); Wert nach dem tatsächlichen Strom der Lüfter wählen.
- Die SMD-Teile (Widerstände, Kondensatoren, Dioden, Transistoren, LEDs, HEF4093, MCP3208) bestückt JLCPCB;
  Liste siehe oben bzw. `hardware/fertigung/hauptplatine/AventP300-JLCPCB-BOM.csv`.

Drucksensorplatine: siehe [`../drucksensor/README.md`](../drucksensor/README.md#einkaufsliste-von-hand-bestückte-teile).

## Entstehung

`tools/gen_kicad.py` erzeugt den Schaltplan aus den installierten KiCad-Bibliotheken (gemeinsamer Teil in
`tools/kicadsch.py`). Das Skript ist die Quelle, solange niemand in KiCad von Hand ändert. Nach der ersten
Handänderung im Schaltplan das Skript nicht mehr ausführen — es überschreibt ihn. Leiterplatte: über den
KiCad-MCP-Server aus dem Schaltplan aktualisiert und platziert; **230-V-Netze von Hand geroutet**, Kleinspannung
mit Freerouting (Java 25). Freerouting verschmälert an Engstellen auf 75 % und hielt die 230-V-Abstände nicht ein,
deshalb 230 V nie automatisch routen.

## Annahmen, die vor dem Bestellen geprüft werden müssen

| Punkt | Warum |
|---|---|
| Mini-Fit-Ausrichtung J1/J2 | Rastnasen zum Rand. Lage von Pin 1 am Original vergleichen, sonst passt der Kabelbaum verdreht. |
| KK-Stecker J4–J8 | Pin 1 links wie auf dem Foto. Codierung (z. B. fehlender Pin 6 an J8) ist im Footprint nicht abgebildet. |
| DevKitC-Pinbelegung (J10/J11) | Annahme: ESP32-DevKitC V4, 2×19, Reihenabstand 25,4 mm, gedreht (USB oben). Klone weichen ab. |
| ADC | MCP3208 an VSPI: IO18 SCK, IO19 MISO, IO23 MOSI, IO5 CS (Strapping-Pin, 10k Pull-up). ESPHome `mcp3208`. |
| Lüfter-Stufe | Schaltung nach Forum ([`docs/Konzept.md`](../../docs/Konzept.md)), nicht nachgemessen. PWM-Pegel/Frequenz offen. Rot (+10 V) < 1,1 mA prüfen. |
| NTC-Referenz | 2,7 kΩ nach Handbuch-Tabelle. Fühler am Gerät nachmessen. |
| Bypass-Motor | 230 V laut Handbuch (J2 Pin 3/4/7), Strom/Endlagen ungeprüft. K1/K2 nie gleichzeitig (Software). |
| Relais | 4 × Finder 34.51 (6 A / 250 V): 11 = COM, 14 = NO, 12 = NC, A1/A2 Spule. 5-V-Spule. J3: 1–4 = K3, 3–6 = K4 (Schließer); Original-Belegung am Kabelbaum prüfen. |
| 230-V-Abstände | Siehe Abschnitt „Luft- und Kriechstrecken“. Schlitz und Sperrflächen nach jeder Änderung im 230-V-Bereich erneut prüfen. |
| Sicherung | T2A als Platzhalter (Original: T4A). |
| Bauhöhe unter dem DevKit | Nur SMD unter dem Modul; Buchsenleisten ≥ 8,5 mm hoch wählen. |
| 5-V-Einspeisung J14 | Noch nicht im Schaltplan/Layout (siehe „5-V-Variante“). Wird zusammen mit weiteren Änderungen eingebaut. |

## Ideen für Erweiterungen (gesammelt, noch nicht umgesetzt)

| Idee | Stand / Ansatz |
|---|---|
| 5-V-Einspeisung J14 | siehe [5-V-Variante](#5-v-variante-ohne-230-v-teil--geplant) |
| Luftqualität in der **Abluft** (Luft aus den Räumen, vor dem Wärmetauscher) | Eigene kleine Sensorplatine, ≈ 30 cm Leitung zur Hauptplatine an J13 (KK 254 4-pol.: 3V3, SDA, SCL, GND; I²C-Bus 1, 100 kHz). Bestückungsoptionen: Sensirion SHT40 (Feuchte/Temperatur, 0x44), SGP41 (VOC-/NOx-Index, 0x59), SCD41 (CO₂, 0x62) — keine Adresskonflikte, kein Multiplexer nötig. ESPHome: `sht4x`, `sgp4x`, `scd4x`. Pull-ups und Pufferelko (SCD41-Spitzen ≈ 200 mA an 3,3 V) auf der Sensorplatine; der bisherige SHT31-Feuchtesensor an J13 entfällt dann. Nutzen: Lüfterstufe nach Feuchte (Duschen, Kochen), VOC und CO₂ regeln. Offen: Einbauort und Befestigung im Abluftkanal, Gehäuse/Luftzutritt. Das Original sah dafür J8 Pin 2 (Luftqualität) und Pin 4 (Feuchte) vor. |
| Testpunkte | Kupferpads Ø 1,5 mm (nichts zu bestücken) für +5V, +5V_ESP, +3V3, 2 × GND und Signale: SDA/SCL beider I²C-Busse, CTRL1/CTRL2 (PWM), Tacho 1/2, SPI zum MCP3208. Kein Testpunkt im 230-V-Bereich. USB-C J14 wird von Hand gelötet. Schlitz-Steg am Rand 3 mm. |
| Montagelöcher ohne Kupfer | GND-Fläche um alle M4-Löcher freistellen (keine Verbindung zum Gehäuse). Ausnahme wie im Original: **H2** (Editor oben links, neben den KK-Steckern) liegt im Gerät auf Metall/Schutzleiter und bekommt einen durchkontaktierten Ring, verbunden über eine **R‖C-Parallelschaltung nach GND**, beide auf der **Rückseite** und standardmäßig **unbestückt**: R 1 MΩ 1206, C Footprint 1808 für einen Y2-Kondensator (z. B. 4,7 nF). |
| Frässchlitz nicht bis zum Rand | Der L-Schlitz beginnt heute am Platinenrand, der 230-V-Teil hängt dadurch nur noch an einem schmalen Steg. Schlitz einige mm vor dem Rand enden lassen; Kriechstrecke um das Schlitzende herum und die Sperrfläche dort entsprechend prüfen. |
| 230-V-Routing | Platzierung bleibt, **das Routing der 230-V-Netze macht C. Pohl von Hand.** Bei künftigen Änderungen 230-V-Netze ungeroutet lassen (DRC zeigt sie dann als offen). |
| Netzteil Mean Well IRM-05-5 | Statt HLK-PM01: 5 W / 1 A (Spitzenbedarf mit Sensorplatine ≈ 840 mA). Footprint `Converter_ACDC_MeanWell_IRM-05-xx_THT`, 26 × 46,4 mm (3 mm breiter, 9 mm länger) — Umordnung um LEDs, C1, H3 nötig. |
| Pufferung | C1 470 µF / 10 V Ø 8 mm (statt 100 µF). Bestückt (Basic): 10 µF 0805 an +5V_ESP am DevKit, 100 nF an J13. Leer vorgesehen: 22 µF 1206 an +5V bei den Relais, 10 µF 0805 an +3V3 bei MCP3208/J7, 10 µF an J13, zweiter Elko Ø 8 mm parallel zu C1. |
| D1 SS34 statt SS14 | Weniger Spannungsabfall bei WLAN-Spitzen (DevKit-Regler AMS1117 braucht ≈ 1,1 V Dropout). Gleicher SMA-Footprint, LCSC-Nummer beim Einbau prüfen. |
| J13 5-polig mit +5V | Für die Abluft-Sensorplatine (eigener 3,3-V-Regler dort): **1 +5V, 2 SDA, 3 SCL, 4 GND, 5 3V3** (3V3 für einfache Module ohne Regler). Sensorplatine wird als eigenes kompaktes KiCad-Projekt angelegt (≈ 25 × 40 mm, 2 Löcher, Kabelbinder-Schlitze). +5V **vor** D1 abgreifen, damit der Sensorstrom nicht über D1 läuft. |
| J14 vor D1, USB-C | Abweichend von oben: J14 an +5V (vor D1), damit in der 5-V-Variante auch J13 und die gelben LEDs versorgt sind. J14 und Netzteil nicht gleichzeitig einspeisen. Stecker: **USB-C, nur Versorgung** (GCT USB4125/USB4135, 6-pol., Footprint in der KiCad-Bibliothek), 2 × 5,1 kΩ an CC1/CC2 → USB-Netzteile liefern nur 5 V, falsche Spannung unmöglich. Zusätzlich ein KK-254-2-pol.-Footprint parallel, unbestückt (z. B. für ein Hutschienennetzteil). Netzteil ≥ 1,5 A, besser 3 A; nicht an PC-USB-Ports. |
| Firmware | K3/K4 nicht gleichzeitig mit K1/K2 einschalten. |
| J5/J6 im Raster | J5 (2-pol.) und J6 (6-pol.) direkt aneinander, sodass das 2,54-mm-Raster über beide Stecker durchläuft (wie Original); die Teilung in zwei Stecker dient nur der Codierung. |

## Nicht enthalten (Original-Funktionen)

J8: nur 0 V belegt — Luftqualität (2), Feuchte (4), 0–10 V Vorheizregister (5) und externer Volumenstrom (7)
nicht beschaltet. J9 (Funkmodul) entfällt. J3 ist vorhanden (K3/K4), die Funktion legt die Software/HA fest.
Reset-Taster entfällt. Türkontakt sitzt extern in der Zuleitung vor J1.
