# Printed parts (ready to print)

All files are **real size in millimetres**: print at **100%**, no scaling.

| File | Size (mm) | How many |
|---|---|---|
| `print_all.stl` | 166.5 x 125.5 x 18 | All 10 parts on one plate (needs a bed of at least 170 x 130 mm) |
| `motor_mount.stl` | 64 x 74 x 15 | 1 (motor firewall) |
| `control_horn.stl` | 18 x 10 x 18 | 4 (2 ailerons, elevator, rudder) |
| `servo_mount.stl` | 40 x 18 x 5 | 4 (MG90S servo frames) |
| `rx_tray.stl` | 49 x 32 x 10 | 1 (R88 receiver tray) |

## Print settings

```
Scale: 100% (no scaling, units = mm)
Material: PLA (firewall: PETG if possible)
Layer height: 0.2 mm
Walls: 3
Top/bottom layers: 4
Infill: 20% (motor_mount / firewall: 40%)
Supports: none
Brim: 5 mm (helps the small horns stick)
Nozzle: 0.4 mm
```

About 50 g of filament in total. If your slicer shows the parts tiny, it assumed inches: set the units to mm.

These files are exported from [`../plane.scad`](../plane.scad). If you change the design, export again in OpenSCAD (`PART = "print_all"`, F6, File → Export → STL).
