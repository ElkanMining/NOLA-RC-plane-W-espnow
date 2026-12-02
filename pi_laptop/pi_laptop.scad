// Pi 5 clamshell "laptop" case: 3D printed, Raspberry Pi 5 + 2x 18650 + 5" DSI screen.
// Screen: DFRobot DFR0550-V2 (5" 800x480 IPS, optical bonding). Power: 2x 18650 via a UPS HAT.
//
// Open in OpenSCAD (free, openscad.org). Set PART, then:
//   F5 = quick preview, F6 = render.  File > Export > STL to print.
//
// PART options:
//   "assembly"  both halves, open like a laptop, to look at
//   "base"      bottom half: Pi 5 standoffs, 18650 bay, port openings, hinge
//   "lid"       top half: screen pocket + window + hinge
//
// !!! VERIFY every dimension marked VERIFY against your real parts with calipers
//     before printing. These are starting values, not confirmed measurements.

PART = "assembly";

/* ---------- key dimensions (edit these) ---------- */

// Raspberry Pi 5 board (confirmed): 85 x 56 mm, hole pattern 58 x 49 mm, M2.5.
PI_L      = 85;
PI_W      = 56;
PI_H      = 16;      // tallest connector height above the board
PI_HOLE_DX = 58;     // hole spacing along length
PI_HOLE_DY = 49;     // hole spacing along width
PI_HOLE_INSET = 3.5; // holes sit 3.5 mm in from two edges
PI_SCREW  = 2.5;     // M2.5; standoff pilot hole for a self-tapping screw

// 5" screen DFR0550-V2.  VERIFY all four with calipers.
SCR_L     = 121;     // VERIFY outer length
SCR_W     = 78;      // VERIFY outer width
SCR_T     = 9;       // VERIFY thickness of the screen module
WIN_L     = 110;     // VERIFY visible/active length (the see-through window)
WIN_W     = 66;      // VERIFY visible/active width
WIN_OFF_X = 5.5;     // VERIFY window offset from the screen's left edge
WIN_OFF_Y = 6;       // VERIFY window offset from the screen's bottom edge

// 18650 cell: 18.5 mm dia x 65 mm (common). Two cells side by side.
CELL_D    = 18.6;
CELL_L    = 65.5;
CELL_N    = 2;

/* ---------- case shell ---------- */

WALL      = 2.5;     // outer wall thickness
FLOOR     = 2.5;     // floor / lid-face thickness
GAP       = 1.0;     // clearance around parts
STANDOFF_H = 4;      // Pi lifted this far off the floor (room for solder tails)

// Base inner cavity must hold the Pi flat plus the battery bay beside it.
BASE_IN_L = max(SCR_L, PI_L + 2*GAP);          // match the lid/screen width
BASE_IN_W = PI_W + GAP + CELL_D + 4 + 2*GAP;   // Pi depth + battery row
BASE_IN_H = STANDOFF_H + PI_H + 3;             // headroom above the Pi
BASE_OUT_L = BASE_IN_L + 2*WALL;
BASE_OUT_W = BASE_IN_W + 2*WALL;
BASE_OUT_H = BASE_IN_H + FLOOR;

// Lid holds the screen in a pocket.
LID_IN_L  = SCR_L + 2*GAP;
LID_IN_W  = SCR_W + 2*GAP;
LID_OUT_L = LID_IN_L + 2*WALL;
LID_OUT_W = LID_IN_W + 2*WALL;
LID_OUT_H = SCR_T + FLOOR + GAP;

// Hinge
HINGE_D   = 8;       // barrel outer diameter
HINGE_PIN = 3.2;     // for a 3 mm rod / M3 screw as the pivot
HINGE_KNUCKLE = 14;  // length of each hinge barrel segment

$fn = 48;

/* ---------- helper modules ---------- */

module rrect(l, w, h, r = 3) {              // rounded box
  hull() for (x = [r, l-r], y = [r, w-r])
    translate([x, y, 0]) cylinder(r = r, h = h);
}

module pi_standoffs() {
  // Pi sits in the back-left corner of the base cavity.
  for (dx = [0, PI_HOLE_DX], dy = [0, PI_HOLE_DY])
    translate([WALL + GAP + PI_HOLE_INSET + dx,
               WALL + GAP + PI_HOLE_INSET + dy, FLOOR])
      difference() {
        cylinder(d = PI_SCREW + 4, h = STANDOFF_H);
        translate([0, 0, 1])
          cylinder(d = PI_SCREW - 0.3, h = STANDOFF_H);  // pilot for self-tap
      }
}

module battery_bay() {
  // Two half-pipe cradles along the front edge of the base.
  bay_y = WALL + GAP + PI_W + GAP + CELL_D/2;
  for (i = [0 : CELL_N-1])
    translate([BASE_OUT_L/2 - CELL_L/2,
               bay_y + (i - (CELL_N-1)/2) * (CELL_D + 3),
               FLOOR])
      rotate([0, 90, 0])
        difference() {
          cylinder(d = CELL_D + 2*WALL, h = CELL_L);
          translate([0, 0, -0.5]) cylinder(d = CELL_D + GAP, h = CELL_L + 1);
          // open the top so the cell drops in
          translate([-(CELL_D), 0, 0]) cube([2*CELL_D, CELL_D*2, CELL_L+1]);
        }
}

module port_slot(wall_len) {
  // Generic access opening; widen/move per your Pi orientation. VERIFY positions.
  translate([wall_len*0.2, 0, FLOOR + STANDOFF_H])
    cube([wall_len*0.6, WALL*3, PI_H - 2]);
}

module hinge_knuckles(span_l, n, segs) {
  // n barrels centred along the back edge; 'segs' = which indices are solid here.
  seg_l = span_l / n;
  for (i = segs)
    translate([i*seg_l + 1, 0, HINGE_D/2])
      rotate([0, 90, 0])
        difference() {
          cylinder(d = HINGE_D, h = seg_l - 2);
          translate([0, 0, -0.5]) cylinder(d = HINGE_PIN, h = seg_l + 1);
        }
}

/* ---------- base ---------- */

module base() {
  difference() {
    union() {
      difference() {
        rrect(BASE_OUT_L, BASE_OUT_W, BASE_OUT_H);        // outer shell
        translate([WALL, WALL, FLOOR])
          rrect(BASE_IN_L, BASE_IN_W, BASE_OUT_H);        // hollow
      }
      pi_standoffs();
      battery_bay();
      // hinge barrels on the back wall: base takes the odd segments
      translate([(BASE_OUT_L - min(BASE_OUT_L, LID_OUT_L))/2, BASE_OUT_W, 0])
        hinge_knuckles(min(BASE_OUT_L, LID_OUT_L), 5, [1, 3]);
    }
    // port opening on the right wall
    translate([BASE_OUT_L - WALL*1.5, WALL + GAP + PI_W*0.2, 0])
      port_slot(PI_W);
  }
}

/* ---------- lid ---------- */

module lid() {
  difference() {
    union() {
      difference() {
        rrect(LID_OUT_L, LID_OUT_W, LID_OUT_H);
        // screen pocket
        translate([WALL, WALL, FLOOR])
          rrect(LID_IN_L, LID_IN_W, LID_OUT_H);
      }
      // hinge barrels: lid takes the even segments so they interleave with the base
      translate([(LID_OUT_L - min(BASE_OUT_L, LID_OUT_L))/2, 0, 0])
        hinge_knuckles(min(BASE_OUT_L, LID_OUT_L), 5, [0, 2, 4]);
    }
    // window through the lid face so the screen shows
    translate([WALL + GAP + WIN_OFF_X, WALL + GAP + WIN_OFF_Y, -1])
      cube([WIN_L, WIN_W, FLOOR + 2]);
  }
}

/* ---------- selector ---------- */

if (PART == "base") base();
else if (PART == "lid") lid();
else {                                   // assembly: lid hinged open ~110 deg
  base();
  translate([0, BASE_OUT_W, 0])
    rotate([110, 0, 0])
      translate([0, 0, -LID_OUT_H])
        lid();
}
