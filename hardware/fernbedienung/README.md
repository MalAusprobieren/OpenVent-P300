# OpenVent P300 – Adapter für die Original-Funkfernbedienung (v1.0, fehlerhaft)

> 🛑 **v1.0 ist falsch belegt: nicht nachbauen, nicht bestellen, das Originalkabel nicht auf J3 stecken.**
> An J3 ist die **Belegung gegenüber dem Originalkabel gespiegelt, 12 V und 0 V sind vertauscht** (festgestellt am 2026-12-29 am gefertigten Adapter).
> Das Funkmodul wird verpolt versorgt, die Drossel L1 wird sehr heiß. **Funkmodul, Adapter und der ESP32 auf der
> Hauptplatine können dabei beschädigt werden.** Schaltplan, Layout und alle Fertigungsdateien (auch im
> [Nutzen](../nutzen/README.md)) enthalten den Fehler noch. Siehe [Fehler in v1.0](#fehler-in-v10).

> ⚠️ Ungeprüfter Entwurf: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Der Adapter selbst führt nur 5 V / 12 V, wird aber im Lüftungsgerät auf die Hauptplatine gesteckt.

Kleine Aufsteckplatine, mit der das **Original-Funkmodul** der Pluggit-Fernbedienung an der neuen Steuerung weiterlaufen soll,
z. B. für alle, die an der Lüftung kein WLAN haben. Hintergrund, Protokoll (Modbus RTU, 4800 8N1) und Messwerte:
[docs/Fernbedienung.md](../../docs/Fernbedienung.md). **Firmware dafür gibt es noch nicht.** Der Adapter v1.0
ist gefertigt: Der Step-up liefert 12,5 V, die Belegung von J3 ist falsch.

## Fehler in v1.0

- **Befund:** Mit dem Originalkabel an J3 wurde L1 sehr heiß. Ohne Funkmodul bleibt sie kalt, und an J3 liegen 12,5 V.
  Ursache: Die vier belegten Pins sind gespiegelt, also 12 V mit 0 V und Senden mit Empfangen vertauscht. Mit komplett
  gespiegeltem Anschluss leuchtet die LED am Funkmodul.

  | J3 Pin | v1.0 (falsch) | v1.1 (soll, für das Originalkabel) |
  |---|---|---|
  | 1 | +12 V | GND |
  | 3 | Senden | Empfangen |
  | 5 | Empfangen | Senden |
  | 7 | GND | +12 V |
  | 2, 4, 6, 8 | frei | frei |

- **Wie es dazu kam:** Das Handbuch zählt J9 einreihig (1–4). Die Zuordnung auf die Pins 1/3/5/7 des 2 × 4-Steckers war
  aus Fotos abgeleitet und nicht am Kabel nachgemessen.
- **Noch offen:** Die Versorgung ist mit der gespiegelten Belegung bestätigt, die Datenleitungen nicht. Die Kommunikation
  ist nicht getestet.
- **Vorhandene v1.0-Platinen:** nur mit einzeln zugeordneten Adern verwenden, nach Signal und nicht nach Steckerposition.
  Vor dem Anschließen 12 V und 0 V am Kabelende nachmessen, zuerst nur die Versorgung anschließen, mit Strombegrenzung.

**Für die nächste Version (v1.1) zu ändern:**

1. J3 in Schaltplan und Layout nach der Tabelle oben spiegeln.
2. Vor der Bestellung die Datenleitungen mit einem Mitschnitt bestätigen (4800 8N1).
3. Signalnamen neben J3 in den Bestückungsdruck, Versionsnummer auf v1.1.
4. Verpolschutz oder Strombegrenzung für den 12-V-Ausgang prüfen.
5. ERC/DRC, Fertigungsdateien neu erzeugen, danach auch den Nutzen.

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
| J3 | Wannenstecker 2 × 4, RM 2,54, Oberseite | Kabel vom Funkmodul (früher J9 der Original-Steuerung) | v1.0: 1 +12 V, 3 Senden, 5 Empfangen, 7 GND; 2, 4, 6, 8 frei. **Passt nicht zum Originalkabel** |

Die Tabelle zeigt, was auf der Platine v1.0 tatsächlich an J3 liegt. Die frühere Angabe, das Originalkabel passe 1:1 und
sei durch die Wanne verpolsicher, war **falsch**. Beim Verdrahten einzelner Adern sorgfältig nachzählen: Um eine Position
versetzt liegen 12 V an einer Datenleitung, und es gibt keinen Pegelwandler, der das abfängt.

## Aufbau und Einbau

1. Auf der Hauptplatine **J15 und J16** bestücken (dort im Schaltplan DNP): Stiftleisten 1 × 2 und 1 × 3, RM 2,54.
2. Auf dem Adapter J1 und J2 als **Buchsenleisten von unten** einlöten, J3 von oben (Kerbe der Wanne wie im
   Bestückungsdruck).
3. **Vor dem ersten Aufstecken** den Adapter allein an 5 V legen (J2) und an J3 Pin 1 gegen Pin 7 messen: ca. 12,4 V.
4. Adapter auf J15/J16 stecken. **Bei v1.0 das Funkmodulkabel nicht auf J3 stecken**, siehe [Fehler in v1.0](#fehler-in-v10).
5. Unter dem Adapter liegt das ESP32-Modul mit dem U.FL-Pigtail. Prüfen, dass das Antennenkabel nicht gequetscht wird
   und der Gehäusedeckel schließt.

UART0 an J16 ist frei, weil der Logger der Firmware über USB läuft. Beim Start gibt der ESP32 sein Boot-Log mit
115200 Baud auf IO43 aus; das Funkmodul sieht dabei bei 4800 Baud nur Datenmüll mit falscher Prüfsumme.

## Fertigung

> 🛑 Die Dateien von v1.0 nicht bestellen, J3 ist falsch belegt.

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

- **J3 korrigieren (v1.1)**, siehe [Fehler in v1.0](#fehler-in-v10).
- Firmware (Modbus-RTU-Slave an UART0), siehe [docs/Fernbedienung.md](../../docs/Fernbedienung.md#was-die-firmware-können-müsste).
- Ob das Funkmodul eine nachgebaute Steuerung akzeptiert und ob die Funkadresse übernommen werden muss.
- Senderichtung: „Empfangen“ (Pin 5) ist nach der Ruhepegel-Messung sehr wahrscheinlich der Sendeausgang des Moduls,
  bestätigt ist das erst mit einem Mitschnitt.
