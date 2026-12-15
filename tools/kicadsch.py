"""Gemeinsamer Schaltplan-Generator (Symbole aus den KiCad-Bibliotheken, Felder lesbar platziert).

Genutzt von gen_kicad.py (Hauptplatine) und gen_drucksensor.py (Drucksensorplatine).
"""
import os, sys, uuid, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kicadlib as kl
from kicadlib import Str, dump

NS = uuid.UUID("6f1b6a52-0b3c-4a77-9d0e-2f7a1c4b8e10")
POWER = {"GND": "power:GND", "+5V": "power:+5V", "+3V3": "power:+3V3", "+12V": "power:+12V"}
NC = None
# Zweipolige Bauteile: Abstand der Beschriftung vom Symbolmittelpunkt (mm)
PASSIVE = {"Device:R": 2.54, "Device:Fuse": 2.54, "Device:C": 3.175, "Device:C_Polarized": 3.175,
           "Device:Varistor": 3.81, "Diode:1N5819": 3.175, "Diode:1N4148": 3.175, "Diode:1N4148W": 3.175}
FIELD_SIDE = {"RV1": "left"}  # Beschriftung links statt rechts (rechts verläuft eine Leitung)


def uid(*k):
    return str(uuid.uuid5(NS, "/".join(map(str, k))))


class Sch:
    def __init__(self, project, title, root=None, date="2026-11-20", rev="0.2", comment="", paper="A2"):
        self.project, self.title, self.date, self.rev, self.comment, self.paper = project, title, date, rev, comment, paper
        self.root = root or str(uuid.uuid5(NS, project + "/root"))
        self.parts = []  # dicts
        self.libsyms = {}  # libid -> node
        self.items = []  # nodes (wire, label, symbol, ...)
        self.pwrcount = 0
        self.flgcount = 0
        self.texts = []
        self.wired = set()  # (ref, unit, pin): mit eingezeichneter Leitung, kein Stummel
        self.nwire = 0

    def sym(self, libid):
        if libid not in self.libsyms:
            lib, name = libid.split(":", 1)
            node, bare = kl.get_symbol(lib, name)
            self.libsyms[libid] = (node, bare)
        return self.libsyms[libid]

    def add(self, ref, libid, value, fp, x, y, nets, unit=1, datasheet="", desc="", show_props=True, rot=0,
            mir=None, anchor=None, lcsc=None, dnp=False):
        """Platziert ein Symbol. anchor=(pin, ax, ay): Pin 'pin' landet auf (ax, ay), x/y werden ignoriert."""
        node, bare = self.sym(libid)
        if anchor:
            num, ax, ay = anchor
            pp = [q for q in kl.pins(node, bare, unit) if q[0] == str(num)][0]
            dx, dy = tf(pp[3], pp[4], rot, mir)
            x, y = ax - dx, ay - dy
        g = 1.27
        x, y = round(x / g) * g, round(y / g) * g
        self.parts.append(dict(ref=ref, libid=libid, value=value, fp=fp, x=x, y=y, nets=nets, unit=unit,
                               ds=datasheet, desc=desc, show=show_props, rot=rot, mir=mir,
                               lcsc="" if dnp else (LCSC.get((libid, value, fp), "") if lcsc is None else lcsc), dnp=dnp))

    def pinpos(self, ref, num, unit=1):
        """Anschlusspunkt (x, y) eines Pins und Richtung nach aussen (vx, vy) in Bildschirmkoordinaten."""
        p = [q for q in self.parts if q["ref"] == ref and q["unit"] == unit][0]
        node, bare = self.libsyms[p["libid"]]
        pp = [q for q in kl.pins(node, bare, unit) if q[0] == str(num)][0]
        dx, dy = tf(pp[3], pp[4], p["rot"], p["mir"])
        return round(p["x"] + dx, 4), round(p["y"] + dy, 4), outdir(pp[5], p["rot"], p["mir"])

    def link(self, a, b, via=(), junctions=()):
        """Leitung zwischen zwei Pins: a=(ref, pin[, unit]), b ebenso; via = Zwischenpunkte."""
        a = tuple(a) + (1,) * (3 - len(a))
        b = tuple(b) + (1,) * (3 - len(b))
        pa, pb = self.pinpos(a[0], a[1], a[2]), self.pinpos(b[0], b[1], b[2])
        self.wire([pa[:2]] + list(via) + [pb[:2]])
        self.wired.add((a[0], a[2], str(a[1])))
        self.wired.add((b[0], b[2], str(b[1])))
        for j in junctions:
            self.junction(*j)

    def wire(self, pts):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) > 1e-6 and abs(y1 - y2) > 1e-6:
                raise SystemExit(f"schraege Leitung {x1},{y1} -> {x2},{y2}")
            self.nwire += 1
            self.items.append(["wire", ["pts", ["xy", fmt(x1), fmt(y1)], ["xy", fmt(x2), fmt(y2)]],
                               ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Str(uid("xw", self.nwire))]])

    def junction(self, x, y):
        self.items.append(["junction", ["at", fmt(x), fmt(y)], ["diameter", "0"], ["color", "0", "0", "0", "0"],
                           ["uuid", Str(uid("j", fmt(x), fmt(y)))]])

    def netlabel(self, net, x, y, ang=0):
        self.items.append(["label", Str(net), ["at", fmt(x), fmt(y), str(ang)],
                           ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", "left", "bottom"]],
                           ["uuid", Str(uid("nl", net, fmt(x), fmt(y)))]])

    def flag_at(self, net, x, y):
        """PWR_FLAG direkt auf eine bestehende Leitung setzen."""
        self.junction(x, y)
        self.power("power:PWR_FLAG", "PWR_FLAG", x, y, "flag@" + net, flag=True)

    def power_at(self, net, x, y):
        self.junction(x, y)
        self.power(POWER[net], net, x, y, "pw@%s@%s@%s" % (net, fmt(x), fmt(y)))

    def note(self, x, y, text, size=1.27):
        self.texts.append((x, y, text, size))

    # ---- Ausgabe ----
    def _effects(self, size=1.27, hide=False, justify=None):
        e = ["effects", ["font", ["size", str(size), str(size)]]]
        if justify:
            e.append(["justify"] + justify.split())
        if hide:
            e.append(["hide", "yes"])
        return e

    def _prop(self, name, val, x, y, hide=False, justify=None, ang=0):
        return ["property", Str(name), Str(val), ["at", fmt(x), fmt(y), str(ang)], self._effects(hide=hide, justify=justify)]

    def _stub(self, net, px, py, out, key):
        """Stummel ab Pin-Anschlusspunkt (px,py) in Richtung out=(dx,dy) und Netzlabel/Power-Symbol am Ende."""
        L = 2.54
        ex, ey = px + out[0] * L, py + out[1] * L
        for q in ((px, py), (ex, ey)):
            k = (round(q[0], 2), round(q[1], 2))
            old = self.__dict__.setdefault("_pts", {}).get(k)
            if old and old[0] != net:
                print(f"WARNUNG Kollision bei {k}: {old} <-> {(net, key)}")
            self._pts[k] = (net, key)
        wire = ["wire", ["pts", ["xy", fmt(px), fmt(py)], ["xy", fmt(ex), fmt(ey)]],
                ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Str(uid("w", key))]]
        self.items.append(wire)
        if net in POWER:
            self.power(POWER[net], net, ex, ey, key, out=out)
            return
        ang, just = {(1, 0): (0, "left bottom"), (-1, 0): (180, "right bottom"),
                     (0, 1): (270, "right bottom"), (0, -1): (90, "left bottom")}[out]
        self.items.append(["label", Str(net), ["at", fmt(ex), fmt(ey), str(ang)],
                           ["effects", ["font", ["size", "1.27", "1.27"]], ["justify"] + just.split()],
                           ["uuid", Str(uid("l", key))]])

    def power(self, libid, value, x, y, key, flag=False, out=None):
        """Versorgungssymbol; out = Richtung des Stummels (Symbol zeigt vom Pin weg)."""
        node, bare = self.sym(libid)
        if flag:
            self.flgcount += 1
            ref = "#FLG%03d" % self.flgcount
        else:
            self.pwrcount += 1
            ref = "#PWR%03d" % self.pwrcount
        gnd = libid == "power:GND"
        if out is None:
            out = (0, 1) if gnd else (0, -1)
        if gnd:
            rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[out]
        else:
            rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[out]
        ang = 90 if rot % 180 == 90 else 0
        if out[0] == 0:
            val = (x, y + out[1] * 3.7, ang, None)
        else:
            just = "left" if out[0] > 0 else "right"
            if rot == 90:  # KiCad spiegelt die Ausrichtung bei 90 Grad
                just = "right" if just == "left" else "left"
            val = (x + out[0] * 3.3, y, ang, just)
        self.items.append(self._instance(ref, libid, value, "", x, y, 1, {"1": value}, hidden_ref=True, nokey=True,
                                         key="pw" + str(key), rot=rot, fields=[(x, y, ang, None), val]))

    def field_layout(self, ref, libid, x, y, rot, mir, unit):
        """Positionen (x, y, winkel, justify) für Reference und Value, Text immer waagerecht lesbar."""
        node, bare = self.libsyms[libid]
        sp = [tf(q[3], q[4], rot, mir) for q in kl.pins(node, bare, unit)]
        ang = 90 if rot % 180 == 90 else 0
        if libid in PASSIVE:
            d = PASSIVE[libid]
            if abs(sp[0][0] - sp[1][0]) < 1e-6:  # senkrecht
                if FIELD_SIDE.get(ref) == "left":
                    return [(x - d, y - 1.27, ang, "right"), (x - d, y + 1.27, ang, "right")]
                return [(x + d, y - 1.27, ang, "left"), (x + d, y + 1.27, ang, "left")]
            return [(x, y - d, ang, None), (x, y + d, ang, None)]
        if libid == "4xxx:HEF4093B":
            if unit == 5:  # Versorgungs-Unit: Beschriftung rechts neben dem Kasten
                return [(x + 5.08, y - 1.27, 0, "left"), (x + 5.08, y + 1.27, 0, "left")]
            return [(x, y - 6.35, 0, None), (x, y + 6.35, 0, None)]
        if "_02x" in libid:  # zweireihig: Pins links und rechts, Beschriftung ober-/unterhalb
            ys = [y + q[1] for q in sp]
            return [(x + 1.27, min(ys) - 3.81, ang, None), (x + 1.27, max(ys) + 3.81, ang, None)]
        if libid.startswith("Connector"):
            ys = [y + q[1] for q in sp]
            if mir:
                return [(x, min(ys) - 3.81, ang, None), (x + 6.35, max(ys) + 3.81, ang, None)]
            return [(x + 2.54, min(ys), ang, "left"), (x + 2.54, min(ys) + 2.54, ang, "left")]
        res = []
        for name in ("Reference", "Value"):
            pr = [c for c in node if isinstance(c, list) and c[0] == "property" and c[1] == name][0]
            at = [c for c in pr if isinstance(c, list) and c[0] == "at"][0]
            ef = [c for c in pr if isinstance(c, list) and c[0] == "effects"][0]
            js = [c for c in ef if isinstance(c, list) and c[0] == "justify"]
            dx, dy = tf(float(at[1]), float(at[2]), rot, mir)
            res.append((x + dx, y + dy, ang, js[0][1] if js and js[0][1] in ("left", "right") else None))
        return res

    def _instance(self, ref, libid, value, fp, x, y, unit, nets, ds="", desc="", hidden_ref=False, nokey=False,
                  key="", hide_value=False, show=True, rot=0, mir=None, fields=None, lcsc="", dnp=False):
        node, bare = self.libsyms[libid]
        if fields is None:
            fields = self.field_layout(ref, libid, x, y, rot, mir, unit)
        (rx, ry, ra, rj), (vx, vy, va, vj) = fields
        pinlist = kl.pins(node, bare, unit)
        n = ["symbol", ["lib_id", Str(libid)], ["at", fmt(x), fmt(y), str(rot)]]
        if mir:
            n.append(["mirror", mir])
        n += [["unit", str(unit)],
             ["exclude_from_sim", "no"], ["in_bom", "no" if hidden_ref else "yes"],
             ["on_board", "no" if hidden_ref else "yes"], ["dnp", "yes" if dnp else "no"], ["uuid", Str(uid("s", key or ref, unit))]]
        n.append(self._prop("Reference", ref, rx, ry, hide=hidden_ref, justify=rj, ang=ra))
        n.append(self._prop("Value", value, vx, vy, hide=hide_value or not show, justify=vj, ang=va))
        n.append(self._prop("Footprint", fp, x, y, hide=True))
        n.append(self._prop("Datasheet", ds, x, y, hide=True))
        n.append(self._prop("Description", desc, x, y, hide=True))
        if lcsc:
            n.append(self._prop("LCSC", lcsc, x, y, hide=True))
        for (num, name, typ, px, py, ang) in pinlist:
            n.append(["pin", Str(num), ["uuid", Str(uid("p", key or ref, unit, num))]])
        n.append(["instances", ["project", Str(self.project),
                                ["path", Str("/" + self.root), ["reference", Str(ref)], ["unit", str(unit)]]]])
        return n

    def build(self):
        for p in self.parts:
            ref, libid, unit = p["ref"], p["libid"], p["unit"]
            node, bare = self.libsyms[libid]
            x, y = p["x"], p["y"]
            self.items.append(self._instance(ref, libid, p["value"], p["fp"], x, y, unit, p["nets"], p["ds"],
                                             p["desc"], show=p["show"], rot=p["rot"], mir=p["mir"], lcsc=p["lcsc"], dnp=p.get("dnp", False)))
            for (num, name, typ, px, py, ang) in kl.pins(node, bare, unit):
                dx, dy = tf(px, py, p["rot"], p["mir"])
                cx, cy = x + dx, y + dy
                out = outdir(ang, p["rot"], p["mir"])
                net = p["nets"].get(num, "UNSPEC")
                if net == "UNSPEC":
                    raise SystemExit(f"{ref} Pin {num} ({name}) ohne Netz")
                key = f"{ref}.{unit}.{num}"
                if (ref, unit, num) in self.wired:
                    continue
                if net is NC:
                    self.items.append(["no_connect", ["at", fmt(cx), fmt(cy)], ["uuid", Str(uid("nc", key))]])
                else:
                    self._stub(net, cx, cy, out, key)
        # PWR_FLAGs
        for i, (net, x, y) in enumerate(self.flags):
            x, y = round(x / 2.54) * 2.54, round(y / 2.54) * 2.54
            self.items.append(["wire", ["pts", ["xy", fmt(x), fmt(y)], ["xy", fmt(x), fmt(y - 2.54)]],
                               ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Str(uid("fw", net))]])
            self.items.append(["label", Str(net), ["at", fmt(x), fmt(y), "0"],
                               ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", "left", "bottom"]],
                               ["uuid", Str(uid("fl", net))]])
            self.power("power:PWR_FLAG", "PWR_FLAG", x, y - 2.54, "flag" + net, flag=True)
        for i, (x, y, t, size) in enumerate(self.texts):
            self.items.append(["text", Str(t), ["exclude_from_sim", "no"], ["at", fmt(x), fmt(y), "0"],
                               ["effects", ["font", ["size", str(size), str(size)]], ["justify", "left", "top"]],
                               ["uuid", Str(uid("t", i))]])

    flags = []

    def write(self, path):
        self.build()
        root = ["kicad_sch", ["version", "20250610"], ["generator", Str("eeschema")],
                ["generator_version", Str("10.0")], ["uuid", Str(self.root)], ["paper", Str(self.paper)],
                ["title_block", ["title", Str(self.title)], ["date", Str(self.date)],
                 ["rev", Str(self.rev)], ["comment", "1", Str(self.comment)]]]
        ls = ["lib_symbols"]
        for libid, (node, bare) in self.libsyms.items():
            ls.append(node)
        root.append(ls)
        root += self.items
        root.append(["sheet_instances", ["path", Str("/"), ["page", Str("1")]]])
        root.append(["embedded_fonts", "no"])
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump(root) + "\n")


def tf(px, py, rot, mir):
    """Pin-/Punktversatz im Symbol (y nach oben) -> Bildschirmversatz (y nach unten)."""
    if mir == "y":
        px = -px
    elif mir == "x":
        py = -py
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot % 360]
    return px * c - py * s, -(px * s + py * c)


def outdir(ang, rot, mir):
    import math
    vx, vy = -math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    dx, dy = tf(round(vx), round(vy), rot, mir)
    return (int(round(dx)), int(round(dy)))


def fmt(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return s if s != "-0" else "0"


# ---- Footprints ----------------------------------------------------------------------------------
FP_R = "Resistor_SMD:R_0805_2012Metric"
FP_C = "Capacitor_SMD:C_0805_2012Metric"
FP_CP = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_SO14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
FP_SO16 = "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
FP_TSSOP24 = "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm"
FP_SOD123 = "Diode_SMD:D_SOD-123"
FP_SMA = "Diode_SMD:D_SMA"
FP_HDR = {n: f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical" for n in (2, 3, 4, 6, 8)}
# Steckverbinder wie Original: 230 V Molex Mini-Fit Jr. 4,2 mm, Kleinspannung Molex KK-254 (2,54 mm, codiert)
FP_KK = {n: f"Connector_Molex:Molex_KK-254_AE-6410-{n:02d}A_1x{n:02d}_P2.54mm_Vertical" for n in (2, 4, 5, 6, 8)}
FP_MF = {2: "Connector_Molex:Molex_Mini-Fit_Jr_5566-02A_2x01_P4.20mm_Vertical",
         6: "Connector_Molex:Molex_Mini-Fit_Jr_5566-06A_2x03_P4.20mm_Vertical",
         8: "Connector_Molex:Molex_Mini-Fit_Jr_5566-08A_2x04_P4.20mm_Vertical"}
FP_M4 = "MountingHole:MountingHole_4.3mm_M4"
FP_M3 = "MountingHole:MountingHole_3.2mm_M3"
FP_LED = "LED_SMD:LED_0805_2012Metric"
FP_R1206 = "Resistor_SMD:R_1206_3216Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_C1808 = "Capacitor_SMD:C_1808_4520Metric"
FP_CP8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"

# ---- JLCPCB/LCSC-Nummern (am 2026-11-20 im JLCPCB-Katalog nachgeschlagen) ----------------------
# Schluessel (Symbol, Wert, Footprint). "Basic" = ohne Ruestgebuehr, "Extended" = 3,07 $ je Bestellung.
LCSC = {
    ("Device:R", "1k", FP_R): "C17513",          # Basic, UNI-ROYAL 0805W8F1001T5E
    ("Device:R", "2.7k", FP_R): "C17530",        # Basic, 0805W8F2701T5E
    ("Device:R", "4.7k", FP_R): "C17673",        # Basic, 0805W8F4701T5E
    ("Device:R", "10k", FP_R): "C17414",         # Basic, 0805W8F1002T5E
    ("Device:R", "47k", FP_R): "C17713",         # Basic, 0805W8F4702T5E
    ("Device:R", "100k", FP_R): "C149504",       # Basic, 0805W8F1003T5E
    ("Device:R", "470", FP_R): "C17710",         # Basic, 0805W8F4700T5E
    ("Device:C", "100n", FP_C): "C49678",        # Basic, YAGEO CC0805KRX7R9BB104 50 V
    ("Device:C", "1u", FP_C): "C28323",          # Basic (laut DFM-Liste, vor Bestellung pruefen)
    ("Diode:1N4148W", "1N4148W", FP_SOD123): "C81598",            # Basic
    ("Diode:1N5819", "SS14", FP_SMA): "C2480",                    # Basic (laut DFM-Liste, pruefen)
    ("Transistor_BJT:MMBT3904", "MMBT3904", FP_SOT23): "C20526",  # Basic, JSCJ
    ("4xxx:HEF4093B", "HEF4093B", FP_SO14): "C7867",              # Extended, Nexperia HEF4093BT,653
    ("Analog_ADC:MCP3208", "MCP3208", FP_SO16): "C16939",         # Extended, MCP3208-CI/SL
    ("Interface_Expansion:TCA9548APWR", "TCA9548APWR", FP_TSSOP24): "C130026",  # Extended
    ("Device:LED", "KT-0805G", FP_LED): "C2297",         # Basic, gruen (Vf 2,6-3,1 V)
    ("Device:LED", "NCD0805R1", FP_LED): "C84256",       # Basic, rot
    ("Device:LED", "KT-0805Y", FP_LED): "C2296",         # Basic, gelb
    ("Diode:1N5819", "SS34", FP_SMA): "C8678",                    # Basic, SS34 3 A (pruefen)
    ("Device:C", "10u", FP_C): "C15850",         # Basic, Samsung CL21A106KAYNNNE 25 V
    ("Device:R", "5.1k", FP_R): "C27834",        # Basic, 0805W8F5101T5E
    ("Device:C", "22u", FP_C): "C45783",         # Basic, Samsung CL21A226MAQNNNE (pruefen)
    ("Regulator_Linear:AMS1117-3.3", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2"): "C6186",  # Basic
    ("Switch:SW_Push", "BOOT", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A"): "C318884",   # Basic, TS-1187A-B-A-B
    ("Switch:SW_Push", "RESET", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A"): "C318884",  # Basic
    ("RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1U-N8", "AventP300:ESP32-S3-WROOM-1U_Drill0.3"): "C2980297",  # Extended
    ("Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"): "C165948",  # Extended
    # Abluftsensor (Schaltplan per KiCad-MCP angelegt, nicht generiert; Eintraege fuer gen_jlcpcb.py)
    ("Device:R", "4.7", FP_R): "C17675",         # Basic, 4,7 Ohm (0805W8F470KT5E = 4R70)
    ("Sensor_Humidity:SHT4x", "SHT40-AD1B", "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad"): "C2909890",  # Extended
    ("Connector_Generic:Conn_01x07", "SGP41-D-R4", "Abluftsensor:Sensirion_SGP41_DFN-6_2.44x2.44mm_P0.8mm"): "C3659325",  # Extended
    ("Sensor_Gas:SCD40-D-R2", "SCD41-D-R2", "Sensor:Sensirion_SCD4x-1EP_10.1x10.1mm_P1.25mm_EP4.8x4.8mm"): "C3659294",  # Extended, teuer
    # Fernbedienungs-Adapter (per KiCad-MCP angelegt)
    ("Regulator_Switching:MT3608", "MT3608", "Package_TO_SOT_SMD:SOT-23-6"): "C84817",          # Extended
    ("Device:L", "22u", "Inductor_SMD:L_Sunlord_SWPA5040S"): "C9391",                            # SXN SMNR5040-220MT, 1,4 A (pruefen)
    ("Device:D_Schottky", "B5819W", "Diode_SMD:D_SOD-123"): "C8598",                             # Basic
}


def U(k):
    return k * 2.54
