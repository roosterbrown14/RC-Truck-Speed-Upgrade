# Safety, failure analysis, braking, steering, failsafe and thermal protection

An RC car at 100 km/h carries about 0.8 kJ of kinetic energy, about the same as a 2 kg rock dropped from 40 m. Treat
high-speed runs as a hazardous activity.

## Ground rules

1. Run **only in a closed area** with no pedestrians, animals or public traffic: an empty private lot, a closed track
   or an RC speed-run venue, with permission. Never on public roads, sidewalks or parks in use.
2. Keep everyone **behind the driver** and well back from the run line. No one stands at the end of the run.
3. Two people minimum: driver and spotter/marshal who controls the area and can call a stop.
4. Wear safety glasses. Keep a LiPo fire bag, a bucket of sand and a fire extinguisher nearby.
5. Increase speed in steps (section "Progressive speed steps" in the [testing guide](testing-guide.md)).

## Radio failsafe (mandatory)

The vehicle is controlled only by the commercial 2.4 GHz radio. The ESP32 logger has no connection to throttle or
steering signals.

* Set the receiver failsafe so throttle goes to **neutral (or light brake)** on signal loss. On many ready-to-run
  radios this is fixed to "hold last"; if so, the radio must be replaced with one whose failsafe can be set.
* Test it **every session**, wheels off the ground: run at low throttle, switch the transmitter off, the wheels must
  stop within 1 s.
* Range-check at 30 m+ before the first run of the day.

## Emergency stop

* **Primary**: release the throttle / apply brake. **Secondary**: the failsafe (transmitter off).
* **Hard disconnect**: pull the XT60 battery connector or switch off the ESC. Fit the ESC switch where it can be reached
  without touching the wheels.
* Never reach near spinning wheels or the spur gear with a battery connected.

## Thermal protection

* Enable the ESC's thermal cut-off and low-voltage cut-off (3.3-3.4 V per cell for LiPo).
* Log motor and ESC temperatures with the telemetry DS18B20s. Stop the session if the motor exceeds **80 °C** or the ESC
  exceeds **90 °C**, or if a LiPo is too hot to hold comfortably (about 60 °C).
* Allow 5 minutes between speed runs for the budget configuration (stock 62 W motor is over-driven).

## Braking considerations

* ESC brake strength: start at 25-50 % and test from 30 km/h before using it from higher speed.
* 4WD braking through the diffs can lock the lighter rear end and spin the car; brake in a straight line.
* Budget for stopping distance: from 100 km/h at 0.6 g, about 66 m plus about 14 m reaction distance. The run line plus the
  stopping zone must fit inside the closed area with margin.

## Steering considerations

* Use the transmitter's **steering dual-rate at 30-50 %** for speed runs; full lock at speed flips the truck.
* Steering servo spec is unknown: a weak servo can be back-driven by bump steer at speed. Check servo saver stiffness.
* Set slight toe-in at the front (1-2°) for straight-line stability; this needs the stock arms to permit it.
* Never turn at full speed: lift off first. At 100 km/h the minimum turn radius before sliding or rolling is about 90 m.

## Failure modes and effects (FMEA, qualitative)

Severity (S), occurrence (O), detection (D), 1-5, at speeds above 80 km/h. RPN = S x O x D. Ratings are engineering
judgment, not measured data.

| Component | Failure mode | Effect | S | O | D | RPN | Mitigation |
|---|---|---|---|---|---|---|---|
| Tyres | ballooning, tread separation | loss of control, crash | 5 | 4 | 3 | 60 | belted on-road tyres, glued, balanced; inspect after every run |
| Diff gears | tooth stripping | sudden yaw, stop | 4 | 4 | 2 | 32 | metal gears; inspect; or purpose-built platform |
| Dogbones / cups | pop-out or break | wheel undriven, yaw | 4 | 3 | 2 | 24 | CVDs, cup tightness check |
| Wheel hex / nut | loosening | wheel loss | 5 | 2 | 3 | 30 | nylon locknuts, threadlock where metal-to-metal |
| Body shell | lift, detaches | flip, debris | 4 | 3 | 3 | 36 | body clips on all posts + tape, progressive testing, wing |
| Printed motor adapter | creep / crack | pinion mesh lost, gear strip | 3 | 3 | 3 | 27 | PETG/ASA prototype, then aluminium |
| Printed fan clamp | softens near hot can | fan loss | 2 | 3 | 2 | 12 | PETG, temp logging |
| Motor | over-temperature, demagnetisation | power loss | 3 | 3 | 2 | 18 | temp limit, gearing, cool-down |
| ESC | over-current / thermal cut | sudden power cut | 3 | 2 | 2 | 12 | current limit, thermal cut-off |
| LiPo | over-discharge, puncture | fire | 5 | 2 | 2 | 20 | LVC, hard case, bag, storage charge |
| Radio | signal loss | runaway | 5 | 2 | 1 | 10 | failsafe test, range check, closed area |
| Servo | stripped gears | no steering | 4 | 2 | 2 | 16 | metal-gear servo, dual rate |
| Telemetry | GPS speed spike | wrong record | 1 | 3 | 2 | 6 | spike filter, both-direction averaging |

## PLA use

Printed PLA is only used for low-load, low-temperature parts: battery tray, telemetry box, GPS mast, cable clips,
shell buck. Parts near the motor or carrying motor loads (fan clamp, motor adapter) are specified in PETG / ASA, and
the motor adapter is intended to be replaced by aluminium after fit-checking. No drivetrain or suspension part is
printed. Printed body shells are heavy (PLA about 150 g) and shatter in a crash; a vacuum-formed polycarbonate shell over
the printed buck is the recommended final form.
