# Original-Funkfernbedienung weiter nutzen (Rekonstruktion, ungetestet)

Für alle, die an der Lüftung kein WLAN haben oder die Original-Fernbedienung behalten wollen. **Nichts davon ist mit
der OpenVent-Platine ausprobiert.** Alles stammt aus dem Handbuch, dem Typenschild des Funkmoduls und zwei
Hobbyprojekten, die die Schnittstelle an der *Original*-Steuerung mitgeschnitten haben. Firmware dafür gibt es noch
nicht. Wer es umsetzt: bitte Messwerte und Ergebnis hier nachtragen.

## Was verbaut ist

| Teil | Angaben |
|---|---|
| Funkmodul („Wireless Module“) im Gerät | Product 055807-067850, PN 4DTH0010P01V04E01, **Versorgung 12 V DC**, Software V03.08.01 (Typenschild) |
| Fernbedienung | z. B. DTH-029255-04, PN 4DTH0011P01V04E06 [2] |
| Funk | 868,4 MHz, Nordic nRF905 (GFSK/ShockBurst), Reichweite laut Handbuch ca. 30 m [2] |
| Anschluss an der Original-Steuerung | **J9**: 1 = 12 V, 2 = Senden, 3 = Empfangen, 4 = 0 V (Handbuch, Verdrahtungsplan S. 28) |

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
| Pegel | 3,3 V, „kein 5-V-Arduino anschließen“ | [2] Behauptung, **nicht gemessen** |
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

## Anschluss an die OpenVent-Platine (Vorschlag)

Die Platine hat keinen J9. Es geht aber ohne neue Platine mit einem Adapterkabel:

| Funkmodul (Kabel vom alten J9) | OpenVent |
|---|---|
| 12 V | Step-up-Modul 5 V → 12 V (z. B. MT3608, auf 12 V einstellen), Eingang von **J15** Pin 1 (+5V) und Pin 2 (GND). Strombedarf des Moduls unbekannt, vermutlich deutlich unter 100 mA. |
| Senden / Empfangen | **J16** Pin 2 TX (IO43) und Pin 3 RX (IO44), über je 1 kΩ in Reihe. Welcher Draht wohin, vorher messen. |
| 0 V | J16 Pin 1 (GND) |

J15 und J16 sind unbestückt, also Stiftleisten einlöten. Der Logger der Firmware läuft über USB, UART0 an J16 ist frei.

**Vorher an der Original-Steuerung messen** (Gerät offen, Elektrofachkraft, siehe Sicherheitshinweise):
1. Spannung an J9 Pin 2 und Pin 3 gegen Pin 4 im Ruhezustand: Ruhepegel 3,3 V oder 5 V? Wer sendet (Oszilloskop
   oder Logic-Analyzer an beiden Leitungen, dann eine Taste auf der Fernbedienung drücken)?
2. Liegt der Pegel bei 5 V, braucht der ESP32-Eingang einen Spannungsteiler (z. B. 1 kΩ / 2 kΩ) oder einen Pegelwandler.
3. Mitschnitt von 4800 8N1 auf beiden Leitungen. Damit lässt sich prüfen, welche Register das Funkmodul tatsächlich liest
   und schreibt.
4. **Die Funkadresse sichern:** Register 5 und 6 auslesen (`01 03 00 05 00 02 D4 0A`, z. B. mit USB-UART-Adapter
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

- J9-Pegel, Senderichtung, Strombedarf des Moduls: nicht gemessen.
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
