"""Erzeugt hardware/drucksensor/Drucksensor.kicad_sch: Ersatz der Drucksensorplatine V4 (mikrocontroller.net 477458).

Kein Mikrocontroller mehr: zwei Sensirion SDP810-500Pa (I2C, feste Adresse 0x25) hinter einem I2C-Umschalter
TCA9548A (0x70, Kanal 0 = Sensor 1, Kanal 1 = Sensor 2). Versorgung 3,3 V von der Hauptplatine ueber K1.
K1 hat dieselbe Lage und Bauform wie bei V4, die Belegung ist aber neu: 1 3V3, 2 SDA, 3 SCL, 4 GND.
Aufruf:  python -I tools/gen_drucksensor.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicadsch import *

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "drucksensor"))
PROJECT = "Drucksensor"
S = Sch(PROJECT, "OpenVent P300 - Drucksensorplatine (2x SDP810, I2C)", paper="A3", date="2026-11-25", rev="1.0",
        comment="Ersatz fuer Drucksensorboard V4 - nur mit der neuen ESP32-Steuerung verwenden")
FP_SDP = "Drucksensor:Sensirion_SDP81x"
cnt = {"R": 0, "C": 0}


def R(val, a, b, x, y):
    cnt["R"] += 1
    S.add("R%d" % cnt["R"], "Device:R", val, FP_R, x, y, {"1": a, "2": b})


def C(val, a, b, x, y):
    cnt["C"] += 1
    S.add("C%d" % cnt["C"], "Device:C", val, FP_C, x, y, {"1": a, "2": b})


S.note(15, 12, "Drucksensorplatine fuer Avent P300 - digital, ohne Mikrocontroller", 2)
S.note(15, 18, "Ersetzt Board V4 (ATtiny85 + PWM + LM358, 0-10 V). Gleiche Masse 80 x 40 mm, gleiche Lage von Sensoren, K1 und Befestigungsloechern (M3).", 1.27)
S.note(15, 22, "ACHTUNG: K1-Belegung ist neu (3V3, SDA, SCL, GND). Nie an die Original-Steuerung stecken (dort 12 V an Pin 1)!", 1.27)

# Stecker K1 (Lage wie V4, TE MTA-100 640456-4 bzw. kompatible 2,54-mm-Stiftleiste)
S.add("K1", "Connector_Generic:Conn_01x04", "K1 I2C zur Hauptplatine", FP_HDR[4], 40, 60,
      {"1": "+3V3", "2": "SDA", "3": "SCL", "4": "GND"},
      desc="2,54 mm, z. B. TE 640456-4 (wie V4). Hauptplatine J7: 1 3V3, 2 SDA2, 3 SCL2, 4 GND")
C("1u", "+3V3", "GND", 60, 62)
R("4.7k", "+3V3", "SDA", 75, 55)
R("4.7k", "+3V3", "SCL", 85, 55)
S.flags += [("+3V3", 25, 40), ("GND", 40, 40)]

# I2C-Umschalter
S.add("U1", "Interface_Expansion:TCA9548APWR", "TCA9548APWR", FP_TSSOP24, 140, 90,
      {"1": "GND", "2": "GND", "21": "GND", "3": "RST", "22": "SCL", "23": "SDA", "24": "+3V3", "12": "GND",
       "4": "SDA_S1", "5": "SCL_S1", "6": "SDA_S2", "7": "SCL_S2",
       "8": NC, "9": NC, "10": NC, "11": NC, "13": NC, "14": NC, "15": NC, "16": NC, "17": NC, "18": NC,
       "19": NC, "20": NC},
      desc="I2C-Umschalter, Adresse 0x70 (A0-A2 = GND); ESPHome: tca9548a, Kanal 0/1")
C("100n", "+3V3", "GND", 165, 62)
R("10k", "+3V3", "RST", 110, 70)
S.note(100, 125, "Beide SDP810 haben die feste Adresse 0x25 -> getrennte Kanaele des TCA9548A.", 1.27)

# Sensoren mit Pull-ups und Entkopplung je Kanal
for i, x in ((1, 210), (2, 270)):
    S.add(f"S{i}", "Connector_Generic:Conn_01x04", "SDP810-500Pa", FP_SDP, x, 100,
          {"1": f"SCL_S{i}", "2": "+3V3", "3": "GND", "4": f"SDA_S{i}"}, dnp=True,
          desc="Sensirion SDP810-500Pa, Pins 1 SCL, 2 VDD, 3 GND, 4 SDA; I2C 0x25; unbestueckt, von der alten Platine umsetzen")
    R("4.7k", "+3V3", f"SDA_S{i}", x - 25, 70)
    R("4.7k", "+3V3", f"SCL_S{i}", x - 15, 70)
    C("100n", "+3V3", "GND", x + 15, 70)
S.note(185, 125, "S1 = Sensor 1 (Kanal 0), S2 = Sensor 2 (Kanal 1). Vorzeichen des Drucks ggf. in ESPHome umkehren (Schlauch P+/P-).", 1.27)

for i, x in enumerate((40, 55, 70), start=1):
    S.add(f"H{i}", "Mechanical:MountingHole", "M3", FP_M3, x, 140, {})
S.note(15, 150, "H1/H2: Ecken einer Laengsseite, 4 mm von beiden Raendern; H3: Mitte der anderen Laengsseite, 4 mm vom Rand.", 1.27)

S.write(os.path.join(OUT, PROJECT + ".kicad_sch"))
print("geschrieben:", os.path.join(OUT, PROJECT + ".kicad_sch"), len(S.parts), "Symbolinstanzen")
