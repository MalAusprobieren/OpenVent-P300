# OpenVent P300 – Fertigungsnutzen (Drucksensor, Abluftsensor, Fernbedienung)

> 🛑 **So nicht bestellen:** Der enthaltene Fernbedienungs-Adapter v1.0 ist falsch belegt (12 V und 0 V an J3 vertauscht)
> und kann Funkmodul und ESP32 beschädigen, siehe [Fehler in v1.0](../fernbedienung/README.md#fehler-in-v10). Der Nutzen
> muss nach der Korrektur neu erzeugt werden. Drucksensor und Abluftsensor sind davon nicht betroffen.

Die drei kleinen Platinen als **ein** Nutzen für JLCPCB. Grund: Jede hat eigene Extended-Teile, und der SGP41 auf dem
Abluftsensor gibt es nur mit „Standard PCBA“. Einzeln bestellt fielen Einrichtungsgebühr, Leiterplattenauftrag und
Versand dreimal an, als Nutzen einmal.

`Nutzen.kicad_pcb` wird von [`tools/gen_nutzen.py`](../../tools/gen_nutzen.py) mit KiKit aus den drei fertigen Platinen
erzeugt. **Nicht von Hand ändern.** Wenn sich eine der drei Platinen ändert: deren Exporte neu erzeugen
(`tools/gen_jlcpcb.py`), dann den Nutzen neu erzeugen und die Gerber neu exportieren.

## Aufbau

- 91,7 × 81,0 mm, 2 Lagen. Oben links Abluftsensor, oben rechts Fernbedienung (90° gedreht, der schmale Arm liegt am
  Rand), unten Drucksensor.
- 2 mm Abstand, 17 Stege à 3 mm mit Mausbissen (Bohrung 0,5 mm, Abstand 1 mm). V-Cut geht nicht, weil die
  Fernbedienung L-förmig ist. Die Stege sitzen nur dort, wo gegenüber eine Platine oder der Rand liegt, und mit Abstand
  zu Bohrungen, Steckern und Sensoren. J3 belegt fast die ganze Unterkante der Fernbedienung, J2 sitzt an der
  Armspitze; deshalb hängt die Fernbedienung vor allem am oberen Rand.
- Ränder oben und unten je 5 mm mit 4 Werkzeugbohrungen 1,152 mm und 3 Passermarken (1 mm Kupfer, 2 mm Maskenöffnung).
- Die Platzhalter `JLCJLCJLCJLC` der Einzelplatinen sind im Nutzen entfernt. Ein einzelner sitzt auf dem unteren Rand,
  die Auftragsnummer fällt also beim Ausbrechen mit weg.
- Die Bauteilnamen bleiben im Nutzen und im Bestückungsdruck unverändert. Nur in BOM/CPL sind sie eindeutig gemacht:
  Drucksensor R1 → R101, Abluftsensor R1 → R201, Fernbedienung R1 → R301.

DRC: 0 Fehler, 0 offen. Übrig sind Warnungen zum Bestückungsdruck, die schon auf den Einzelplatinen bestehen, und
Hinweise auf die nicht eingebundenen Projekt-Footprint-Bibliotheken.

## Bestellen

Dateien in `../fertigung/nutzen/`:

- `Nutzen-gerber.zip`
- `Nutzen-JLCPCB-BOM.csv` und `Nutzen-JLCPCB-CPL.csv` (35 Teile, 17 Positionen)

Im Bestellformular:

- **Panel by Customer**, **Different Design: 3**. Der Aufpreis für mehrere Designs ist meist kleiner als die
  gesparten Gebühren, vorher aber nachsehen.
- „Edge Rails / Fiducials“: sind schon im Nutzen, nichts zusätzlich bestellen.
- „Mark on PCB“: **Order Number (Specify Position)**.
- PCBA: **Standard** (wegen SGP41, C3659325), Top Side. Die Bestückung lässt sich auf 2 Nutzen begrenzen.
- In der Bestückungsvorschau Drehlage und Position prüfen, vor allem bei den Teilen der gedrehten Fernbedienung
  (U1 MT3608, D1) und bei SOT-23/SOD-123/TSSOP.

Von Hand nach dem Ausbrechen: die Teile, die in den READMEs der Einzelplatinen als Handlöt-Teile stehen (SDP810,
SCD41, Stecker, Buchsenleisten, J3). Die Kanten an den Mausbissen mit Feile oder Schleifpapier glätten.

## Neu erzeugen

KiKit braucht KiCads eigenes Python. Am einfachsten in einer eigenen Umgebung, damit die KiCad-Installation unverändert
bleibt:

```
"C:\Program Files\KiCad\10.0\bin\python.exe" -m venv --system-site-packages kikit-venv
kikit-venv\Scripts\python.exe -m pip install kikit==1.8.1
kikit-venv\Scripts\python.exe tools\gen_nutzen.py          # Nutzen + BOM/CPL
(DRC und Gerber-Export von hardware/nutzen/Nutzen.kicad_pcb nach hardware/fertigung/nutzen/gerber)
kikit-venv\Scripts\python.exe tools\gen_nutzen.py --zip    # Gerber-ZIP
```
