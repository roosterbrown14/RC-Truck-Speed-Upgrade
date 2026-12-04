# Motor and electronics

The primary control system stays a **commercial 2.4 GHz transmitter + receiver** with a tested failsafe. The ESP32
telemetry logger (`../../telemetry`) is optional and listen-only.

## Component comparison

| Option | Motor | ESC | Battery | Voltage limit | Current at launch (model) | Fit |
|---|---|---|---|---|---|---|
| Stock | 2840 4000 KV, 62 W | 45 A | 2S Li-ion | 2S; 3S claimed, unverified | about 22 A | as supplied |
| Budget | stock | stock | 3S 2200 mAh LiPo | **ESC label must say 3S** | 30 A (punch limited) | battery tray |
| Intermediate | Surpass KK2845 3800 KV | Hobbywing WP 10BL60 G2 (60 A, 2-3S) | 3S 2200 mAh | 2-3S | 40 A | same can class; mount unverified |
| Performance | Hobbywing 3660SL G2 3700 KV (5 mm shaft) | Hobbywing MAX10 G2 (80 A, 2-3S) | 3S 3300 HV | 2-3S | 60 A | printed / aluminium adapter |

Values marked in `rclib/vehicle.py` as VERIFIED come from the product pages in `data/sources.json`; winding resistance,
no-load current (except the 3660SL) and power classes are ASSUMED.

**Voltage:** all verified upgrade ESCs and motors are 2-3S. 4S would need a 2-4S ESC *and* a 4S-rated motor and is not
recommended (voltage chart). **Connectors:** XT60 for 3S packs at these currents (about 60 A burst); 3.5 mm bullets for
motor phases. **Cooling:** 30 mm fan on a printed PETG clamp for the 2845/3660; MAX10 has its own fan; vent the shell.
**Efficiency:** the model includes battery, ESC and winding I R losses; electrical efficiency at top speed is about 80-88 %.

![Kv](kv_vs_speed.png)
![Voltage](voltage_vs_speed.png)
![Temperatures](component_temperatures.png)

## Printed parts and print settings

| File | Part | Material | Orientation | Infill | Supports | Notes |
|---|---|---|---|---|---|---|
| fan_mount_28mm_can | fan clamp for 28 mm cans | PETG | ring flat | 40 % | none | M3 clamp screw |
| fan_mount_36mm_can | fan clamp for 36 mm cans | PETG | ring flat | 40 % | none | |
| esc_mounting_plate | ESC plate | PLA / PETG | flat | 40 % | none | double-sided tape + 2 x M3 |
| motor_adapter_3660_to_1-14 | 1/10 motor adapter | PETG / ASA, then aluminium | flat | 100 % | none | **load-bearing: measure both patterns** |
| battery_tray_3s_2200 | tray 105 × 34 | PLA | flat | 30 % | none | strap slots |
| battery_tray_3s_3300_hv | tray 138 × 47 | PLA | flat | 30 % | none | |

All: 0.2 mm layers, 3-4 walls. `reference-models/` holds representative (non-printed) models of the commercial motors,
ESCs and batteries.
