# Original-Platine Pluggit Avent P300 (Stand: Handbuch 09/2011, Seiten 10–28)

Quelle: `ref/Avent P300 Betriebsanleitung Lüftungsanlage.pdf` (nicht im Repo, Urheberrecht). Alles
unten ist **aus dem Handbuch, nicht am Gerät gemessen** — Pegel und Strombedarf vor dem Layout prüfen.

## Steckerbelegung (Verdrahtungsplan S. 28)

| Stecker | Pin | Funktion |
|---|---|---|
| J1 | 1/2 | 230 V L / N |
| J2 | 1,2 | Lüfter 1 / 2 — **L** (schaltend) |
| J2 | 5,6 | Lüfter 1 / 2 — N |
| J2 | 3,4,7 | Bypass Sommer / Winter / N (230 V-Stellmotor, 2 Richtungen) |
| J3 | 1-4, 3-6 | 2 potentialfreie Relais A-1 / A-2 (230 V, max 5 A); Fehler- bzw. Zusatzausgang |
| J4 | 1-4 | Lüfter 1: Tacho, PWM, 10 V, 0 V |
| J4 | 5-8 | Lüfter 2: Tacho, PWM, 10 V, 0 V (im Handbuch fälschlich "Tacho 1") |
| J5 | 1,2 | NTC T1 Außenluft |
| J6 | 3-8 | NTC T2 Zuluft, T3 Abluft, T4 Fortluft |
| J7 | 1-4 | 12 V, Drucksensor 1, Drucksensor 2, 0 V |
| J8 | 1,3 | 12 V |
| J8 | 2, 4 | Luftqualität, Luftfeuchte (Hygrostat: potentialfrei gegen 12 V) |
| J8 | 5 | Vorheizregister 0–10 V Ausgang |
| J8 | 7, 8 | externe Volumenstromvorgabe 0–10 V (3 V = Stufe 1, 6 V = 2, 9 V = 3) / 0 V |
| J9 | 1–4 (Zählung im Handbuch) | 12 V, Senden, Empfangen, 0 V (Funkmodul der Fernbedienung). Bauform 2 × 4 Wannenstecker RM 2,54. **Achtung:** Die frühere Zuordnung auf 1, 3, 5, 7 war am Adapter v1.0 gespiegelt (12 V und 0 V vertauscht), siehe [Fernbedienung.md](Fernbedienung.md); vor dem Anschließen messen |

Zusätzlich: schwarzer Reset-Taster auf der Platine, weißer Unterbrecherschalter oben am Gerät
(trennt die interne Stromversorgung).

## Folgerungen für den Nachbau

- **Lüfter sind 230 V-Geräte mit eigener Elektronik.** Die Platine schaltet nur L/N (Relais) und
  liefert 10 V + PWM-Sollwert; Tacho kommt zurück. Es gibt keine Motorendstufe auf der Platine.
- **PWM-Pegel:** Prozessor-5 V → Transistor (BC847) → Schmitt-Trigger HEF4093 → 470 Ω → J4, gezogen
  auf die 10 V des Lüfters. Das ist 10-V-Open-Collector-Logik; ein ESP32-Pin (3,3 V) braucht einen
  Pegelwandler. Bekannter Ausfall: Q3/Q4 → PWM dauernd hoch, Lüfter Vollgas
  (mikrocontroller.net/topic/502266).
- **Fehler 02 mit Lüfter auf Vollgas ist nicht automatisch ein Plattenschaden.** Erst Q3/Q4 prüfen.
- **NTC-Kennlinie nicht 10k/25 °C:** 8790 Ω @ 0 °C, 3372 Ω @ 20 °C, 2700 Ω @ 25 °C, 1764 Ω @ 35 °C
  (Tabelle −20…35 °C im Handbuch S. 23) → B ≈ 3850 K, R25 ≈ 2,7 kΩ. In ESPHome `ntc`-Platform mit
  drei Tabellenpunkten kalibrieren, nicht mit Standardwerten.
- **Drucksensoren** ("Flowthron", 2×2 cm, beide Anschlüsse auf einer Seite, ältere: 2×0,5 cm) hängen
  an 12 V; Ausgang nach Abgleich ≈ 2 V. Genauer Typ unbekannt → am Gerät auslesen (Aufdruck,
  Datenblatt), dann ADC/Verstärkung festlegen.
- **Fernbedienung entfällt.** Funk (J9) wird nicht nachgebaut; HA ersetzt sie, Wochenprogramm
  läuft in HA. Wie das Funkmodul angebunden ist (Modbus RTU, 4800 Baud) und wie man es per Adapter an J15/J16
  weiter nutzen könnte: [Fernbedienung.md](Fernbedienung.md) (Adapter v1.0 fehlerhaft).

## Regelung, die der ESP32 nachbilden muss

| Funktion | Verhalten laut Handbuch |
|---|---|
| Stufen | 1 = 70 %, 2 = Basis, 3 = 130 % vom Volumenstrom (Basis 160 m³/h Abluft, einstellbar 120–230 in 10er-Schritten); Stufe 3 fällt nach 4 h auf 2 zurück |
| Konstantvolumenstrom | Differenzdruck am Wärmetauscher (50 Pa bei Kalibrierung) → Drehzahl; Werksstufe 2 ≈ 1550 rpm |
| Erstkalibrierung | 5–10 min; merkt sich Drehzahl für 200 m³/h; 2 h Anlaufbetrieb, danach Abschaltung (Error 01) wenn nicht kalibriert |
| Wöchentlich | Montag 10:00 Kalibrierung; höhere Drehzahl = Filter verschmutzt (Filtersymbol/Error 02), niedrigere Abluftdrehzahl = Vereisung |
| Bypass öffnen | T1 < T3−2 **und** T3 > T_Max (20–30 °C, Standard 24) **und** T1 > T_Min (10–20 °C, Standard 13) |
| Frostschutz | Fortluft T4 < +2 °C (Außen ≈ −6 °C): Zuluftventilator drosseln/abschalten, Abtauen über Abluft; Vereisung per Druck erkannt → längerer Zyklus |
| Vorheizregister | 0–10 V, 60-s-Intervall; aktiv wenn T1 < +10 °C und T4 zwischen +5 und +2 °C |
| Zuluftüberwachung | Zuluft < 6 °C → 1 h Abschaltung (Error 08), dann 2-min-Test |
| Feuerstätte | optional: statt Frostschutz 4 h komplett aus |
| Fehler | 01 nicht kalibriert · 02 Filter/Systemdruck · 03 NTC · 04 Drucksensor · 05 Lüfter (S1 = Fortluft, S2 = Zuluft) · 06 Frostschutz trotz Wärme · 07 Eis bei Kalibrierung (Neustart nach 4 h) · 08 Zuluft < 6 °C |
| Lüfterausfall | beide Lüfter aus, damit kein Unter-/Überdruck entsteht |

## Offen (am Gerät klären)

- Netzteil der Originalplatine: Typ, 12 V-Strom, Gesamtbedarf (Sensoren, Relais).
- Typenschild der Lüfter (ebm-papst R3G190-AB07-10 laut Forum, ungeprüft): Tacho-Impulse pro
  Umdrehung, PWM-Frequenz, Spannung des 10 V-Pins unter Last.
- Bypass-Motor: Laufzeit, ob Endlagenschalter vorhanden (Handbuch: "langsam nach links").
- Zustand der Originalplatine: Q3/Q4-Test, bevor ein Nachbau sich lohnt.
