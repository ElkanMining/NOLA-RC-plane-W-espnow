// RC controller case (Nano ESP32 + 2 joysticks + 16x2 I2C LCD + throttle pot + 18650)
// Open in OpenSCAD (free, openscad.org). F5 = preview, F6 = render, then File > Export > STL.
// Set PART below:
//   "both"  = assembled view (to look at)
//   "tray"  = bottom half only (to print)
//   "lid"   = top half only, flipped for printing
//   "print" = tray + flipped lid side by side
//
// All sizes in mm. Measure your own parts and change the numbers in the
// "PART POSITIONS" section if they differ (hole spacings vary between sellers).
// Parts are held with hot glue except the joysticks (M2 self-tapping screws) and the
// LCD (M3 self-tapping screws), which screw onto standoffs under the lid.
// Lid screws to tray with 4x M3x10.

PART = "both";
$fn = 64;

// ---------- CASE SIZE ----------
W = 180;        // width (left-right)
D = 100;        // depth (front-back)
H = 32;         // tray height
LID_T = 3;      // lid thickness
WALL = 2.5;
FLOOR = 2.5;
R = 10;         // corner radius
LIP_H = 3;      // alignment lip under the lid

POST_D = 8;         // corner screw posts
POST_INSET = 7;
SCREW_PILOT = 2.6;  // M3 self-tapping pilot hole in tray posts
SCREW_CLEAR = 3.4;  // M3 clearance hole in lid
HEAD_D = 6.5;       // M3 head counterbore in lid

// ---------- PART POSITIONS (x from left edge, y from front edge) ----------
STICK_L = [30, 55];     // rudder joystick (left)
STICK_R = [150, 55];    // aileron/elevator joystick (right)
STICK_HOLE = 26;        // hole for the joystick dome
KY_HOLES = [26.5, 20.5];// KY-023 mounting hole spacing (x, y) - measure yours
KY_STANDOFF = 6;        // standoff length under lid

LCD_C = [90, 78];       // 16x2 LCD module centre (board is 80 x 36 mm)
LCD_WIN = [65, 16];     // visible window
LCD_WIN_OFF = [0, 0];   // window offset from module centre
LCD_HOLES = [75, 31];   // 1602 LCD mounting hole spacing - measure yours
LCD_STANDOFF = 2;

POT_C = [90, 44];       // throttle potentiometer
POT_HOLE = 7.5;         // shaft hole (WH148 pot, 7 mm thread)

ARM_X = 90;             // arm switch (SS12D00) slot in FRONT wall
ARM_SLOT = [9, 4.5];
ARM_Z = 14;             // height of slot centre above floor

PWR_Y = 25;             // power switch (SS12D00) slot in RIGHT wall
PWR_Z = 14;

NANO_USB_X = 90;        // Nano ESP32 USB-C in BACK wall
NANO_USB_Z = 6;
TP_USB_X = 153;         // TP4056 USB-C (charging) in BACK wall
TP_USB_Z = 5;
USB_SLOT = [13, 7];

BATT_Y = [14, 35];      // 18650 holder sits between these y values, centred in x
BATT_LEN = 80;

// ---------- HELPERS ----------
module rrect(w, d, h, r) {
  hull() for (x = [r, w - r]) for (y = [r, d - r])
    translate([x, y, 0]) cylinder(r = r, h = h);
}

function posts() = [
  [POST_INSET, POST_INSET], [W - POST_INSET, POST_INSET],
  [POST_INSET, D - POST_INSET], [W - POST_INSET, D - POST_INSET]
];

// Standoffs hanging down from the lid underside (z = 0), blind pilot hole from below
module standoffs(c, spacing, len, od, pilot) {
  for (sx = [-1, 1]) for (sy = [-1, 1])
    translate([c[0] + sx * spacing[0] / 2, c[1] + sy * spacing[1] / 2, -len])
      difference() {
        cylinder(d = od, h = len + 0.01);
        translate([0, 0, -0.01]) cylinder(d = pilot, h = len - 0.5);
      }
}

module label(t, pos, size = 4) {
  translate([pos[0], pos[1], LID_T - 0.6])
    linear_extrude(1) text(t, size = size, halign = "center", valign = "center",
                           font = "Liberation Sans:style=Bold");
}

// ---------- TRAY ----------
module tray() {
  difference() {
    union() {
      difference() {
        rrect(W, D, H, R);
        translate([WALL, WALL, FLOOR]) rrect(W - 2 * WALL, D - 2 * WALL, H, R - WALL);
      }
      // corner screw posts
      for (p = posts()) translate([p[0], p[1], 0]) cylinder(d = POST_D, h = H);
      // 18650 holder rails
      for (y = [BATT_Y[0] - 2, BATT_Y[1]])
        translate([(W - BATT_LEN) / 2, y, FLOOR - 0.01]) cube([BATT_LEN, 2, 6]);
    }
    // pilot holes in posts
    for (p = posts()) translate([p[0], p[1], FLOOR]) cylinder(d = SCREW_PILOT, h = H);
    // back wall USB-C slots
    for (u = [[NANO_USB_X, NANO_USB_Z], [TP_USB_X, TP_USB_Z]])
      translate([u[0] - USB_SLOT[0] / 2, D - WALL - 1, FLOOR + u[1] - USB_SLOT[1] / 2])
        cube([USB_SLOT[0], WALL + 2, USB_SLOT[1]]);
    // front wall arm switch slot
    translate([ARM_X - ARM_SLOT[0] / 2, -1, FLOOR + ARM_Z - ARM_SLOT[1] / 2])
      cube([ARM_SLOT[0], WALL + 2, ARM_SLOT[1]]);
    // right wall power switch slot
    translate([W - WALL - 1, PWR_Y - ARM_SLOT[0] / 2, FLOOR + PWR_Z - ARM_SLOT[1] / 2])
      cube([WALL + 2, ARM_SLOT[0], ARM_SLOT[1]]);
  }
}

// ---------- LID (assembled orientation: underside at z = 0) ----------
module lid() {
  difference() {
    union() {
      rrect(W, D, LID_T, R);
      // alignment lip that drops inside the tray walls
      translate([0, 0, -LIP_H]) difference() {
        translate([WALL + 0.3, WALL + 0.3, 0])
          rrect(W - 2 * (WALL + 0.3), D - 2 * (WALL + 0.3), LIP_H + 0.01, R - WALL - 0.3);
        translate([WALL + 1.8, WALL + 1.8, -1])
          rrect(W - 2 * (WALL + 1.8), D - 2 * (WALL + 1.8), LIP_H + 2, R - WALL - 1.8);
      }
      for (c = [STICK_L, STICK_R]) standoffs(c, KY_HOLES, KY_STANDOFF, 5, 2.2);
      standoffs(LCD_C, LCD_HOLES, LCD_STANDOFF, 6, 2.5);
    }
    // clear the lip around the corner posts
    for (p = posts()) translate([p[0], p[1], -LIP_H - 1]) cylinder(d = POST_D + 1, h = LIP_H + 1);
    // lid screws with counterbore
    for (p = posts()) {
      translate([p[0], p[1], -LIP_H - 2]) cylinder(d = SCREW_CLEAR, h = 20);
      translate([p[0], p[1], LID_T - 1.5]) cylinder(d = HEAD_D, h = 5);
    }
    // joystick holes
    for (c = [STICK_L, STICK_R]) translate([c[0], c[1], -1]) cylinder(d = STICK_HOLE, h = LID_T + 2);
    // LCD window with 45 degree chamfer on top
    translate([LCD_C[0] + LCD_WIN_OFF[0], LCD_C[1] + LCD_WIN_OFF[1], 0])
      hull() {
        translate([0, 0, -1]) cube([LCD_WIN[0], LCD_WIN[1], 2], center = true);
        translate([0, 0, LID_T]) cube([LCD_WIN[0] + 2 * LID_T, LCD_WIN[1] + 2 * LID_T, 0.02], center = true);
      }
    // throttle pot shaft
    translate([POT_C[0], POT_C[1], -1]) cylinder(d = POT_HOLE, h = LID_T + 2);
    // engraved labels
    label("THR", [POT_C[0], POT_C[1] - 9]);
    label("RUD", [STICK_L[0], STICK_L[1] - 20]);
    label("AIL / ELE", [STICK_R[0], STICK_R[1] - 20]);
    label("ESP-NOW RC", [W / 2, 8], 5);
  }
}

// ---------- OUTPUT ----------
if (PART == "tray") tray();
if (PART == "lid") translate([0, D, LID_T]) rotate([180, 0, 0]) lid();
if (PART == "both") {
  color("dimgray") tray();
  color("orange") translate([0, 0, H]) lid();
}
if (PART == "print") {
  tray();
  translate([0, 2 * D + 10, LID_T]) rotate([180, 0, 0]) lid();
}
