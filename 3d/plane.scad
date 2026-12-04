// NOLA RC trainer plane: 3 mm foam (Depron / Polyfoam) + 3D printed parts
// Power: A2212 1000KV + 30A ESC + 1045 prop + 3S 2200 mAh (~14 min flights). Radio: Jumper T-Pro + R88 PWM receiver.
// Span 1000 mm, wing area ~22 dm2, expected flying weight ~600-700 g (gentle trainer).
//
// Open in OpenSCAD (free, openscad.org). Set PART, then:
//   F5 = quick preview, F6 = render.
//   3D parts: File > Export > STL.   Foam templates: File > Export > SVG or DXF, print 1:1.
//
// PART options:
//   "assembly"     whole plane, to look at
//   "templates"    2D foam cutting templates, laid out on 4 sheets of 1000 x 500 mm
//   "motor_mount"  printed firewall for the A2212
//   "control_horn" one control horn (print 4)
//   "servo_mount"  one 9g servo frame (print 4)
//   "rx_tray"      tray for the R88 receiver
//   "print_all"    all printed parts on one plate
PART = "assembly";
$fn = 48;

// ---------- MAIN SIZES (mm) ----------
FOAM = 3;               // foam sheet thickness

SPAN = 1000;
CHORD = 220;
KF_CHORD = 110;         // top layer of the KFm2 "step" airfoil (front half of the wing)
AIL_CHORD = 55;         // aileron width (25% of chord)
AIL_IN = 130;           // aileron start, from wing centre
AIL_OUT = 500;          // aileron end, from wing centre (runs to the tip: no fragile 20 mm stub)
DIHEDRAL = 3;           // degrees per side
WING_LE_X = 120;        // wing leading edge, measured from the firewall

FUS_LEN = 800;
FUS_H = 80;             // fuselage height at nose
FUS_W_NOSE = 70;
FUS_W_TAIL = 40;
BOTTOM_KINK_X = 300;    // bottom starts rising toward the tail here
TAIL_RISE = 40;         // how much the bottom rises at the tail

HSTAB_SPAN = 380;
HSTAB_CHORD = 100;
ELEV_CHORD = 35;
HSTAB_X = 690;          // stabilizer leading edge

FIN_H = 150;
FIN_ROOT = 130;
FIN_TIP = 80;
RUD_CHORD = 40;

THRUST_Z = 45;          // motor shaft height above fuselage bottom
PROP_D = 254;           // 10 inch prop

CG_X = WING_LE_X + 0.28 * CHORD;   // balance point: 28% of chord (about 62 mm behind wing LE)

// ---------- 2D SHAPES (used by assembly and templates) ----------
function fus_w(x) = FUS_W_NOSE - (FUS_W_NOSE - FUS_W_TAIL) * x / FUS_LEN;

module wing_core_half_2d() {     // x = chord (0 = LE), y = span from centre
  difference() {
    square([CHORD, SPAN / 2]);
    translate([CHORD - AIL_CHORD, AIL_IN]) square([AIL_CHORD + 1, AIL_OUT - AIL_IN]);
  }
}
module aileron_half_2d() {
  translate([CHORD - AIL_CHORD + 1, AIL_IN]) square([AIL_CHORD - 1, AIL_OUT - AIL_IN]);
}
module hstab_2d() { square([HSTAB_CHORD - ELEV_CHORD, HSTAB_SPAN]); }
module elevator_2d() { translate([HSTAB_CHORD - ELEV_CHORD + 1, 0]) square([ELEV_CHORD - 1, HSTAB_SPAN]); }
module fin_2d() {          // x = chord, y = height
  polygon([[0, 0], [FIN_ROOT - RUD_CHORD, 0], [FIN_ROOT - RUD_CHORD, FIN_H], [FIN_ROOT - FIN_TIP, FIN_H]]);
}
module rudder_2d() {
  translate([FIN_ROOT - RUD_CHORD + 1, 0]) square([RUD_CHORD - 1, FIN_H]);
}
module fus_side_2d() {     // x along fuselage, y = height
  polygon([[0, 0], [BOTTOM_KINK_X, 0], [FUS_LEN, TAIL_RISE], [FUS_LEN, FUS_H], [0, FUS_H]]);
}
module fus_top_2d() {      // top and bottom plates (bottom: trim the tail end to fit the slope)
  polygon([[0, -fus_w(0) / 2 + FOAM], [FUS_LEN, -fus_w(FUS_LEN) / 2 + FOAM],
           [FUS_LEN, fus_w(FUS_LEN) / 2 - FOAM], [0, fus_w(0) / 2 - FOAM]]);
}
module former_2d(x) {      // bulkhead that fits inside the fuselage at position x
  square([fus_w(x) - 2 * FOAM, FUS_H - 2 * FOAM]);
}

// ---------- ASSEMBLY ----------
module assembly() {
  // fuselage
  color("whitesmoke") hull() {
    translate([0, -fus_w(0) / 2, 0]) cube([0.1, fus_w(0), FUS_H]);
    translate([BOTTOM_KINK_X, -fus_w(BOTTOM_KINK_X) / 2, 0]) cube([0.1, fus_w(BOTTOM_KINK_X), FUS_H]);
    translate([FUS_LEN - 0.1, -fus_w(FUS_LEN) / 2, TAIL_RISE]) cube([0.1, fus_w(FUS_LEN), FUS_H - TAIL_RISE]);
  }
  // wing (KFm2: full bottom layer + half-chord top layer), with dihedral
  for (m = [0, 1]) mirror([0, m, 0])
    translate([WING_LE_X, 0, FUS_H]) rotate([DIHEDRAL, 0, 0]) {
      color("white") linear_extrude(FOAM) wing_core_half_2d();
      color("white") translate([0, 0, FOAM]) linear_extrude(FOAM) square([KF_CHORD, SPAN / 2]);
      color("red") linear_extrude(FOAM) aileron_half_2d();
    }
  // horizontal stabilizer + elevator
  translate([HSTAB_X, -HSTAB_SPAN / 2, FUS_H]) {
    color("white") linear_extrude(FOAM) hstab_2d();
    color("red") linear_extrude(FOAM) elevator_2d();
  }
  // fin + rudder (trailing edge lined up with stabilizer trailing edge)
  // (colour is set on each 3D extrusion: OpenSCAD ignores colour on 2D shapes)
  translate([HSTAB_X + HSTAB_CHORD - FIN_ROOT, 0, FUS_H + FOAM]) rotate([90, 0, 0]) {
    color("white") linear_extrude(FOAM, center = true) fin_2d();
    color("red") linear_extrude(FOAM, center = true) rudder_2d();
  }
  // motor and prop disc
  color("silver") translate([-32, 0, THRUST_Z]) rotate([0, 90, 0]) cylinder(d = 28, h = 30);
  color("gray", 0.25) translate([-45, 0, THRUST_Z]) rotate([0, 90, 0]) cylinder(d = PROP_D, h = 1);
  // insides (shown for planning): battery, receiver, servos
  color("royalblue") translate([15, -17, FOAM + 1]) cube([105, 34, 25]);  // 3S 2200 mAh

  color("green") translate([150, -14, FOAM + 1]) cube([46, 29, 10]);   // receiver
  color("orange") for (y = [-8, 8]) translate([260, y - 6, FOAM + 1]) cube([23, 12, 22]);
  // CG marker
  color("magenta") translate([CG_X, 0, FUS_H + 2 * FOAM + 3]) sphere(d = 8);
}

// ---------- FOAM TEMPLATES (4 sheets of 1000 x 500) ----------
SHEET = [1000, 500];
module sheet_outline() { difference() { square(SHEET); translate([1, 1]) square(SHEET - [2, 2]); } }
module tlabel(t, p, s = 12) { translate(p) text(t, size = s, font = "Liberation Sans"); }

module templates() {
  // Sheet 1: wing bottom (one piece) + KF top layer + ailerons
  sheet_outline();
  translate([0, 10]) {
    // wing bottom: LE at the top edge, TE at y = 0
    difference() {
      square([SPAN, CHORD]);
      for (s = [-1, 1]) translate([SPAN / 2 + (s > 0 ? AIL_IN : -AIL_OUT), -1])
        square([AIL_OUT - AIL_IN, AIL_CHORD + 1]);
    }
    for (s = [-1, 1]) translate([SPAN / 2 + (s > 0 ? AIL_IN : -AIL_OUT) + 1, 0])
      square([AIL_OUT - AIL_IN - 2, AIL_CHORD - 1]);
  }
  translate([0, CHORD + 30]) square([SPAN, KF_CHORD]);
  tlabel("SHEET 1  WING BOTTOM / KF TOP / AILERONS", [20, 420]);

  // Sheet 2: tail
  translate([0, 520]) {
    sheet_outline();
    translate([20, 20]) rotate([0, 0, 0]) {
      translate([0, 0]) square([HSTAB_SPAN, HSTAB_CHORD - ELEV_CHORD]);
      translate([0, HSTAB_CHORD - ELEV_CHORD + 10]) square([HSTAB_SPAN, ELEV_CHORD - 1]);
    }
    translate([450, 20]) { fin_2d(); translate([20, 0]) rudder_2d(); }
    translate([650, 20]) { fin_2d(); }   // spare fin layer (glue 2 layers for a stiffer fin)
    tlabel("SHEET 2  STABILIZER / ELEVATOR / FIN / RUDDER", [20, 420]);
  }

  // Sheet 3: fuselage sides (2) + nose doublers (2)
  translate([0, 1040]) {
    sheet_outline();
    translate([20, 20]) fus_side_2d();
    translate([20, 120]) fus_side_2d();
    translate([20, 220]) intersection() { fus_side_2d(); square([BOTTOM_KINK_X, FUS_H]); }
    translate([360, 220]) intersection() { fus_side_2d(); square([BOTTOM_KINK_X, FUS_H]); }
    tlabel("SHEET 3  FUSELAGE SIDES + NOSE DOUBLERS", [20, 420]);
  }

  // Sheet 4: fuselage top + bottom, formers
  translate([0, 1560]) {
    sheet_outline();
    translate([20, 20 + fus_w(0) / 2]) fus_top_2d();
    translate([20, 120 + fus_w(0) / 2]) fus_top_2d();
    translate([20, 220]) former_2d(0);
    translate([110, 220]) former_2d(WING_LE_X);
    translate([200, 220]) former_2d(WING_LE_X + CHORD);
    tlabel("SHEET 4  FUSELAGE TOP / BOTTOM / FORMERS (nose, wing LE, wing TE)", [20, 420]);
  }
}

// ---------- PRINTED PARTS ----------
// Firewall: fits inside the nose. Radial slots fit the A2212 16 mm and 19 mm screw patterns.
// Add 2 degrees down-thrust and 2 degrees right-thrust with washers behind the motor.
module motor_mount() {
  w = fus_w(0) - 2 * FOAM;
  h = FUS_H - 2 * FOAM;
  difference() {
    union() {
      translate([-w / 2, 0, 0]) cube([w, h, 4]);
      // tabs that glue against the fuselage sides
      for (s = [-1, 1]) translate([s > 0 ? w / 2 - 3 : -w / 2, 5, 0]) cube([3, h - 10, 15]);
    }
    translate([0, THRUST_Z - FOAM, -1]) {
      cylinder(d = 12, h = 10);                                  // shaft / circlip clearance
      for (a = [0, 90, 180, 270]) rotate([0, 0, a + 45])
        hull() { translate([7.5, 0, 0]) cylinder(d = 3.3, h = 10); translate([10, 0, 0]) cylinder(d = 3.3, h = 10); }
    }
    translate([-6, THRUST_Z - FOAM - 25, -1]) cube([12, 8, 10]);  // motor wire pass-through
  }
}

module control_horn() {
  difference() {
    union() {
      translate([-9, -5, 0]) cube([18, 10, 1.5]);                    // glue plate
      translate([0, 1, 0]) rotate([90, 0, 0]) linear_extrude(2)
        polygon([[-8, 0], [8, 0], [2, 18], [-2, 18]]);             // horn
    }
    for (z = [10, 15]) translate([0, 2, z]) rotate([90, 0, 0]) cylinder(d = 1.4, h = 5);
  }
}

module servo_mount() {        // 9g servo (SG90 / MG90S), body 23 x 12.5 mm, tab holes 27.5 mm apart
  difference() {
    translate([-20, -9, 0]) cube([40, 18, 5]);
    translate([-11.8, -6.4, -1]) cube([23.6, 12.8, 7]);
    for (x = [-13.75, 13.75]) translate([x, 0, -1]) cylinder(d = 1.8, h = 7);
  }
}

module rx_tray() {            // R88 PWM receiver (40 x 26 mm), fits up to 45 x 28 mm
  L = 46; W = 29; wall = 1.5; H = 10;
  difference() {
    translate([-wall, -wall, 0]) cube([L + 2 * wall, W + 2 * wall, H]);
    translate([0, 0, 1.5]) cube([L, W, H]);
    translate([-wall - 1, W / 2 - 6, 3]) cube([wall + 2, 12, H]);   // servo lead opening
    for (x = [12, L - 15]) translate([x, -wall - 1, -1]) cube([3, W + 2 * wall + 2, 1.5 + 1]);  // velcro strap slots
    translate([L / 2 - 10, W / 2 - 1.5, -1]) cube([20, 3, 4]);       // wire/zip-tie slot
  }
}

module print_all() {
  motor_mount();
  for (i = [0:3]) translate([50 + i * 22, 0, 0]) control_horn();
  for (i = [0:3]) translate([60 + (i % 2) * 45, 30 + floor(i / 2) * 22, 0]) servo_mount();
  translate([-40, 90, 0]) rx_tray();
}

// ---------- OUTPUT ----------
if (PART == "assembly") assembly();
if (PART == "templates") templates();
if (PART == "motor_mount") motor_mount();
if (PART == "control_horn") control_horn();
if (PART == "servo_mount") servo_mount();
if (PART == "rx_tray") rx_tray();
if (PART == "print_all") print_all();
