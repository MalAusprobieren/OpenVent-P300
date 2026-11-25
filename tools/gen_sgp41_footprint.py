"""Erzeugt den Footprint Sensirion SGP41 (DFN-6, 2,44 x 2,44 mm, Raster 0,8 mm) nach Datenblatt SGP41 V1.0, Fig. 18.

KiCad 10 bringt dafuer keinen Footprint mit. Koordinaten in mm, Draufsicht, Ursprung = Gehaeusemitte.
Pins: 1 VDD, 2 VSS, 3 SDA (links, von oben nach unten), 4 n/a, 5 VDDH, 6 SCL (rechts, von unten nach oben);
Pad 7 = Die-Pad (GND, Fase oben links = Pin-1-Seite). Pads NSMD, Schablone 125-150 um.
Landepads 0,55 x 0,4 mm, Mittenabstand der Reihen 2,3 mm; Die-Pad 1,25 x 1,7 mm, Paste 1,05 x 1,5 mm.
Aufruf: python -I tools/gen_sgp41_footprint.py
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "abluftsensor", "lib", "Abluftsensor.pretty",
                   "Sensirion_SGP41_DFN-6_2.44x2.44mm_P0.8mm.kicad_mod")
PX, PW, PH, P = 1.15, 0.55, 0.4, 0.8
PADS = [("1", -PX, -P), ("2", -PX, 0), ("3", -PX, P), ("4", PX, P), ("5", PX, 0), ("6", PX, -P)]
BODY = 1.22


def f(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


L = ['(footprint "Sensirion_SGP41_DFN-6_2.44x2.44mm_P0.8mm"', '\t(version 20241229)', '\t(generator "pcbnew")',
     '\t(generator_version "9.0")', '\t(layer "F.Cu")',
     '\t(descr "Sensirion SGP41 VOC/NOx-Sensor, DFN-6 2,44 x 2,44 mm, Raster 0,8 mm, nach Datenblatt SGP41 V1.0 Fig. 18")',
     '\t(tags "Sensirion SGP41 SGP40 DFN-6")',
     '\t(property "Reference" "REF**" (at 0 -2.4 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
     '\t(property "Value" "SGP41" (at 0 2.4 0) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))',
     '\t(attr smd)']
b = f(BODY)
L.append(f'\t(fp_rect (start -{b} -{b}) (end {b} {b}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))')
L.append(f'\t(fp_circle (center -0.75 -0.75) (end -0.6 -0.75) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))')
# Siebdruck nur oben/unten (seitlich liegen die Pads), Pin-1-Punkt links oben ausserhalb
s = f(BODY + 0.11)
L.append(f'\t(fp_line (start -0.75 -{s}) (end 0.75 -{s}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
L.append(f'\t(fp_line (start -0.75 {s}) (end 0.75 {s}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
L.append('\t(fp_circle (center -1.75 -1.25) (end -1.6 -1.25) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))')
L.append('\t(fp_rect (start -1.7 -1.6) (end 1.7 1.6) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
for num, x, y in PADS:
    L.append(f'\t(pad "{num}" smd roundrect (at {f(x)} {f(y)}) (size {f(PW)} {f(PH)}) (layers "F.Cu" "F.Paste" "F.Mask") '
             f'(roundrect_rratio 0.15))')
L.append('\t(pad "7" smd roundrect (at 0 0) (size 1.25 1.7) (layers "F.Cu" "F.Mask") (roundrect_rratio 0) '
         '(chamfer_ratio 0.24) (chamfer top_left))')
L.append('\t(pad "" smd roundrect (at 0 0) (size 1.05 1.5) (layers "F.Paste") (roundrect_rratio 0) '
         '(chamfer_ratio 0.24) (chamfer top_left))')
L.append(')')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(L) + "\n")
print("geschrieben:", os.path.normpath(OUT))
