# DIY simulator controller (PicaSim)

Turns an Arduino Nano ESP32, a joystick and a 10k potentiometer into a USB game controller, so you can practise in PicaSim (free) before flying the real plane. No drivers needed: Windows sees it as a gamepad.

| Control | Part | Sim axis |
|---|---|---|
| Aileron (roll) | Joystick left/right | X |
| Elevator (pitch) | Joystick up/down | Y |
| Throttle | 10k pot | Z |
| Button | Joystick press | Button 1 (use for "reset" in the sim) |

Rudder is not included (one joystick). A trainer flies fine without it; for rudder, add a second joystick on A3 and send it as the `rz` axis.

## Wiring

Power everything from **3V3**, not 5V (the Nano ESP32 inputs are 3.3 V only).

| Part pin | Nano ESP32 pin |
|---|---|
| Pot middle pin | A0 |
| Pot outer pins | 3V3 and GND |
| Joystick VRx | A1 |
| Joystick VRy | A2 |
| Joystick SW | D2 |
| Joystick +5V | 3V3 |
| Joystick GND | GND |

## Upload

1. Arduino IDE → Boards Manager → install **Arduino ESP32 Boards**.
2. Open `sim_controller/sim_controller.ino`, choose board **Arduino Nano ESP32**, upload.
3. If the upload fails after the first time (the board is now a gamepad), **double-tap the reset button** to enter bootloader mode and upload again.

## Check it in Windows

1. Plug in the Nano. **Do not touch the joystick for 1 second** (it measures the stick centre).
2. Press Windows key, type `joy.cpl`, Enter → select the Nano → **Properties**.
3. Move the joystick and pot: the X/Y cross and the Z bar should follow.

## Set up PicaSim

1. Install PicaSim (free, picasim.com or Steam).
2. In PicaSim's settings, open the **controller / joystick setup** and enable the joystick.
3. Assign: **X → Aileron**, **Y → Elevator**, **Z → Throttle**. Calibrate if asked (move every axis to both ends).
4. If a control works backwards, tick **invert** for that axis in PicaSim (or set `INVERT_...` to `true` in the sketch and upload again).
5. Pick a **high-wing trainer**, calm wind, and practise the routine in [FLIGHT_GUIDE.md](../FLIGHT_GUIDE.md): take-off, ovals, figure-8s, landing into the wind. Goal: 10 clean landings in a row.

Practising on the real RadioMaster (USB Joystick mode) is even better because the sticks feel the same as on the field; use this controller when the radio is not available.

## Notes

- Axes are 8-bit (-127 to 127): plenty for a simulator.
- Sends about 100 updates per second.
- The sketch has been checked against the Espressif USB gamepad source but not yet run on a board.
