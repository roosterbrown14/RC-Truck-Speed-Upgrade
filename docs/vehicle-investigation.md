# Initial vehicle investigation: DEERC 1/14 brushless 4x4 truck

Status of every specification used in this repository. **VERIFIED** = stated on a manufacturer or retailer page that was
actually read (source given). **CONFLICT** = sources disagree. **INFERRED** = derived from verified figures (method given).
**UNKNOWN** = not published anywhere found; a provisional value is used and listed in the
[measurement checklist](measurement-checklist.md).

Model identification: DEERC sells several near-identical 1/14 brushless trucks (1611 / 14210 / 1205 / 9005E). The
specification below is the 1611/14210 listing ("50 km/h, 2 Li-ion batteries"). **Confirm the model number on the box
and chassis before buying any part.**

| Item | Value used | Status | Source / note |
|---|---|---|---|
| Advertised top speed | 50 km/h (supplied packs) | VERIFIED (claim, not measured) | DEERC product page [deerc_1611] |
| 3S claim | "3S upgrade ready", "42+ mph with 3S" on some listings | VERIFIED as marketing claim | DEERC / Walmart listings; never measured here |
| Motor | 2840 size, 4000 KV, 62 W, sensorless brushless | VERIFIED size / KV / power on the DEERC page | |
| Motor size conflict | 2840 vs 2847 | CONFLICT | other listings say 2847: measure the can |
| Motor shaft | 3.175 mm assumed | UNKNOWN | measure |
| Motor resistance, no-load current | 0.040 Ω, 1.2 A | ASSUMED (typical 2840 4000 KV) | |
| ESC | 45 A, waterproof | VERIFIED | 3S rating implied by "3S ready", **not stated**: read the ESC label |
| Battery | 2S 7.4 V 2000 mAh Li-ion, two supplied | VERIFIED (DEERC page) | |
| Battery conflict | one listing says 3S 11.1 V Li-ion | CONFLICT | read the pack label |
| Battery internal resistance / current | 45 mOhm/cell, 15 A | ASSUMED (typical 18650-class) | |
| Mass | 1725.6 g | VERIFIED (item weight) | |
| Overall size | 12 × 8.9 × 4.92 in = 305 × 226 × 125 mm | VERIFIED (listing dimensions) | |
| Drivetrain | 4WD, centre shaft, front + rear differentials | VERIFIED as 4x4; diff type UNKNOWN | open gear diffs assumed |
| Gear ratio (total) | 7.6 : 1 | INFERRED | from 4000 KV x 7.4 V x 85 mm tyre and the 50 km/h claim (loaded speed about 0.72 x gearing speed, calibrated in `rclib/vehicle.py`) |
| Pinion / spur teeth, module | - | UNKNOWN | count and measure |
| Tyre diameter / width | 85 / 38 mm | UNKNOWN (provisional typical 1/14 truggy) | measure |
| Wheel hex | - | UNKNOWN (12 mm common at 1/14, not confirmed) | measure |
| Wheelbase / track | 190 / 188 mm | UNKNOWN (provisional, consistent with 305 × 226 overall) | measure |
| Driveshafts | plastic / steel dogbones assumed | UNKNOWN | inspect |
| Suspension | independent, coil-over shocks | Listed as oil-filled on some listings; NOT verified | inspect |
| Steering servo | - | UNKNOWN torque / speed | read label |
| Radio | 2.4 GHz pistol-grip transmitter + receiver (in the ESC on some versions) | VERIFIED 2.4 GHz | check failsafe behaviour (testing guide) |
| Body | polycarbonate monster-truck shell | VERIFIED visually from listing photos | Cd 0.9 ASSUMED; frontal area from CAD |

## Sources (as read for this study)

All URLs are in `data/sources.json` (keys in brackets above). No part of the vehicle was physically measured or
tested for this repository. Prices in the BOM are estimates, not quotes.

## What the inferred ratio means

With 4000 KV x 8.4 V (2S full charge) the motor's no-load speed is 33,600 rpm. With an 85 mm tyre and 7.6 : 1, the
no-load gearing speed is 70.8 km/h. The model's loaded top speed on the stock packs is 50 km/h, matching the claim,
which is how the ratio was inferred. If the measured tyre diameter differs, re-run `tools/build.py` after editing
`TYRE_STOCK` / `RATIO_STOCK` in `rclib/vehicle.py`.
