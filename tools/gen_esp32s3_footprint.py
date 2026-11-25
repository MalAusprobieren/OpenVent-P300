"""Erzeugt hardware/hauptplatine/lib/AventP300.pretty/ESP32-S3-WROOM-1U_Drill0.3.kicad_mod.

Kopie des KiCad-Footprints RF_Module:ESP32-S3-WROOM-1U. Die Masse-Durchkontaktierungen im Thermalpad
(13 x Bohrung 0,2 mm) liegen unter der JLCPCB-Standardklasse (min. 0,3 mm); es bleiben 6 Vias mit 0,3 mm
im Raster 1,4 mm. Aufruf:  python -I tools/gen_esp32s3_footprint.py
"""
import os, re
KICAD = os.environ.get("KICAD10_FOOTPRINT_DIR") or r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
SRC = os.path.join(KICAD, "RF_Module.pretty", "ESP32-S3-WROOM-1U.kicad_mod")
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "hauptplatine",
                                    "lib", "AventP300.pretty", "ESP32-S3-WROOM-1U_Drill0.3.kicad_mod"))
KEEP = {(-2.9, -1.39), (-2.9, 0.01), (-1.5, -1.39), (-1.5, 0.01), (-0.1, -1.39), (-0.1, 0.01)}

s = open(SRC, encoding="utf-8").read()
s = s.replace('(footprint "ESP32-S3-WROOM-1U"', '(footprint "ESP32-S3-WROOM-1U_Drill0.3"', 1)


def pad_blocks(text):
    i = 0
    while True:
        i = text.find('\t(pad "41" thru_hole', i)
        if i < 0:
            return
        depth, j = 0, i + 1
        while True:
            c = text[j]
            depth += c == "("
            depth -= c == ")"
            j += 1
            if depth == 0:
                break
        yield i, j
        i = j


out, last, kept = [], 0, 0
for a, b in list(pad_blocks(s)):
    blk = s[a:b]
    x, y = map(float, re.search(r"\(at ([-\d.]+) ([-\d.]+)", blk).groups())
    out.append(s[last:a])
    if (round(x, 2), round(y, 2)) in KEEP:
        out.append(blk.replace("(drill 0.2)", "(drill 0.3)"))
        kept += 1
    last = b
out.append(s[last:])
s = re.sub(r"\n\s*\n", "\n", "".join(out))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(s)
print("geschrieben:", OUT, "-", kept, "Vias 0,3 mm")
