# Lüfter ebm-papst R3G190-RC05-03 (Motor M3G055-BI)

Quelle: `ref/ebm-R3G190-BA.pdf` (Betriebsanleitung, Freigabe 2026-08-18, nicht im Repo). Typenschild am
Gerät noch gegenzulesen — die Anleitung gilt für die Baureihe, der Pluggit-Lüfter kann ein
Variantenstand (andere Kennlinie/Parametrierung) sein.

## Daten

230 V (200–240 V), 50/60 Hz, 83 W, 0,75 A, 3200 min⁻¹ max, S1. Schutz: Rotorlage/Blockierung
(Neustart automatisch), Überspannung, Übertemperatur. Reset von Schutzabschaltungen: Netz ≥ 25 s aus.

## Anschluss (Kapitel 4.4)

| Pin | Farbe | Funktion |
|---|---|---|
| — | schwarz / blau / grün-gelb | L / N / PE |
| 1 GND | blau | Bezugsmasse Steuerschnittstelle (SELV) |
| 2 | gelb | **Steuereingang** 0–10 V **oder** PWM, Impedanz 100 kΩ, Kennlinie parametrierbar |
| 3 | rot | **+10 V Ausgang, max. 1,1 mA** (für externe Geräte, z. B. Poti) |
| 4 | weiß | **Tacho**: Open Collector, 1 Impuls/Umdrehung |

Steuerseite ist sicher vom Netz getrennt (SELV): der ESP32 kann direkt an Steuereingang/Tacho,
ohne Optokoppler für die Netztrennung. Gemeinsame Masse (blau) mit dem ESP32 ist erlaubt.

## Folgerungen

- **Rot (+10 V) ist ein Ausgang mit 1,1 mA.** Dort darf nichts eingespeist werden und nichts Nennenswertes
  hängen. Ein externes 10 V-Netzteil an diesem Pin speist in die Motorelektronik zurück → riskant
  (Bastelaufbau abbauen, siehe unten).
- Original-PWM-Pfad (Platine): Transistor → Schmitt-Trigger → Entkopplung 470 Ω, Pull-up 47 kΩ auf die
  10 V des Lüfters. Das lässt sich mit 1 Transistor je Lüfter nachbauen: Open-Collector gegen
  gelb, Pull-up auf rot. Ohne separates Netzteil, ohne DAC.
- Alternativ 0–10 V per DAC (z. B. GP8403) auf gelb; dann keine 10 V vom Lüfter nötig. Welche Variante
  besser regelt, hängt von der Kennlinie ab (ob Totband/Abschaltschwelle) — Test am Gerät.
- Tacho: 1 Impuls/U → bei 3200 min⁻¹ nur 53 Hz; Pull-up auf 3,3 V, ESP32 `pulse_counter`.
- **Fail-safe:** Wird der Steuereingang nicht beschaltet bzw. fällt die Sollwert-Quelle weg, kann der Motor
  laut Anleitung ("bei angelegter Steuerspannung … läuft der Motor automatisch wieder an") ungewollt
  starten — Verhalten bei offenem Eingang am Lüfter prüfen.
- Nicht in der Anleitung: PWM-Frequenz/Pegel, Verhalten bei offenem Eingang, Abschaltschwelle.
  Mit Oszi an der Originalplatine messen oder bei ebm-papst nachfragen.
