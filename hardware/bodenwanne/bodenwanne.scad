// Bodenwanne für die Hauptplatine Avent P300 (optional, nur für den Betrieb auf dem Tisch)
//
// Die Platine (128 x 80 mm, 4 Bohrungen 3,5 mm in den Ecken, Mitte 5 mm vom Rand) liegt auf vier Domen und wird mit
// M3-Schrauben von oben durchgeschraubt; die Muttern sitzen in Sechskanttaschen im Boden. Die Wanne deckt die
// Unterseite mit allen 230-V-Lötstellen ab und reicht seitlich bis über die Platinenkante.
// Oben bleibt die Platine offen (Stecker, ESP32, Sicherung zugänglich) - 230 V an der Oberseite nicht berühren!
//
// Druck: PETG oder ASA (kein PLA: wird im Gerät/bei Wärme weich), 0,2 mm Schicht, 3 Wände, ohne Stützen.
// Export: openscad -o bodenwanne.stl bodenwanne.scad

/* [Platine] */
pcb_l = 128;          // Länge (x)
pcb_b = 80;           // Breite (y)
pcb_d = 1.6;          // Dicke
loch_rand = 5;        // Lochmitte vom Rand
spiel = 0.6;          // Luft zwischen Platine und Wand

/* [Wanne] */
wand = 2.0;
boden = 2.0;
dom_h = 8.0;          // Abstand Boden - Platinenunterseite (Lötstellen/Pins bis ca. 4 mm)
ueberstand = 1.5;     // Wand reicht so weit über die Platinenoberseite
ecke_r = 3;

/* [Befestigung] */
dom_d = 8.5;
schraube_d = 3.4;     // M3 Durchgang
mutter_sw = 5.7;      // M3-Mutter Schlüsselweite 5,5 + Spiel
mutter_h = 2.6;

/* [Lüftung unter dem Netzteil Mean Well IRM-05-5] */
lueftung = true;

$fn = 48;

innen_l = pcb_l + 2 * spiel;
innen_b = pcb_b + 2 * spiel;
aussen_l = innen_l + 2 * wand;
aussen_b = innen_b + 2 * wand;
hoehe = boden + dom_h + pcb_d + ueberstand;

module rundquader(l, b, h, r) {
    hull() for (x = [r, l - r], y = [r, b - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

// Lochpositionen in Wannenkoordinaten (Platine sitzt um wand+spiel versetzt)
function loecher() = [for (x = [loch_rand, pcb_l - loch_rand], y = [loch_rand, pcb_b - loch_rand])
                      [wand + spiel + x, wand + spiel + y]];

module wanne() {
    difference() {
        rundquader(aussen_l, aussen_b, hoehe, ecke_r);
        // Innenraum
        translate([wand, wand, boden]) rundquader(innen_l, innen_b, hoehe, max(ecke_r - wand, 0.5));
        // Griffmulden an den Längsseiten zum Herausnehmen der Platine
        for (y = [-1, aussen_b - wand - 0.01])
            translate([aussen_l / 2 - 12, y, boden + dom_h - 1]) cube([24, wand + 1.01, hoehe]);
        // Lüftungsschlitze im Boden unter dem Netzteil (rechtes Drittel in Platinenkoordinaten)
        if (lueftung)
            // IRM-05-5 auf der Platine bei x 100,5–126,5 / y 23–69 mm (Rev. 2)
            for (i = [0 : 5])
                translate([wand + spiel + 102 + i * 4, wand + spiel + 26, -1]) cube([2, 38, boden + 2]);
    }
    // Dome
    for (p = loecher()) translate([p[0], p[1], 0]) difference() {
        cylinder(d = dom_d, h = boden + dom_h);
        translate([0, 0, -1]) cylinder(d = schraube_d, h = boden + dom_h + 2);
    }
}

difference() {
    wanne();
    // Sechskanttaschen für M3-Muttern von unten
    for (p = loecher()) translate([p[0], p[1], -0.01])
        cylinder(d = mutter_sw / cos(30), h = mutter_h, $fn = 6);
    // Kennzeichnung im Boden
    translate([aussen_l / 2, aussen_b / 2, -0.01]) mirror([1, 0, 0])
        linear_extrude(0.6) text("AVENT P300  230 V", size = 6, halign = "center", valign = "center");
}
