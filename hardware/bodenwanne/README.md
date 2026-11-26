# Bodenwanne (optional)

> ⚠️ Netzspannung, ungeprüfter Entwurf: vor jeder Verwendung die [Sicherheitshinweise und den Haftungsausschluss](../../README.md#sicherheitshinweise-und-haftungsausschluss) lesen. Arbeiten an Netzspannung nur durch Elektrofachkräfte.

3D-Druckteil für den Betrieb der Hauptplatine auf dem Tisch, z. B. bei der Inbetriebnahme. Es deckt die
Unterseite mit allen 230-V-Lötstellen ab. Im Gerät wird die Wanne nicht gebraucht, die Platine sitzt dort auf
den Original-Befestigungen.

**Die Oberseite bleibt offen.** Mini-Fit-Stecker, Sicherung, Relaiskontakte und das Netzteil führen Netzspannung.
Netzstecker ziehen, bevor du dort etwas anfasst.

- Modell: [`bodenwanne.scad`](bodenwanne.scad) (OpenSCAD, parametrisch). STL erzeugen mit
  `openscad -o bodenwanne.stl bodenwanne.scad`.
- Material PETG oder ASA, 0,2 mm Schicht, 3 Wände, keine Stützen nötig.
- Befestigung: 4 × M3 × 16 von oben durch Platine und Dom, Mutter in der Sechskanttasche unten.
- Abstand Boden – Platinenunterseite 8 mm (`dom_h`), Wand 1,5 mm über die Platinenoberseite.
- Lüftungsschlitze unter dem Netzteil, Griffmulden an beiden Längsseiten.
