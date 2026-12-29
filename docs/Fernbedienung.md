# Original-Funkfernbedienung weiter nutzen (Rekonstruktion, Adapter v1.0 fehlerhaft)

> 🛑 **Der Adapter v1.0 ist falsch belegt.** J3 ist gegenüber dem Originalkabel gespiegelt, 12 V und 0 V sind vertauscht. Das kann
> Funkmodul, Adapter und ESP32 beschädigen. Nicht nachbauen und das Originalkabel nicht aufstecken. Details und nötige
> Änderungen: [hardware/fernbedienung](../hardware/fernbedienung/README.md#fehler-in-v10).

Für alle, die an der Lüftung kein WLAN haben oder die Original-Fernbedienung behalten wollen. **Die
Kommunikation mit der OpenVent-Platine ist nicht ausprobiert.** Alles stammt aus dem Handbuch, dem Typenschild des Funkmoduls und zwei
Hobbyprojekten, die die Schnittstelle an der *Original*-Steuerung mitgeschnitten haben. Firmware dafür gibt es noch
nicht. Wer es umsetzt: bitte Messwerte und Ergebnis hier nachtragen.

## Was verbaut ist

| Teil | Angaben |
|---|---|
| Funkmodul („Wireless Module“) im Gerät | Product 055807-067850, PN 4DTH0010P01V04E01, **Versorgung 12 V DC**, Software V03.08.01 (Typenschild) |
| Fernbedienung | z. B. DTH-029255-04, PN 4DTH0011P01V04E06 [2] |
| Funk | 868,4 MHz, Nordic nRF905 (GFSK/ShockBurst), Reichweite laut Handbuch ca. 30 m [2] |
| Anschluss an der Original-Steuerung | **J9**, 2 × 4 Wannenstecker RM 2,54 (Foto der Original-Platine). Laut Handbuch (Verdrahtungsplan S. 28, einreihig gezählt): 1 = 12 V (rot), 2 = Senden (gelb), 3 = Empfangen (grün), 4 = 0 V (rosa). Auf J3 des Adapters bezogen liegt das Originalkabel so: **Pin 1 = 0 V, 3 = Empfangen, 5 = Senden, 7 = 12 V** (Versorgung am Gerät bestätigt, Datenleitungen noch nicht). Die frühere, aus Fotos abgeleitete Zuordnung war genau gespiegelt und falsch. Vor dem Anschließen messen. **Nicht** auf eine 1 × 4-Leiste umstecken: Ein um eine Reihe oder Spalte versetzter Stecker legt 12 V an eine Datenleitung. |

## Wie die Fernbedienung angebunden ist

Das Funkmodul ist **kein dummer Funk-Durchreicher**: Es spricht über J9 per UART **Modbus RTU** mit der Steuerung und
setzt das selbst in Funkpakete für die Fernbedienung um. Die Steuerung ist dabei **Slave**, das Funkmodul ist **Master**.
Das Funkmodul fragt die Werte ab, die die Fernbedienung anzeigt, und schreibt, was dort eingestellt wird (Stufe, Uhrzeit,
Wochenprogramm usw.). Herleitung: Der Teensy-Proxy von d00616 [1] reicht die Anfragen der Funkmodul-Seite an die
Hauptplatine durch und gibt deren Antworten zurück. Getestet hat [1] das mit Funkmodul-Software 03.08.01, also derselben
Version wie auf dem Typenschild oben, mit 02.00.03 dagegen nicht.

| Parameter | Wert | Quelle, Sicherheit |
|---|---|---|
| Schnittstelle | UART, 4800 Baud, 8N1 | [1] Quelltext, sicher |
| Pegel | **3,3 V**: Funkmodul allein mit 12 V an Pin 1/7 versorgt, J9 Pin 5 („Empfangen“) gegen Pin 7 in Ruhe 3,19 V | gemessen (2026-12), bestätigt [2] („kein 5-V-Arduino anschließen“) |
| Strombedarf Funkmodul | ca. 20 mA bei 12 V | gemessen (2026-12) |
| Protokoll | Modbus RTU, Slave-Adresse 1, Funktion 0x03 (Lesen) und 0x10 (Schreiben), CRC-16/Modbus (Low-Byte zuerst) | [1] Quelltext und Testvektor, sicher |
| Pausen | Frame-Ende nach 3,5 Zeichen (ca. 7 ms) | [1] |
| Beispiel | `01 03 00 05 00 02 D4 0A` = lies Register 5–6 | [1] test.cpp |

Welcher J9-Pin auf welcher Seite Sendeleitung ist („Senden“ aus Sicht der Steuerung oder des Moduls), ist nicht
dokumentiert. Das muss man am Gerät messen.

### Register (aus dem Wiki von [1], „keine Gewähr“)

| Reg. | r/w | Bedeutung |
|---|---|---|
| 0 | rw | Lüfterstufe (Werte 0, 9, 1, 2, 3; was 9 bedeutet, ist offen) |
| 1 | rw | Grundeinstellung Volumenstrom / 10 |
| 2 | rw | Wochentag als Bit (1 = Mo, 2 = Di, 4 = Mi … 64 = So) |
| 3, 4 | rw | Stunde, Minute |
| 5, 6 | ? | **Funkadresse der Fernbedienung**, Teil 1 und 2 |
| 7 | rw | 1 schreiben = Kalibrieren |
| 13 | rw | 4 = raumluftabhängige Feuerstätte, 0 = keine |
| 14, 15 | rw | Sommerbypass Max / Min |
| 16–19 | r | T1–T4 (ganze °C, vorzeichenbehaftet) |
| 20, 21 | r | S1/2, S2/2 |
| 24 | r | Status Vorheizregister |
| 25 | r | Kalibrierung: 0 = nicht kalibriert, 2 = läuft, 3 = fertig |
| 30 | r | Sommerbypass: 127 = inaktiv, 255 = aktiv |
| 33–36 | r | Drehzahl Lüfter S1 / S2 (je H- und L-Byte) |
| 38, 39 | r | Fehler-/Anlauf-Countdown (H/L) |
| 512 + 6·n | rw | Wochenprogramm n (0–19): Stufe, Wochentage, Start h/min, Ende h/min |
| 1024–1043 | r | „komprimiert“: Register 1024 + k enthält Register 2k (H) und 2k+1 (L). **Diese fragt die Fernbedienung ab.** |

Eine Fehlercode-Tabelle fehlt im Wiki. Aus einem Forumsbeitrag zu einer älteren Protokollversion [3]: 12 = Filter
verschmutzt, 21 = Drucksensor (S1 blinkt), 52 = Zuluftlüfter (S2 blinkt). Wo diese Codes im neuen Protokoll stehen, ist
offen.

## Anschluss an die OpenVent-Platine: Adapterplatine

Die Hauptplatine hat keinen J9. Dafür gibt es die Aufsteckplatine
[hardware/fernbedienung](../hardware/fernbedienung/README.md) (v1.0 gefertigt, **J3 falsch belegt**, wird geändert). Sie
steckt auf **J15** (+5V, GND) und **J16** (GND, TX IO43, RX IO44) der Hauptplatine. Darauf sitzen:

- ein Step-up MT3608 von 5 V auf ca. 12,4 V für das Funkmodul;
- je 1 kΩ in Reihe in „Senden“ und „Empfangen“, sonst direkt an den ESP32, weil das Modul 3,3-V-Logik hat;
- ein Wannenstecker 2 × 4 für das J9-Kabel. **In v1.0 sind 12 V und 0 V vertauscht, das Originalkabel darf nicht
  aufgesteckt werden.**

J15 und J16 sind auf der Hauptplatine unbestückt, also Stiftleisten einlöten. Der Logger der Firmware läuft über USB,
UART0 an J16 ist frei.

**Noch zu messen bzw. zu sichern**, wer eine funktionierende Original-Steuerung hat (Gerät offen, Elektrofachkraft,
siehe Sicherheitshinweise):
1. Wer sendet: Oszilloskop oder Logic-Analyzer an J9 Pin 3 und Pin 5, dann eine Taste auf der Fernbedienung drücken.
2. Mitschnitt von 4800 8N1 auf beiden Leitungen. Damit lässt sich prüfen, welche Register das Funkmodul tatsächlich liest
   und schreibt.
3. **Die Funkadresse sichern:** Register 5 und 6 auslesen (`01 03 00 05 00 02 D4 0A`, z. B. mit USB-UART-Adapter
   anstelle des Funkmoduls). Die Adresse steht im EEPROM der *alten* Steuerung. Liefert die neue Steuerung eine andere,
   erkennt das Funkmodul die gekoppelte Fernbedienung vermutlich nicht mehr. Wie ein neues Anlernen abläuft, ist unbekannt.

## Was die Firmware können müsste

- Modbus-RTU-**Slave** mit Adresse 1 an UART0 (IO43/IO44), 4800 8N1.
- Funktion 0x03: Register 0–39 und die komprimierten 1024–1043 aus den Werten der ESPHome-Steuerung beantworten (Stufe,
  T1–T4, Drehzahlen, Bypass, Kalibrierstatus 3 usw.), Register 5/6 mit der gesicherten Funkadresse.
- Funktion 0x10: Schreibzugriffe übernehmen, mindestens Register 0 (Stufe) und 2–4 (Uhrzeit), sinnvollerweise 512 ff.
  (Wochenprogramm), sonst bestätigen und verwerfen.
- ESPHome bringt einen Modbus-Server nur eingeschränkt mit (`modbus_controller` mit `server_registers`, nur Lesen). Für
  die Schreibzugriffe braucht es vermutlich eine eigene Komponente oder einen UART-Lambda.

## Offene Punkte

- Adapter korrigieren (v1.1): J3 spiegeln. Die übrigen Pin-Nummern in diesem Dokument (Messwerte, Mitschnitt) folgen noch
  der alten Zuordnung 1 = 12 V, 3 = Senden, 5 = Empfangen, 7 = 0 V; maßgeblich ist der Signalname.
- Senderichtung nicht gemessen. Gemessen am Modul allein: Pegel 3,3 V (Pin 5 liegt in Ruhe auf 3,19 V, vermutlich
  der Sendeausgang des Moduls) und Strombedarf ca. 20 mA bei 12 V.
- Bedeutung von Stufe 9, Lage der Fehlercodes, Register für Filteranzeige.
- Ob das Funkmodul eine nachgebaute Steuerung akzeptiert: Es gibt keinen dokumentierten Versuch. Bekannt ist nur, dass
  ein Proxy *zwischen* Modul und Original-Steuerung funktioniert [1].

## Quellen

1. d00616/P300: Teensy-Proxy zwischen Funkmodul und Hauptplatine, Quelltext und Wiki „Modbus Register“ –
   <https://github.com/d00616/P300>, <https://github.com/d00616/P300/wiki/Modbus-Register>
2. ClemensMueller1/pluggit (laut eigener Angabe ungetestet): Funkseite nRF905/868 MHz, UART-Pegel –
   <https://github.com/ClemensMueller1/pluggit>
3. KNX-User-Forum, „Pluggit Lüftungsanlage anbinden“, Seite 17 (Beitrag von 2018) –
   <https://knx-user-forum.de/forum/%C3%B6ffentlicher-bereich/knx-eib-forum/25323-pluggit-l%C3%BCftungsanlage-anbinden/page17>
