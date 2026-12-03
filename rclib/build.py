"""Generate every deliverable: vehicle assemblies, subsystem CAD, renders, drawings, charts, data, BOMs."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

from . import charts, render, drawings, export
from .cadparts import SHELLS, PRINT
from .geometry import CQ, Part, T_translate, cq_of, mesh_of
from .truck import Vehicle, DIM
from .vehicle import CONFIGS, SOURCES

ROOT = Path(__file__).resolve().parents[1]


def _dir(*p):
    d = ROOT.joinpath(*p)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _export_printable(name, builder, out, **kw):
    spec = CQ(builder, **kw)
    m = mesh_of(spec).copy()
    m.apply_translation([-m.bounds.mean(axis=0)[0], -m.bounds.mean(axis=0)[1], -m.bounds[0][2]])
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "step").mkdir(parents=True, exist_ok=True)
    m.export(out / "stl" / f"{name}.stl")
    cq.exporters.export(cq.Workplane().add(cq_of(spec)), str(out / "step" / f"{name}.step"))
    ext = np.sort(m.extents)[::-1]
    return dict(file=name, extents=ext.round(1).tolist(), watertight=bool(m.is_watertight), fits_245=bool(ext.max() <= 245),
                volume_cm3=round(abs(m.volume) / 1000, 1))


class _Sheet:
    """Adapter so drawings.pla_sheet can draw a list of standalone printable parts."""
    def __init__(self, title, slug, parts):
        self.title, self.slug, self.parts, self.id = title, slug, parts, 0


def build_all(log=print):
    rows, validation = [], {}
    # ------------------------------------------------------------------ vehicles
    vdir = _dir("vehicle")
    areas = {}
    vehicles = {}
    for c in CONFIGS:
        v = Vehicle(c, shell=c.shell, ride_drop=8.0 if c.key == "performance" else 0.0)
        vehicles[c.key] = v
        A, _ = v.frontal_area()
        areas[c.shell] = A
        if abs(A - c.area) / c.area > 0.03:
            log(f"  WARNING {c.key}: CAD frontal area {A:.4f} differs from model area {c.area:.4f}; update rclib/vehicle.py")
        sub = _dir("vehicle", c.key)
        export.combined(v, 0.0).export(sub / f"assembled_{c.key}.stl")
        render.render(v, sub / "assembled.png", 0.0, "iso", title=c.title[:80])
        render.render(v, sub / "side.png", 0.0, "front", title=f"{c.key}: side elevation")
        render.render(v, sub / "no_shell.png", 0.0, "iso", title=f"{c.key}: shell hidden", hide={"shell"})
        t, res, P = c.thermal()
        rows.append(dict(key=c.key, title=c.title, motor=c.motor.name, esc=c.esc.name, battery=c.battery.name, ratio=c.ratio,
                         tyre_mm=c.tyre_d * 1000, tyre=c.tyre, shell=c.shell, cd=c.cd, area_m2=round(A, 4), crr=c.crr, eta=c.eta,
                         mass_g=round(c.mass * 1000), gearing_kmh=round(c.gearing_speed(), 1), power_limited_kmh=round(c.top_speed()[0], 1),
                         realistic_kmh=round(c.realistic_speed(), 1), limit=c.limiting_factor(),
                         realistic_low_kmh=round(_band(c, -1), 1), realistic_high_kmh=round(_band(c, +1), 1),
                         P_at_100_W=round(c.power_required(100 / 3.6)), burst_power_W=c.BURST * c.motor.p_class,
                         T_motor=round(float(res["motor"][-1]), 1), T_esc=round(float(res["esc"][-1]), 1),
                         T_battery=round(float(res["battery"][-1]), 1), cost_cad=c.cost_cad, notes=" | ".join(c.notes)))
        log(f"  {c.key}: A={A:.4f} realistic {rows[-1]['realistic_kmh']} km/h")
    # stock reference model + exploded of the performance build
    stock = vehicles["stock"]
    ref = _dir("vehicle", "chassis-reference")
    export.export_part_stls(stock, _dir("vehicle", "chassis-reference", "stl"))
    trimesh.util.concatenate([p.mesh for p in stock.parts if p.group in ("chassis", "wheels")]).export(ref / "chassis_reference.stl")
    perf = vehicles["performance"]
    export.combined(perf, 0.0, explode=1.0).export(vdir / "exploded_performance.stl")
    render.render(perf, vdir / "exploded_performance.png", 0.0, "iso", explode=1.0, title="Higher-performance build, exploded",
                  size=(9, 7))
    export.viewer(perf, vdir / "viewer_performance.html", frames=(0.0,))
    export.viewer(stock, vdir / "viewer_stock.html", frames=(0.0,))
    export.export_step(perf, _dir("vehicle", "step"))
    drawings.general_arrangement(_GA(perf), vdir / "mounting_layout_performance.png")
    # ------------------------------------------------------------------ aerodynamics
    aero = _dir("subsystems", "aerodynamics")
    shells = {}
    for nm in SHELLS:
        kw = dict(wb=DIM["wheelbase"], track=DIM["track"], tyre_d=85.0 if nm in ("baseline", "streamlined") else 80.0,
                  tyre_w=38.0 if nm in ("baseline", "streamlined") else 30.0,
                  axle_z=42.5 if nm in ("baseline", "streamlined") else 40.0 + (8.0 if nm == "teardrop" else 0.0), spats=nm == "teardrop")
        for half in ("front", "rear"):
            shells[f"{nm}_{half}"] = _export_printable(f"shell_{nm}_{half}_half", "shell_half", aero, shape=nm, which=half, **kw)
        mfull = mesh_of(CQ("shell", shape=nm, **kw))
        mfull.export(aero / "stl" / f"shell_{nm}_full_reference.stl")
    shells["joiner"] = _export_printable("shell_joiner_strip", "shell_joiner", aero)
    validation["aero"] = shells
    charts.drag_vs_speed(areas, aero / "drag_vs_speed.png")
    charts.power_vs_speed(aero / "power_required_vs_speed.png")
    for c in CONFIGS:
        pass
    _shell_lineup(vehicles, aero / "shell_lineup.png")
    with open(aero / "shells.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["shell", "Cd_assumed", "frontal_area_m2_CAD", "CdA_m2", "drag_50kmh_N", "drag_100kmh_N", "power_100kmh_W_aero_only"])
        for nm, sp in SHELLS.items():
            A = areas[nm]
            d50 = 0.5 * 1.2 * sp["cd"] * A * (50 / 3.6) ** 2
            d100 = 0.5 * 1.2 * sp["cd"] * A * (100 / 3.6) ** 2
            w.writerow([nm, sp["cd"], round(A, 4), round(sp["cd"] * A, 5), round(d50, 2), round(d100, 2), round(d100 * 100 / 3.6, 1)])
    # ------------------------------------------------------------------ motor & electronics
    me = _dir("subsystems", "motor-electronics")
    validation["motor"] = {
        "fan_mount_28mm": _export_printable("fan_mount_28mm_can", "fan_mount", me, can_d=28.0),
        "fan_mount_36mm": _export_printable("fan_mount_36mm_can", "fan_mount", me, can_d=36.0),
        "esc_plate": _export_printable("esc_mounting_plate", "esc_plate", me),
        "motor_adapter": _export_printable("motor_adapter_3660_to_1-14", "motor_adapter", me),
        "battery_tray_3s2200": _export_printable("battery_tray_3s_2200", "battery_tray", me, L=105.0, W=34.0),
        "battery_tray_3s3300": _export_printable("battery_tray_3s_3300_hv", "battery_tray", me, L=138.0, W=47.0),
    }
    charts.kv_vs_speed(me / "kv_vs_speed.png")
    charts.voltage_vs_speed(me / "voltage_vs_speed.png")
    charts.temperatures(me / "component_temperatures.png")
    # ------------------------------------------------------------------ drivetrain
    dt = _dir("subsystems", "drivetrain")
    charts.gear_ratio(dt / "gear_ratio_vs_torque_and_speed.png")
    # ------------------------------------------------------------------ wheels & suspension
    ws = _dir("subsystems", "wheels-suspension")
    charts.wheel_diameter(ws / "wheel_diameter_vs_speed.png")
    charts.stability(ws / "stability_rollover.png")
    # ------------------------------------------------------------------ chassis & mounting
    cm = _dir("subsystems", "chassis-mounting")
    validation["chassis"] = {
        "telemetry_box": _export_printable("telemetry_box", "telemetry_box", cm),
        "telemetry_lid": _export_printable("telemetry_lid", "telemetry_lid", cm),
        "gps_mast": _export_printable("gps_mast", "gps_mast", cm),
        "post_extension": _export_printable("body_post_extension_20mm", "post_extension", cm),
        "wing": _export_printable("rear_wing_180mm", "wing", cm),
        "wing_mount": _export_printable("rear_wing_upright", "wing_mount", cm),
        "cable_clip": _export_printable("cable_clip_6mm", "cable_clip", cm),
    }
    sheet_parts = []
    x = 0
    for nm, b, kw in (("telemetry_box", "telemetry_box", {}), ("telemetry_lid", "telemetry_lid", {}), ("gps_mast", "gps_mast", {}),
                      ("post_extension", "post_extension", {}), ("wing", "wing", {}), ("wing_mount", "wing_mount", {}),
                      ("cable_clip", "cable_clip", {}), ("fan_mount", "fan_mount", {}), ("esc_plate", "esc_plate", {}),
                      ("motor_adapter", "motor_adapter", {}), ("battery_tray", "battery_tray", dict(L=105.0, W=34.0))):
        p = Part(nm, f"P{len(sheet_parts) + 1:02d}", "pla", CQ(b, **kw), np.eye(4), desc=nm.replace("_", " "))
        p.print_settings = PRINT.get(b, {})
        sheet_parts.append(p)
    drawings.pla_sheet(_Sheet("Printable upgrade parts", "PRT", sheet_parts), cm / "printed_parts_dimensions.png")
    # ------------------------------------------------------------------ overall charts, data
    ch = _dir("charts")
    charts.comparison(ch / "configuration_comparison.png", rows)
    charts.mass_vs_accel(ch / "mass_vs_acceleration.png")
    for src, dst in ((me / "kv_vs_speed.png", "kv_vs_speed.png"), (me / "voltage_vs_speed.png", "voltage_vs_speed.png"),
                     (dt / "gear_ratio_vs_torque_and_speed.png", "gear_ratio_vs_torque_and_speed.png"),
                     (aero / "drag_vs_speed.png", "drag_vs_speed.png"), (aero / "power_required_vs_speed.png", "power_required_vs_speed.png"),
                     (ws / "wheel_diameter_vs_speed.png", "wheel_diameter_vs_speed.png"),
                     (me / "component_temperatures.png", "component_temperatures.png")):
        (ch / dst).write_bytes(src.read_bytes())
    dd = _dir("data")
    with open(dd / "configurations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (dd / "configurations.json").write_text(json.dumps(rows, indent=1))
    (dd / "sources.json").write_text(json.dumps(SOURCES, indent=1))
    (dd / "validation.json").write_text(json.dumps(validation, indent=1))
    write_boms(rows)
    write_printed_bom(validation)
    return rows, validation


def _band(c, sgn):
    """Realistic speed with pessimistic (sgn=-1) or optimistic (+1) values of the uncertain inputs."""
    from dataclasses import replace
    f = 1.3 if sgn < 0 else 0.7
    b = replace(c.battery, r_cell=c.battery.r_cell * (2.0 if sgn < 0 else 1.0))
    cc = c.variant(cd=c.cd * f, crr=c.crr * f, eta=c.eta - 0.05 * (1 if sgn < 0 else -1), battery=b)
    return cc.realistic_speed()


class _GA:
    """Minimal model for the mounting-layout drawing (top + side views with dimensions)."""
    def __init__(self, v):
        self.parts = v.parts
        self.title = v.title
        self.slug = "performance"
        self.d = v.d

    def parts_at(self, s):
        return [(p, np.eye(4)) for p in self.parts]


def _shell_lineup(vehicles, path):
    import matplotlib.pyplot as plt
    from .render import collect, draw
    fig = plt.figure(figsize=(16, 4.4), dpi=110)
    for k, c in enumerate(CONFIGS):
        ax = fig.add_subplot(1, 4, k + 1, projection="3d")
        polys, cols = collect(vehicles[c.key], 0.0)
        draw(ax, polys, cols)
        ax.view_init(18, -60)
        ax.set_title(f"{c.shell}", fontsize=10)
    fig.subplots_adjust(0, 0, 1, 0.92, 0.0, 0.0)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


BOM = {
    "budget": [
        ("U01", "3S LiPo pack", "11.1 V 2200 mAh 50C hard-case LiPo (fits the measured tray), XT60 or matching connector", 2, 32.0, "Amazon.ca / hobby shop",
         "Verify the stock ESC accepts 3S on its label before use"),
        ("U02", "LiPo charger", "Balance charger 2-4S, 50 W (e.g. ISDT/ToolkitRC class)", 1, 45.0, "Amazon.ca", "Never charge unattended; LiPo bag"),
        ("U03", "Pinion gear", "One or two teeth larger than stock, same module and bore (MEASURE)", 1, 8.0, "Amazon.ca / DEERC parts", "Check mesh with paper"),
        ("U04", "Streamlined shell", "Printed (2 halves + joiner) or vacuum-formed polycarbonate from the printed buck", 1, 3.0, "printed", "PLA ~150 g: heavy; PETG or Lexan preferred"),
        ("U05", "Telemetry kit", "ESP32 DevKit + MPU-6050 + 2 x DS18B20 + voltage divider", 1, 25.0, "Amazon.ca", "Optional; logging only"),
        ("U06", "GPS module", "u-blox NEO-M8N (10 Hz) with antenna", 1, 25.0, "Amazon.ca", "Speed measurement"),
    ],
    "intermediate": [
        ("U01", "Motor", "Surpass Hobby KK2845 3800KV sensorless (3.175 mm shaft; M3 at 16/19 mm per listings: MEASURE stock mount)", 1, 35.0, "Amazon.ca / HobbyKing", SOURCES["surpass_kk2845_5900"]),
        ("U02", "ESC", "Hobbywing QuicRun WP 10BL60 G2 (60 A, 2-3S, waterproof)", 1, 70.0, "Hobbywing dealers", SOURCES["hw_wp10bl60g2"]),
        ("U03", "3S LiPo pack", "11.1 V 2200 mAh 50C hard case", 2, 32.0, "Amazon.ca", ""),
        ("U04", "On-road tyres", "Belted on-road / speed-run tyres, ~80 mm, on wheels with the stock hex (MEASURE hex size)", 4, 9.0, "hobby shop", "Belted tyres resist ballooning"),
        ("U05", "Pinion + spur", "Gearing for ~5.4:1 total in the stock module (MEASURE)", 1, 15.0, "DEERC parts / generic", ""),
        ("U06", "Motor fan", "30 x 30 x 10 mm 5 V fan + printed clamp", 1, 6.0, "Amazon.ca", ""),
        ("U07", "Charger + telemetry + GPS", "as budget", 1, 95.0, "", ""),
        ("U08", "Low-drag shell", "printed buck -> vacuum-formed 0.75 mm polycarbonate, or printed PETG", 1, 12.0, "printed / Lexan sheet", ""),
    ],
    "performance": [
        ("U01", "Motor", "Hobbywing QuicRun 3660SL G2 3700KV (2-3S, 5 mm shaft, ~250 g)", 1, 75.0, "Hobbywing dealers", SOURCES["hw_3660sl_3700"]),
        ("U02", "ESC", "Hobbywing EzRun MAX10 G2 80 A (2-3S, 120 g, fan)", 1, 110.0, "Hobbywing dealers", SOURCES["hw_max10g2"]),
        ("U03", "3S HV LiPo", "11.4 V 3300 mAh 60C HV hard case", 2, 55.0, "Amazon.ca", "Larger tray printed"),
        ("U04", "Motor adapter", "Printed PETG/ASA prototype, then aluminium plate (MEASURE both patterns)", 1, 15.0, "local machine shop", ""),
        ("U05", "Pinion", "5 mm bore pinion in the stock module (MEASURE module)", 1, 10.0, "", ""),
        ("U06", "Metal diff gears + CVD/heavy dogbones", "Upgrade if available for this chassis; otherwise a purpose-built platform", 1, 60.0, "DEERC parts / aftermarket", "Unverified availability"),
        ("U07", "Balanced belted on-road tyres", "~80 mm, pre-glued, balanced with putty", 4, 12.0, "hobby shop", ""),
        ("U08", "Shocks / springs", "Stiffer springs + thicker oil, lowered ride height 8 mm", 1, 25.0, "", ""),
        ("U09", "Charger + telemetry + GPS + teardrop shell + wing", "", 1, 110.0, "", ""),
    ],
}


def write_boms(rows):
    out = _dir("bom")
    cols = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)", "Total cost (CAD)",
            "Supplier", "Product link", "Manufacturing / purchasing notes"]
    md_all = ["# Upgrade bills of materials\n", "Canadian retail **estimates** (late 2026), not quotes. Product links are given only "
              "where a manufacturer / retailer page was actually read for the spec (not for price). **Compatibility with the DEERC "
              "1611 is NOT verified for any part**: complete the [measurement checklist](../docs/measurement-checklist.md) first.\n"]
    for key, items in BOM.items():
        total = sum(q * u for (_, _, _, q, u, _, _) in items)
        md_all += [f"## {key.capitalize()} configuration (about ${total:.0f} CAD)\n", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        with open(out / f"bom_{key}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for (pid, comp, desc, q, u, sup, note) in items:
                link = note if note.startswith("http") else ""
                notes = "" if note.startswith("http") else note
                r = [pid, comp, desc, "-", "-", q, f"{u:.2f}", f"{q * u:.2f}", sup, link, notes]
                w.writerow(r)
                md_all.append("| " + " | ".join(str(x) for x in r) + " |")
        md_all.append("")
        md_all.append("Printed parts for this build: see the subsystem folders (`stl/`, `step/`); print settings in each subsystem README.\n")
    md_all += ["## Manufactured parts\n", "Printed parts are listed separately in [printed_parts.md](printed_parts.md) / `bom_printed.csv`.\n",
               "## Compatibility requirements\n",
               "* ESC: rated for the pack's cell count (2-3S here); LVC and thermal cut-off programmable.",
               "* Motor: shaft diameter matches an available pinion of the stock gear module; mount pattern matches (or adapter).",
               "* Pinion / spur: same module (MEASURE); the motor slot must allow the new centre distance.",
               "* Battery: fits the measured tray with 1 mm clearance; connector matches the ESC; C rating x capacity >= 1.5x ESC limit.",
               "* Tyres / wheels: stock hex size (MEASURE); outside diameter changes the effective ratio.\n",
               "## Alternatives\n",
               "* Motor: other 2845 KVs (3100-4400) trade speed for heat; Hobbywing 3652SL (shorter 1/10 can) instead of 3660SL.",
               "* ESC: any 60-80 A 2-3S sensorless car ESC with a programmable LVC and a temperature cut-off.",
               "* Batteries: keep 3S. The verified ESCs / motors here are rated 2-3S; 4S needs a 2-4S ESC (e.g. Hobbywing MAX10 G2S 140A, "
               "2-4S per its listing) **and** a 4S-rated motor, and pushes the drivetrain far beyond its design.",
               "* Shell: vacuum-form 0.75 mm polycarbonate over the printed buck (lighter, safer in a crash than printed PLA)."]
    (out / "README.md").write_text("\n".join(md_all) + "\n")


PRINTED_USE = {
    "fan_mount_28mm": ("intermediate", "PETG"), "fan_mount_36mm": ("performance", "PETG"), "esc_plate": ("intermediate, performance", "PLA/PETG"),
    "motor_adapter": ("performance", "PETG/ASA (then aluminium)"), "battery_tray_3s2200": ("budget, intermediate", "PLA"),
    "battery_tray_3s3300": ("performance", "PLA"), "telemetry_box": ("all (optional)", "PLA"), "telemetry_lid": ("all (optional)", "PLA"),
    "gps_mast": ("all (optional)", "PLA"), "post_extension": ("as needed", "PETG"), "wing": ("performance (optional)", "PLA"),
    "wing_mount": ("performance (optional)", "PETG"), "cable_clip": ("all", "PLA/PETG"), "joiner": ("all printed shells", "PLA/PETG"),
}


def write_printed_bom(validation):
    """Manufactured (printed) parts BOM, separate from the purchased BOMs.  Mass from CAD volume x infill estimate."""
    out = _dir("bom")
    cols = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)", "Total cost (CAD)",
            "Supplier", "Product link", "Manufacturing / purchasing notes"]
    rows = []
    n = 0
    for grp, d in validation.items():
        for key, r in d.items():
            n += 1
            if key.startswith(("baseline", "streamlined", "low_drag", "teardrop")):
                use, mat = (key.rsplit("_", 1)[0] + " shell", "PETG / PLA")
            else:
                use, mat = PRINTED_USE.get(key, ("", "PLA"))
            solid_frac = 0.55 if "shell" in use or key == "joiner" else 0.45
            mass = r["volume_cm3"] * (1.0 if key.startswith(("baseline", "streamlined", "low_drag", "teardrop")) else solid_frac) * 1.24
            cost = mass * 0.03                                         # ~$30 CAD / kg filament
            qty = 2 if key in ("wing_mount", "joiner") else 1
            rows.append([f"M{n:02d}", r["file"], f"Printed part, used in: {use}", " x ".join(f"{x:.0f}" for x in r["extents"]), mat, qty,
                         f"{cost:.2f}", f"{cost * qty:.2f}", "printed in-house", "", f"~{mass:.0f} g; watertight {r['watertight']}; "
                         f"fits 245 mm: {r['fits_245']}; settings in subsystem README"])
    with open(out / "bom_printed.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    md = ["# Manufactured (printed) parts BOM\n", "Filament cost at ~$30 CAD/kg; mass estimated from CAD volume (solid shell walls, "
          "~45 % effective fill for other parts). Not every part is needed for every configuration (see 'used in').\n",
          "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    (out / "printed_parts.md").write_text("\n".join(md) + "\n")
    return rows
