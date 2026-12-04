# Drivetrain

![Gear ratio](gear_ratio_vs_torque_and_speed.png)

| Item | Stock (expected) | Issue at 80-100+ km/h | Recommendation |
|---|---|---|---|
| Gearing | about 7.6 : 1 total (inferred) | too short for speed | 6.3 (budget), 5.4 (intermediate), 4.6 (performance); stay below the point where the motor overheats |
| Pinion / spur | unknown module | larger pinion may not fit the motor slot | measure module; hardened steel pinion |
| Differentials | gear diffs, plastic likely | stripping under shock load | metal gears; heavier oil to limit one-wheel spin |
| Driveshafts | dogbones likely | pop-out, wear at high rpm | CVDs if available |
| Wheel hubs | 12 mm hex? | loosening | locknuts, check every run |
| Bearings | unknown (bushings?) | heat, drag | full rubber-sealed ball bearings |
| Couplings | centre shaft | whip at high rpm | check straightness, set screws with threadlock |
| Efficiency | 0.80 assumed | | 0.82-0.84 with bearings and good mesh (assumed) |

**No printed drivetrain parts.** All high-load, high-speed parts must be appropriately rated commercial components;
PLA cannot carry these loads or the heat. `reference-models/` contains representative housings and shafts used in
the assembly (provisional dimensions).

At 100 km/h with 80 mm tyres the wheels turn about 6,600 rpm; with 4.6 : 1 the motor turns about 30,500 rpm, inside the 3660SL's
range (3700 KV x 11.4 V = 42,000 rpm no-load).
