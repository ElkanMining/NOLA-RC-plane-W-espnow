# ESP-NOW RC Plane

A 1 m foam RC trainer plane, in two versions that share the same airframe and 3D files:

| Version | Radio | Cost | Parts |
|---|---|---|---|
| **Budget** | RadioMaster transmitter (ExpressLRS) + Happymodel EPW6 receiver, A2212 motor, MG90S servos, 1 battery | Rp1.052.084 | [PARTS.md](PARTS.md#budget-version-rp1052084) |
| **Better** | RadioMaster transmitter (ExpressLRS) + ER6 receiver, premium motor, ESC, servos, 3 batteries | Rp2.728.750 | [PARTS.md](PARTS.md#better-version-rp2728750) |

Both versions fly with the RadioMaster transmitter: see [RadioMaster setup](#radiomaster-setup). The ESP32 code, controller wiring, LCD and controller case below are an **optional DIY radio** (ESP-NOW) that is not needed for either version.

| Folder | What it is |
|---|---|
| `rc_tx/` | Controller code: Arduino Nano ESP32 + 2 joysticks + throttle knob + 16x2 I2C LCD |
| `rc_rx/` | Plane code: ESP32-S3-WROOM, drives the ESC and servos, sends battery voltage back |
| `3d/controller_case.scad` | 3D printable controller case (OpenSCAD) |
| `3d/plane.scad` | The plane: 3D view, foam cutting templates, and printed parts (OpenSCAD) |
| [`PARTS.md`](PARTS.md) | Full parts list with Shopee links and prices |
| [`BUILD_STEPS.md`](BUILD_STEPS.md) | Step-by-step checklist from ordering parts to first flight |

## Arduino IDE setup

1. Boards Manager: install **Arduino ESP32 Boards** (for the Nano ESP32) and **esp32 by Espressif Systems** (for the ESP32-S3).
2. Library Manager: install **ESP32Servo** and **LiquidCrystal I2C** (by Frank de Brabander).
3. Upload `rc_tx` with board **Arduino Nano ESP32**.
4. Upload `rc_rx` with board **ESP32S3 Dev Module**.

`LINK_ID`, `WIFI_CH` and `USE_LR` must be the same in both sketches.

## Controller wiring (Nano ESP32)

| Part | Pin |
|---|---|
| Throttle 10k potentiometer (middle pin) | A0 (outer pins to 3V3 and GND) |
| Right joystick X (aileron) | A1 |
| Right joystick Y (elevator) | A2 |
| Left joystick X (rudder) | A3 |
| Arm switch | D2 to GND |
| LCD I2C board SDA / SCL | A4 / A5 |
| Joysticks + LCD power | **3V3** and GND (not 5V) |
| Power | 18650 -> TP4056 -> power switch -> MT3608 boost (set to 7 V) -> VIN / GND |

- Set the MT3608 to 7 V with a multimeter **before** connecting it to the Nano.
- Power the LCD from 3V3, not 5V. At 5V its I2C board pulls the data lines to 5V, which can damage the Nano ESP32. If the text is faint, turn the blue contrast screw on the back.
- If the LCD stays blank, change `LCD_ADDR` from `0x27` to `0x3F` in `rc_tx.ino`.

## Plane wiring (ESP32-S3)

| Part | Pin |
|---|---|
| ESC signal | GPIO 4 |
| Aileron servos (Y-cable) | GPIO 5 |
| Elevator servo | GPIO 6 |
| Rudder servo | GPIO 7 |
| Battery sense: 3S+ -> 47k -> GPIO 1 -> 10k -> GND | GPIO 1 |
| ESC BEC 5V / GND | 5V and GND of board + servo power |

All grounds must be connected together. Do not power the ESP32-S3 from USB while the ESC is plugged in.

## LCD screen

```
ARMED   LQ  98%
T 45%  11.42V
```

- Line 1: **SAFE / ARMED**, link quality, or `NO LINK`
- Line 2: throttle % and plane battery voltage, or a warning: `LOWER THROTTLE`, `PLANE FAILSAFE`, flashing `LOW BATTERY!` under 3.5 V per cell

## Safety

- **Take the propeller off** for all bench tests.
- Failsafe: if the plane gets no signal for 0.5 s, the motor stops and servos center. Test it by switching the controller off with the prop removed.
- The motor only arms when the arm switch is on **and** the throttle is at zero.
- Do not touch the sticks while switching the controller on (it measures stick centers at startup).
- Charge LiPos only on a balance charger, in a LiPo bag, never unattended.

## 3D: controller case

Open `3d/controller_case.scad` in [OpenSCAD](https://openscad.org) (free). Change `PART` to `"print"`, press F6, then File > Export > STL.
Case is 180 x 100 x 35 mm. Measure your joystick and LCD mounting holes and update `KY_HOLES` and `LCD_HOLES` before printing.
Needs 4x M3x10 screws for the lid, 8x M2 screws for the joysticks and 4x M3 screws for the LCD.

## 3D: plane

`3d/plane.scad` is a high-wing foam trainer: 1000 mm span, 220 mm chord, 800 mm fuselage, KFm2 step airfoil, 3 degree dihedral.
Built from 4 sheets of 3 mm foam (100 x 50 cm) plus printed parts.

| `PART` | Use |
|---|---|
| `"assembly"` | Look at the whole plane |
| `"templates"` | Foam cutting templates. Export as SVG/PDF and print 1:1 (tiled), or copy the sizes with a ruler |
| `"print_all"` | Motor firewall, 4 control horns, 4 servo frames, ESP32 tray. Export STL |

Build notes:
- Wing: glue the KF top layer onto the front half of the wing bottom. Add a spar (6 mm wooden dowel or 2 balsa sticks) under the KF step, full span.
- Dihedral: cut the wing at the centre, sand a small bevel, and glue it back with each tip raised about 26 mm.
- Ailerons, elevator, rudder: cut the hinge line 2/3 through the foam, bend, and tape both sides.
- **Balance point (CG): 62 mm behind the wing leading edge.** Slide the battery (3S 1500 mAh) forward or back until the plane balances there. The 1500 mAh is lighter, so it will usually sit right behind the firewall. Never fly it tail-heavy; add a little nose weight if needed.
- Flight time with 3S 1500 mAh: about 8 minutes. Land when the LCD shows `LOW BATTERY!`.
- Motor: add about 2 degrees down-thrust and 2 degrees right-thrust with washers behind the motor.

## RadioMaster setup

Both versions use the RadioMaster transmitter. No code to upload. Receiver: Happymodel EPW6 (Budget) or RadioMaster ER6 (Better).

1. Check the RadioMaster has an **ExpressLRS (ELRS)** module (internal or external). A CC2500-only radio cannot talk to an ELRS receiver.
2. Update the RadioMaster and the receiver to the same ExpressLRS version (ExpressLRS Configurator), and set the same **binding phrase** on both.
3. Plug into the receiver: ESC on CH3 (throttle), aileron servos (Y-cable) on CH1, elevator on CH2, rudder on CH4. The ESC's BEC powers the receiver and the servos.
4. Better (ER6) only: solder the battery voltage wire to the ER6 **VBAT** input so the RadioMaster screen shows the plane battery voltage; set a low-voltage alarm at 3.5 V per cell (10.5 V).
5. Set **failsafe** in the ExpressLRS settings: throttle cut, servos centred. Test it by switching the transmitter off with the prop removed.
6. Better only: use an **8x4.5 or 9x5** prop on the SunnySky 1400KV motor (Budget: the 1045 prop that comes with the A2212) and check with the watt meter that full throttle stays under 20 A.
