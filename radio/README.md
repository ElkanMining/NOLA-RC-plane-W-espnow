# T-Pro radio setup

## What is on our T-Pro now (OpenTX 2.3.14)

The school's T-Pro runs OpenTX, so the models were made in **OpenTX Companion 2.3.15** and written straight to the radio's memory (bootloader mode: hold both horizontal trims inward while switching on, plug in USB, copy `EEPROM.BIN`). Backups of the radio memory before every change are kept on the build PC. **Choose "No" if the radio ever asks to format the EEPROM**, then restore a backup in bootloader mode.

**NOLA** (the real plane, R88 receiver: MULTI → FrSky → D16, failsafe throttle -100)

| Control | Does |
|---|---|
| Sticks | Mode 2, AETR: CH1 aileron, CH2 elevator, CH3 throttle, CH4 rudder |
| **SA** (arm) | Up = motor locked (throttle forced to -100). Down = armed. Always put the throttle down before flipping SA down |
| Rates | Aileron and elevator 70% with 30% expo; rudder 100% with 20% expo |
| Throttle | Normal range up to 90% |
| **SW1 BST** (hold) | Boost: full 100% throttle while held |
| **SW2 RTE** (on/off) | High rates: aileron and elevator 100% |
| **SW3 TMR** (hold) | Reset Timer 1 |
| **SW4 TRM** (hold) | Instant trim: hold 1 s in straight, level flight |
| **SW5 TRN** (hold) | Trainer: hands the sticks to a second radio on the trainer jack |
| **SW6 CUT** (on/off) | Motor cut |
| Timer 1 "Fli" | 10:00 countdown while throttle is up, beeps each minute. Land when it ends |
| Signal alarm | RSSI low 45 / critical 42 (radio beeps "signal low"): fly closer |

> **Tried and rejected by the radio (2 Dec 2026):** knob-controlled rates (S1) and throttle limit (S2) using global variables, safe arm with logical switches, a battery timer and custom telemetry screens. Companion 2.3.15 built the file, but the T-Pro's OpenTX 2.3.14 (Jumper build) reported **"EEPROM bad / format"** and wiped its memory. The working memory was restored from a backup. If you try these again, add them one at a time and check the radio after each.

**PICASIM** (for the simulator over USB): AETR, elevator and throttle inverted to suit PicaSim, internal RF off, no arm switch. See [picasim/](../picasim/README.md).

## EdgeTX model file (only after updating the radio to EdgeTX)

Ready-made model settings for the NOLA plane on the school's **Jumper T-Pro** with the **R88** receiver, so you do not have to set everything up by hand. Copy the file to the radio over USB-C.

| File | Radio | Receiver |
|---|---|---|
| [`NOLA_TPro_R88.yml`](NOLA_TPro_R88.yml) | Jumper T-Pro (internal JP4IN1 multiprotocol module) | RadioMaster R88 (FrSky X, D16) |

## What is inside

| Setting | Value |
|---|---|
| Model name | NOLA |
| Channels | AETR: CH1 aileron, CH2 elevator, CH3 throttle, CH4 rudder |
| Rates / expo | Aileron and elevator 70% with 30% expo; rudder 100% with 20% expo |
| Throttle limit | CH3 max 90% |
| Arm switch | **SA up = disarmed** (CH3 forced to -100). Flip SA **down** to arm |
| Timer 1 | 10:00 countdown, runs while throttle is above idle, beeps each minute and at the end |
| Throttle warning | On (radio warns if throttle is not at zero when the model loads) |
| Radio link | Internal multiprotocol module, FrSky X, D16, 8 channels |
| Failsafe | **Not set in the file: you set it on the radio** (step 6 below) |

Written in EdgeTX 2.9 format (`semver: 2.9.0`); EdgeTX 2.10 and 2.11 convert it automatically when they load it (2.11 is the last EdgeTX version for the T-Pro). It has been checked to be valid YAML and the values were compared against real EdgeTX model files, but it has **not been tested on a real radio yet**, so do the full check below.

## How to import (USB-C)

1. Check the firmware: `SYS` → Version. It must be **EdgeTX 2.9 or newer**. Our T-Pro runs **OpenTX 2.3.14**, which cannot use this file: either set the model up by hand with [FLIGHT_GUIDE.md](../FLIGHT_GUIDE.md) section 1, or update the radio to EdgeTX first (back up the radio before updating). EdgeTX keeps models on a **microSD card** (FAT32); our T-Pro has none in it, so add one.
2. Turn the radio on, plug in the USB-C cable, choose **USB Storage (SD)**. The SD card appears on the computer.
3. Open the **`MODELS`** folder. Copy the file there and **rename it to a free model number**, for example `model50.yml` (check that name is not already used).
4. Eject the drive, unplug, restart the radio.
5. `MDL` → Model select → choose **NOLA**. If the radio asks about switch or throttle positions, put the throttle down and **SA up**.
6. **Bind** the R88: hold the R88 bind button while powering the plane, press Bind on the radio (`MDL` → Model setup → Internal RF), wait for a solid LED, re-power the plane.
7. **Frequency tune** (once): same page → Freq tune. Raise the value in steps of 10 until the R88 loses the link, write it down; do the same going negative; set it halfway between the two.
8. **Set the failsafe** (prop off, plane battery in, receiver bound): Internal RF → Failsafe → **Custom**: throttle (CH3) at **-100**, the other channels centred → **Set**.

## Check before the first flight (propeller OFF)

- [ ] Right stick right → right aileron **up**, left aileron **down**. If not: `OUTPUTS` → CH1 → Invert.
- [ ] Right stick back → elevator **up**. If not: invert CH2.
- [ ] Left stick right → rudder **right**. If not: invert CH4.
- [ ] **SA up:** throttle stick does nothing. **SA down:** motor follows the throttle stick.
- [ ] Full throttle reaches only about 90% (the motor still runs strongly).
- [ ] Switch the radio **off**: the motor stops within a second (failsafe).
- [ ] Throttle up: Timer 1 starts counting down from 10:00.
- [ ] Range check: walk 30 m away with the plane on the ground; all controls still work.

If anything is wrong, fix it on the radio (`OUTPUTS`, `INPUTS`, `SPECIAL FUNCTIONS`) and back up the corrected model to the computer the same way (USB Storage → copy the file from `MODELS`).
