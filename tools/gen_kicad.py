"""Erzeugt hardware/hauptplatine/AventP300.kicad_sch (Hauptplatine) aus der Netzliste unten.

Quelle des Schaltplans, solange niemand in KiCad von Hand aendert. Erneutes Ausfuehren ueberschreibt
den Schaltplan. Gemeinsame Teile (Symbol-/Feldplatzierung, Footprints, LCSC-Nummern) in kicadsch.py.
Aufruf:  python -I tools/gen_kicad.py
"""
import os, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicadsch import *

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "hauptplatine"))
PROJECT = "AventP300"
S = Sch(PROJECT, "OpenVent P300 - Steuerplatine für Pluggit Avent P300", root=str(uuid.uuid5(NS, "root")),
        date="2026-11-25", rev="1.0",
        comment="Entwurf, nicht geprüft - siehe hardware/hauptplatine/README.md")
FP_T2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
FP_T3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"
FP_T4 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal"
FP_T6 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-6-5.08_1x06_P5.08mm_Horizontal"
FP_TO92 = "Package_TO_SOT_THT:TO-92_Inline"
FP_DO35 = "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal"
FP_DO41 = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
FP_DIP14 = "Package_DIP:DIP-14_W7.62mm"
SCREW = {2: "Connector:Screw_Terminal_01x02", 3: "Connector:Screw_Terminal_01x03",
         4: "Connector:Screw_Terminal_01x04", 6: "Connector:Screw_Terminal_01x06"}
FPT = {2: FP_T2, 3: FP_T3, 4: FP_T4, 6: FP_T6}
cnt = {"R": 0, "C": 0}



def R(val, a, b, x, y, ref=None):
    cnt["R"] += 1
    S.add(ref or "R%d" % cnt["R"], "Device:R", val, FP_R, x, y, {"1": a, "2": b})


def C(val, a, b, x, y):
    cnt["C"] += 1
    S.add("C%d" % cnt["C"], "Device:C", val, FP_C, x, y, {"1": a, "2": b})


def CPOL(val, a, b, x, y, fp=FP_CP):
    cnt["C"] += 1
    S.add("C%d" % cnt["C"], "Device:C_Polarized", val, fp, x, y, {"1": a, "2": b})


def term(ref, n, nets, x, y, desc=""):
    S.add(ref, SCREW[n], desc or ref, FPT[n], x, y, {str(i + 1): nets[i] for i in range(n)})


def kk(ref, n, nets, x, y, value, desc=""):
    """Kleinspannungs-Stecker Molex KK-254, 1 x n."""
    S.add(ref, f"Connector_Generic:Conn_01x{n:02d}", value, FP_KK[n], x, y, {str(i + 1): nets[i] for i in range(n)},
          desc=desc)


def minifit(ref, rows, nets, x, y, value, desc=""):
    """230-V-Stecker Molex Mini-Fit Jr., 2 x rows (Pins 1..rows erste Reihe, rows+1..2*rows zweite)."""
    S.add(ref, f"Connector_Generic:Conn_02x{rows:02d}_Top_Bottom", value, FP_MF[2 * rows], x, y,
          {str(i + 1): nets[i] for i in range(2 * rows)}, desc=desc)


# ---- Block A: Netz und Versorgung (links oben) --------------------------------------------------
S.note(15, 12, "A  Netzeingang und Versorgung   (230 V: Abstaende/Kriechstrecken beachten, Netz- und Kleinspannungsteil trennen)", 2)
y0 = U(14)
# Netzklemme gespiegelt: Pins zeigen nach rechts
S.add("J1", "Connector_Generic:Conn_01x02", "J1 230V AC", FP_MF[2], 0, 0, {"1": "L", "2": "N"}, mir="y",
      anchor=(1, U(8), y0), desc="Original J1: 1 L, 2 N (Mini-Fit Jr. 2x1)")
S.add("F1", "Device:Fuse", "T2A 250V", "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open", 0, 0,
      {"1": "L", "2": "L_F"}, rot=90, anchor=(1, U(16), y0))
S.add("PS1", "Converter_ACDC:IRM-05-5", "IRM-05-5", "Converter_ACDC:Converter_ACDC_MeanWell_IRM-05-xx_THT", 0, 0,
      {"1": "N", "2": "L_F", "3": "GND", "4": "+5V"}, mir="x", anchor=(2, U(32), y0),
      desc="Mean Well IRM-05-5, 5 V / 1 A (5 W). AC-Eingang ungepolt")
yN = y0 + U(5)
S.add("RV1", "Device:Varistor", "S10K275", "Varistor:RV_Disc_D12mm_W3.9mm_P7.5mm", 0, 0, {"1": "L_F", "2": "N"},
      anchor=(1, U(24), y0 + U(2)))
S.link(("J1", 1), ("F1", 1))
S.wire([S.pinpos("F1", 2)[:2], (U(26), y0)])  # PS1 per Netzlabel (Pinlage je nach Netzteil-Symbol)
S.wired.add(("F1", 1, "2"))
S.junction(U(24), y0)
S.wire([(U(24), y0), S.pinpos("RV1", 1)[:2]])
S.wired.add(("RV1", 1, "1"))
S.wire([S.pinpos("J1", 2)[:2], (U(13), y0 + 2.54), (U(13), yN), (U(24), yN)])
S.wired.add(("J1", 1, "2"))
S.wire([(U(24), yN), S.pinpos("RV1", 2)[:2]])
S.wired.add(("RV1", 1, "2"))
S.netlabel("L", U(13), y0)
S.netlabel("L_F", U(21), y0)
S.netlabel("N", U(14), yN)
S.flag_at("L_F", U(26), y0)
S.flag_at("N", U(16), yN)
CPOL("470u/10V", "+5V", "GND", U(50), 40, fp=FP_CP8)
C("100n", "+5V", "GND", U(56), 40)
S.note(15, 100, "Strombedarf (geschaetzt): ESP32 mit WLAN bis ca. 350 mA, ein Relais ca. 40 mA, Rest < 10 mA -> mit Sensorplatine an J13 ca. 840 mA Spitze; IRM-05-5 1 A.", 1.27)
S.add("D1", "Diode:1N5819", "SS34", FP_SMA, U(112), 40, {"1": "+5V", "2": "VBUS"},
      desc="USB-VBUS -> +5V; verhindert Rueckspeisung vom Netzteil in den USB-Host")
for i, x in enumerate((U(10), U(20), U(30), U(40)), start=1):
    if i == 2:  # H2 liegt im Geraet auf Metall/Schutzleiter (wie Original): Kontakt ueber R||C nach GND
        S.add("H2", "Mechanical:MountingHole_Pad", "3,5 mm Kontakt", "MountingHole:MountingHole_3.5mm_Pad_Via", x, 80,
              {"1": "CHASSIS"}, desc="Montageloch mit Kontakt zum Geraetegehaeuse")
    else:
        S.add(f"H{i}", "Mechanical:MountingHole", "3,5 mm", "MountingHole:MountingHole_3.5mm", x, 80, {})
S.note(15, 88, "H1-H4: Bohrung 3,5 mm in den Ecken, Lochraster 118 x 70 mm, Mittelpunkt 5 mm von beiden Raendern (Platine 128 x 80 mm, nachgemessen).", 1.27)
S.note(15, 92, "Tuerkontakt (weisser Unterbrecher) sitzt extern in der Zuleitung vor J1 (Verdrahtungsplan S. 28).", 1.27)
S.note(15, 96, "D1: USB-C (J14) speist ueber D1 in +5V ein; Netzteil und USB duerfen gleichzeitig angeschlossen sein.", 1.27)
S.flags += [("V10_1", 150, 72), ("VBUS", 300, 22)]

# ---- Block B: ESP32-S3-WROOM-1U (Modul, externe Antenne ueber u.FL) ---------------------------
S.note(330, 12, "B  ESP32-S3-WROOM-1U-N8 (Modul direkt auf der Platine, externe Antenne an u.FL), 3,3-V-Regler, USB, BOOT/RESET", 2)
esp = {"1": "GND", "40": "GND", "41": "GND", "2": "+3V3", "3": "EN",
       "4": "PWM1", "5": "PWM2", "6": "TACH1", "7": "TACH2",
       "12": "SDA", "17": "SCL", "18": "SDA2", "19": "SCL2",
       "20": "ADC_SCK", "21": "ADC_MISO", "22": "ADC_MOSI", "8": "ADC_CS",
       "9": "K1_IO", "10": "K2_IO", "11": "K3_IO", "23": "K4_IO",
       "39": "LED_STATUS", "38": "LED_FEHLER",
       "13": "USB_DN", "14": "USB_DP", "27": "IO0", "36": "RXD0", "37": "TXD0",
       "15": NC, "16": NC, "24": NC, "25": NC, "26": NC, "28": NC, "29": NC, "30": NC, "31": NC,
       "32": NC, "33": NC, "34": NC, "35": NC}
S.add("U1", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1U-N8", "AventP300:ESP32-S3-WROOM-1U_Drill0.3", 410, 60, esp,
      desc="Espressif ESP32-S3-WROOM-1U-N8, 8 MB Flash, ohne PSRAM, u.FL-Antennenbuchse", lcsc="C2980297")
S.add("U4", "Regulator_Linear:AMS1117-3.3", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", 490, 30,
      {"1": "GND", "2": "+3V3", "3": "+5V"}, desc="5 V -> 3,3 V, 1 A", lcsc="C6186")
S.add("C17", "Device:C", "22u", FP_C, 515, 30, {"1": "+3V3", "2": "GND"}, desc="Ausgang U4", lcsc="C45783")
S.add("C18", "Device:C", "100n", FP_C, 527, 30, {"1": "+3V3", "2": "GND"}, desc="am Modul")
S.add("R40", "Device:R", "10k", FP_R, 540, 30, {"1": "+3V3", "2": "EN"}, desc="EN-Pull-up")
S.add("C19", "Device:C", "1u", FP_C, 552, 30, {"1": "EN", "2": "GND"}, desc="EN-Verzoegerung")
S.add("SW2", "Switch:SW_Push", "RESET", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", 565, 30, {"1": "EN", "2": "GND"},
      lcsc="C318884")
S.add("SW1", "Switch:SW_Push", "BOOT", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", 585, 30, {"1": "IO0", "2": "GND"},
      lcsc="C318884", desc="IO0 beim Reset gedrueckt = Download-Modus (nur fuers erste Flashen)")
S.note(330, 96, "IO4/5 = PWM1/2, IO6/7 = TACH1/2, IO8/9 = SDA/SCL (Bus 1, J12/J13), IO10/11 = SDA2/SCL2 (Bus 2, J7)", 1.27)
S.note(330, 100, "VSPI zum MCP3208: IO12 SCK, IO13 MISO, IO14 MOSI, IO15 CS.  Relais: IO16 K1, IO17 K2, IO18 K3, IO21 K4.", 1.27)
S.note(330, 104, "IO1 = LED STATUS, IO2 = LED FEHLER, IO19/20 = USB D-/D+ (J14), IO43/44 = UART0 (TP).", 1.27)
S.note(330, 108, "Strapping-Pins IO0 (BOOT), IO3, IO45, IO46 nicht belegt. IO35-37 frei (kein Octal-PSRAM bei N8).", 1.27)
S.note(330, 112, "Modulfuss-Antennenbereich: u.FL am Modul, externe Antenne mit Pigtail (Blechgehaeuse).", 1.27)

# ---- Block C: Lüfter 1/2 Treiber (links Mitte) -----------------------------------------------
S.note(15, 130, "C  Luefter-Ansteuerung: Transistor -> Schmitt-Trigger HEF4093 -> 470R -> Steuereingang (gelb).  10 V = Ausgang des Luefters 1 (rot, max. 1,1 mA)", 2)
for n, oy in ((1, U(72)), (2, U(98))):
    gy = oy - 7.62
    # Basisseite
    S.add(f"Q{n}", "Transistor_BJT:MMBT3904", "MMBT3904", FP_SOT23, 0, 0, {"3": f"DRV{n}", "1": f"QB{n}", "2": "GND"},
          anchor=(1, U(23), oy))
    cnt["R"] += 1
    rb = f"R{cnt['R']}"
    S.add(rb, "Device:R", "4.7k", FP_R, 0, 0, {"1": f"PWM{n}", "2": f"QB{n}"}, rot=90, anchor=(2, U(18), oy))
    cnt["R"] += 1
    rpd = f"R{cnt['R']}"
    S.add(rpd, "Device:R", "10k", FP_R, 0, 0, {"1": f"QB{n}", "2": "GND"}, anchor=(1, U(20), oy + U(2)))
    S.link((rb, 2), (f"Q{n}", 1), junctions=[(U(20), oy)])
    S.wire([(U(20), oy), S.pinpos(rpd, 1)[:2]])
    S.wired.add((rpd, 1, "1"))
    # Kollektor: Pull-up nach oben, Abzweig zum Gatter
    cnt["R"] += 1
    r3 = f"R{cnt['R']}"
    S.add(r3, "Device:R", "47k", FP_R, 0, 0, {"1": "V10_1", "2": f"DRV{n}"}, anchor=(2, U(26), oy - U(5)))
    S.link((f"Q{n}", 3), (r3, 2), junctions=[(U(26), gy)])
    # Gatter (Unit 1 bzw. 2): beide Eingaenge zusammen, Eingangsleitung trifft die Verbindung in der Mitte
    pin_in = ("1", "2") if n == 1 else ("5", "6")
    pin_out = "3" if n == 1 else "4"
    gx = U(34)
    S.add("U2", "4xxx:HEF4093B", "HEF4093B", FP_SO14, gx, gy, {pin_in[0]: f"DRV{n}", pin_in[1]: f"DRV{n}", pin_out: f"GOUT{n}"},
          unit=n)
    pa, pb = S.pinpos("U2", pin_in[0], n), S.pinpos("U2", pin_in[1], n)
    S.link(("U2", pin_in[0], n), ("U2", pin_in[1], n), junctions=[(pa[0], gy)])
    S.wire([(U(26), gy), (pa[0], gy)])
    S.netlabel(f"DRV{n}", U(28), gy)
    # Ausgang -> 470R -> Steuereingang, Pull-down 100k
    cnt["R"] += 1
    ro = f"R{cnt['R']}"
    S.add(ro, "Device:R", "470", FP_R, 0, 0, {"1": f"GOUT{n}", "2": f"CTRL{n}"}, rot=90, anchor=(1, U(40), gy))
    S.link(("U2", pin_out, n), (ro, 1))
    cnt["R"] += 1
    rp = f"R{cnt['R']}"
    S.add(rp, "Device:R", "100k", FP_R, 0, 0, {"1": f"CTRL{n}", "2": "GND"}, anchor=(1, U(46), gy + U(2)))
    S.wire([S.pinpos(ro, 2)[:2], (U(50), gy)])
    S.wired.add((ro, 1, "2"))
    S.junction(U(46), gy)
    S.wire([(U(46), gy), S.pinpos(rp, 1)[:2]])
    S.wired.add((rp, 1, "1"))
    S.netlabel(f"CTRL{n}", U(50), gy)
    # Tacho-Aufbereitung (Pull-up und Vorwiderstand), Netze per Label
    R("10k", "+3V3", f"TACH{n}_RAW", U(66), gy + U(6))
    R("1k", f"TACH{n}_RAW", f"TACH{n}", U(71), gy + U(6))
# Unit 3/4 (ungenutzte Gatter) und Versorgung
S.add("U2", "4xxx:HEF4093B", "HEF4093B", FP_SO14, U(80), U(72), {"8": "GND", "9": "GND", "10": NC}, unit=3)
S.add("U2", "4xxx:HEF4093B", "HEF4093B", FP_SO14, U(80), U(98), {"12": "GND", "13": "GND", "11": NC}, unit=4)
S.add("U2", "4xxx:HEF4093B", "HEF4093B", FP_SO14, U(100), U(85), {"7": "GND", "14": "V10_1"}, unit=5)
C("100n", "V10_1", "GND", U(112), U(85))
kk("J4", 8, ["TACH1_RAW", "CTRL1", "V10_1", "GND", "TACH2_RAW", "CTRL2", NC, "GND"], U(56), U(80), "J4 Luefter",
   desc="Original J4: 1 Tacho1, 2 PWM1, 3 10V (Luefter 1), 4 0V, 5 Tacho2, 6 PWM2, 7 10V (Luefter 2), 8 0V")
S.note(U(52), U(90), "J4: 1 Tacho1, 2 PWM1, 3 +10V L1, 4 0V,", 1.0)
S.note(U(52), U(91), "5 Tacho2, 6 PWM2, 7 +10V L2 (offen), 8 0V", 1.0)
S.add("D6", "Diode:1N4148W", "1N4148W", FP_SOD123, U(78), U(80), {"1": "V10_1", "2": "CTRL1"})
S.add("D7", "Diode:1N4148W", "1N4148W", FP_SOD123, U(90), U(80), {"1": "CTRL1", "2": "GND"})
S.add("D8", "Diode:1N4148W", "1N4148W", FP_SOD123, U(78), U(88), {"1": "V10_1", "2": "CTRL2"})
S.add("D9", "Diode:1N4148W", "1N4148W", FP_SOD123, U(90), U(88), {"1": "CTRL2", "2": "GND"})
S.note(U(52), U(93), "D6-D9: Schutz der PWM-Ausgaenge gegen Spitzen vom Kabel (Klemme auf GND / 10 V).", 1.0)
S.note(15, 280, "V10_1 (roter Draht Lüfter 1) versorgt den HEF4093 und die Pull-ups beider Kanäle (Original: IC an Lüfter 1). Rot Lüfter 2 bleibt offen.", 1.27)
S.note(15, 284, "Gesamtstrom aus dem roten Draht < 1,1 mA - am Gerät nachmessen. Q1-Q4: MMBT3904 (SOT-23, JLCPCB Basic).", 1.27)

# ---- Block D: Sensoren (rechts Mitte) -----------------------------------------------------------
S.note(330, 130, "D  Sensoren: 4x NTC (2,7k @25C, B~3850K) ueber MCP3208 (12 Bit, SPI); Drucksensorplatine (2x SDP810) digital an I2C-Bus 2", 2)
R("4.7k", "+3V3", "SDA", 390, 150)
R("4.7k", "+3V3", "SCL", 400, 150)
S.add("J12", "Connector_Generic:Conn_01x04", "I2C-Erweiterung", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
      430, 150, {"1": "+3V3", "2": "GND", "3": "SDA", "4": "SCL"})
kk("J13", 5, ["+5V", "SDA", "SCL", "GND", "+3V3"], 470, 150, "J13 Sensorplatine Abluft",
   desc="1 +5V (vor D1), 2 SDA, 3 SCL, 4 GND, 5 3V3 (fuer einfache Module ohne Regler)")
S.note(330, 335, "J13: Abluft-Sensorplatine (SHT40 0x44, SGP41 0x59, SCD41 0x62, eigener 3,3-V-Regler), ca. 30 cm Kabel.", 1.27)
kk("J5", 2, ["T1", "GND"], 340, 230, "J5 NTC T1", desc="Original J5: 1/2 NTC T1 Aussenluft")
kk("J6", 6, ["T2", "GND", "T3", "GND", "T4", "GND"], 340, 255, "J6 NTC T2-T4",
   desc="Original J6 (Pins 3-8): T2 Zuluft, T3 Abluft, T4 Fortluft")
for i, x in enumerate((380, 400, 420, 440), start=1):
    R("2.7k", "+3V3", f"T{i}", x, 235)
    C("100n", f"T{i}", "GND", x + 10, 242)
kk("J7", 4, ["+3V3", "SDA2", "SCL2", "GND"], 340, 290, "J7 Drucksensor I2C",
   desc="Neue Drucksensorplatine (hardware/drucksensor): 3V3, SDA, SCL, GND. NICHT mit der Original-Steuerung (12 V an Pin 1) verbinden!")
S.note(330, 300, "J7: Drucksensorplatine mit 2x SDP810 (0x25) hinter TCA9548A (0x70), Pull-ups auf der Sensorplatine.", 1.27)
S.add("U3", "Analog_ADC:MCP3208", "MCP3208", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", 395, 190,
      {"1": "T1", "2": "T2", "3": "T3", "4": "T4", "5": NC, "6": NC, "7": NC, "8": NC, "9": "GND",
       "10": "ADC_CS", "11": "ADC_MOSI", "12": "ADC_MISO", "13": "ADC_SCK", "14": "GND", "15": "+3V3", "16": "+3V3"},
      desc="8 Kanaele 12 Bit SPI, Vref = 3V3 (ratiometrisch zu den NTC-Teilern)")
C("100n", "+3V3", "GND", 425, 185)
C("1u", "+3V3", "GND", 435, 185)
R("10k", "+3V3", "ADC_CS", 445, 185)
kk("J8", 8, [NC, NC, NC, NC, NC, NC, NC, "GND"], 470, 190, "J8 Zusatz",
   desc="Original J8: 1/3 12V, 2 Luftqualitaet, 4 Feuchte, 5 Heizregister 0-10V, 7 ext. Volumenstrom 0-10V, 8 0V")
S.note(330, 323, "J8 nur fuer den Kabelbaum: nur 0 V belegt, Signale (Luftqualitaet, Feuchte, 0-10 V) und 12 V nicht beschaltet.", 1.27)
S.note(330, 327, "NTC: 3V3 - 2,7k - Knoten (100n) - NTC - GND, an MCP3208 CH0-3 (Vref = 3V3, ratiometrisch). Kennlinie in ESPHome.", 1.27)

# ---- Block E: Relais (unten) ----------------------------------------------------------------
S.note(15, 310, "E  Relais: K1/K2 Bypass Sommer/Winter (230 V, NIE gleichzeitig). K3/K4 potentialfrei an J3 (Zusatz-/Stoermeldeausgang) - optional bestuecken.", 2)
relays = [("K1", "BYP_S", "L_F", U(26), "D4"), ("K2", "BYP_W", "L_F", U(50), "D5"),
          ("K3", "K3_NO", "K3_COM", U(74), "D10"), ("K4", "K4_NO", "K4_COM", U(98), "D11")]
ry = U(138)
for i, (k, no, com, x, dref) in enumerate(relays, start=1):
    S.add(k, "Relay:FINDER-34.51", "Finder 34.51 5V", "Relay_THT:Relay_SPDT_Finder_34.51_Vertical", x, ry,
          {"11": com, "14": no, "12": NC, "A2": f"KC{i}", "A1": "+5V"})
    p5, p2 = S.pinpos(k, "A1"), S.pinpos(k, "A2")
    # Treiber-Transistor unter dem Relais, Kollektor direkt an Spulenpin 2
    S.add(f"Q{i + 2}", "Transistor_BJT:MMBT3904", "MMBT3904", FP_SOT23, 0, 0, {"3": f"KC{i}", "1": f"KB{i}", "2": "GND"},
          anchor=(3, p2[0], p2[1] + U(4)))
    S.link((k, "A2"), (f"Q{i + 2}", 3), junctions=[(p2[0], p2[1] + U(2))])
    qb = S.pinpos(f"Q{i + 2}", 1)
    cnt["R"] += 1
    rb = f"R{cnt['R']}"
    S.add(rb, "Device:R", "4.7k", FP_R, 0, 0, {"1": f"K{i}_IO", "2": f"KB{i}"}, rot=90, anchor=(2, qb[0] - U(5), qb[1]))
    cnt["R"] += 1
    rd = f"R{cnt['R']}"
    S.add(rd, "Device:R", "10k", FP_R, 0, 0, {"1": f"KB{i}", "2": "GND"}, anchor=(1, qb[0] - U(2), qb[1] + U(2)))
    S.link((rb, 2), (f"Q{i + 2}", 1), junctions=[(qb[0] - U(2), qb[1])])
    S.wire([(qb[0] - U(2), qb[1]), S.pinpos(rd, 1)[:2]])
    S.wired.add((rd, 1, "1"))
    # Freilaufdiode: Kathode (oben) an +5V, Anode (unten) an Kollektor
    yT = p5[1] - U(2)
    dx = p5[0] - U(8)
    S.add(dref, "Diode:1N4148W", "1N4148W", FP_SOD123, 0, 0, {"1": "+5V", "2": f"KC{i}"}, rot=270,
          anchor=(1, dx, yT + U(1)))
    da = S.pinpos(dref, 2)
    S.wire([p5[:2], (p5[0], yT), (dx, yT), S.pinpos(dref, 1)[:2]])
    S.wired.add((k, 1, "A1"))
    S.wired.add((dref, 1, "1"))
    S.power_at("+5V", p5[0], yT)
    yb = p2[1] + U(2)
    S.wire([da[:2], (dx, yb), (p2[0], yb)])
    S.wired.add((dref, 1, "2"))
    S.netlabel(f"KC{i}", p2[0] - U(2), yb)
minifit("J2", 4, ["L_F", "L_F", "BYP_S", "BYP_W", "N", "N", "N", NC], U(116), U(128), "J2 230V Ausgang",
        desc="Original J2: 1 Luefter1 L, 2 Luefter2 L, 3 Bypass Sommer, 4 Bypass Winter, 5 Luefter1 N, 6 Luefter2 N, 7 Bypass N")
S.note(287, 340, "J2: 1/2 Luefter L, 3 Bypass Sommer, 4 Winter, 5/6 Luefter N, 7 Bypass N.", 1.27)
S.note(287, 348, "Bypass-Motor-Daten (230 V, Endlagen) noch pruefen.", 1.27)
minifit("J3", 3, ["K3_COM", NC, "K4_COM", "K3_NO", NC, "K4_NO"], U(116), U(150), "J3 Relaisausgaenge",
        desc="Original J3: 1-4 Relais A-1, 3-6 Relais A-2, potentialfrei 230 V / max 5 A. Optional bestuecken.")
S.note(287, 400, "J3: 1-4 Kontakt K3, 3-6 Kontakt K4 (Schliesser, potentialfrei, bis 230 V). K3/K4, Treiber und J3 duerfen unbestueckt bleiben.", 1.27)

# ---- Block F: Status-LEDs (JLCPCB-Basic, 0805) --------------------------------------------------
S.note(465, 226, "F  Status-LEDs", 2)
S.note(465, 232, "PWR (gruen), STATUS (gruen, IO14), FEHLER (rot, IO12), K1-K4 (gelb, parallel zum Relaistreiber)", 1.27)
leds = [("D12", "R30", "KT-0805G", "+3V3", "470", "LED_PWR_A", "GND", "PWR"),
        ("D13", "R31", "KT-0805G", "LED_STATUS", "470", "LED_ST_A", "GND", "STATUS"),
        ("D14", "R32", "NCD0805R1", "LED_FEHLER", "1k", "LED_FE_A", "GND", "FEHLER")]
for i in range(1, 5):
    leds.append((f"D{14 + i}", f"R{32 + i}", "KT-0805Y", "+5V", "2.7k", f"LED_K{i}_A", f"KC{i}", f"K{i}"))
for j, (d, r, val, src, rval, mid, kat, name) in enumerate(leds):
    x = 472 + j * 17
    S.add(r, "Device:R", rval, FP_R, x, 250, {"1": src, "2": mid}, desc=f"Vorwiderstand LED {name}")
    S.add(d, "Device:LED", val, FP_LED, x, 270, {"2": mid, "1": kat}, rot=90, desc=f"LED {name}")
S.note(465, 292, "Relais-LEDs leuchten, wenn der Treiber durchschaltet - auch bei unbestuecktem K3/K4. Ca. 1 mA je LED.", 1.27)

# ---- Block G: Versorgung 5 V extern, Pufferung, Gehaeusekontakt, UART -----------------------------
S.note(465, 305, "G  USB-C (Daten + 5 V), Pufferung, Gehaeusekontakt H2, UART J16", 2)
S.add("J14", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C",
      "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", 480, 330,
      {"A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
       "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN",
       "A8": NC, "B8": NC, "SH": "GND"}, lcsc="C165948",
      desc="USB 2.0 zum ESP32-S3 (Flashen, Log) und 5-V-Einspeisung ueber D1. 2 x 5,1k an CC1/CC2 -> Quelle liefert nur 5 V.")
S.add("U5", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", 505, 350,
      {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "2": "GND", "5": "VBUS"}, dnp=True,
      desc="ESD-Schutz USB, unbestueckt (JLCPCB Extended)")
S.add("R38", "Device:R", "5.1k", FP_R, 505, 330, {"1": "CC1", "2": "GND"})
S.add("R39", "Device:R", "5.1k", FP_R, 515, 330, {"1": "CC2", "2": "GND"})
kk("J15", 2, ["+5V", "GND"], 530, 330, "5V extern (opt.)", desc="Alternative 5-V-Einspeisung, unbestueckt")
S.parts[-1]["dnp"] = True
S.add("R37", "Device:R", "1M", FP_R1206, 550, 330, {"1": "CHASSIS", "2": "GND"}, dnp=True,
      desc="Gehaeuse - GND, Rueckseite, unbestueckt")
S.add("C10", "Device:C", "4.7n Y2", FP_C1808, 560, 330, {"1": "CHASSIS", "2": "GND"}, dnp=True,
      desc="Y2-Kondensator Gehaeuse - GND, Rueckseite, unbestueckt")
S.add("C11", "Device:C", "100n", FP_C, 525, 360, {"1": "+5V", "2": "GND"}, desc="an J13")
S.add("C12", "Device:C", "10u", FP_C, 535, 360, {"1": "+5V", "2": "GND"}, dnp=True, desc="an J13, unbestueckt")
S.add("C13", "Device:C", "10u", FP_C, 545, 360, {"1": "+5V", "2": "GND"}, desc="Eingang U4")
S.add("C14", "Device:C", "22u", FP_C1206, 555, 360, {"1": "+5V", "2": "GND"}, dnp=True, desc="bei den Relais, unbestueckt")
S.add("C15", "Device:C", "10u", FP_C, 565, 360, {"1": "+3V3", "2": "GND"}, desc="am Modul (3V3)")
S.add("C16", "Device:C_Polarized", "470u/10V", FP_CP8, 578, 360, {"1": "+5V", "2": "GND"}, dnp=True,
      desc="zweiter Puffer-Elko parallel zu C1, unbestueckt")
S.add("J16", "Connector_Generic:Conn_01x03", "UART", FP_HDR[3], 480, 395, {"1": "GND", "2": "TXD0", "3": "RXD0"},
      dnp=True, desc="UART0 fuer USB-Seriell-Adapter (3,3 V), unbestueckt: 1 GND, 2 TX, 3 RX")
S.note(465, 412, "J16: UART0 (3,3 V), unbestueckt. C10/R37: Rueckseite, unbestueckt.", 1.27)

S.write(os.path.join(OUT, PROJECT + ".kicad_sch"))
print("geschrieben:", os.path.join(OUT, PROJECT + ".kicad_sch"), len(S.parts), "Symbolinstanzen")
