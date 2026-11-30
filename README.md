# NOLA RC Plane

![3D view of the plane](3d/plane_preview.png)

A 1 m foam RC trainer plane flown with a RadioMaster transmitter (ExpressLRS). Two versions share the same airframe and 3D files:

| Version | Receiver and power system | Cost | Parts |
|---|---|---|---|
| **Budget** | Happymodel EPW6 receiver, A2212 motor, MG90S servos, 1 battery | Rp1.052.084 | [PARTS.md](PARTS.md#budget-version-rp1052084) |
| **Better** | RadioMaster ER6 receiver, SunnySky motor, Hobbywing ESC, Emax servos, 3 batteries | Rp2.728.750 | [PARTS.md](PARTS.md#better-version-rp2728750) |

| File | What it is |
|---|---|
| `3d/plane.scad` | The plane: 3D view, foam cutting templates and printed parts (OpenSCAD) |
| [`PARTS.md`](PARTS.md) | Parts lists for both versions with Shopee links and prices |
| [`BUILD_STEPS.md`](BUILD_STEPS.md) | Step-by-step checklist from ordering parts to first flight |
| [`analysis/AERO_TEST.md`](analysis/AERO_TEST.md) | Test results: balance point, motor/prop (eCalc), airflow simulation (VLM) |
| `analysis/vlm.py` | Vortex Lattice airflow simulation, run with `python analysis/vlm.py` |

## RadioMaster setup

No code to upload: the receiver drives the ESC and servos directly.

1. Check the RadioMaster has an **ExpressLRS (ELRS)** module (internal or external). A CC2500-only radio cannot talk to an ELRS receiver.
2. Update the RadioMaster and the receiver to the same ExpressLRS version (ExpressLRS Configurator), and set the same **binding phrase** on both.
3. Plug into the receiver: aileron servos (Y-cable) on CH1, elevator on CH2, ESC on CH3 (throttle), rudder on CH4. The ESC's BEC powers the receiver and the servos.
4. Better (ER6) only: solder the battery voltage wire to the ER6 **VBAT** input so the RadioMaster screen shows the plane battery voltage; set a low-voltage alarm at 3.5 V per cell (10.5 V).
5. Set **failsafe** in the ExpressLRS settings: throttle cut, servos centred. Test it by switching the transmitter off with the prop removed.
6. Props: Budget uses the 1045 prop that comes with the A2212. Better uses an **8x4.5 or 9x5** prop on the SunnySky 1400KV; check with the watt meter that full throttle stays under 20 A.

## Safety

- **Take the propeller off** for all bench tests.
- Arm the motor only with the throttle at zero; use the RadioMaster's arm switch.
- Charge LiPos only on a balance charger, in a LiPo bag, never unattended.
- Fly in an open field, light wind, teacher present, away from people, roads and buildings.

## 3D: plane

`3d/plane.scad` is a high-wing foam trainer: 1000 mm span, 220 mm chord, 800 mm fuselage, KFm2 step airfoil, 3 degree dihedral.
Built from 4 sheets of 3 mm foam (100 x 50 cm) plus printed parts. Open it in [OpenSCAD](https://openscad.org) (free) and set `PART`:

| `PART` | Use |
|---|---|
| `"assembly"` | Look at the whole plane |
| `"templates"` | Foam cutting templates. Export as SVG/PDF and print 1:1 (tiled), or copy the sizes with a ruler |
| `"print_all"` | Motor firewall, 4 control horns, 4 servo frames, receiver tray. Export STL |

Build notes:
- Wing: glue the KF top layer onto the front half of the wing bottom. Add a spar (6 mm wooden dowel) under the KF step, full span.
- Dihedral: cut the wing at the centre, sand a small bevel, and glue it back with each tip raised about 26 mm.
- Ailerons, elevator, rudder: cut the hinge line 2/3 through the foam, bend, and tape both sides.
- **Balance point (CG): 61 mm behind the wing leading edge.** Slide the battery forward or back until the plane balances there. Never fly it tail-heavy; add a little nose weight if needed.
- Motor: add about 2 degrees down-thrust and 2 degrees right-thrust with washers behind the motor.
- Printed parts use about 50 g of PLA (0.2 mm layers, 3 walls, 20% infill; firewall 40% infill, PETG if possible).
