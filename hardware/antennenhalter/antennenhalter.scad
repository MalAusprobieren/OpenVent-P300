// Antennenhalter für die OpenVent-P300-Hauptplatine
//
// Klemmt an einer Platinenkante neben dem Montageloch H1 und hält eine SMA-/RP-SMA-Einbaubuchse (Pigtail vom
// ESP32-Modul) waagerecht, also parallel zur Platine, mit der Buchse von der Kante weg nach außen. Der Halter wird
// an die Kante geklemmt, die im Gerät oben liegt; dort wird die Verlängerungsleitung zur Antenne außerhalb des
// Blechgehäuses angeschraubt. Die Schraube in H1 bleibt frei zugänglich, der Halter lässt sich auch bei
// eingebauter Platine aufstecken. Die Mutter der Buchse sitzt in einer Sechskanttasche auf der Außenseite.
//
// Koordinaten: x entlang der Platinenkante (0 = Platinenecke), y in die Platine hinein (y < 0 = außerhalb),
// z nach oben, z = 0 ist die Platinenoberseite. H1 liegt bei x = 5, y = 5.
// Druck: PETG oder ASA, 0,2 mm, auf der Seitenfläche x = klemme_x0 liegend (ohne Stützen), hohe Füllung.
// Export: openscad -o antennenhalter.stl antennenhalter.scad

/* [Platine] */
pcb_d = 1.6;          // Platinendicke
spalt = 1.55;         // Klemmspalt (etwas kleiner als pcb_d -> Vorspannung)

/* [Klemme] */
klemme_x0 = 10;       // Beginn ab Platinenecke (H1-Mitte bei 5, Schraubenkopf bis ca. 7,8)
klemme_l = 25;        // Länge entlang der Kante
oben_t = 5;           // wie weit die obere Backe auf der Platine aufliegt
unten_t = 3.5;        // wie weit die untere Backe unter die Platine greift
backe_d = 1.6;        // Dicke der unteren Backe (federt)
nase_h = 0.35;        // Druckpunkt-Nase an der unteren Backe

/* [Buchse] */
achse_z = 13;         // Höhe der Buchsenachse über der Platine (Buchsenkörper ca. Ø 9 -> Unterkante ca. 8,5 mm)
loch_d = 6.6;         // SMA/RP-SMA-Gewinde 1/4"-36 = 6,35 mm
platte_d = 4;         // Wandstärke der Buchsenplatte (inkl. Mutterntasche)
mutter_sw = 8.0;      // Schlüsselweite der Buchsenmutter (meist 8 mm bzw. 5/16")
mutter_h = 2.2;       // Tiefe der Mutterntasche (Mutter meist ca. 2 mm)
spiel = 0.25;         // Luft in der Tasche
platte_h = 21;        // Oberkante der Platte über der Platine

$fn = 64;
x0 = klemme_x0;
x1 = klemme_x0 + klemme_l;
xm = (x0 + x1) / 2;
aussen = -platte_d + 0.2;   // Außenfläche der Platte (liegt knapp vor der Platinenkante)

module klemme() {
    // Rücken vor der Kante (bildet zugleich die Buchsenplatte)
    translate([x0, aussen, -spalt - backe_d]) cube([klemme_l, -aussen, spalt + backe_d + 2]);
    // obere Backe (liegt auf der Platine)
    translate([x0, aussen, 0]) cube([klemme_l, -aussen + oben_t, 2]);
    // untere Backe mit Druckpunkt-Nase an der Spitze, beidseitig angeschrägt
    translate([x0, aussen, -spalt - backe_d]) cube([klemme_l, -aussen + unten_t, backe_d]);
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(klemme_l)
        polygon([[unten_t - 1.4, -spalt - 0.2], [unten_t - 1.4, -spalt], [unten_t - 0.7, -spalt + nase_h],
                 [unten_t, -spalt], [unten_t, -spalt - 0.2]]);
}

module buchsenplatte() {
    difference() {
        translate([x0, aussen, 0]) cube([klemme_l, platte_d, platte_h]);
        // Gewindeloch
        translate([xm, aussen - 1, achse_z]) rotate([-90, 0, 0]) cylinder(d = loch_d, h = platte_d + 2);
        // Sechskanttasche für die Mutter auf der Außenseite
        translate([xm, aussen - 0.01, achse_z]) rotate([-90, 0, 0]) rotate([0, 0, 30])
            cylinder(d = (mutter_sw + spiel) / cos(30), h = mutter_h, $fn = 6);
    }
    // Rippen an den Enden zur Platine hin (Buchsenkörper Ø ca. 9 bleibt in der Mitte frei)
    for (x = [x0, x1 - 2.5])
        translate([x, aussen + platte_d, 2]) rotate([90, 0, 90])
            linear_extrude(2.5) polygon([[0, 0], [5, 0], [0, platte_h - 2]]);
}

klemme();
buchsenplatte();

// Platine zur Kontrolle (nicht drucken): %-Modifier blendet sie nur in der Vorschau ein
%translate([0, 0, -pcb_d]) difference() {
    cube([35, 20, pcb_d]);
    translate([5, 5, -1]) cylinder(d = 3.5, h = pcb_d + 2);
}
