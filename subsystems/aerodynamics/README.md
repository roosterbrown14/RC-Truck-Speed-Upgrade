# Aerodynamics

Four body-shell concepts, parametric lofts in `rclib/cadparts.py` (`SHELLS`, `shell`, `shell_half`). Frontal area is
measured from the CAD silhouette of the assembled vehicle; **Cd is assumed** from published ranges (no CFD).

| Shell | Concept | Cd (assumed) | A (CAD, m²) | Drag 100 km/h (N) | Stability | Cooling | Manufacturing |
|---|---|---|---|---|---|---|---|
| baseline | stock-style monster-truck box | 0.90 | 0.0241 | 10.0 | high drag, lifts at speed | open, good | stock polycarbonate |
| streamlined | rounded nose, sloped rear | 0.62 | 0.0187 | 5.4 | better; still open underneath | good | 2 printed halves or vac-formed |
| low_drag | low ellipse section, long tail | 0.48 | 0.0151 | 3.4 | lower CG of body, less lift area | needs a vent over the motor | 2 halves, buck for vac-forming |
| teardrop | teardrop body + wheel spats | 0.38 | 0.0161 | 2.8 | spats sensitive to crosswind | tight: vent + motor fan required | most complex; spats print separately |

![Shells](shell_lineup.png)
![Drag](drag_vs_speed.png)
![Power](power_required_vs_speed.png)

Files: `stl/shell_<name>_<front|rear>_half.stl` (each half < 245 mm), `stl/shell_<name>_full_reference.stl` (not printable
in one piece), `stl/shell_joiner_strip.stl`, matching `step/`. Data: `shells.csv`.

## Print settings

| Part | Material | Orientation | Layer | Walls | Infill | Supports |
|---|---|---|---|---|---|---|
| shell halves | PETG preferred (PLA ok for a buck) | open side down | 0.24 mm | 2 | 0 % | tree supports under the roof only |
| joiner strip | PLA / PETG | flat | 0.2 mm | 3 | 40 % | none |

Printed shells weigh about 120-180 g and shatter in a crash; for running, vacuum-form 0.75 mm polycarbonate over the printed
half as a buck. Shells are 1.2 mm thick and have arch cut-outs, driveshaft slots, post holes on the shock towers, a
42 mm GPS-mast hole and (all) holes for the optional wing uprights.
