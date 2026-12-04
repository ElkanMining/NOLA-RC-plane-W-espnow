# NOLA in PicaSim

Our own plane for PicaSim, built from the same numbers as [`3d/plane.scad`](../3d/plane.scad), so you practise on the plane you will fly.

| | NOLA in PicaSim |
|---|---|
| Wing | 1000 mm span, 220 mm chord, 3° dihedral, ailerons from 130 mm out to the tips (370 x 55 mm) |
| Tail | Stabiliser 380 x 100 mm with 35 mm elevator; fin 150 mm high with 40 mm rudder |
| Fuselage | 800 mm, 80 mm high at the nose |
| Weight and balance | 0.70 kg, balance point 61 mm behind the wing leading edge |
| Power | A2212 1000KV, 10x4.5 prop (Budget setup), about 8500 rpm at full throttle |
| Launch | Hand launch, about 9 m/s |
| Controls | Aileron, elevator, rudder, throttle |

## Install

1. Install PicaSim (free).
2. Run, from the repo folder:
   ```
   python picasim/make_nola.py --install
   ```
   This builds the files and copies them to `C:\Program Files (x86)\PicaSim\UserData\Aeroplanes\NOLA` and `...\UserSettings\Aeroplane\NOLA.xml`. (Or copy them there by hand: the `NOLA` folder and `NOLA.xml` are in this folder.)
3. Restart PicaSim → **Free-Fly** → **Make your own choice** → **All** → scroll to the bottom → **User files: nola** → pick a flat scenery (for example **Flatland**).

## Fly it with the T-Pro

Select the **PICASIM** model on the radio (elevator and throttle already inverted for PicaSim), plug in USB → **USB Joystick**, then set the axes in PicaSim's controller settings (aileron X, elevator Y, throttle Z, rudder 4th axis).

## Notes

- The physics is an estimate (flat-plate tail, Clark Y wing in place of the KFm2 step). It flies like a light, gentle high-wing trainer, which is what NOLA should be.
- If it feels too fast or too slow on the motor, change **Engine scale** in PicaSim's plane settings (for example 0.8 or 1.2). If you change a number in `make_nola.py`, run it again with `--install`.
- The 3D model is simple flat foam panels, like the real plane. Ailerons, elevator, rudder and propeller move.
