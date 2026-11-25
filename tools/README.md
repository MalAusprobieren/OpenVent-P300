# Werkzeuge

Python-Skripte (Python 3, keine Zusatzpakete), Aufruf aus dem Repository-Wurzelordner:

| Skript | Erzeugt |
|---|---|
| `gen_kicad.py` | Schaltplan der Hauptplatine `hardware/hauptplatine/AventP300.kicad_sch` |
| `gen_drucksensor.py` | Schaltplan der Drucksensorplatine `hardware/drucksensor/Drucksensor.kicad_sch` |
| `gen_sdp81x_footprint.py` | Footprint `hardware/drucksensor/lib/Drucksensor.pretty/Sensirion_SDP81x.kicad_mod` |
| `gen_sgp41_footprint.py` | Footprint `hardware/abluftsensor/lib/Abluftsensor.pretty/Sensirion_SGP41_DFN-6_2.44x2.44mm_P0.8mm.kicad_mod` (Schaltplan und Leiterplatte des Abluftsensors sind nicht generiert, sondern direkt in KiCad angelegt) |
| `gen_jlcpcb.py` | JLCPCB-Stückliste, Bestückungsliste und Gerber-ZIP in `hardware/fertigung/` |
| `gen_jlcpcb_rules.py` | KiCad-Regeldateien `*.kicad_dru` mit den Fertigungsgrenzen der JLCPCB-Standardklasse (alle Platinen) |
| `gen_esp32s3_footprint.py` | Footprint `hardware/hauptplatine/lib/AventP300.pretty/ESP32-S3-WROOM-1U_Drill0.3.kicad_mod` (Thermalvias 0,3 mm) |
| `kicadsch.py`, `kicadlib.py` | gemeinsame Bausteine (Symbolplatzierung, Footprints, LCSC-Nummern) |

```
python -I tools/gen_kicad.py
```

Die Schaltpläne werden aus den installierten KiCad-10-Symbolbibliotheken gebaut (Windows-Standardpfad oder
Umgebungsvariable `KICAD10_SYMBOL_DIR`). Die Skripte sind die Quelle der Schaltpläne, solange niemand in KiCad
von Hand ändert — ein erneuter Aufruf überschreibt den Schaltplan. Die Leiterplatten werden in KiCad bearbeitet;
nach einer Schaltplanänderung dort „Leiterplatte aus Schaltplan aktualisieren“.

`gen_jlcpcb.py` braucht vorher die KiCad-Exporte (Stückliste, Positionsdatei, Gerber) in
`hardware/fertigung/<platine>/`. Im Schaltplan als DNP markierte Teile werden übersprungen.
