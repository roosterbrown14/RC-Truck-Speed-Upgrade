# Measurement checklist

Fill these in from the physical vehicle before ordering parts or printing mounts. Every CAD dimension marked
PROVISIONAL depends on them. Edit `DIM` in `rclib/truck.py` and the constants in `rclib/vehicle.py`, then run
`python tools/build.py`.

Tools: digital caliper (0.01 mm), kitchen scale (1 g), multimeter, tachometer or phone slow-motion video, tape measure.

| # | Measurement | How | Provisional value | Used in | Measured |
|---|---|---|---|---|---|
| 1 | Model number on box / chassis | read | 1611 / 14210 | everything | |
| 2 | Battery label (cells, V, mAh, chemistry) | read | 2S 7.4 V 2000 mAh Li-ion | `STOCK_BATT` | |
| 3 | ESC label: rated cells, current, BEC | read | 45 A, 3S unconfirmed | budget config | |
| 4 | Motor can diameter x length | caliper | 28 × 40 mm | `motor_can`, fan clamp | |
| 5 | Motor shaft diameter | caliper | 3.175 mm | pinion choice | |
| 6 | Motor mount hole pattern (spacing, thread) | caliper | M3 at 16 / 19 mm? | motor swap | |
| 7 | Pinion teeth, spur teeth, gear module (or pitch) | count; tooth pitch / pi | total 7.6 : 1 | `RATIO_STOCK` | |
| 8 | Diff internal ratio | rotate wheel 10 turns, count driveshaft turns | included in 7.6 | `RATIO_STOCK` | |
| 9 | Tyre outside diameter, width (inflated by spinning? note) | caliper, 3 places | 85 × 38 mm | speed, arches | |
| 10 | Wheel hex size and axle thread | caliper | 12 mm hex? | tyre swap | |
| 11 | Wheelbase (axle to axle) | tape, both sides | 190 mm | CAD, shell arches | |
| 12 | Track (tyre centre to centre) | tape, front and rear | 188 mm | CAD, stability | |
| 13 | Chassis plate length x width, thickness | caliper | 260 × 80 × 3 mm | mounting layout | |
| 14 | Body post positions (x, y) and diameter | caliper from front axle | on shock towers | shell holes | |
| 15 | Ground clearance / ride height | ruler under the plate | 20 mm | stability | |
| 16 | CG height | tilt test: lift one side until it balances | 55 mm assumed | rollover chart | |
| 17 | Vehicle mass with battery, and axle split | scale, front / rear separately | 1726 g | acceleration | |
| 18 | Battery bay length x width x height | caliper | 70 × 38 × 20 mm | battery tray | |
| 19 | Servo label (torque, speed) | read | unknown | steering assessment | |
| 20 | Driveshaft type and material | inspect | dogbone, plastic cups? | durability | |
| 21 | Diff gear material | open a diff | plastic? | durability | |
| 22 | Bearings or bushings at each wheel / diff | inspect, count | unknown | efficiency | |
| 23 | Pack internal resistance | voltage drop at a known load, or charger IR readout | 45 mOhm/cell | speed model | |
| 24 | Measured top speed, stock (GPS logger) | telemetry, 3 passes each way | 50 km/h claim | model calibration | |
| 25 | Coast-down from 40 km/h on flat ground | telemetry log | - | gives Cd A and Crr | |

Item 25 is the single most useful test: fitting `m dv/dt = -(0.5 rho CdA v^2 + Crr m g)` to a coast-down log replaces
the two least certain inputs (assumed Cd and Crr) with measured ones: `python tools/coastdown_fit.py runNNN.csv --mass <kg> --t0 <s> --t1 <s>`.
