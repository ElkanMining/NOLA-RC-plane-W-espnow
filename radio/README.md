# RadioMaster model files (EdgeTX)

Ready-made model settings for the NOLA plane, so you do not have to set everything up by hand. Copy one file to the radio over USB-C.

| File | Use when the RadioMaster has... | Receiver |
|---|---|---|
| [`NOLA_R88_4in1.yml`](NOLA_R88_4in1.yml) | a **4-in-1 / CC2500 (multiprotocol)** module, most older RadioMasters | RadioMaster R88 (FrSky X D16) |
| [`NOLA_ELRS.yml`](NOLA_ELRS.yml) | an **ExpressLRS (ELRS)** module | Happymodel EPW6 or RadioMaster ER6 |

## What is inside

| Setting | Value |
|---|---|
| Model name | NOLA |
| Channels | AETR: CH1 aileron, CH2 elevator, CH3 throttle, CH4 rudder |
| Rates / expo | Aileron and elevator 70% with 30% expo; rudder 100% with 20% expo |
| Throttle limit | CH3 max 90% |
| Arm switch | **SF up = disarmed** (CH3 forced to -100). Flip SF **down** to arm |
| Timer 1 | 10:00 countdown, runs while throttle is above idle, beeps each minute and at the end |
| Throttle warning | On (radio warns if throttle is not at zero when the model loads) |
| Radio link | R88 file: internal multiprotocol module, FrSky X, D16. ELRS file: internal CRSF (ELRS) |
| Failsafe | **Not set in the file: you set it on the radio** (step 6 below) |

Written in EdgeTX 2.9 format (`semver: 2.9.0`); newer EdgeTX versions convert it automatically when they load it. It has been checked to be valid YAML and the values were compared against real EdgeTX model files, but it has **not been tested on a real radio yet**, so do the full check below.

## How to import (USB-C)

1. Check the radio runs **EdgeTX 2.9 or newer**: `SYS` → Version. (OpenTX radios cannot use these files; set the model up by hand with [FLIGHT_GUIDE.md](../FLIGHT_GUIDE.md) section 1.)
2. Turn the radio on, plug in the USB-C cable, choose **USB Storage (SD)**. The SD card appears on the computer.
3. Open the **`MODELS`** folder. Copy the right file there and **rename it to a free model number**, for example `model50.yml` (check that name is not already used).
4. Eject the drive, unplug, restart the radio.
5. `MDL` → Model select → choose **NOLA**. If the radio asks about switch or throttle positions, put the throttle down and **SF up**.
6. **Set the failsafe** (prop off, plane battery in, receiver bound):
   - **R88:** `MDL` → Model setup → Internal RF → Failsafe → **Custom**: throttle (CH3) at **-100**, the other channels centred → **Set**.
   - **ELRS:** in ExpressLRS the receiver holds its last values or stops output when the link is lost; set the throttle output (CH3) failsafe to **"No pulses"** (or a set position at -100) in the receiver's PWM output settings (receiver Wi-Fi web page, or the ELRS Lua script under `SYS` → Tools → ExpressLRS, depending on the ELRS version), so the ESC cuts the motor.
7. **Bind** the receiver (R88: press Bind on the radio while holding the R88 bind button at power-up; ELRS: same binding phrase).

## Check before the first flight (propeller OFF)

- [ ] Right stick right → right aileron **up**, left aileron **down**. If not: `OUTPUTS` → CH1 → Invert.
- [ ] Right stick back → elevator **up**. If not: invert CH2.
- [ ] Left stick right → rudder **right**. If not: invert CH4.
- [ ] **SF up:** throttle stick does nothing. **SF down:** motor follows the throttle stick.
- [ ] Full throttle reaches only about 90% (the motor still runs strongly).
- [ ] Switch the radio **off**: the motor stops within a second (failsafe).
- [ ] Throttle up: Timer 1 starts counting down from 10:00.

If anything is wrong, fix it on the radio (`OUTPUTS`, `INPUTS`, `SPECIAL FUNCTIONS`) and back up the corrected model to the computer the same way (USB Storage → copy the file from `MODELS`).
