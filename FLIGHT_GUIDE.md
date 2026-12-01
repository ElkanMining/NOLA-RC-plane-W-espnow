# Flight guide

How to fly the NOLA RC trainer safely, from radio setup to landing. Read it all before the first flight, and fly the first flights with an experienced pilot or teacher if you can.

## The controls

![Tail close-up: rudder (red, on the fin) and elevator (red, on the horizontal tail)](3d/tail_preview.png)

| Control surface | Where | What it does | Stick (Mode 2) |
|---|---|---|---|
| **Ailerons** (2) | Back edge of the wing, near the tips | **Roll**: bank left or right | Right stick, left / right |
| **Elevator** | Back of the horizontal tail | **Pitch**: nose up (climb) or down (dive) | Right stick, back / forward |
| **Rudder** | Back of the vertical fin | **Yaw**: nose left or right | Left stick, left / right |
| **Throttle** | Motor | Speed and climb | Left stick, up / down |

Stick right = right aileron **up**, left aileron **down**. Stick back = elevator **up**. Left stick right = rudder **right**.

## 1. Set up the Jumper T-Pro (once)

No coding needed: you set up the T-Pro in its menus. Takes about 15 minutes. Check the firmware first: `SYS` → Version. Our T-Pro runs **OpenTX 2.3.14** (checked 1 Dec 2026); the menus are almost the same as EdgeTX, but only **EdgeTX** can import the ready-made model file. EdgeTX 2.11 is the last version that supports the T-Pro.

**Shortcut (EdgeTX 2.9 to 2.11):** import the ready-made model file over USB-C instead: see [radio/README.md](radio/README.md). You still need to bind, set the failsafe and do the checks below. **Do all of this with the propeller OFF.**

| # | What | Where in EdgeTX | Setting |
|---|---|---|---|
| 1 | Stick mode | `SYS` → Radio setup → Mode | **Mode 2** (throttle on the left stick) |
| 2 | New model | `MDL` → Model select → New model | Template **Airplane**, name it `NOLA` |
| 3 | Radio link | `MDL` → Model setup → Internal RF | Mode **MULTI**, protocol **FrSky X** (D16), sub-type **D16**, channels CH1-8 |
| 4 | Bind | Same page → **Bind** | Hold the R88 bind button while powering the plane, press Bind on the radio, wait for a solid LED, then re-power the plane |
| 4b | Frequency tune | Same page → **Freq tune** (RF freq. fine tune) | D16 receivers need this once. Plane powered, 1-2 m away: raise the value in steps of 10 until the R88 loses the link (LED changes), write it down; do the same going negative. Set the value **halfway between the two**. Bind again if needed |
| 5 | Channel order | Airplane template | **AETR**: CH1 aileron, CH2 elevator, CH3 throttle, CH4 rudder. Plug the servos in the same order |
| 6 | Rates and expo | `INPUTS` → Ail, then Ele | **Weight 70%**, **Expo 30%** (gentle for learning; raise later) |
| 7 | Throttle limit | `OUTPUTS` → CH3 | **Max 90%** (keeps the A2212 inside its power rating, see [AERO_TEST](analysis/AERO_TEST.md)) |
| 8 | Arm switch | `SPECIAL FUNCTIONS` → new line | Switch **SA↑**, function **Override CH3**, value **-100**. Motor can only run with SA down (SA is a 3-position switch: up = locked, middle or down = armed; use down to arm). Always disarm when carrying the plane |
| 9 | Wrong direction? | `OUTPUTS` → that channel | **Invert** (check against the table in "The controls") |
| 10 | Centre the flaps | `OUTPUTS` → that channel → Subtrim | Small adjustments only; fix big offsets with the pushrod |
| 11 | Failsafe | `MDL` → Model setup → Internal RF → Failsafe | **Custom**: throttle **-100**, other channels centred. Then press **Set** with the sticks centred and throttle down |
| 12 | Flight timer | `MDL` → Model setup → Timer 1 | **10:00**, counting down, start **THs** (runs while throttle is up), sound at end |
| 13 | Signal alarm | `TELEMETRY` → Discover new sensors | The R88 sends **RSSI** (signal strength) only, no battery voltage. Keep the radio's RSSI low/critical alarms on: if it warns, fly closer. Use the timer (step 12) for the battery |

### ESC brake (stop the prop when gliding)

With **brake ON**, the prop stops when the throttle is at zero instead of windmilling. A stopped prop has less drag than a windmilling one, so the plane glides a bit further, and the prop is less likely to break on landing. (A folding prop is even better, but needs a different spinner.)

Hobby ESCs are set with the **throttle stick and beeps**. The steps below are the usual method for the A2212 combo ESC and the Hobbywing Skywalker; **check the leaflet that comes with your ESC**, because the beep codes differ between brands. The Skywalker can also be set with a Hobbywing LED program card.

> **Propeller OFF.** In programming mode the throttle is at full when the battery is plugged in.

1. Radio on, arm switch **down** (armed), throttle stick **fully up**. (The radio may warn "throttle not idle": skip the warning for this.)
2. Plug in the plane battery. After about 2 seconds you hear a short tune, then after about 5 more seconds a special tune: the ESC is in **programming mode**.
3. The ESC now plays the setting items one by one, each with its own beep pattern. **Brake is usually item 1** (one short beep).
4. Right after the brake beep, move the throttle **fully down** within 3 seconds. The ESC enters the brake item and plays the options.
5. When it plays the option for **brake ON** (usually two beeps; one beep is brake off), move the throttle **fully up**. A confirm tune means it is saved.
6. Unplug the battery. Disarm.

Check: plug in again with throttle down, spin the motor up, then cut the throttle. With brake on, the motor stops quickly instead of coasting. On the bench, spin the prop by hand at zero throttle: it should feel stiff.

**Test it all (prop off, plane battery in):**
- [ ] Each stick moves the right flap the right way (see "The controls").
- [ ] With SA up, throttle stick does nothing. With SA down, the motor follows the stick.
- [ ] Switch the radio **off**: the motor stops within a second and the flaps centre (failsafe).
- [ ] Throttle up: the timer starts counting.
- [ ] Throttle back to zero: the motor stops quickly (ESC brake on).

## 2. Check before every flight

- [ ] Battery fully charged (12.6 V) and strapped in so it cannot slide.
- [ ] **Balance point 61 mm** behind the wing leading edge (lift the plane with two fingers under the wing there; it should hang level or slightly nose-down).
- [ ] Every control moves the **right way** (table above) and the right amount: about 10 mm up and down at the back edge.
- [ ] Hinges, horns, pushrods and the wing are firm; prop tight and undamaged.
- [ ] Range check: radio in range-check mode, walk about 30 m away, controls still work.
- [ ] Wind under about 15 km/h (small leaves move, branches don't). Field clear of people, roads and power lines.
- [ ] Radio on **first**, then plug in the plane battery. (Off: battery first, then radio.)

## 3. Take-off (hand launch)

1. Arm, check the controls one last time.
2. One person launches, the pilot holds the radio. Face **into the wind**.
3. **Full throttle**, then throw the plane firmly **level or slightly nose-up** (about 10 deg), wings level, like a dart. Do not throw it upwards steeply.
4. Let it climb straight ahead on full throttle. Small corrections only.
5. At about 30 m height, reduce throttle to about **50-60%** for cruising.

## 4. Flying

**Trim first:** in calm straight flight, use the trim buttons (not the sticks) until the plane flies straight and level with your hands off the sticks.

**Turning (right turn; left is the mirror):**
1. Right stick a little **right**: the plane banks right.
2. At about 20-30 deg of bank, stick back to **centre**: the bank stays.
3. Ease the right stick slightly **back** (up elevator) so the nose comes around and the plane keeps its height.
4. To finish, a little **left** stick until the wings are level, then centre.

A little rudder (left stick) in the same direction as the aileron makes turns smoother.

**Practice pattern:** fly big ovals ("circuits") high and upwind of you. Keep the plane in front of you, never behind you or overhead.

**When the plane flies towards you, left and right look reversed.** Rule of thumb: push the stick **towards the low wing** to lift it.

**Speed:** stall is about 26 km/h. Never fly slowly while turning low. If the plane wobbles or the nose drops by itself, add throttle and lower the nose a little.

## 5. Landing

1. Start when the **10-minute timer** beeps (both versions: the R88 cannot send battery voltage, so the timer is the battery alarm).
2. Fly a wide circuit and line up **into the wind**, far out.
3. Reduce throttle to about **20-30%** and let the plane descend slowly in a straight line, wings level.
4. About 1 m above the grass, throttle to **zero** and gently hold a little **up elevator** so the plane floats and settles (the "flare").
5. **Disarm** right away, then unplug the battery.

If the approach looks wrong (too high, too fast, not lined up): **full throttle, climb, and try again**. Going around is always allowed.

## 6. Emergencies

| Problem | What to do |
|---|---|
| Lost orientation (cannot tell which way it is going) | Climb, make a gentle turn and watch which way it moves; fly towards yourself slowly |
| Plane diving and fast | Throttle to zero, wings level with ailerons, then gently pull up |
| Stall (nose drops, wing drops) | Release the elevator, nose down a little, throttle up, wings level |
| Signal lost | Failsafe cuts the motor; the plane glides down. Watch where it lands |
| Crash | **Disarm first**, unplug the battery, check the battery for damage (puffy, dented, hot = do not charge, put it in the LiPo bag outside) |

## 7. After flying

- [ ] Disarm, unplug the battery, then radio off.
- [ ] Let the battery cool, then charge it on the balance charger **inside the LiPo bag**, never unattended.
- [ ] Not flying for over a week? Put batteries at **storage voltage** (3.8 V per cell, 11.4 V) on the charger.
- [ ] Check the airframe: loose hinges, cracked foam, bent prop. Fix before the next flight.
