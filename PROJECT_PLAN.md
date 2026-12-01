# Project plan

**Goal:** design, build and fly a 1 m foam RC trainer, and prove the design works by comparing our calculations with real measurements.

**Finished when:** the plane has made 3 controlled flights with take-off, circuits and landing, and the report compares predicted and measured results.

## Team and roles

Two students. Each owns an area, both help everywhere, and we swap for the report so both understand everything.

| Area | Owner | What it covers |
|---|---|---|
| Build and electronics | Student A | Foam cutting, 3D printing, motor, ESC, servos, wiring, soldering |
| Radio, testing and safety | Student B | T-Pro radio setup, simulator practice, bench tests, test logbook, safety plan |
| Report and presentation | Both | Write-up, photos, predicted vs measured, lessons learned |

Fill in the names here: Student A = ______, Student B = ______. Supervising teacher = ______.

## Timeline

Dates assume we start the week of 30 Nov 2026; move them for school holidays.

| Week | Dates | Milestone | Done when |
|---|---|---|---|
| 1 | 30 Nov - 6 Dec | **Decide and approve** | R88 receiver ordered, budget approved, safety plan signed |
| 2 | 7 - 13 Dec | **Order parts, start simulator** | All parts ordered; both of us practising in PicaSim |
| 3 | 14 - 20 Dec | **Practice glider** | Small free-flight glider built, balanced and flying in circles |
| 4 | 21 - 27 Dec | **Print and cut** | 3D parts printed; foam templates checked 1:1; all foam parts cut |
| 5 | 28 Dec - 3 Jan | **Airframe** | Wing (with spar and dihedral), fuselage and tail glued; elevator notch cut |
| 6 | 4 - 10 Jan | **Electronics and radio** | Motor, ESC, servos, receiver installed; model loaded on the T-Pro |
| 7 | 11 - 17 Jan | **Bench tests** | Every item in "Bench tests" in [TEST_LOG.md](TEST_LOG.md) passed, prop off then on |
| 8 | 18 - 24 Jan | **Glide test and first flight** | Hand-glide test, then first flight with an experienced pilot or teacher present |
| 9 | 25 - 31 Jan | **Flights and report** | 3 good flights logged; report and presentation done |

## Week 1 checklist (do these first)

- [x] Radio model: **Jumper T-Pro** (original, JP4IN1 multiprotocol), firmware **OpenTX 2.3.14**, no SD card in it (checked 1 Dec 2026; firmware and EEPROM backed up)
- [x] Receiver: **RadioMaster R88** (see [PARTS.md](PARTS.md#receiver-radiomaster-r88-both-versions))
- [ ] Choose Budget or Better version
- [ ] Ask the school: where can we fly, must a teacher be present, where can we charge LiPo batteries
- [ ] Get the safety plan (below) signed by the teacher
- [ ] Install PicaSim and connect the T-Pro as a USB joystick

## Budget

| Version | Parts | +20% shipping and crash spares | Plan for |
|---|---|---|---|
| Budget | about Rp985.000 | about Rp200.000 | **Rp1,2 juta** |
| Better | about Rp2.430.000 | about Rp490.000 | **Rp2,9 juta** |

Crash spares to expect: 4 props, 2 foam sheets, 1 servo, glue. For the Budget version, also add the [watt meter (Rp95.500)](https://shopee.co.id/DC-watt-meter-60V-100A-volt-ampere-rc-watt-meter-Dc-60V-100A-power-analyzer-i.126515461.6261703257): it is the only way to check the motor stays inside its power rating.

## Risks and what we do about them

| Risk | How likely | What we do |
|---|---|---|
| R88 link problems (bind or short range) | Low | Do the frequency tune after binding; range-check 30 m on the ground before every first flight of the day |
| Crash on the first flight | High | Simulator practice (10 clean landings in a row), practice glider first, experienced pilot or trainer cable for the first flight |
| Plane heavier than 700 g | Medium | Weigh every part; keep glue light; check stall speed and thrust again if over 750 g |
| Motor overheats (budget A2212 over 150 W at full throttle) | Medium | 90% throttle limit on the radio; measure current with the watt meter; full throttle only for take-off |
| Parts arrive late | Medium | Order everything in week 2; build the glider and print parts while waiting |
| LiPo fire | Low, serious | Balance charger, LiPo bag, never charge unattended, damaged battery goes outside |
| Wing breaks | Medium | Spare foam; build a second wing if time allows |

## Safety plan (for the teacher to sign)

1. **Batteries:** LiPos are charged only on the balance charger, inside the LiPo bag, on a non-flammable surface, never unattended. Damaged or puffy batteries are not charged and are stored outside in the bag.
2. **Bench tests:** always with the **propeller removed**, except the final thrust test, which is done with the plane held firmly and nobody in front of the prop.
3. **Radio:** failsafe (motor cut on signal loss) is tested every flying day; the motor is armed with a switch only when the plane is ready to launch.
4. **Flying field:** open field approved by the school, away from people, roads, buildings and power lines; wind under about 15 km/h.
5. **People:** a teacher is present at every flight; spectators stay behind the pilot; the launcher wears safety glasses and gloves.
6. **In charge on the field:** ______ (name). They can stop flying at any time.

Teacher signature: ______________ Date: ________

## Decision log

Record big decisions and why, for the report.

| Date | Decision | Why |
|---|---|---|
| 29 Nov 2026 | Foam KFm2 high-wing trainer, 1000 mm span | Cheap, easy to repair, slow and stable |
| 30 Nov 2026 | Use the school's Jumper T-Pro instead of a DIY ESP-NOW radio | Proven, longer range, failsafe built in |
| 30 Nov 2026 | CNHL 2200mAh 3S battery for both versions | Cheaper than the 1500mAh and about 40% more flight time |
| 30 Nov 2026 | Balance point 61 mm behind the wing leading edge | CG calculator and our VLM simulation both show it is stable (15% static margin) |
| 1 Dec 2026 | Receiver: RadioMaster R88 for both versions | The Jumper T-Pro has a JP4IN1 multiprotocol module (FrSky D16), no ELRS |

## Report outline

1. Introduction: goal and why a foam trainer
2. Design: sizes, airfoil, 3D model, parts choice (Budget vs Better)
3. Calculations: CG calculator, eCalc, VLM simulation ([AERO_TEST.md](analysis/AERO_TEST.md))
4. Build: photos and problems solved
5. Testing: predicted vs measured from [TEST_LOG.md](TEST_LOG.md), with reasons for differences
6. Flights: what happened, what we changed
7. Conclusion and what we would do better next time
