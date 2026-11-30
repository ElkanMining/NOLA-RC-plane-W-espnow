# Build steps

Do these in order. Tick each box as you go. Setup details are in [README.md](README.md), parts in [PARTS.md](PARTS.md).

## 1. Prepare

- [ ] Choose Budget or Better, get it approved, and order the parts in [PARTS.md](PARTS.md)
- [ ] Check which radio system the RadioMaster has (**ELRS** or **4-in-1 / CC2500**) and order the matching receiver ([Which receiver?](PARTS.md#which-receiver-check-the-radiomaster-first))
- [ ] Install OpenSCAD (openscad.org); for ELRS also ExpressLRS Configurator

## 2. Radio on the desk (no plane yet)

- [ ] Bind the receiver to the RadioMaster (R88: FrSky D16 bind; ELRS: same version and binding phrase), see [README](README.md#radiomaster-setup)
- [ ] Power the receiver from the ESC, check it binds (solid LED)
- [ ] Plug in one servo and check it moves with the sticks
- [ ] Set failsafe (throttle cut, servos centred) and set up an arm switch on the RadioMaster

## 3. Build the plane

- [ ] Export the foam templates (`3d/plane.scad`, `PART = "templates"`), print 1:1 on tiled A4
- [ ] Cut all foam parts; glue the wing KF top layer on, add the dowel spar
- [ ] Cut the wing at the centre and rejoin with each tip raised about 26 mm (dihedral)
- [ ] Build the fuselage box with the formers; glue in the printed firewall
- [ ] Print and fit control horns, servo frames, receiver tray (`PART = "print_all"`)
- [ ] Install servos, pushrods, motor (with ~2 deg down- and right-thrust)
- [ ] Connect receiver: CH1 ailerons (Y-cable), CH2 elevator, CH3 ESC, CH4 rudder

## 4. Bench test (propeller OFF)

- [ ] Check every control surface moves the right way; reverse channels on the RadioMaster if not
- [ ] Arm with throttle at zero; motor spins with throttle
- [ ] Turn the transmitter off: motor must stop and servos centre (failsafe)
- [ ] Better only: RadioMaster shows the plane battery voltage (ER6 VBAT)

## 5. Before the first flight

- [ ] Balance point: **61 mm behind the wing leading edge** (see [test results](analysis/AERO_TEST.md)) (move the battery, add nose weight if needed)
- [ ] Range test (radio's range-check / range-test mode), walk about 30 m away, check the controls still respond
- [ ] Charge the LiPo on the balance charger inside the LiPo bag
- [ ] Read the [flight guide](FLIGHT_GUIDE.md) and set up the RadioMaster (low rates, throttle limit, 10-minute timer)
- [ ] Fly in an open field, light wind, teacher present; land when the timer beeps
