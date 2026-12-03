"""Representative (non-printed) models: commercial components and stock reference parts, per subsystem."""
from __future__ import annotations

from pathlib import Path

import cadquery as cq

from .geometry import CQ, cq_of, mesh_of

ROOT = Path(__file__).resolve().parents[1]

REF = {
    "motor-electronics": [
        ("motor_stock_2840_4000kv", "motor_can", dict(d=28.0, L=40.0, shaft=3.175)),
        ("motor_surpass_2845_3800kv", "motor_can", dict(d=28.0, L=45.0, shaft=3.175)),
        ("motor_hobbywing_3660sl_3700kv", "motor_can", dict(d=36.0, L=60.0, shaft=5.0)),
        ("esc_hobbywing_wp10bl60_g2", "esc_box", dict(L=35.0, W=31.0, H=30.8)),
        ("esc_hobbywing_max10_g2", "esc_box", dict(L=53.0, W=39.5, H=37.2, fan=True)),
        ("battery_3s_2200_lipo", "batt_pack", dict(L=105.0, W=34.0, H=26.0)),
        ("battery_3s_3300_hv_lipo", "batt_pack", dict(L=138.0, W=47.0, H=25.0)),
        ("battery_stock_2s_liion", "batt_pack", dict(L=70.0, W=38.0, H=20.0)),
    ],
    "drivetrain": [
        ("diff_housing_reference", "gearbox", dict(L=34.0, W=46.0, H=38.0)),
        ("dogbone_reference", "rod", dict(d=6.0, L=52.0)),
        ("centre_shaft_reference", "rod", dict(d=6.0, L=148.0)),
    ],
    "wheels-suspension": [
        ("tyre_stock_85x38", "tyre", dict(d=85.0, w=38.0, rim_d=55.0)),
        ("tyre_onroad_80x30", "tyre", dict(d=80.0, w=30.0, rim_d=55.0)),
        ("rim_reference", "rim", dict(d=54.8, w=36.0)),
        ("shock_reference", "shock", dict(L=36.0, d=10.0)),
        ("lower_arm_reference", "plate", dict(L=24.0, W=52.0, t=5.0)),
        ("shock_tower_reference", "tower", dict(W=80.0, H=12.0)),
        ("servo_reference", "servo", {}),
    ],
}


def export_refs():
    out = {}
    for sub, items in REF.items():
        d = ROOT / "subsystems" / sub / "reference-models"
        d.mkdir(parents=True, exist_ok=True)
        for name, b, kw in items:
            spec = CQ(b, **kw)
            mesh_of(spec).export(d / f"{name}.stl")
            cq.exporters.export(cq.Workplane().add(cq_of(spec)), str(d / f"{name}.step"))
            out[name] = sub
    return out
