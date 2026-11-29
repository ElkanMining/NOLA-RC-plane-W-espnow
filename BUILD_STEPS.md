# Build steps

Do these in order. Tick each box as you go. Wiring details are in [README.md](README.md), parts in [PARTS.md](PARTS.md).

**Both versions use the RadioMaster transmitter.** Skip steps 2 and 3 (they are only for the optional DIY ESP-NOW radio) and the ESP32 wiring in step 4; follow [RadioMaster setup](README.md#radiomaster-setup) instead.

## 1. Prepare

- [ ] Get the budget approved and order the parts in [PARTS.md](PARTS.md)
- [ ] Install Arduino IDE 2, then in Boards Manager: **Arduino ESP32 Boards** and **esp32 by Espressif Systems**
- [ ] Library Manager: **ESP32Servo** and **LiquidCrystal I2C** (Frank de Brabander)
- [ ] Install OpenSCAD (openscad.org)

## 2. Test the radio on the desk (no plane yet)

- [ ] Upload `rc_rx/rc_rx.ino` to the ESP32-S3 (board: ESP32S3 Dev Module)
- [ ] Upload `rc_tx/rc_tx.ino` to the Nano ESP32 (board: Arduino Nano ESP32)
- [ ] Open Serial Monitor (115200) on the ESP32-S3: it should print `seq=...` lines
- [ ] Wire the LCD (SDA A4, SCL A5, **VCC to 3V3**). If blank: change `LCD_ADDR` to `0x3F`
- [ ] Wire joysticks and throttle pot (A0-A3, power from 3V3) and check the numbers change in Serial Monitor
- [ ] Switch the controller off: the receiver should print `NO SIGNAL - failsafe` within 0.5 s

## 3. Build the controller

- [ ] Measure joystick and LCD mounting holes, update `KY_HOLES` and `LCD_HOLES` in `3d/controller_case.scad`
- [ ] Print the tray and lid (`PART = "tray"` / `"lid"`)
- [ ] Set the MT3608 to **7 V** with a multimeter **before** connecting it
- [ ] Wire 18650 -> TP4056 -> power switch -> MT3608 -> Nano VIN
- [ ] Mount everything, close the lid with 4x M3 screws

## 4. Build the plane

- [ ] Export the foam templates (`3d/plane.scad`, `PART = "templates"`), print 1:1 on tiled A4
- [ ] Cut all foam parts; glue the wing KF top layer on, add the dowel spar
- [ ] Cut the wing at the centre and rejoin with each tip raised about 26 mm (dihedral)
- [ ] Build the fuselage box with the formers; glue in the printed firewall
- [ ] Print and fit control horns, servo frames, ESP32 tray (`PART = "print_all"`)
- [ ] Install servos, pushrods, motor (with ~2 deg down- and right-thrust)
- [ ] Wire ESC (GPIO 4), servos (GPIO 5, 6, 7), battery sensor (47k/10k to GPIO 1)

## 5. Bench test (propeller OFF)

- [ ] Check every control surface moves the right way; fix with `REV_AIL` / `REV_ELE` / `REV_RUD`
- [ ] Arm with throttle at zero; motor spins with throttle
- [ ] Turn the controller off: motor must stop and servos centre
- [ ] LCD shows the plane battery voltage; adjust `BATT_SCALE` against a multimeter

## 6. Before the first flight

- [ ] Balance point: **62 mm behind the wing leading edge** (move the battery, add nose weight if needed)
- [ ] Range test: walk 50 m away, check LQ on the LCD stays high
- [ ] Charge the LiPo on the B3 charger inside the LiPo bag
- [ ] Fly in an open field, light wind, teacher present; land at `LOW BATTERY!`
