# Fehlersuche AP300 (ERROR 05, S2 blinkt)

## Befund (Stand 2026-11-08, von Chris)

- ERROR 05, S2 blinkt (S1 = Fortluft, S2 = Zuluft). Zuluftlüfter getauscht → keine Änderung.
- Beim Einschalten dreht **keiner** der Lüfter; an den Motorklemmen der Platine liegen 230 V an.
- Auf der Platine leuchten eine rote und eine grüne LED.
- Elkos auf der Platine getauscht → keine Änderung.
- Lüfter sind EC-Motoren (ebm-papst): 230 V Dauerversorgung + Sollwert (0–10 V/PWM), Tacho zurück.
  Ohne Sollwert stehen sie still, die Platine sieht keinen Tacho → ERROR 05, beide Lüfter aus.
- Bisheriger Schluss: 10 V auf der Platine fehlen → Ursache auf der Steuerplatine.

## Vorbehalt zum Schluss

Laut Handbuch (J4 Pin 3/7 "10 V (Ventilator 1/2)"), Forum und ebm-papst-Anleitung (`Luefter.md`:
rot = +10 V Ausgang, max. 1,1 mA) liefert **der Lüfter** die 10 V an die Platine, nicht umgekehrt; die Platine nutzt sie zur Versorgung des PWM-Treibers (HEF4093) und als
Pegel. "10 V fehlen" kann also auch heißen: Lüfter bekommt keine Netzspannung, Lüfter-Elektronik
tot oder Stecker/Leitung unterbrochen. Dass das Tauschen eines Lüfters nichts ändert, spricht
gegen den Lüfter, schließt aber den **gemeinsamen** Pfad nicht aus (230 V-Zweig, Türkontakt, Stecker).
Vor dem Nachbau messen:

1. 230 V direkt am **Lüfterstecker** (nicht nur an der Platine) bei geschlossenem Türkontakt.
2. An J4 (Lüfter angesteckt): 10 V zwischen Pin 3–4 bzw. 7–8; PWM-Pegel an Pin 2/6.
3. Ein Lüfter allein am Netz (stromlos aufbauen, Sollwert-Pin auf 10 V legen): dreht er?

## Fallen

- **Türkontakt (weißer Unterbrecherschalter):** Bei abgenommenem Frontdeckel offen → Lüfter laufen
  nie. Beim Test gedrückt halten. Hinter dem Schalter liegt weiter Netzspannung an.
- Kalibrierung geht nur mit laufenden Lüftern; nach Platinenreset sonst ERROR 01.
- Reset: Gerät kurz stromlos, wieder ein; innerhalb 1 min Deckel ab, Wärmetauscher raus; schwarzen
  Reset-Knopf halten + weißen Unterbrecher drücken, beide loslassen. Alle Einstellungen weg.

## Plan A: Reparatur

Elkos im Netzteilteil getauscht, ohne Wirkung. Weiter: Spannungsregler (Ein-/Ausgang), Gleichrichter,
Dioden, Lötstellen am Kühlkörper; die Maßnahmen oben (10 V) zuerst, damit klar ist, wo gesucht wird.
Nur stromlos löten, Elkos entladen.

## Plan B: ESP32-Ersatz (Ideen aus früherer Diskussion, noch nicht geprüft)

| Funktion | Idee | Anmerkung |
|---|---|---|
| Sollwert ×2 | Transistor + HEF4093 je Lüfter, PWM mit 10 V-Pegel (wie Original), siehe `Konzept.md` | Lüfter nimmt 0–10 V oder PWM; 10 V kommen vom Lüfter (rot, 1,1 mA), kein Netzteil |
| 10 V | entfällt | vom Lüfter |
| Tacho ×2 | Optokoppler (PC817) → Pulse Counter | Impulse/U und Pegel aus Lüfter-Datenblatt |
| Differenzdruck ×2 | ADS1115 + Originalsensoren (SM5552?) oder Sensirion SDP810/SDP31 | Original: 12 V, ≈2 V nach Abgleich |
| Temperatur ×4 | Original-NTCs über ADC (Kennlinie siehe Original-Platine.md) oder DS18B20 | Fühler sitzen im Gerät; Tausch vermeiden |
| Bypass | Relais, Motor 230 V laut Handbuch (J2 Pin 3/4/7) | Paste vermutete 24 V → am Motor prüfen |
| Türkontakt | Lüfter hardwareseitig sperren | nicht nur per Software |
| Netzteil | Mean Well IRM-10-24 o. ä. | Hi-Link o. ä. reicht ggf. (12 V für Sensoren) |
| Controller | ESP32-WROOM-32U / S3-WROOM-1U (u.FL) + Pigtail auf RP-SMA | Metallgehäuse; Alternative Ethernet (WT32-ETH01, Olimex POE) |

Software (ESPHome): Stufen 1/2/3 = 70/100/130 %, Tacho-Ausfallerkennung, Frostschutz, Bypass-Logik,
Wochenprogramm in HA, Watchdog, definierter Zustand beim Boot. Details in `Original-Platine.md`.

## Offen

- [ ] Lüfter-Typenschild → Datenblatt (Sollwert, 10 V-Ausgang, Tacho, Aderfarben)
- [ ] Strombedarf 10 V-Leitung
- [ ] Bypassmotor: 230 V oder 24 V, Anzahl Leitungen
- [ ] Drucksensor-Typ ablesen
- [ ] Netzwerkkabel in der Nähe der KWL?
- [ ] Community-Projekte für AP300/AP450 (mikrocontroller.net, FHEM)

## Sicherheit

Platine und Lüfter hängen an 230 V. Netz- und Kleinspannungsteil trennen, Messaufbauten nur stromlos
ändern.
