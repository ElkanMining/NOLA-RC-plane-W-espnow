# NOLA RC Plane

![3D view of the plane](3d/plane_preview.png)

A 1 m foam RC trainer plane flown with the school's **Jumper T-Pro** transmitter and a **RadioMaster R88** receiver. Two versions share the same airframe, radio and 3D files:

| Version | Power system | Cost | Parts |
|---|---|---|---|
| **Budget** | A2212 motor, MG90S servos, 1x CNHL 2200mAh battery | about Rp985.000 | [PARTS.md](PARTS.md#budget-version-about-rp985000) |
| **Better** | SunnySky motor, Hobbywing ESC, Emax servos, 3 batteries, smart charger | about Rp2.430.000 | [PARTS.md](PARTS.md#better-version-about-rp2430000) |

| File | What it is |
|---|---|
| [`PROJECT_PLAN.md`](PROJECT_PLAN.md) | **Start here:** goal, roles, timeline, week-1 checklist, budget, risks, safety plan, decisions |
| [`TEST_LOG.md`](TEST_LOG.md) | Logbook to fill in: predicted vs measured, weights, bench tests, flights, simulator practice |
| `3d/plane.scad` | The plane: 3D view, foam cutting templates and printed parts (OpenSCAD) |
| [`PARTS.md`](PARTS.md) | Parts lists for both versions with Shopee links and prices |
| [`BUILD_STEPS.md`](BUILD_STEPS.md) | Step-by-step checklist from ordering parts to first flight |
| [`picasim/`](picasim/README.md) | Our plane for the PicaSim simulator (same size, weight, balance and motor), install with one command |
| [`sim_controller/`](sim_controller/README.md) | DIY USB controller for PicaSim practice: Nano ESP32 + joystick + 10k pot |
| [`radio/`](radio/README.md) | T-Pro (EdgeTX) model file to import over USB-C, for the R88 receiver |
| [`FLIGHT_GUIDE.md`](FLIGHT_GUIDE.md) | How to fly: controls, radio setup, pre-flight checks, take-off, turns, landing, emergencies |
| [`analysis/AERO_TEST.md`](analysis/AERO_TEST.md) | Test results: balance point, motor/prop (eCalc), airflow simulation (VLM) |
| `analysis/vlm.py` | Vortex Lattice airflow simulation, run with `python analysis/vlm.py` |

## Radio setup (Jumper T-Pro + R88)

No code to upload: the receiver drives the ESC and servos directly. The T-Pro has a built-in JP4IN1 multiprotocol module (FrSky D8/D16 and other older protocols, no ELRS), so the receiver is the **R88** for both versions. Full menu steps: [FLIGHT_GUIDE.md](FLIGHT_GUIDE.md#1-set-up-the-jumper-t-pro-once).

1. Check the firmware: `SYS` → Version. **EdgeTX** can import the ready-made model in [`radio/`](radio/README.md). **OpenTX** (ours runs OpenTX 2.3.14) cannot; set the model up by hand or update to EdgeTX (2.11 is the last EdgeTX version for the T-Pro).
2. Bind: Internal RF → **MULTI**, protocol **FrSky X**, sub-type **D16**. Hold the R88 bind button while powering it, then press Bind on the radio. Then fine-tune the frequency (**Freq tune**) as described in the flight guide.
3. Plug into the receiver: aileron servos (Y-cable) on CH1, elevator on CH2, ESC on CH3 (throttle), rudder on CH4 (default AETR order). The ESC's BEC powers the receiver and the servos.
4. Arm switch: **SA** (SA up = motor locked). Battery: the R88 has no voltage telemetry, so use the timer and land after 10 minutes.
5. Set **failsafe** on the radio (Internal RF → Failsafe → Custom: throttle -100, other channels centred). Test it by switching the transmitter off with the prop removed.
6. Props: Budget uses the 1045 prop that comes with the A2212. Better uses an **8x4.5 or 9x5** prop on the SunnySky 1400KV; check with the watt meter that full throttle stays under 20 A.

## Safety

- **Take the propeller off** for all bench tests.
- Arm the motor only with the throttle at zero; use the T-Pro's arm switch (SA).
- Charge LiPos only on a balance charger, in a LiPo bag, never unattended.
- Fly in an open field, light wind, teacher present, away from people, roads and buildings.

## 3D: plane

`3d/plane.scad` is a high-wing foam trainer: 1000 mm span, 220 mm chord, 800 mm fuselage, KFm2 step airfoil, 3 degree dihedral.
Built from 4 sheets of 3 mm foam (100 x 50 cm) plus printed parts. Open it in [OpenSCAD](https://openscad.org) (free) and set `PART`:

| `PART` | Use |
|---|---|
| `"assembly"` | Look at the whole plane |
| `"templates"` | Foam cutting templates. Ready to print: [3d/templates/NOLA_foam_templates.pdf](3d/templates/NOLA_foam_templates.pdf) (measurement overviews + 1:1 A4 tiles) |
| `"print_all"` | Motor firewall, 4 control horns, 4 servo frames, receiver tray. Ready-made STL files and print settings: [3d/stl/](3d/stl/README.md) |

Build notes:
- Wing: glue the KF top layer onto the front half of the wing bottom. Add a spar (6 mm wooden dowel) under the KF step, full span.
- Dihedral: cut the wing at the centre, sand a small bevel, and glue it back with each tip raised about 26 mm.
- Ailerons run from 130 mm out to the wing tips (370 x 55 mm each): the piece cut out of each wing notch is the aileron (trim 1 mm off its inner end).
- Ailerons, elevator, rudder: tape hinges. Leave a 1 mm gap, tape along the top, fold the flap fully down and tape the bottom too.
- Rudder: the rudder (back 40 mm of the fin) sits on top of the elevator. Cut a **notch about 45 mm wide and 15 mm deep** in the middle of the elevator's back edge, under the rudder, so the elevator can move up without hitting it. Leave a 2 mm gap under the rudder.
- **Balance point (CG): 61 mm behind the wing leading edge.** Slide the battery (CNHL 2200mAh, about 180 g) forward or back until the plane balances there. Never fly it tail-heavy; add a little nose weight if needed.
- Motor: add about 2 degrees down-thrust and 2 degrees right-thrust with washers behind the motor.
- Printed parts use about 50 g of PLA (0.2 mm layers, 3 walls, 20% infill; firewall 40% infill, PETG if possible).
