"""Erzeugt die KiCad-Regeldateien (<projekt>.kicad_dru) mit den Fertigungsgrenzen von JLCPCB.

Grenzen der guenstigen Standardklasse (2 Lagen, 1,6 mm, 1 oz, HASL), Stand 2026-11 laut
https://jlcpcb.com/capabilities/pcb-capabilities - vor dem Bestellen dort gegenpruefen.
Die Netzklassen im .kicad_pro (Netz230V, Versorgung, Default) sind strenger und bleiben massgeblich;
diese Datei faengt nur ab, was die Fertigung nicht kann (z. B. Freerouting-Engstellen, Footprint-Bohrungen).
Aufruf:  python -I tools/gen_jlcpcb_rules.py
"""
import os

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware"))
BOARDS = {"hauptplatine": "AventP300", "drucksensor": "Drucksensor", "abluftsensor": "Abluftsensor", "fernbedienung": "Fernbedienung"}

RULES = r'''(version 1)

# JLCPCB, 2 Lagen, Standardklasse - erzeugt mit tools/gen_jlcpcb_rules.py, nicht von Hand aendern.

# ACHTUNG: Hier KEINE allgemeinen clearance-/track_width-/edge_clearance-Regeln eintragen. Eigene Regeln haben in
# KiCad Vorrang vor den Netzklassen und dem Board-Setup und wuerden z. B. die 1,5 mm der Netzklasse Netz230V auf
# den JLCPCB-Mindestwert (0,127 mm) absenken. Netzklassen (min. 0,27 mm) und Board-Setup (Rand 0,5 mm,
# Bahn min. 0,2 mm) sind ohnehin strenger als JLCPCB (Bahn/Abstand 0,127 mm, Rand 0,3 mm).

(rule "JLCPCB Bohrung min. 0,3 mm (kleiner kostet Aufpreis)"
	(constraint hole_size (min 0.3mm)))

(rule "JLCPCB Bohrung max. 6,3 mm"
	(constraint hole_size (max 6.3mm)))

(rule "JLCPCB Restring Via min. 0,13 mm"
	(condition "A.Type == 'Via'")
	(constraint annular_width (min 0.13mm)))

(rule "JLCPCB Restring Pad min. 0,15 mm (Fertigungsgrenze 0,13 mm)"
	(condition "A.Type == 'Pad' && A.Pad_Type == 'Through-hole'")
	(constraint annular_width (min 0.15mm)))

(rule "JLCPCB Bohrung zu Bohrung min. 0,5 mm"
	(constraint hole_to_hole (min 0.5mm)))

(rule "JLCPCB Bohrung zu Kupfer min. 0,254 mm"
	(constraint hole_clearance (min 0.254mm)))

(rule "JLCPCB nur Durchgangs-Vias"
	(constraint disallow buried_via micro_via))

(rule "JLCPCB Siebdruck Strichstaerke min. 0,15 mm"
	(condition "A.Layer == 'F.Silkscreen' || A.Layer == 'B.Silkscreen'")
	(constraint text_thickness (min 0.15mm)))

(rule "JLCPCB Siebdruck Schrifthoehe min. 1,0 mm"
	(condition "A.Layer == 'F.Silkscreen' || A.Layer == 'B.Silkscreen'")
	(constraint text_height (min 1.0mm)))
'''

# Platinenspezifische Ergaenzungen (keine Fertigungsgrenzen)
EXTRA = {
    "hauptplatine": r'''
# 230 V: Abstand zu allem anderen Kupfer mindestens 1,5 mm. Die Netze sind hier namentlich aufgefuehrt und nicht ueber
# die Netzklasse Netz230V, weil KiCad die Netzklassen-Zuordnung im .kicad_pro beim Speichern verlieren kann.
# Kriechstrecken zur Kleinspannung sichern Schlitz und Sperrflaechen.
(rule "230 V Abstand min. 1,5 mm"
	(condition "@HV@")
	(constraint clearance (min 1.5mm)))

# GND-Pads, an denen zwischen den Leiterbahnen keine zwei Waermefallen-Stege Platz finden, voll anbinden:
# USB-C J14 (0,3-mm-Pads im 0,5-mm-Raster), KK-Stecker J4/J6, UART J16, C2 am Netzteil.
# Elektrisch unkritisch (alle per Bahn/Via verbunden); beim Handloeten von J4/J6/J16 etwas mehr Hitze geben.
(rule "GND-Pads voll an die Flaeche"
	(condition "A.Type == 'Pad' && A.NetName == 'GND' && (A.Parent == 'J14' || A.Parent == 'J4' || A.Parent == 'J6' || A.Parent == 'J16' || A.Parent == 'C2')")
	(constraint zone_connection solid))
''',
}

HV_NETS = ["/L", "/L_F", "/N", "/BYP_S", "/BYP_W", "/K3_COM", "/K3_NO", "/K4_COM", "/K4_NO"]
HV_COND = " || ".join(f"{x}.NetName == '{n}'" for x in "AB" for n in HV_NETS)
EXTRA = {k: v.replace("@HV@", HV_COND) for k, v in EXTRA.items()}

for folder, proj in BOARDS.items():
    path = os.path.join(BASE, folder, proj + ".kicad_dru")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(RULES + EXTRA.get(folder, ""))
    print("geschrieben:", path)
