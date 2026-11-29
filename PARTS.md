# Parts list

Two versions of the same plane. Prices from Shopee Indonesia on 29 Nov 2026, before shipping. Prices change; check before buying.

| Version | Radio | Cost |
|---|---|---|
| **Budget** | Our own ESP32 controller over ESP-NOW (code in `rc_tx/` and `rc_rx/`) | **Rp872.670** |
| **Better** | RadioMaster transmitter (already owned) + ExpressLRS receiver, premium power system | **Rp2.728.750** |

---

## Budget version: Rp872.670

| Part | Used for | Qty | Price (Rp) |
|---|---|---|---|
| [CNHL Black 1500mAh 3S LiPo, XT60](https://shopee.co.id/CNHL-Black-Series-V2-1500mAh-11.1V-3S-100C-130C-Lipo-Battery-XT60-for-Drones-i.1860801032.55466218042) | Plane battery (~8 min flight) | 1 | 243.000 |
| [A2212 1000KV motor + 30A ESC + 1045 props](https://shopee.co.id/A2212-1000KV-Brushless-Motor-with-30A-ESC-and-1045-Propeller-(1-pair)-i.5623654.55991992) | Plane motor and speed control | 1 | 224.089 |
| [Polyfoam 3 mm, 100x50 cm](https://shopee.co.id/Polyfoam-Import-PxL-100x50cm-Tebal-1-5mm-10mm-Depron-Foam-Foamboard-Maket-PS-Foam-Sheet-Lembaran-Papan-i.1622994326.49751578379) | Wing, fuselage, tail | 4 | 88.000 |
| [MG90S metal-gear servo](https://shopee.co.id/servo-mini-mg-90-mg90s-mg-90s-motor-mg90-i.533505386.43902750211) | Ailerons, elevator, rudder | 4 | 82.800 |
| [iMax B3 20W balance charger](https://shopee.co.id/Charger-Baterai-Lipo-Compact-Original-Imax-B3-20W-10W-Pro-Lipo-Battery-Balance-Charger-Adaptor-i.315470229.3476129870) | Charging the 3S LiPo | 1 | 77.000 |
| [LiPo safe bag 185x75x60 mm](https://shopee.co.id/Lipo-Safe-Bag-Tas-Baterai-Lipo-Drone-RC-Anti-Api-Fireproof-i.6668881.2118827658) | Fire-safe charging and storage | 1 | 64.500 |
| [Resistor kit 600 pcs, 30 values](https://shopee.co.id/Paket-600PCS-Resistor-1-4W-1-Metal-Film-%E2%80%93-30-Nilai-Resistor-per-20PCS-untuk-Proyek-Elektronik-i.1078675148.18094203642) | Battery voltage sensor (47k + 10k) | 1 | 26.500 |
| [XT60 connector pair](https://shopee.co.id/1-Pasang-Konektor-xt60-batere-lipo-male-female-i.178615340.21954537564) | Battery to ESC (seller minimum 5) | 5 | 19.575 |
| [MT3608 boost module](https://shopee.co.id/MT3608-Step-Up-DC-DC-2A-Stepup-DC-to-DC-Module-Power-Booster-MT3608-Type-C-Step-Up-Adjustable-DC-to-DC-Module-MT-3608-1-PCS-New-i.1091975405.43401231601) | Controller power 3.7 V to 7 V (seller minimum 3) | 3 | 16.758 |
| [Servo Y-cable 15 cm](https://shopee.co.id/Servo-extension-Y-kabel-cable-150mm-(15cm)-i.178615340.23135137673) | Joins the 2 aileron servos (seller minimum 2) | 2 | 14.000 |
| [KY-023 joystick](https://shopee.co.id/ky-023-dual-axis-dua-axis-XY-JOYSTICK-for-arduino-i.533505386.56269063299) | Second controller stick | 1 | 7.500 |
| [TP4056 Type-C charger module](https://shopee.co.id/TP4056-Type-C-Protection-Module-Charger-for-18650-Lithium-Battery-5V-1A-i.183665326.40006520240) | Charges the controller 18650 | 1 | 4.950 |
| [WH148 10k potentiometer](https://shopee.co.id/ITBisa-Potensio-B10K-WH148-Mono-Potentiometer-Variabel-Resistor-10K-Ohm-Linear-Single-Gang-3-Kaki-3-Pin-Shaft-15mm-Knob-Mur-Ring-Volume-Audio-Dimmer-Kontrol-Motor-Input-Analog-Potensiometer-Putar-Panel-Arduino-ESP32-Raspberry-Pi-Breadboard-DIY-i.80492423.52914490107) | Throttle knob (seller may require 6) | 2 | 3.998 |

**Cheaper and longer flights:** the [CNHL Black 2200mAh 3S 40C](https://shopee.co.id/CNHL-Black-Series-2200mAh-3S-11.1V-40C-Lipo-Battery-with-XT60-Dean-Plug-i.1860801032.56266565269) costs Rp215.600, less than the 1500mAh above, and flies about 12 minutes instead of 8.

Already owned: Arduino Nano ESP32, ESP32-S3-WROOM, 16x2 I2C LCD, 1 joystick, 18650 + holder.

---

## Better version: Rp2.728.750

Uses the RadioMaster transmitter we already have, so `rc_tx/` and `rc_rx/` are not needed. The receiver drives the ESC and servos directly and sends battery voltage back to the RadioMaster screen.

| Part | Why it is better | Qty | Price (Rp) |
|---|---|---|---|
| [RadioMaster ER6 ELRS PWM receiver, 6 ch](https://shopee.co.id/Radiomaster-ER6-2.4GHz-ELRS-PWM-Receiver-6CH-Telemetry-RX-i.1603340972.40825305170) | ExpressLRS: 2-10 ms latency, km range, battery telemetry built in | 1 | 499.143 |
| [CNHL Black 2200mAh 3S 40C LiPo, XT60](https://shopee.co.id/CNHL-Black-Series-2200mAh-3S-11.1V-40C-Lipo-Battery-with-XT60-Dean-Plug-i.1860801032.56266565269) | 3 batteries = about 35 min of flying per session | 3 | 646.800 |
| [ToolkitRC M4AC smart charger](https://shopee.co.id/ToolkitRC-M4AC-30w-LiPO-LiFE-LiHV-Compact-AC-Smart-RC-Batteries-Charger-With-XT60-Interface-32-Bit-ARM-IPS-Bright-for-RC-FPV-Racing-Drone-i.1860801032.47766245336) | Balance + storage charge, cell readout, same shop as the batteries | 1 | 455.700 |
| [SunnySky X2212 1400KV II motor](https://shopee.co.id/Motor-Brushless-Sunnysky-X2212-1400KV-II-for-Plane-dan-multi-Copter-i.159441474.20306189810) | Brand-name motor, better bearings and efficiency | 1 | 320.000 |
| [Hobbywing Skywalker 40A V2 ESC](https://shopee.co.id/ESC-Hobbywing-Skywalker-40a-V2-i.159441474.19848075037) | Reliable ESC with 5 V 3 A BEC, headroom for the motor (same shop as the motor) | 1 | 258.000 |
| [Emax ES08MA II metal-gear servo](https://shopee.co.id/EMAX-ES08MA-II-Mini-Metal-Gear-Servo-AIFRobotic-i.214108565.4438715638) | More precise and durable than MG90S; 1 spare | 5 | 194.250 |
| [Polyfoam 3 mm, 100x50 cm](https://shopee.co.id/Polyfoam-Import-PxL-100x50cm-Tebal-1-5mm-10mm-Depron-Foam-Foamboard-Maket-PS-Foam-Sheet-Lembaran-Papan-i.1622994326.49751578379) | 2 extra sheets for repairs or a second wing | 6 | 132.000 |
| [DC watt meter 60V 100A](https://shopee.co.id/DC-watt-meter-60V-100A-volt-ampere-rc-watt-meter-Dc-60V-100A-power-analyzer-i.126515461.6261703257) | Measure motor current to choose the safest prop | 1 | 95.500 |
| [LiPo safe bag 185x75x60 mm](https://shopee.co.id/Lipo-Safe-Bag-Tas-Baterai-Lipo-Drone-RC-Anti-Api-Fireproof-i.6668881.2118827658) | Fire-safe charging and storage | 1 | 64.500 |
| [LiPo checker + low-voltage alarm 1-8S](https://shopee.co.id/1-8S-Lipo-Li-ion-Fe-Battery-Tester-Checker-Low-Voltage-Buzzer-Alarm-Baterai-Checker-IT--i.49844700.57010805718) | Check every cell before flying | 1 | 29.282 |
| [XT60 connector pair](https://shopee.co.id/1-Pasang-Konektor-xt60-batere-lipo-male-female-i.178615340.21954537564) | Battery to ESC (seller minimum 5) | 5 | 19.575 |
| [Servo Y-cable 15 cm](https://shopee.co.id/Servo-extension-Y-kabel-cable-150mm-(15cm)-i.178615340.23135137673) | Joins the 2 aileron servos | 2 | 14.000 |

Also buy: **8x4.5 or 9x5 propellers** (APC or Gemfan, about 4 spares) from a local RC shop. Do **not** use a 10x4.5 prop on the 1400KV motor: check the current with the watt meter and stay under 20 A.

Already owned: RadioMaster transmitter. Check that it has **ExpressLRS (ELRS)** built in; a CC2500-only RadioMaster needs a different receiver.

---

## Optional practice glider (no controls): Rp56.223

| Part | Qty | Price (Rp) |
|---|---|---|
| [720 coreless motor + 55 mm prop](https://shopee.co.id/720-Hollow-Cup-Coreless-Motor-Mini-Drone-Quadcopter-Propeller-55mm-i.93858841.25959547502) | 1 | 28.900 |
| [LiPo 3.7 V 402030 with protection](https://shopee.co.id/Baterai-Battery-Batre-LiPo-3.7V-550mAh-402030-Lithium-Polymer-3.7V-550mAh-Dengan-PCB-Proteksi-i.173966459.56554038972) | 1 | 11.999 |
| [SS12D00 slide switch (one is also the Budget controller arm switch)](https://shopee.co.id/Saklar-Geser-Slide-SS-12D00-SS12D00-SPDT-3P-3pin-ON-OFF-1P2T-Mini-Toggle-Switch-Slide-i.173966459.29770383265) | 26 | 10.374 |
| [TP4056 Type-C charger module](https://shopee.co.id/TP4056-Type-C-Protection-Module-Charger-for-18650-Lithium-Battery-5V-1A-i.183665326.40006520240) | 1 | 4.950 |

## Still needed for both versions (not in the totals)

- 6 mm wooden dowel or 8 mm carbon tube (wing spar)
- Hot glue gun + glue sticks
- M2 and M3 screws
- About 50 g PLA for the plane parts (+125 g for the Budget controller case)
- Soldering iron, solder, wire, heat-shrink, tape
