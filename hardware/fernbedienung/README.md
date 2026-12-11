# OpenVent P300 – Adapter für die Original-Funkfernbedienung (v1.0, ungetestet)

> ⚠️ Ungeprüfter Entwurf: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Der Adapter selbst führt nur 5 V / 12 V, wird aber im Lüftungsgerät auf die Hauptplatine gesteckt.

Kleine Aufsteckplatine, mit der das **Original-Funkmodul** der Pluggit-Fernbedienung an der neuen Steuerung weiterläuft,
z. B. für alle, die an der Lüftung kein WLAN haben. Hintergrund, Protokoll (Modbus RTU, 4800 8N1) und Messwerte:
[docs/Fernbedienung.md](../../docs/Fernbedienung.md). **Firmware dafür gibt es noch nicht**, der Adapter ist nicht
gefertigt und nicht getestet.

Schaltplan `Fernbedienung.kicad_sch` (ERC 0), Leiterplatte `Fernbedienung.kicad_pcb` (DRC 0 Fehler, 0 offen, nur
Silkscreen-Warnungen). Beide direkt in KiCad bzw. über den KiCad-MCP-Server angelegt, Änderungen also in KiCad machen.
Platine 24,5 × 44,7 mm (L-Form), GND-Fläche auf beiden Lagen, OSHW-Logo und Beschriftung auf der Unterseite.

## Schaltung

- **12 V für das Funkmodul:** Step-up U1 MT3608 aus +5 V, L1 22 µH, D1 B5819W, C1 (Eingang) und C2/C3 (Ausgang) je 22 µF.
  Rückkopplung R1 100 kΩ / R2 5,1 kΩ: U_aus = 0,6 V × (1 + 100/5,1) ≈ 12,4 V. Das Modul zieht ca. 20 mA bei 12 V
  (gemessen), am 5-V-Eingang also ca. 60 mA.
- **UART direkt, ohne Pegelwandler:** Das Funkmodul arbeitet mit 3,3-V-Logik (gemessen: J9 Pin 5 liegt in Ruhe auf
  3,19 V). ESP32-TX (IO43) geht über R3 1 kΩ auf „Senden“, „Empfangen“ über R4 1 kΩ auf ESP32-RX (IO44). Die
  Widerstände begrenzen den Strom, falls beide Seiten gleichzeitig treiben.
- Breite Leiterbahnen für +5V und SW (0,8 mm) und +12V (0,5 mm).

## Anschlüsse

| Ref. | Bauform | an | Belegung |
|---|---|---|---|
| J1 | Buchsenleiste 1 × 3, **Unterseite** | Hauptplatine **J16** (UART0) | 1 GND, 2 ESP_TX (IO43), 3 ESP_RX (IO44) |
| J2 | Buchsenleiste 1 × 2, **Unterseite** | Hauptplatine **J15** (5 V) | 1 +5 V, 2 GND |
| J3 | Wannenstecker 2 × 4, RM 2,54, Oberseite | Kabel vom Funkmodul (früher J9 der Original-Steuerung) | 1 +12 V, 3 Senden, 5 Empfangen, 7 GND; 2, 4, 6, 8 frei |

J3 hat dieselbe Bauform und Belegung wie J9 auf der Original-Platine. Das Originalkabel passt 1:1 und ist durch die
Wanne verpolsicher. **Nicht** mit losen Steckbrücken oder einem 1 × 4-Stecker verbinden: Um eine Position versetzt
liegen 12 V an einer Datenleitung, und es gibt keinen Pegelwandler mehr, der das abfängt.

## Aufbau und Einbau

1. Auf der Hauptplatine **J15 und J16** bestücken (dort im Schaltplan DNP): Stiftleisten 1 × 2 und 1 × 3, RM 2,54.
2. Auf dem Adapter J1 und J2 als **Buchsenleisten von unten** einlöten, J3 von oben (Kerbe der Wanne wie im
   Bestückungsdruck).
3. **Vor dem ersten Aufstecken** den Adapter allein an 5 V legen (J2) und an J3 Pin 1 gegen Pin 7 messen: ca. 12,4 V.
4. Adapter auf J15/J16 stecken, Funkmodulkabel auf J3.
5. Unter dem Adapter liegt das ESP32-Modul mit dem U.FL-Pigtail. Prüfen, dass das Antennenkabel nicht gequetscht wird
   und der Gehäusedeckel schließt.

UART0 an J16 ist frei, weil der Logger der Firmware über USB läuft. Beim Start gibt der ESP32 sein Boot-Log mit
115200 Baud auf IO43 aus; das Funkmodul sieht dabei bei 4800 Baud nur Datenmüll mit falscher Prüfsumme.

## Fertigung

Günstiger ist die Bestellung zusammen mit den Sensorplatinen als [Fertigungsnutzen](../nutzen/README.md).
Einzeln: Dateien in `../fertigung/fernbedienung/`, Vorgehen wie bei der Hauptplatine
([Fertigung bei JLCPCB](../hauptplatine/README.md#fertigung-bei-jlcpcb)). JLCPCB bestückt 10 Teile:

| Teil | LCSC | Klasse |
|---|---|---|
| C1–C3 22 µF 0805 | C45783 | Basic |
| R1 100k, R2 5,1k, R3/R4 1k (0805) | C149504, C27834, C17513 | Basic |
| D1 B5819W (SOD-123) | C8598 | Basic |
| L1 22 µH 5 × 5 mm | C9391 | vor dem Bestellen prüfen: Footprint ist Sunlord SWPA5040S, Teil ist SMNR5040-220MT (gleiche Größe), Sättigungsstrom ≥ 1 A |
| U1 MT3608 (SOT-23-6) | C84817 | **Extended** (≈ 3 $ Rüstgebühr) |

Von Hand: J1, J2, J3. In der Bestückungsvorschau von JLCPCB die Drehlage von U1 und D1 prüfen.

**Auftragsnummer:** Auf der Unterseite steht der Platzhalter `JLCJLCJLCJLC`. Damit JLCPCB die Nummer dorthin druckt,
im Bestellformular bei „Mark on PCB“ die Option **„Order Number (Specify Position)“** wählen. Sonst setzt JLCPCB die
Nummer an eine beliebige Stelle.

## Einkaufsliste: von Hand bestückte Teile

| Ref. | Anz. | Teil |
|---|---|---|
| J1 | 1 | Buchsenleiste 1 × 3, RM 2,54, gerade |
| J2 | 1 | Buchsenleiste 1 × 2, RM 2,54, gerade |
| J3 | 1 | Wannenstecker 2 × 4, RM 2,54, gerade (IDC-Stiftleiste mit Wanne) |
| Hauptplatine J16 / J15 | je 1 | Stiftleiste 1 × 3 / 1 × 2, RM 2,54 |

## Offen

- Firmware (Modbus-RTU-Slave an UART0), siehe [docs/Fernbedienung.md](../../docs/Fernbedienung.md#was-die-firmware-können-müsste).
- Ob das Funkmodul eine nachgebaute Steuerung akzeptiert und ob die Funkadresse übernommen werden muss.
- Senderichtung: „Empfangen“ (Pin 5) ist nach der Ruhepegel-Messung sehr wahrscheinlich der Sendeausgang des Moduls,
  bestätigt ist das erst mit einem Mitschnitt.
