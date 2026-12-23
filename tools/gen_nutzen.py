"""Erzeugt den Fertigungsnutzen aus Drucksensor, Abluftsensor und Fernbedienungs-Adapter (KiKit).

Die drei Platinen haben je eigene Extended-/Standard-Teile; als ein Nutzen fallen Einrichtungsgebuehr, Leiterplatten-
auftrag und Versand nur einmal an. Aufbau (Draufsicht):

    +--------------------------------------------- Rand 5 mm (Passermarken, Werkzeugbohrungen) --+
    | Abluftsensor 45 x 25   | Fernbedienung, 90 Grad gedreht (Arm oben, am Rand)                  |
    |            +----------------------------------------------------------------------------+    |
    |            | Drucksensor 80 x 40                                                          |    |
    +--------------------------------------------- Rand 5 mm (Platzhalter Auftragsnummer) ----+

2 mm Abstand, Stege mit Mausbissen (L-foermige Fernbedienung -> kein V-Cut). Die drei Platzhalter JLCJLCJLCJLC der
Einzelplatinen werden im Nutzen entfernt; ein einzelner sitzt auf dem unteren Rand und faellt beim Ausbrechen weg.

Bauteil-Referenzen werden nur in BOM/CPL eindeutig gemacht (Drucksensor R1 -> R101, Abluftsensor R1 -> R201,
Fernbedienung R1 -> R301); im Nutzen und im Bestueckungsdruck stehen die Originalnamen.

Aufruf (braucht KiCad-Python mit KiKit, z. B. venv mit --system-site-packages aus KiCads python.exe + pip install kikit):
    <kikit-python> tools/gen_nutzen.py          Nutzen + JLCPCB-BOM/CPL erzeugen
    <kikit-python> tools/gen_nutzen.py --zip    nach dem Gerber-Export: Gerber-ZIP packen
Danach DRC und Gerber-Export des Nutzens mit dem KiCad-MCP-Server nach hardware/fertigung/nutzen/gerber.
"""
import csv, os, re, sys, zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HW = os.path.join(ROOT, "hardware")
OUT_PCB = os.path.join(HW, "nutzen", "Nutzen.kicad_pcb")
FAB = os.path.join(HW, "fertigung", "nutzen")
KEEP = ("F_Cu", "B_Cu", "F_Mask", "B_Mask", "F_Silkscreen", "B_Silkscreen", "F_Paste", "Edge_Cuts")

# (Ordner, Projekt, Referenz-Offset, Mitte im Nutzen [mm, relativ zu X0/Y0], Drehung [Grad, KiCad: + = gegen Uhrzeiger])
X0, Y0 = 100.0, 100.0
GAP = 2.0
BOARDS = [
    ("drucksensor",   "Drucksensor",   100, (91.7 - 40.0, 25.0 + GAP + 20.0), 0),
    ("abluftsensor",  "Abluftsensor",  200, (22.5, 12.5), 0),
    ("fernbedienung", "Fernbedienung", 300, (45.0 + GAP + 44.7 / 2, 24.5 / 2), 90),
]
PLACEHOLDER = "JLCJLCJLCJLC"


def renumber(ref, offset):
    m = re.fullmatch(r"([A-Za-z_]+)(\d+)", ref)
    return f"{m.group(1)}{int(m.group(2)) + offset}" if m else ref


# Stege von Hand gesetzt: nur wo gegenueber eine Platine oder der Rand liegt, mit Abstand zu Bohrungen, Steckern und
# Sensoren (J3 belegt fast die ganze Unterkante der Fernbedienung, J2 sitzt an der Armspitze).
# (Platinen-Index in BOARDS, Kante, Positionen entlang der Kante [mm, absolut im Nutzen])
TABS = [
    (1, "oben",  [110, 138]),                    # Abluftsensor -> oberer Rand (weg von H1 und SGP41)
    (1, "unten", [128, 136]),                    # Abluftsensor -> Drucksensor (zwischen JP1 und SHT40)
    (0, "oben",  [128, 136, 167]),               # Drucksensor -> Abluftsensor / Fernbedienung
    (2, "oben",  [155.5, 163, 172, 180, 189]),   # Fernbedienung -> oberer Rand (Arm mitgehalten)
    (2, "unten", [167]),                         # Fernbedienung -> Drucksensor (neben J3)
    (0, "unten", [120, 138, 166, 184]),          # Drucksensor -> unterer Rand (weg von H3)
]
TAB_WIDTH = 3.0


def build_panel():
    import pcbnew
    from kikit.panelize import Panel, Origin
    from kikit.units import mm
    from kikit.annotations import TabAnnotation
    from kikit.panelize_ui_impl import dummyFramingSubstrate

    os.makedirs(os.path.dirname(OUT_PCB), exist_ok=True)
    os.makedirs(FAB, exist_ok=True)
    first = pcbnew.LoadBoard(os.path.join(HW, BOARDS[0][0], BOARDS[0][1] + ".kicad_pcb"))
    panel = Panel(OUT_PCB)
    panel.inheritDesignSettings(first)
    panel.inheritProperties(first)
    panel.inheritLayerNames(first)
    panel.setCopperLayers(2)

    # Die drei .kicad_dru sind identisch (gen_jlcpcb_rules.py); KiKit kann nur eine uebernehmen.
    owner = {}                                   # Footprint-UUID -> Platinen-Index
    for i, (folder, proj, off, (cx, cy), rot) in enumerate(BOARDS):
        panel.appendBoard(os.path.join(HW, folder, proj + ".kicad_pcb"),
                          pcbnew.VECTOR2I(pcbnew.FromMM(X0 + cx), pcbnew.FromMM(Y0 + cy)),
                          origin=Origin.Center, rotationAngle=pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T),
                          tolerance=int(1 * mm), inheritDrc=(i == 0),
                          netRenamer=lambda n, name, p=proj[:2].upper(): f"{p}-{name}")
        for fp in panel.board.GetFootprints():
            owner.setdefault(fp.m_Uuid.AsString(), i)

    # Platzhalter der Einzelplatinen entfernen (sonst drei Stellen fuer eine Auftragsnummer)
    for d in list(panel.board.GetDrawings()):
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() == PLACEHOLDER:
            panel.board.Remove(d)

    preset = {"framing": {"type": "railstb", "vspace": int(GAP * mm)}}
    ghosts = dummyFramingSubstrate(panel.substrates, preset)
    panel.buildPartitionLineFromBB(ghosts)
    panel.clearTabsAnnotations()
    for i, edge, xs in TABS:
        minx, miny, maxx, maxy = panel.substrates[i].bounds()
        y, d = (miny - 0.3 * mm, (0, 1)) if edge == "oben" else (maxy + 0.3 * mm, (0, -1))
        for x in xs:
            panel.substrates[i].annotations.append(
                TabAnnotation(None, (pcbnew.FromMM(x), y), d, int(TAB_WIDTH * mm)))
    cuts = panel.buildTabsFromAnnotations(int(1 * mm))
    panel.makeRailsTb(int(5 * mm), vspace=int(GAP * mm))

    panel.addCornerTooling(4, int(4 * mm), int(2.5 * mm), int(1.152 * mm))
    panel.addCornerFiducials(3, int(10 * mm), int(2.5 * mm), int(1 * mm), int(2 * mm))
    minx, miny, maxx, maxy = (int(v) for v in panel.panelBBox())
    midx = (minx + maxx) // 2
    panel.addText("OpenVent P300 - Nutzen v1.1 (Drucksensor, Abluftsensor, Fernbedienung)",
                  pcbnew.VECTOR2I(midx, int(miny + 2.5 * mm)), width=int(1.2 * mm), height=int(1.2 * mm),
                  thickness=int(0.2 * mm))
    panel.addText(PLACEHOLDER, pcbnew.VECTOR2I(midx, int(maxy - 2.5 * mm)), width=int(1 * mm),
                  height=int(1 * mm), thickness=int(0.15 * mm))

    panel.makeMouseBites(cuts, int(0.5 * mm), int(1.0 * mm), int(0.2 * mm), int(0.5 * mm))
    print(f"Nutzen: {pcbnew.ToMM(maxx - minx):.1f} x {pcbnew.ToMM(maxy - miny):.1f} mm, {len(cuts)} Stege -> {OUT_PCB}")
    write_jlc(panel.board, owner)
    panel.save(refillAllZones=True)
    if panel.hasErrors():
        for pos, msg in panel.errors:
            print("  FEHLER:", msg)


def write_jlc(board, owner):
    """BOM/CPL des Nutzens: Teileauswahl und LCSC aus den JLCPCB-BOMs der Einzelplatinen, Lage aus dem Nutzen.
    Referenzen werden nur hier eindeutig gemacht (R1 -> R101/R201/R301); der Nutzen behaelt die Originalnamen."""
    import pcbnew
    fps = {(owner[fp.m_Uuid.AsString()], fp.GetReference()): fp for fp in board.GetFootprints()
           if fp.m_Uuid.AsString() in owner}
    groups, cpl = {}, []
    for i, (folder, proj, off, _c, _r) in enumerate(BOARDS):
        with open(os.path.join(HW, "fertigung", folder, proj + "-JLCPCB-BOM.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                for ref in r["Designator"].split(","):
                    fp = fps[(i, ref.strip())]
                    new = renumber(ref.strip(), off)
                    groups.setdefault((r["Comment"], r["Footprint"], r["LCSC"]), []).append(new)
                    pos = fp.GetPosition()
                    cpl.append([new, f"{pcbnew.ToMM(pos.x):.3f}mm", f"{-pcbnew.ToMM(pos.y):.3f}mm",
                                "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom",
                                f"{fp.GetOrientationDegrees() % 360:g}"])
    with open(os.path.join(FAB, "Nutzen-JLCPCB-BOM.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC"])
        for (val, fpn, code), refs in sorted(groups.items(), key=lambda g: g[0][2]):
            w.writerow([val, ",".join(refs), fpn, code])
    with open(os.path.join(FAB, "Nutzen-JLCPCB-CPL.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows(cpl)
    print(f"Nutzen: {len(cpl)} Teile JLCPCB ({len(groups)} Positionen)")


def write_zip():
    gdir = os.path.join(FAB, "gerber")
    with zipfile.ZipFile(os.path.join(FAB, "Nutzen-gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(gdir)):
            if fn.endswith(".drl") or any(k in fn for k in KEEP):
                z.write(os.path.join(gdir, fn), fn)
    print("Nutzen-gerber.zip geschrieben")


if __name__ == "__main__":
    if "--zip" in sys.argv:
        write_zip()
    else:
        build_panel()
