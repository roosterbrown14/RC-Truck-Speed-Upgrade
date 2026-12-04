# Engineering report: DEERC 1/14 brushless truck, 50 km/h toward 100 km/h

**Status: analytical study.** Nothing in this repository has been built, measured or road-tested. Every speed,
temperature and force below is an **estimate from the analytical model** in `rclib/vehicle.py` (no CFD, no FEA, no
physical tests). Chassis dimensions are provisional until the [measurement checklist](measurement-checklist.md) is done.

## 1. Objective

Find out whether the advertised about 50 km/h of the DEERC 1/14 brushless 4x4 truck can be raised toward a 100 km/h design
target, what it would take, and whether the original chassis is a sensible platform for that speed.

## 2. Method

### 2.1 Vehicle model (`rclib/vehicle.py`)

Steady-state and time-stepped longitudinal model, flat ground, no wind:

* Resistance: `F = 0.5 rho Cd A v^2 + Crr m g`, rho = 1.20 kg/m³.
* Motor: `Kt = 60 / (2 pi Kv)`, `T = Kt (I - I0)`; terminal voltage = pack voltage minus the battery, ESC and winding I R
  drops; current capped by the ESC current-limit (punch) setting and the battery's burst rating.
* Wheel force: `F = eta T G / r_wheel` (eta = drivetrain efficiency, G = total ratio).
* Acceleration: time-stepped, wheel force capped by 4WD traction `mu m g`, mass x 1.08 for rotating inertia.
* Thermal: lumped single-node models of motor, ESC and battery for repeated speed passes (one full-throttle pass to
  top speed plus 2 s held every 30 s).

### 2.2 Three speeds, kept separate throughout

| Name | Meaning |
|---|---|
| **Theoretical (gearing) speed** | Kv x full-charge voltage / ratio x tyre circumference. The no-load ceiling: never reached. |
| **Power-limited speed** | Where the motor's available wheel force (after electrical losses) equals drag + rolling resistance. |
| **Realistic speed** | Power-limited speed, additionally capped by the motor's short-burst power (2 x its continuous power class). |

The burst factor 2.0 was **calibrated**, not assumed: it makes the stock motor on 3S reach about 68 km/h, consistent with the
seller's "42+ mph with 3S" claim. The stock ratio (7.6 : 1) was inferred so the stock truck on 2S gives the advertised
50 km/h. Both calibrations rely on marketing claims, so the absolute numbers carry roughly ±10-15 % uncertainty; the
**comparisons** between configurations are more reliable than the absolute values.

### 2.3 Aerodynamics

Frontal areas are **measured from the CAD silhouettes** (projected union of every part, `Vehicle.frontal_area`). Drag
coefficients are **assumed** from published ranges for bluff truck bodies (0.8-1.0), rounded sport bodies (0.5-0.7)
and streamlined speed-run bodies (0.3-0.45). No CFD or wind-tunnel work was done; `tools/coastdown_fit.py` measures
Cd x A from a coast-down log once the vehicle exists.

| Shell | Cd (assumed) | A (CAD, m²) | Cd A (m²) | Drag at 100 km/h (N) | Aero power at 100 km/h (W) |
|---|---|---|---|---|---|
| baseline (monster truck) | 0.90 | 0.0241 | 0.0217 | 10.0 | 278 |
| streamlined | 0.62 | 0.0187 | 0.0116 | 5.4 | 149 |
| low drag | 0.48 | 0.0151 | 0.0073 | 3.4 | 93 |
| teardrop + wheel spats | 0.38 | 0.0161 | 0.0061 | 2.8 | 79 |

The teardrop has slightly more frontal area than the low-drag shell (the spats add area) but less Cd A. The optional
rear wing in the performance CAD is **not** in the drag figures; it would add drag in exchange for rear downforce.

## 3. Configurations

| | Stock | Budget | Intermediate | Higher performance |
|---|---|---|---|---|
| Motor | stock 2840 4000 KV, 62 W | stock | Surpass KK2845 3800 KV | Hobbywing 3660SL G2 3700 KV |
| ESC | stock 45 A | stock (3S rating to verify) | Hobbywing WP 10BL60 G2 60 A | Hobbywing MAX10 G2 80 A |
| Battery | 2S 2000 mAh Li-ion | 3S 2200 mAh LiPo | 3S 2200 mAh LiPo | 3S 3300 mAh HV LiPo |
| Total ratio | 7.6 (inferred) | 6.3 | 5.4 | 4.6 |
| Tyres | stock about 85 mm | stock | belted on-road 80 mm | belted on-road 80 mm, balanced |
| Shell | baseline | streamlined | low drag | teardrop, lowered 8 mm |
| Mass | 1726 g | 1811 g | 1876 g | 2106 g |
| Upgrade cost (CAD, estimate) | 0 | about 95 | about 235 | about 420 |

## 4. Results (estimates)

| | Stock | Budget | Intermediate | Higher performance |
|---|---|---|---|---|
| Theoretical gearing speed (km/h) | 70.8 | 128.2 | 133.7 | 158.3 |
| Power-limited speed (km/h) | 50.2 | 97.5 | 108.6 | 128.7 |
| **Realistic speed (km/h)** | **50.2** | **82.3** | **108.6** | **128.7** |
| Realistic, pessimistic-optimistic band | 41.5-53.2 | 72.7-95.9 | 101.4-111.2 | 120.6-131.3 |
| What limits it | electrical power vs drag | stock motor's power (heat) | electrical power vs drag | electrical power vs drag |
| Shaft power needed at 100 km/h (W) | 372 | 211 | 129 | 109 |
| 0-50 km/h (s) | not reached | 3.9 | 2.8 | 2.4 |
| 0-100 km/h (s) | - | - | 6.3 | 5.0 |
| Motor / ESC / battery after 5 min of passes (C) | 39 / 34 / 34 | 71 / 51 / 34 | 49 / 46 / 36 | 47 / 58 / 44 |

The band varies Cd and Crr by ±30 %, drivetrain efficiency by ±5 points and battery resistance up to 2×.

![Comparison](../charts/configuration_comparison.png)

Key observations:

1. **The power needed to hold 100 km/h is modest once the shell is right.** The stock body needs about 370 W at the motor
   shaft; the low-drag or teardrop shell cuts that to 110-130 W. Aerodynamics matter more than any single electrical
   upgrade, which is why the budget configuration gains about 30 km/h from a 3S pack and a better shell alone.
2. **The budget configuration is limited by the stock motor.** Its 62 W rating allows about 124 W in short bursts, and the
   modelled motor temperature (about 71 °C) is close to the 80 °C guideline. It is not a 100 km/h configuration.
3. **Intermediate and higher-performance configurations reach 100 km/h on paper** (about 109 and about 129 km/h) with margin,
   on 3S only. 4S is not needed and is not recommended (charts: `voltage_vs_speed.png`).
4. **Launches are current-limited, not traction-limited**, at the ESC punch settings used (30-60 A). Raising the current
   limit shortens 0-100 km/h times but increases drivetrain shock loads.
5. Too tall a gear ratio does not help: past about 5 : 1 the 2845 motor runs out of power before reaching its gearing speed
   (`subsystems/drivetrain/gear_ratio_vs_torque_and_speed.png`).

## 5. Limits that the speed model does not include

The model says the **power** for 100 km/h is available. It cannot say the vehicle **survives** or **stays controllable**
at 100 km/h. The following govern above roughly 70 km/h, and none of them is modelled:

* **Tyres.** At 100 km/h an 80 mm tyre turns at about 6,600 rpm. Foam-insert monster-truck tyres balloon (the effective
  diameter grows, raising the speed and the load), lose contact patch and can delaminate. Only belted on-road tyres,
  balanced, are acceptable, and tyre growth is unmeasured.
* **Stability.** A short wheelbase (190 mm, provisional) and a high CG make the truck sensitive to bumps and steering
  inputs. At 100 km/h the minimum turn radius before sliding or rolling is about 90 m+ (`stability_rollover.png`). Lowering
  ride height 8 mm helps a little; it does not create an on-road car.
* **Aerodynamic lift.** Bodies that are close to the ground and not sealed underneath can generate lift and become
  airborne at speed. No lift estimate is made here; the rear wing and a front splitter are the usual mitigations.
* **Drivetrain durability.** Plastic diff gears, dogbones and small bearings in a 62 W truck are being asked to carry
  5-10× the design power. Steady loads are small (about 0.14 N·m per wheel at launch), but impact loads (landing, curb strike,
  wheel hop) are not modelled and are the usual failure.
* **Braking.** Kinetic energy at 100 km/h is about 0.8 kJ, 4× that at 50 km/h. Stopping from 100 km/h at 0.6 g takes about 66 m
  plus about 14 m of reaction distance. The ESC's drag brake on a 4WD truck must be tested progressively.
* **Radio range and latency.** At 100 km/h the truck covers 28 m per second; a 1 s signal drop with no failsafe means
  28 m of uncontrolled travel.

## 6. Failure analysis (summary)

Full table in [safety-and-failure-analysis.md](safety-and-failure-analysis.md). Highest-risk modes:

| Mode | Likelihood at > 80 km/h | Consequence | Mitigation |
|---|---|---|---|
| Tyre ballooning / delamination | high (stock tyres) | loss of control | belted on-road tyres only, balanced, glued |
| Diff gear / dogbone failure | high (stock parts) | sudden yaw, debris | metal gears / CVDs or a different platform |
| Aero lift / flip | medium | vehicle airborne | lower, flat underside, splitter + wing, progressive speed steps |
| Motor / ESC over-temperature | medium (budget) | power cut | ESC thermal cut-off, logging, cool-down between runs |
| LiPo damage | low-medium | fire | LVC 3.3 V/cell, hard case, fireproof bag, never charge unattended |
| Radio loss | low | runaway | failsafe to neutral tested every session; closed area |

## 7. Conclusion: is the original chassis suitable?

* **Up to about 70-80 km/h: yes, with care.** A 3S LiPo (if the ESC label confirms 3S), a streamlined shell and on-road tyres
  get the stock truck into the 70-85 km/h range at a cost of about $95-235 CAD. The stock motor becomes the limit.
* **100 km/h: the power is achievable, the platform is not a good fit.** The intermediate and higher-performance
  configurations show the electrical system can reach 100+ km/h on 3S. But a monster-truck chassis with long-travel
  suspension, a high CG, a short wheelbase and drivetrain parts sized for 62 W is the wrong platform to make that speed
  **safe and repeatable**. The tyres, stability and drivetrain limits in section 5 dominate, and they are not solved by
  printed parts.
* **Recommendation.** Use the DEERC for the budget / intermediate stages and to validate the model with the telemetry
  logger (measured top speed and coast-down). For a genuine 100 km/h attempt, use a purpose-built on-road platform
  (1/10 touring or speed-run chassis with a long wheelbase, low CG, belted tyres, ball diffs or spools, CVDs). The
  motors, ESCs, batteries, telemetry and shell concepts in this repository carry over.

## 8. Limitations and assumptions

* No component was measured and no vehicle was tested. Every result is an estimate.
* Cd values are assumed (no CFD). Frontal areas come from simplified CAD, not a scanned body.
* The stock ratio, tyre size and chassis dimensions are inferred or provisional.
* Motor winding resistance, no-load current and power classes of the upgrade motors are typical values, not datasheet.
* The thermal model is a single node per component with assumed thermal resistance and capacity; treat temperatures as
  trends. The telemetry logger exists to replace them with measurements.
* Prices are Canadian retail estimates (late 2026), not quotes. Compatibility of every commercial part is unverified.

## 9. Next steps

1. Complete the measurement checklist; rebuild with measured values.
2. Fit the telemetry logger; record stock top speed (3 passes each direction) and a coast-down.
3. Run `tools/coastdown_fit.py`; replace assumed Cd A / Crr with measured values (label as MEASURED).
4. Stage the budget upgrade; compare measured vs predicted speed and temperature.
5. Decide on the platform for anything beyond about 80 km/h.
