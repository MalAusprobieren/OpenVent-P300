"""Erzeugt JLCPCB-Bestueckungsdateien (BOM + CPL) und das Gerber-ZIP fuer beide Platinen.

Eingang: die mit dem KiCad-MCP-Server exportierten Dateien in hardware/fertigung/<platine>/
(<projekt>-bom.csv, <projekt>-pos.csv, gerber/). Nur Teile mit LCSC-Nummer aus kicadsch.LCSC kommen in BOM/CPL -
alles andere (Stecker, Relais, Netzteil, Sicherung, Sensoren, Buchsenleisten, Elko) wird von Hand geloetet.
Aufruf:  python -I tools/gen_jlcpcb.py
"""
import csv, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicadsch import LCSC

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "fertigung"))
BOARDS = {"hauptplatine": "AventP300", "drucksensor": "Drucksensor", "abluftsensor": "Abluftsensor", "fernbedienung": "Fernbedienung"}
BY_VAL_FP = {(v, fp): c for (_lib, v, fp), c in LCSC.items()}
# Gerber-Lagen, die JLCPCB braucht (Rest wie User/Fab/Courtyard weglassen)
KEEP = ("F_Cu", "B_Cu", "F_Mask", "B_Mask", "F_Silkscreen", "B_Silkscreen", "F_Paste", "Edge_Cuts")


def build(folder, proj):
    d = os.path.join(BASE, folder)
    with open(os.path.join(d, proj + "-bom.csv"), newline="", encoding="utf-8") as f:
        bom = list(csv.DictReader(f))
    with open(os.path.join(d, proj + "-pos.csv"), newline="", encoding="utf-8") as f:
        pos = {r["Ref"]: r for r in csv.DictReader(f)}

    groups, smt, hand, dnp = {}, [], [], []
    for r in bom:
        refs = [x.strip() for x in r["Refs"].replace(";", ",").split(",") if x.strip()]
        if r.get("DNP", "").strip():          # im Schaltplan als "nicht bestuecken" markiert
            dnp += refs
            continue
        code = BY_VAL_FP.get((r["Value"], r["Footprint"]))
        for ref in refs:
            (smt if code else hand).append(ref)
            if code:
                groups.setdefault((r["Value"], r["Footprint"], code), []).append(ref)

    with open(os.path.join(d, proj + "-JLCPCB-BOM.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC"])
        for (val, fp, code), refs in sorted(groups.items(), key=lambda g: g[1][0]):
            w.writerow([val, ",".join(refs), fp.split(":")[1], code])

    with open(os.path.join(d, proj + "-JLCPCB-CPL.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref in smt:
            p = pos[ref]
            rot = float(p["Rot"]) % 360
            w.writerow([ref, f"{float(p['PosX']):.3f}mm", f"{float(p['PosY']):.3f}mm",
                        "Top" if p["Side"] == "top" else "Bottom", f"{rot:g}"])

    gdir = os.path.join(d, "gerber")
    zpath = os.path.join(d, proj + "-gerber.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(gdir)):
            if fn.endswith(".drl") or any(k in fn for k in KEEP):
                z.write(os.path.join(gdir, fn), fn)
    print(f"{proj}: {len(smt)} Teile JLCPCB ({len(groups)} Positionen), von Hand: {' '.join(sorted(hand))}"
          + (f"; unbestueckt: {' '.join(sorted(dnp))}" if dnp else ""))


for folder, proj in BOARDS.items():
    build(folder, proj)
