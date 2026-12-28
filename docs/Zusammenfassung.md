# Pluggit Avent P300: Ersatzsteuerung mit ESP32 (Zusammenfassung, Stand 2026-11-19)

Überblick über den Stand. Details: `Original-Platine.md`, `Luefter.md`, `Fehlersuche.md`, `Konzept.md`, `../hardware/hauptplatine/README.md`.

## Ausgangslage

- Gerät: Pluggit Avent AP300, Handbuch 09/2011 (Verdrahtungsplan S. 28). Bedienung nur per Funk-Fernbedienung,
  kein Modbus/Ethernet. Die Modbus-Register aus HA-/openHAB-Foren gelten für AP310/AP460/AP190, nicht hierfür.
- Fehler: **ERROR 05, S2 blinkt** (Zuluftlüfter). Zuluftlüfter getauscht: keine Änderung. Beide Lüfter stehen,
  an den Motorklemmen liegen 230 V. Elkos auf der Platine getauscht: ohne Wirkung.
- Lüfter laufen, wenn man extern am Steuereingang 5 V anlegt → **Lüfter und 230 V sind in Ordnung**, defekt ist die
  Ansteuerung auf der Platine. Welches Bauteil, ist offen. Fehler 05 heißt nur: kein Tachosignal von einem Lüfter.

## Stolpersteine

- **10 V kommen vom Lüfter, nicht von der Platine.** Rotes Kabel des ebm-papst R3G190-RC05-03 ist ein
  10-V-Ausgang, max. 1,1 mA. Die frühere Messung „10 V fehlen auf der Platine“ war bei abgezogenem Lüfter und sagt nichts.
  Dort kein externes Netzteil anschließen, der Pin ist ein Ausgang.
- **Türkontakt** (weißer Unterbrecherschalter): bei abgenommenem Frontdeckel offen → Lüfter laufen nie. Beim Testen gedrückt halten.
- **Platinenreset** (Werkszustand) löscht alle Einstellungen; Kalibrierung geht nur mit laufenden Lüftern, sonst ERROR 01.
- Q3/Q4 (BC847B „1F“) am PWM-Ausgang sind ein bekannter Ausfall, erzeugen aber Vollgas + Fehler 02/04, **nicht** 05
  (mikrocontroller.net/topic/502266).
- NTC-Fühler sind keine 10k/25 °C-Typen: 2,7 kΩ @ 25 °C, 8,79 kΩ @ 0 °C, B ≈ 3850 K (Tabelle im Handbuch S. 23).

## Lüfter R3G190-RC05-03 (ebm-papst Betriebsanleitung)

230 V, 83 W, 0,75 A, 3200 min⁻¹. Steuerseite SELV (sicher vom Netz getrennt).

| Draht | Funktion |
|---|---|
| blau | GND Steuerung |
| gelb | Steuereingang 0–10 V **oder** PWM, 100 kΩ |
| rot | +10 V Ausgang, max. 1,1 mA |
| weiß | Tacho, Open Collector, 1 Impuls/U |

Nicht dokumentiert: PWM-Frequenz/-Pegel, Verhalten bei offenem Eingang, Anlaufschwelle → am Gerät messen.

## Original-Platine (nach Handbuch und Forum)

J1 230 V · J2 Lüfter-L/N + Bypass (230 V, Sommer/Winter/N) · J3 2 potentialfreie Relais · J4 Lüfter 1/2 (Tacho, PWM, 10 V, 0 V) ·
J5/J6 NTC T1–T4 · J7 2 Drucksensoren (12 V, ≈ 2 V nach Abgleich) · J8 Zusatz (Feuchte, Luftqualität, 0–10 V Heizregister, ext. Volumenstrom) ·
J9 Funkmodul. PWM-Pfad: Prozessor 5 V → BC847 → HEF4093 (aus den 10 V des Lüfters) → 470 Ω → Steuereingang.

Regelung: Konstantvolumenstrom über Differenzdruck am Wärmetauscher, Stufen 70/100/130 %, Kalibrierung (erst, dann montags 10:00),
Bypass bei T1 < T3−2 und T3 > T_Max (24) und T1 > T_Min (13), Frostschutz Fortluft < +2 °C, Vorheizregister 0–10 V,
Fehler 01–08 (Liste im Handbuch S. 24–26).

## Entwurf Ersatzplatine

Stand 2026-11-25 (v1.0), Details in [`hardware/hauptplatine/README.md`](../hardware/hauptplatine/README.md).

- ESP32-S3-WROOM-1U-N8 direkt auf der Platine (externe Antenne, USB-C zum Flashen), Mean Well IRM-05-5
  (230 V → 5 V, 5 W), MCP3208 für die NTC, 4 × Finder 34.51
  (K1/K2 Bypass, K3/K4 potentialfrei an J3, optional), Status-LEDs, Stecker wie Original (Mini-Fit Jr., KK-254).
- **Lüfter-Treiber, je Lüfter:** GPIO → 4,7 kΩ → MMBT3904 (Pull-down 10 kΩ an Basis) → 47 kΩ Pull-up auf die roten 10 V
  des Lüfters → HEF4093 (Eingänge zusammen) → 470 Ω → gelb, 100 kΩ Pull-down. Der Schmitt-Trigger macht die Stufe
  nicht invertierend, sodass der Lüfter beim ESP-Reset **aus** bleibt (nur Transistor + Pull-up würde Vollgas geben).
- **Keine galvanische Trennung am Lüfter nötig** (Steuerseite SELV). 230 V und Kleinspannung sind durch einen
  L-förmigen Frässchlitz und Sperrflächen getrennt (Kriechstrecke ≥ 8 mm, auch um das Schlitzende am Steg).
- Tacho: Pull-up auf 3,3 V, ESP32 `pulse_counter` (≤ 53 Hz).
- Drucksensoren: neue Platine mit 2 × SDP810 an I²C ([`hardware/drucksensor/`](../hardware/drucksensor/README.md)).
- Firmware: [`firmware/esphome/`](../firmware/esphome/README.md).

## Offen

- Lüfter-Typenschild, Anlaufschwelle am gelben Eingang; PWM-Pegel/Frequenz am Original (Oszi).
- Bypass-Motor (230 V laut Handbuch, Laufzeit, Endlagen?), Strombedarf der 10-V-Leitung.
- Abluft-Sensorplatine (in Betrieb): Temperaturabweichung zu T3 klären, Reaktion auf Feuchte und VOC prüfen.
- Belegung von J3 (K3/K4) am Kabelbaum prüfen.
- Platinen fertigen lassen und in Betrieb nehmen.

## Werkzeug

KiCad 10 mit dem KiCad-MCP-Server (`mcp-server-kicad`, PyPI) für Platzierung, Routing und Prüfung; Freerouting für die
Kleinspannung, 230 V von Hand. Die Schaltpläne erzeugen die Skripte in [`tools/`](../tools/) — nach Handarbeit in KiCad
nicht erneut ausführen, sie überschreiben den Schaltplan.
