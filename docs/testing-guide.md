# Controlled testing procedures

All testing takes place in a **closed area away from pedestrians and public traffic** (see
[safety](safety-and-failure-analysis.md)). Results from these tests are the first **measured** data for this project;
record them in `data/measured/` and label them as measured.

## Equipment

Telemetry logger (`telemetry/`), GPS with clear sky view (>= 6 satellites), IR thermometer, multimeter, scale, tape
measure, cones, logbook. Optional: phone slow-motion video for wheel-speed checks.

## Pre-run checklist (every session)

1. Wheel nuts tight; tyres glued, no cracks; inspect dogbones, diffs, shell clips.
2. Battery: balanced, fully charged, no swelling; connector secure.
3. Radio: range check at 30 m+; **failsafe test** wheels-up (transmitter off → wheels stop < 1 s).
4. ESC: LVC on, thermal cut-off on, brake strength set, punch/current limit as planned.
5. Telemetry: GPS fix >= 6 satellites, SD logging (web page shows "sd 1"), temperatures reading.
6. Area: clear, marshal in place, run line and stopping zone marked.

## Test 1: baseline (stock)

1. Weigh the truck with battery. Complete the measurement checklist.
2. Three passes each direction at full throttle on flat, smooth ground. Average the two directions (cancels wind and
   slope). Compare to the 50 km/h claim and the model (`data/configurations.csv`).
3. Coast-down: reach about 40 km/h, release throttle (brake 0 %), log until stopped. Repeat each direction. Fit with
   `tools/coastdown_fit.py` → measured Cd A and Crr.
4. Record motor / ESC / battery temperature after a 5-minute run session.

## Progressive speed steps (upgrades)

Increase target speed in steps of about 10 km/h. At each step:

1. Two passes each direction at the step's throttle limit (use the transmitter's throttle end-point to cap speed).
2. Inspect: tyres for growth (measure diameter after the run), shell attachment, temperatures, unusual noise.
3. Watch the IMU log: vertical acceleration spikes or yaw oscillation mean stop and fix before the next step.
4. Proceed only if the vehicle tracked straight, the shell stayed down, and temperatures stayed within limits.

Stop the programme at the first step where the truck wanders, lifts at the nose, or a tyre grows visibly. That speed is
the practical limit of the platform in its current form.

## Test 2: thermal soak

Five passes 30 s apart at the configuration's top speed; log temperatures. Compare to
`subsystems/motor-electronics/component_temperatures.png` (estimate). Stop at 80 °C motor / 90 °C ESC.

## Test 3: braking

From 30, 50 and 70 km/h, apply full brake in a straight line. Measure stopping distance with cones and the GPS log.
Confirm stability (no spin) before testing from higher speed.

## Reporting

For each run record: date, location type, temperature, wind, configuration, gearing, battery and charge state, GPS
satellites, top speed each direction, average, temperatures, anything that broke or loosened. Plot logs with
`python tools/plot_log.py runNNN.csv`.
