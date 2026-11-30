# Aerodynamic and power tests

Three tests on the plane in `3d/plane.scad`, run on 30 Nov 2026. **Result: the plane is stable at the planned balance point (61 mm), and both power systems have enough thrust.** These are calculations, not flight tests; confirm with a careful first flight.

| Test | Tool | Main result |
|---|---|---|
| 1. Balance point (CG) and wing loading | [rcplanes.online CG calculator](https://rcplanes.online/cg_calc.htm) | CG **61 mm** behind wing leading edge, stall ~25 km/h |
| 2. Motor, prop and battery | [eCalc propCalc](https://www.ecalc.ch/motorcalc.php) (demo) | Budget 15.9 A / 960 g thrust; Better 27.9 A / 1352 g thrust |
| 3. Airflow (lift, stability, drag) | Vortex Lattice Method, [`vlm.py`](vlm.py) | Neutral point **95 mm**, static margin **15%** = stable |

## 1. Balance point and wing loading (rcplanes.online)

Inputs: wing 220 mm chord, 500 mm half span, no sweep; stabilizer 100 mm chord, 190 mm half span; 570 mm between leading edges; standard tail efficiency; 10% static margin; 22 dm2, 650 g.

| Result | Value |
|---|---|
| Mean aerodynamic chord | 220 mm |
| Neutral point | 83.0 mm behind wing LE |
| **CG (balance point)** | **61.0 mm behind wing LE** |
| Wing area / stabilizer area | 22.0 dm2 / 3.8 dm2 |
| Aspect ratio | 4.55 |
| Tail volume ratio | 0.42 (normal for a trainer: 0.35-0.5) |
| Wing loading | 30 g/dm2 (light, slow trainer) |
| Cubic wing loading | 6.3 (under 7 = easy to fly) |
| Stall speed (CLmax 1.0) | 24.5 km/h |

## 2. Motor, prop and battery (eCalc propCalc)

The free demo only allows motors from its list. Budget used our A2212 1000KV data (Kv 1000, Io 0.5 A at 10 V, Ri 0.09 ohm, 150 W). Better used the closest listed motor, the **SunnySky X2212-1250 V3**, as a stand-in for the X2212-1400 II. Both: APC SlowFly 10x4.7, 3S, 50 m elevation, 30 C.

| Result | Budget (A2212, 1500 mAh, 30A ESC, 650 g) | Better (SunnySky, 2200 mAh, 40A ESC, 700 g) |
|---|---|---|
| Current at full throttle | 15.9 A (30A ESC: OK) | 27.9 A (40A ESC: OK) |
| Electric power at full throttle | 167 W | 283 W |
| Static thrust | 960 g | 1352 g |
| Thrust-to-weight | 1.48 : 1 | 1.93 : 1 |
| Battery load | 10.6 C | 12.7 C |
| Flight time (mixed flying) | 10.0 min | 10.2 min |
| Est. motor temperature | 52 C | 64 C |
| Est. level speed | 72 km/h | 85 km/h |
| Est. climb rate | 7.3 m/s | 10.3 m/s |

Notes:
- **Budget now uses the CNHL 2200mAh battery** (same as Better). The eCalc run above was done with a 1500mAh battery at 650 g. With the 2200mAh the plane weighs about 700 g: current and thrust stay the same, thrust-to-weight becomes about 1.37 : 1 (still plenty), and mixed flight time rises to about 14 min. Stall speed becomes about 26 km/h (the 700 g row in test 3).
- Budget: eCalc warns the A2212 is slightly over its 150 W short-burst limit at full throttle (167 W). Use full throttle only for take-off and climb, or a 9x6 prop for less current.
- Better: 28 A is with the 1250 KV stand-in and a 10x4.7 prop. On the real 1400 KV motor use an **8x4.5 to 9x4.7** prop and check with the watt meter.
- A thrust-to-weight above 1 : 1 means the plane can climb steeply; 0.6 : 1 is the minimum for a trainer, so both have plenty.

## 3. Airflow test: Vortex Lattice Method (vlm.py)

The wing (with 3 degree dihedral) and the tail are split into 224 small panels, each carrying a horseshoe vortex; the program solves for the airflow so that no air passes through the surfaces, then adds up lift and moments. Run it yourself with `python analysis/vlm.py` (no extra libraries).

| Result | Value | Meaning |
|---|---|---|
| Lift slope | 4.21 per radian (0.074 per degree) | Close to theory for an aspect ratio 4.55 wing (about 4.1) |
| Tail share of lift | 7.9 % | The tail mostly stabilizes, it carries little lift |
| **Neutral point** | **94.8 mm behind wing LE** | The CG must be in front of this |
| **Static margin at CG 61 mm** | **15.4 % of chord** | 5-15 % is the normal stable range: **stable** |
| Span efficiency (VLM) | 1.0 (0.85 used for estimates) | Real fuselage and tips lower it |

| Angle of attack | Lift coefficient CL | Wing CL | Tail CL | Induced drag CDi |
|---|---|---|---|---|
| 0 deg | 0.000 | 0.000 | 0.000 | 0.0000 |
| 2 deg | 0.147 | 0.135 | 0.012 | 0.0015 |
| 4 deg | 0.294 | 0.271 | 0.023 | 0.0060 |
| 6 deg | 0.440 | 0.405 | 0.035 | 0.0135 |
| 8 deg | 0.586 | 0.540 | 0.046 | 0.0237 |

| Weight | Stall speed | Best glide speed | Max L/D (estimate) |
|---|---|---|---|
| Budget 650 g | 25.4 km/h | 29.6 km/h | ~8.2 |
| Better 700 g | 26.4 km/h | 30.7 km/h | ~8.2 |

Limits of this test: VLM assumes thin surfaces and attached airflow, so it does not predict the stall itself (CLmax 1.0 is an estimate for a flat KF wing). Profile and fuselage drag are estimated (CD0 = 0.045), not simulated. The two balance-point methods differ (neutral point 83 mm vs 95 mm) because the calculator uses a simple tail efficiency factor; **both say the 61 mm CG is stable**, and 61 mm is the safer of the two choices.

## What this means for the build

- Balance the plane at **61 mm** behind the wing leading edge. Do not go further back than about 75 mm.
- Both power systems are strong enough; the Budget motor should not be held at full throttle for long.
- Expect about 10 minutes per battery with mixed flying; land earlier on the first flights.
