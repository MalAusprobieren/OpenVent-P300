"""Erzeugt den Footprint Sensirion SDP81x (Schlauchanschluss) nach Datenblatt SDP8xx-Digital V1.1, Fig. 3.

Koordinaten in mm, Blick auf die Sensorseite, Ursprung = Mitte zwischen den Pins (x) / Achse der Schraubloecher (y).
Pins 0,8 mm Bohrung im Raster 2 mm bei y = +2,75: 1 SCL, 2 VDD, 3 GND, 4 SDA.
Clip-Loecher 2,0 mm, Positionierloecher 0,8 mm, Schraubloecher B (optional) bei x = +-12.
Aufruf: python -I tools/gen_sdp81x_footprint.py
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "drucksensor", "lib", "Drucksensor.pretty",
                   "Sensirion_SDP81x.kicad_mod")
PINS = [("1", -3.0), ("2", -1.0), ("3", 1.0), ("4", 3.0)]
CLIPS = [(-11.1, -4.45), (-11.1, 5.95), (11.1, -5.95), (11.1, 5.95)]   # Durchmesser 2,0
LOCATE = [(-11.3, 3.0), (11.3, -3.0)]                                   # Durchmesser 0,8
SCREWS = [(-12.0, 0.0), (12.0, 0.0)]                                    # Gehaeuse 2,9 mm, Schrauben von unten
SCREW_D = 3.0


def f(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


lines = ['(footprint "Sensirion_SDP81x"', '\t(version 20241229)', '\t(generator "pcbnew")', '\t(generator_version "9.0")',
         '\t(layer "F.Cu")',
         '\t(descr "Sensirion SDP810/SDP811 Differenzdrucksensor mit Schlauchanschluss, THT, nach Datenblatt SDP8xx-Digital V1.1 Fig. 3")',
         '\t(tags "Sensirion SDP810 SDP8xx differential pressure")',
         '\t(property "Reference" "REF**" (at 0 -10.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         '\t(property "Value" "Sensirion_SDP81x" (at 0 10.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
         '\t(attr through_hole)']
# Gehaeuse 29 x 18 mm
for layer, w, d in (("F.SilkS", 0.12, 0.11), ("F.Fab", 0.1, 0.0), ("F.CrtYd", 0.05, 0.25)):
    x, y = 14.5 + d, 9.0 + d
    lines.append(f'\t(fp_rect (start {f(-x)} {f(-y)}) (end {f(x)} {f(y)}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))')
lines.append('\t(fp_text user "SCL VDD GND SDA" (at 0 5.2 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))')
lines.append('\t(fp_circle (center -4.5 2.75) (end -4.2 2.75) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))')
for num, x in PINS:
    shape = "rect" if num == "1" else "circle"
    lines.append(f'\t(pad "{num}" thru_hole {shape} (at {f(x)} 2.75) (size 1.3 1.3) (drill 0.8) (layers "*.Cu" "*.Mask"))')
for (x, y) in CLIPS:
    lines.append(f'\t(pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size 2 2) (drill 2) (layers "*.Cu" "*.Mask"))')
for (x, y) in LOCATE:
    lines.append(f'\t(pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size 0.8 0.8) (drill 0.8) (layers "*.Cu" "*.Mask"))')
for (x, y) in SCREWS:
    lines.append(f'\t(pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size {f(SCREW_D)} {f(SCREW_D)}) (drill {f(SCREW_D)}) (layers "*.Cu" "*.Mask"))')
lines.append(')')
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + "\n")
print("geschrieben:", os.path.normpath(OUT))
