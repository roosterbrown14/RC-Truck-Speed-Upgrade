# Assembly guide (numbered)

Before step 1, complete the [measurement checklist](measurement-checklist.md) and rebuild with measured values. Every
printed part listed here is in a subsystem `stl/` folder; print settings are in that subsystem's README. Disconnect the
battery before any work.

## A. Budget configuration

1. Read the ESC label. **If it does not state 3S (or 2-3S), stop**: the budget configuration needs the intermediate ESC.
2. Print `battery_tray_3s_2200` (PLA, 30 % infill). Check the pack fits with 1 mm clearance; adjust `L`, `W` in
   `rclib/cadparts.py` if not.
3. Fix the tray to the chassis with double-sided tape plus the stock battery strap through the slots.
4. Fit the larger pinion (one or two teeth up). Set gear mesh with a strip of paper between pinion and spur; remove the
   paper; there must be slight backlash.
5. Fit a matching connector to the LiPo if needed (solder, heat-shrink; observe polarity).
6. Print the streamlined shell halves (`subsystems/aerodynamics/stl/shell_streamlined_front_half.stl`, `..._rear_half.stl`)
   and two joiner strips. Bond the halves with the joiners (M2 screws or CA glue). Or vacuum-form polycarbonate over it.
7. Drill the body-post holes to match the measured posts; fit with body clips.
8. Optional: build the telemetry logger (section D).
9. Pre-run checklist and baseline tests (testing guide).

## B. Intermediate configuration (in addition to A)

10. Remove the stock motor and ESC. Note the motor mount hole spacing.
11. Fit the 2845 3800 KV motor; check that its mount pattern matches (expected M3 at 16 / 19 mm, **unverified**). Fit a
    pinion for about 5.4 : 1 total.
12. Print `esc_mounting_plate` (PLA/PETG). Fix the 10BL60 G2 ESC to it with double-sided tape; screw the plate to the
    chassis in the right-hand lane behind the servo (mounting layout drawing).
13. Connect the motor phase wires (any order); if it runs backwards, swap two of them. Connect the receiver lead to
    the throttle channel.
14. Calibrate the ESC throttle range with the transmitter (ESC manual). Program: LiPo, 3S auto, LVC 3.3 V/cell,
    thermal cut-off on, punch / current limit low (about 40 A equivalent) for first runs.
15. Print the `fan_mount_28mm_can` in PETG; clamp it on the rear 12 mm of the motor can; fit a 30 mm 5 V fan.
16. Fit belted on-road tyres (about 80 mm) on wheels with the stock hex; balance with putty.
17. Fit the low-drag shell (as step 6). Cable-manage with `cable_clip_6mm`.

## C. Higher-performance configuration (in addition to B)

18. Print `motor_adapter_3660_to_1-14` in PETG/ASA, 100 % infill. Measure both hole patterns on the real parts and edit
    the adapter before printing the final; replace with an aluminium copy once fit is confirmed.
19. Fit the 3660SL 3700 KV with a 5 mm bore pinion of the stock gear module for about 4.6 : 1.
20. Fit the MAX10 G2 ESC across the chassis on its plate (it is too long to sit in line ahead of the servo).
21. Print `battery_tray_3s_3300_hv`; fit the 3S HV pack.
22. Fit metal diff gears / heavy dogbones if available for the chassis; stiffer springs, lower ride height 8 mm.
23. Fit the teardrop shell with its spats; optional rear wing on two `rear_wing_upright`s through the shell.
24. Progressive speed testing only (testing guide).

## D. Telemetry logger (optional, any configuration)

25. Wire the ESP32, GPS, IMU, 2 x DS18B20, divider and SD module per `telemetry/wiring.png`.
26. Install the Arduino ESP32 core and the libraries (telemetry README); upload `telemetry/firmware/rc_telemetry`.
27. Calibrate the voltage reading (telemetry README).
28. Print `telemetry_box` + `telemetry_lid` (PLA) and `gps_mast`. Mount the box on top of the battery with velcro; the
    GPS mast pokes through the 42 mm hole in the shell for sky view.
29. Tape DS18B20 #0 to the motor can and #1 to the ESC heatsink.
30. Join the Wi-Fi network `rc-telemetry` (change the password in the sketch first) and open `192.168.4.1`.
