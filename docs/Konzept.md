# Konzept Ersatzplatine (ESP32)

Stand 2026-11-08. Grundlage: `Original-Platine.md`, `Luefter.md`. Alles Pegel-/Stromwerte noch am Gerät zu messen.

## Blöcke

| Block | Lösung | Begründung |
|---|---|---|
| Controller | ESP32-WROOM-32UE (u.FL) + Pigtail auf RP-SMA außen am Gehäuse | Metallgehäuse; ESPHome |
| Netzteil | 230 V → 12 V (Hi-Link/Mean Well, ≥ 10 W) → 3,3 V (LDO/Buck). **Kein 10 V-Zweig** | Sensoren (Druck) brauchen 12 V; 10 V liefern die Lüfter selbst |
| Lüfter ×2 | Treiberstufe (s. u.), Tacho-Eingang, 230 V dauernd über Türkontakt | Lüfter laufen nur über Sollwert |
| Bypass | 2 Relais (Sommer/Winter, 230 V, ein Motor, gemeinsamer N) | Handbuch J2 Pin 3/4/7; Motor-Daten am Gerät prüfen |
| Temperatur ×4 | Original-NTC (≈ 2,7 kΩ @ 25 °C, B ≈ 3850 K) → Spannungsteiler → ADS1115 | Fühler im Gerät bleiben; Kennlinie aus Tabelle |
| Druck ×2 | Original-Sensoren an 12 V → ADS1115 (PGA passend zu ≈ 2 V) | Typ noch ablesen |
| Reserve | Relais A-1/A-2 (potentialfrei), 0–10 V-Ausgang Vorheizregister, I²C-Header, Reset-Taster | wie Original, optional bestücken |

## Lüfter-Treiberstufe (je Lüfter)

```
ESP32 GPIO (3,3 V) --R(Basis)--> NPN (BC847) --Kollektor--> Eingang IC1a (HEF4093, NAND)
                                          Pull-up 47k auf +10V(Lüfter, rot)   (Eingang 2 des NAND auf +10V)
IC1a Ausgang --470 Ω--> gelb (Steuereingang)      [optional RC-Filter für analog]
IC1 Versorgung: +10V = roter Draht des Lüfters (nur wenige µA), GND = blau
Tacho (weiß): Pull-up auf 3,3 V --> ESP32 pulse_counter (1 Imp/U, ≤ 53 Hz)
```

- Nicht invertierend, Reset-sicher: ESP32-Pin Low/Hi-Z → Transistor sperrt → NAND-Eingang hoch →
  Ausgang Low → Lüfter aus. (Nur Transistor + Pull-up würde beim Booten Vollgas geben.)
- Pull-down 100 kΩ am Steuereingang als Rückfallebene.
- Je ein Treiber **pro Lüfter** mit eigener roter 10 V-Quelle, GND (blau) aller SELV-Pins an ESP32-GND.
- Rot (+10 V) belasten: nur IC-Versorgung und Pull-ups, Gesamtstrom < 1,1 mA (gemessen prüfen!).
- Tacho-Open-Collector: Pull-up nur nach 3,3 V, nicht nach 10 V.
- Zweiter NAND-Eingang auf +10V legen, die zwei übrigen NAND-Gatter des Chips (je Lüfter ein Gatter)
  sind frei: ein HEF4093 reicht für beide Lüfter.

## Netzseite

- 230 V-Anschluss J1, Sicherung, Varistor; Türkontakt (weißer Unterbrecherschalter) in der Lüfter-Netzleitung,
  Bypass-Relais dahinter.
- Netz- und SELV-Bereich räumlich trennen (≥ 6 mm Kriech-/Luftstrecke, Schlitz in der Leiterplatte unter Relais).
- Lüfter, Bypass, J3-Relais: Schraubklemmen, nicht die Original-Stecker nachbauen (außer Wunsch nach Steckbarkeit).

## Software (ESPHome)

Aus `Original-Platine.md`: Stufen 70/100/130 %, Tacho-Ausfallerkennung → Fehler 05, Frostschutz,
Bypass-Bedingung, Vorheizregister, Wochenprogramm in HA, Watchdog, definierter Zustand beim Boot.
Druckregelung (Konstantvolumenstrom, Kalibrierung) als zweiter Schritt; zuerst einfache
Drehzahlstufen mit Tacho-Überwachung.

## Reihenfolge

1. **Lüfter zuerst:** Treiberstufe auf Steckbrett, PWM-Pegel/Frequenz am Original messen (Oszi), prüfen
   ob der Lüfter PWM direkt annimmt und ab welchem Tastgrad er läuft. Typenschild lesen.
2. Prototyp: ESP32 + Treiber + Tacho am Gerät, ESPHome-Grundkonfiguration, Betrieb ohne Bypass/Druck.
3. Sensoren (NTC, Druck) anbinden, Bypass-Relais, Frostschutz.
4. Schaltplan/Layout in KiCad, Netzteil und Netzseite zuletzt (Sicherheit, Abstände).
5. Fertigung (JLCPCB), Inbetriebnahme, Kalibrierung.
