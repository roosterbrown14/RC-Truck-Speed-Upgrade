# RC Truck Speed Upgrade: DEERC 1/14 brushless 4x4, 50 km/h toward 100 km/h

An engineering feasibility study of upgrading a commercially available DEERC 1/14 brushless 4x4 monster truck (advertised
about 50 km/h, supplied with two Li-ion packs) toward a **100 km/h design target**. The 100 km/h figure is an engineering
objective, **not a guaranteed or demonstrated speed**.

> **Status: analytical study.** No vehicle has been built, measured or tested for this repository. All speeds,
> temperatures and forces are **estimates from an analytical model**. No CFD, FEA or physical testing was performed.
> Chassis dimensions are **provisional** until the [measurement checklist](docs/measurement-checklist.md) is completed.

![Higher-performance configuration](vehicle/performance/assembled.png)

## Headline results (estimates)

| Configuration | Theoretical gearing speed | **Realistic speed** (band) | Main limit | Upgrade cost (CAD) |
|---|---|---|---|---|
| Stock | 70.8 km/h | **50 km/h** (42-53) | power vs drag | 0 |
| Budget: 3S LiPo, streamlined shell, taller pinion | 128 km/h | **82 km/h** (73-96) | stock 62 W motor heat | about 95 |
| Intermediate: 2845 3800 KV, 60 A ESC, low-drag shell, on-road tyres | 134 km/h | **109 km/h** (101-111) | power vs drag | about 235 |
| Higher performance: 3660 3700 KV, 80 A ESC, 3S HV, teardrop shell | 158 km/h | **129 km/h** (121-131) | power vs drag | about 420 |

**Conclusion:** the electrical power for 100 km/h is achievable on 3S with a good shell. The original monster-truck
chassis, with its tyres, high CG, short wheelbase and 62 W-class drivetrain, is a good platform up to roughly
70-80 km/h, but not for a **safe, repeatable** 100 km/h. That needs a purpose-built on-road platform; the motors, ESCs,
batteries, shells and telemetry here carry over. Full reasoning: [engineering report](docs/engineering-report.md).

## Repository layout

| Path | Contents |
|---|---|
| `rclib/` | Python source: vehicle model (`vehicle.py`), parametric CAD (`cadparts.py`, `truck.py`), charts, drawings, renders, export, validation |
| `vehicle/` | complete assemblies per configuration (STL, renders), exploded assembly, STEP, interactive 3D viewers, mounting layout drawing, chassis reference model |
| `subsystems/aerodynamics/` | 4 shells (printable halves STL/STEP), drag and power charts, `shells.csv` |
| `subsystems/motor-electronics/` | fan clamps, ESC plate, motor adapter, battery trays; commercial reference models; Kv, voltage, thermal charts |
| `subsystems/drivetrain/` | gearing chart, reference models, drivetrain assessment |
| `subsystems/wheels-suspension/` | wheel diameter and stability charts, reference tyres / suspension models |
| `subsystems/chassis-mounting/` | telemetry box, GPS mast, post extensions, wing, cable clips; dimensioned print sheet |
| `electronics/` | power distribution and control diagram, pin table |
| `telemetry/` | ESP32 data-logger firmware (listen-only), wiring diagram, calibration |
| `bom/` | purchased BOMs per configuration (CSV + Markdown) and the manufactured (printed) parts BOM |
| `charts/` | every required comparison chart |
| `data/` | configuration results, sources, CAD validation and interference results |
| `docs/` | vehicle investigation, measurement checklist, engineering report, safety and failure analysis, testing guide, assembly guide |
| `tools/` | `build.py` (regenerate everything), `coastdown_fit.py`, `plot_log.py` |
| `tests/` | pytest suite |

## Charts

| | |
|---|---|
| ![Kv](charts/kv_vs_speed.png) | ![Voltage](charts/voltage_vs_speed.png) |
| ![Gear ratio](charts/gear_ratio_vs_torque_and_speed.png) | ![Drag](charts/drag_vs_speed.png) |
| ![Power](charts/power_required_vs_speed.png) | ![Wheel](charts/wheel_diameter_vs_speed.png) |
| ![Mass](charts/mass_vs_acceleration.png) | ![Temps](charts/component_temperatures.png) |

![Comparison](charts/configuration_comparison.png)

Every chart separates the **theoretical (gearing) speed** from the **realistic speed** limited by power, drag, traction
and motor durability.

## Method in one paragraph

A longitudinal model (motor Kt/Kv with winding, ESC and battery resistance and current limits; drag `0.5 rho Cd A v^2`;
rolling resistance; drivetrain efficiency; 4WD traction limit; lumped thermal nodes) is calibrated to the seller's
50 km/h (2S) and "42+ mph" (3S) claims. Frontal areas come from the CAD silhouettes; Cd values are assumed from
published ranges. Inputs are tagged VERIFIED / INFERRED / ASSUMED in `rclib/vehicle.py`; see
[vehicle investigation](docs/vehicle-investigation.md).

## CAD

* Parametric CadQuery source in `rclib/cadparts.py` (parts) and `rclib/truck.py` (assemblies). Change `DIM` in
  `truck.py` to measured values and run the build.
* Printable parts: individual STL + STEP in each subsystem's `stl/` and `step/`, all checked watertight and within a
  245 mm cube (shells are split into halves).
* Assemblies: `vehicle/<config>/assembled_<config>.stl` plus renders; `vehicle/exploded_performance.*`;
  `vehicle/step/` (STEP assembly); `vehicle/viewer_*.html` (interactive 3D, open in a browser).
* Grey = stock / reference (provisional), purple = commercial upgrade parts, blue = printed, orange = shell.
* Every configuration was checked for part-to-part interference with mesh booleans: `data/interference.json`
  (0 interferences in all four; the telemetry lid seating on its box is the only allowed contact).

## Build and test

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python tools/build.py        # ~5 min: CAD, renders, charts, BOMs, validation
pytest -q
```

Firmware: see [telemetry/README.md](telemetry/README.md) (ESP32 core, compile-checked).

## BOM summary

| Configuration | Purchased (CAD, estimate) | BOM |
|---|---|---|
| Budget | about $95 | [bom/README.md](bom/README.md), `bom/bom_budget.csv` |
| Intermediate | about $235 | `bom/bom_intermediate.csv` |
| Higher performance | about $420 | `bom/bom_performance.csv` |
| Printed parts | a few dollars of filament | [bom/printed_parts.md](bom/printed_parts.md) |

Prices are Canadian retail estimates, not quotes. Compatibility of every part with this truck is **unverified**.

## Safety

Read [safety and failure analysis](docs/safety-and-failure-analysis.md) and the [testing guide](docs/testing-guide.md)
first. Run only in a **closed area away from pedestrians and public traffic**, with a tested radio failsafe, ESC thermal
and low-voltage cut-offs, and progressive speed steps. The commercial 2.4 GHz radio stays the only control link; the
ESP32 only logs data. No PLA is used in drivetrain, steering or suspension parts.

## Limitations

* No physical measurement or test of any kind; every number is an estimate.
* Drag coefficients assumed; no CFD. Lift is not estimated.
* Stock ratio, tyre size, wheelbase, track and mounting patterns are inferred or provisional.
* Tyre growth, drivetrain shock loads, high-speed stability and aero lift are not modelled, and they govern above about 70 km/h.
* Motor winding resistance, no-load current and power classes are typical values; thermal results are trends.

## License

MIT, see [LICENSE](LICENSE).
