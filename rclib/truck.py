"""Vehicle assembly (provisional reference chassis + configuration parts + shell) and
frontal-area measurement from the CAD silhouette."""
from __future__ import annotations

import math

import numpy as np

from .geometry import Part, T_translate, T_rot, cq_part
from .vehicle import Config

# ---------------- PROVISIONAL chassis dimensions (mm).  Replace with measured values
# (docs/measurement-checklist.md).  Verified: overall 12 x 8.9 x 4.92 in = 305 x 226 x 125 mm, 1725.6 g.
DIM = dict(wheelbase=190.0, track=188.0, tyre_d=85.0, tyre_w=38.0, rim_d=55.0, plate_L=260.0, plate_W=80.0,
           plate_z=20.0, ground_clear=20.0)


class Vehicle:
    def __init__(self, cfg: Config, shell="baseline", tyre_d=None, tyre_w=None, ride_drop=0.0, title=None):
        self.cfg = cfg
        self.title = title or cfg.title
        self.slug = cfg.key
        self.id = 0
        d = dict(DIM)
        d["tyre_d"] = (tyre_d or cfg.tyre_d * 1000)
        d["tyre_w"] = tyre_w or (38.0 if cfg.key in ("stock", "budget") else 30.0)
        self.d = d
        self.parts: list[Part] = []
        add = self.parts.append
        wb, tr, td, tw = d["wheelbase"], d["track"], d["tyre_d"], d["tyre_w"]
        az = td / 2
        zp = d["plate_z"] - ride_drop
        # ---- stock reference parts (grey).  Layout: diffs on the axles; between them two lanes:
        #      left (+y) battery, right (-y) motor + ESC; servo across the front; towers outboard of the diffs.
        add(cq_part("chassis", "", "stock", "plate", T_translate(0, 0, zp + 1.5), desc="Chassis plate (reference, provisional)",
                    category="chassis", group="chassis", L=d["plate_L"], W=d["plate_W"]))
        top = zp + 3.0
        gb_h = 2 * (az - top) - 1.0
        for nm, x in (("front_diff", wb / 2), ("rear_diff", -wb / 2)):
            sx = 1 if x > 0 else -1
            add(cq_part(nm, "", "stock", "gearbox", T_translate(x, 0, az), desc="Diff / gearbox housing (reference)",
                        category="drivetrain", group="chassis", L=34.0, W=46.0, H=gb_h - 6.0))
            for sy in (1, -1):
                L = tr / 2 - 23 - tw / 2 - 1
                add(cq_part(f"{nm}_dogbone{sy:+d}", "", "stock", "rod", T_translate(x, sy * (23 + L / 2), az) @ T_rot("z", 90),
                            desc="Driveshaft / dogbone (reference)", category="drivetrain", group="chassis", d=6.0, L=L))
                add(cq_part(f"{nm}_arm{sy:+d}", "", "stock", "plate", T_translate(x, sy * (23 + L / 2), top + 2.6),
                            desc="Lower suspension arm (reference)", category="suspension", group="chassis", L=24.0, W=L, t=5.0))
                add(cq_part(f"{nm}_shock{sy:+d}", "", "stock", "shock", T_translate(x + sx * 14, sy * 50, az + 4)
                            @ T_rot("x", sy * 50), desc="Oil-filled aluminium shock (reference, laid down)", category="suspension",
                            group="chassis", L=36.0, d=10.0))
            add(cq_part(f"{nm}_tower", "", "stock", "tower", T_translate(x + sx * 20, 0, az + 2), desc="Shock tower (reference)",
                        category="suspension", group="chassis", W=80.0, H=12.0))
        add(cq_part("centre_shaft", "", "stock", "rod", T_translate(0, 0, az), desc="Centre driveshaft (reference)", category="drivetrain",
                    group="chassis", d=6.0, L=wb - 42))
        add(cq_part("servo", "", "stock", "servo", T_translate(wb / 2 - 33, -26, top + 19) @ T_rot("z", 90),
                    desc="Steering servo (reference, spec unknown)", category="steering", group="chassis"))
        for xw in (wb / 2, -wb / 2):
            for sy in (1, -1):
                add(cq_part(f"tyre{xw:+.0f}{sy:+d}", "", "tire", "tyre", T_translate(xw, sy * tr / 2, az),
                            desc=f"Tyre {td:.0f} x {tw:.0f} ({cfg.tyre})", category="wheels", group="wheels", d=td, w=tw,
                            rim_d=min(d["rim_d"], td - 18)))
                add(cq_part(f"rim{xw:+.0f}{sy:+d}", "", "stock", "rim", T_translate(xw, sy * tr / 2, az), desc="Wheel rim (reference)",
                            category="wheels", group="wheels", d=min(d["rim_d"], td - 18) - 0.2, w=tw - 2))
        # ---- power system
        m = cfg.motor
        can_d, can_L = (36.0, 60.0) if "3660" in m.can else (28.0, 45.0 if "2845" in m.can else 40.0)
        kind_m = "stock" if cfg.motor.name.startswith("Stock") else "commercial"
        mz = top + can_d / 2 + 5.0                              # on the motor mount, 5 mm above the plate
        mx = -wb / 2 + 25 + 3 + can_L / 2
        my = -28.0 if can_d > 30 else -24.0
        add(cq_part("motor", "", kind_m, "motor_can", T_translate(mx, my, mz), desc=m.name,
                    category="power", group="chassis", d=can_d, L=can_L, shaft=m.shaft_mm))
        kind_e = "stock" if cfg.esc.name.startswith("Stock") else "commercial"
        esc_dims = (53.0, 39.5, 37.2) if "MAX10" in cfg.esc.name else (35.0, 31.0, 30.8) if "10BL60" in cfg.esc.name else (40.0, 32.0, 20.0)
        rot_esc = "MAX10" in cfg.esc.name                    # long ESC turned across the chassis to clear the servo
        ex = mx + can_L / 2 + 15 + (esc_dims[1] if rot_esc else esc_dims[0]) / 2
        Resc = T_rot("z", 90) if rot_esc else np.eye(4)
        ey = my - 4.0 if rot_esc else my
        add(cq_part("esc", "", kind_e, "esc_box", T_translate(ex, ey, top + 3.2 + esc_dims[2] / 2) @ Resc, desc=cfg.esc.name, category="power",
                    group="chassis", L=esc_dims[0], W=esc_dims[1], H=esc_dims[2], fan="MAX10" in cfg.esc.name))
        b = cfg.battery
        bd = (70.0, 38.0, 20.0) if b.chem == "Li-ion" else (105.0, 34.0, 26.0) if b.capacity_Ah < 3 else (138.0, 47.0, 25.0)
        bx, by = 0.0, 5.0 + bd[1] / 2 + 2.6
        add(cq_part("battery", "", "commercial" if b.chem == "LiPo" else "stock", "batt_pack", T_translate(bx, by, top + 2.1 + bd[2] / 2),
                    desc=b.name, category="power", group="chassis", L=bd[0], W=bd[1], H=bd[2]))
        # ---- printed upgrade parts
        if cfg.key != "stock":
            add(cq_part("battery_tray", "", "pla", "battery_tray", T_translate(bx, by, top), desc="Battery tray for the LiPo pack",
                        category="mount", group="chassis", L=bd[0], W=bd[1]))
            zt = top + 2.1 + bd[2] + 0.5
            add(cq_part("telemetry", "", "pla", "telemetry_box", T_translate(bx, by, zt), desc="Telemetry box (ESP32 + IMU), low profile",
                        category="telemetry", group="chassis", H=18.0, W=min(46.0, bd[1])))
            add(cq_part("telemetry_lid", "", "pla", "telemetry_lid", T_translate(bx, by, zt + 18), desc="Telemetry box lid",
                        category="telemetry", group="chassis", W=min(46.0, bd[1])))
            add(cq_part("gps_mast", "", "pla", "gps_mast", T_translate(-15, 28, zt + 18 + 4.0), desc="GPS mast (through a 42 mm shell hole)",
                        category="telemetry", group="chassis", h=40.0))
        if cfg.key in ("intermediate", "performance"):
            add(cq_part("fan_mount", "", "pla", "fan_mount", T_translate(mx - can_L / 2 + 1, my, mz) @ T_rot("y", 90) @ T_rot("z", 90),
                        desc=f"Motor fan clamp ({can_d:.0f} mm can) - PETG recommended", category="cooling", group="chassis", can_d=can_d))
            add(cq_part("esc_plate", "", "pla", "esc_plate", T_translate(ex, ey, top) @ Resc, desc="ESC mounting plate", category="mount",
                        group="chassis", L=max(60, esc_dims[0] + 6), W=max(45, esc_dims[1] + 6)))
        if cfg.key == "performance":
            add(cq_part("motor_adapter", "", "pla", "motor_adapter", T_translate(mx + can_L / 2 + 2.5, my, top + 22.6),
                        desc="1/10 motor adapter plate (PETG/alu; MEASURE hole patterns)", category="mount", group="chassis", L=44.0))
        # ---- shell (built nose at -x, so turned round)
        shell_name = cfg.shell if shell is None else shell
        lift = 5.0                                          # body-post height setting above the loft datum
        sh = cq_part("shell", "", "shell", "shell", T_translate(0, 0, lift - ride_drop) @ T_rot("z", 180), desc=f"Body shell: {shell_name}",
                     category="shell", group="shell", shape=shell_name, wb=wb, track=tr, tyre_d=td, tyre_w=tw,
                     axle_z=az + ride_drop - lift,
                     spats=shell_name == "teardrop")
        add(sh)
        if cfg.key == "performance":
            for sy in (1, -1):
                add(cq_part(f"wing_mount{sy:+d}", "", "pla", "wing_mount", T_translate(-wb / 2 - 22, sy * 40, az + 36),
                            desc="Rear wing upright (through the shell)", category="aero", group="chassis"))
            add(cq_part("wing", "", "pla", "wing", T_translate(-wb / 2 - 22 + 6, 0, az + 36 + 45 + 2) @ T_rot("z", 180),
                        desc="Rear wing 180 mm (optional, adds downforce and drag)", category="aero", group="chassis"))
        # exploded vectors
        for p in self.parts:
            c = p.mesh.center_mass
            if p.category == "shell":
                e = (0, 0, 120.0)
            elif p.category == "wheels":
                e = (0, 70.0 * np.sign(c[1]), 0)
            elif p.category in ("power", "telemetry", "cooling", "mount"):
                e = (0, 0, 60.0 + (30 if p.category == "telemetry" else 0))
            elif p.category in ("suspension", "drivetrain"):
                e = (0, 25.0 * np.sign(c[1]), -15.0)
            else:
                e = (0, 0, 0)
            p.explode = e
        self._assign()

    def _assign(self):
        pre = {"pla": "P", "stock": "S", "shell": "B", "commercial": "C", "tire": "T", "electronics": "E"}
        seen = {}
        n = {}
        for p in self.parts:
            k = (p.kind, p.spec)
            if k not in seen:
                n[p.kind] = n.get(p.kind, 0) + 1
                seen[k] = f"{pre[p.kind]}{n[p.kind]:02d}"
            p.pid = seen[k]

    def pose(self, group, s):
        return np.eye(4)

    def parts_at(self, s):
        return [(p, np.eye(4)) for p in self.parts]

    def frontal_area(self, res=1.0):
        """Projected frontal area (m^2) of the whole vehicle seen along x (shapely union of triangles)."""
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        polys = []
        for p in self.parts:
            m = p.mesh
            P = m.vertices[:, [1, 2]]
            for f in m.faces:
                tri = P[f]
                a = 0.5 * abs((tri[1, 0] - tri[0, 0]) * (tri[2, 1] - tri[0, 1]) - (tri[2, 0] - tri[0, 0]) * (tri[1, 1] - tri[0, 1]))
                if a > 1e-4:
                    polys.append(Polygon(tri))
        u = unary_union(polys)
        return u.area / 1e6, u
