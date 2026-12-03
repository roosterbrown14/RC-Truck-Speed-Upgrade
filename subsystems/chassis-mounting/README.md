# Chassis and mounting

Printable non-critical mounts, body attachments and cable management. Dimensions are parametric (`rclib/cadparts.py`)
and **provisional** until the chassis is measured. See `../../vehicle/mounting_layout_performance.png` for positions.

![Printed parts](printed_parts_dimensions.png)

| File | Part | Material | Orientation | Layer | Walls | Infill | Supports |
|---|---|---|---|---|---|---|---|
| telemetry_box | ESP32 + IMU box (sits on the battery) | PLA | open side up | 0.2 | 3 | 20 % | none |
| telemetry_lid | lid | PLA | flat | 0.2 | 3 | 20 % | none |
| gps_mast | GPS antenna mast | PLA | upright | 0.2 | 3 | 30 % | none |
| body_post_extension_20mm | raises the shell on stock posts | PETG | upright | 0.2 | 4 | 60 % | none |
| rear_wing_180mm | optional rear wing | PLA | flat, leading edge down | 0.2 | 2 | 15 % | none |
| rear_wing_upright | wing upright (x2) | PETG | flat | 0.2 | 4 | 40 % | none |
| cable_clip_6mm | cable clip | PLA / PETG | flat | 0.2 | 3 | 60 % | none |

Fasteners: M2 / M3 self-tapping screws, double-sided foam tape, velcro straps. No printed part is used in the drivetrain,
steering or suspension.
