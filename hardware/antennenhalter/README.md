# Antennenhalter (3D-Druck)

Halter für die SMA-/RP-SMA-Einbaubuchse des WLAN-Pigtails. Er wird neben dem Montageloch **H1** auf die
Platinenkante geklemmt und hält die Buchse **waagerecht, parallel zur Platine**, mit dem Anschluss von der Kante weg
nach außen. Den Halter an die Kante klemmen, die im Gerät oben liegt; dann zeigt die Buchse nach oben und die
Verlängerungsleitung zur Antenne (außerhalb des Blechgehäuses) wird direkt angeschraubt.

- Passt an **beide** Kanten an der H1-Ecke (Klemmbereich jeweils 10–35 mm von der Platinenecke). Dort sind auf der
  Bauteilseite nur Siebdrucktexte, auf der Unterseite nichts; der Buchsenkörper liegt ca. 8,5 mm über der Platine.
- Die Schraube in H1 bleibt frei zugänglich, der Halter lässt sich auch bei eingebauter Platine aufstecken.
- Klemme 25 mm lang; die untere Backe greift 3,5 mm unter die Platine (Druckpunkt-Nase an der Spitze).
- Buchsenachse 13 mm über der Platine, Loch 6,6 mm für das 1/4"-36-Gewinde, Wand 4 mm.
- **Sechskanttasche** (SW 8 mm, 2,2 mm tief) auf der Außenseite: Mutter einlegen, Buchse von innen durchstecken und
  in die Mutter schrauben. Ist die Mutter eine andere Größe (z. B. 5/16" = 7,94 mm), `mutter_sw` anpassen.
- Achtung SMA vs. RP-SMA: Pigtail und Verlängerungsleitung müssen zueinander passen.

Modell: [`antennenhalter.scad`](antennenhalter.scad) (OpenSCAD, parametrisch: Klemmspalt, Länge, Achshöhe,
Lochmaß, Mutterntasche). STL: `openscad -o antennenhalter.stl antennenhalter.scad`.
Druck: PETG oder ASA, 0,2 mm, auf der schmalen Seitenfläche liegend (ohne Stützen), hohe Füllung. Klemmt er zu
fest oder zu locker, `spalt` um 0,05 mm ändern (Standard 1,55 mm für die 1,6-mm-Platine).
