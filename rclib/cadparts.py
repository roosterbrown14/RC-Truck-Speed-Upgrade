"""CadQuery builders: provisional chassis reference parts, four aero shells, printable upgrade parts.

Axes: x forward, y left, z up, ground at z = 0.  All mm.
Every chassis dimension is PROVISIONAL (see docs/measurement-checklist.md): change the
defaults in rclib/truck.py once the real truck has been measured.
"""
from __future__ import annotations

import math

import cadquery as cq

PRINT = {
    "fan_mount": dict(orientation="ring flat", supports="none", infill_pct=40, material="PETG preferred (near a hot motor); PLA only for testing"),
    "battery_tray": dict(orientation="flat", supports="none", infill_pct=30),
    "esc_plate": dict(orientation="flat", supports="none", infill_pct=40),
    "motor_adapter": dict(orientation="flat", supports="none", infill_pct=100, material="PETG/ASA or aluminium (motor mount is load-bearing): PLA prototype only"),
    "telemetry_box": dict(orientation="open side up", supports="none", infill_pct=20),
    "telemetry_lid": dict(orientation="flat", supports="none", infill_pct=20),
    "gps_mast": dict(orientation="upright", supports="none", infill_pct=30),
    "post_extension": dict(orientation="upright", supports="none", infill_pct=60),
    "wing": dict(orientation="flat, leading edge down", supports="none", infill_pct=15),
    "wing_mount": dict(orientation="flat", supports="none", infill_pct=40),
    "cable_clip": dict(orientation="flat", supports="none", infill_pct=60),
    "shell_half": dict(orientation="open side down, vase-like perimeters (2 walls)", supports="tree supports under the roof only", infill_pct=0,
                       layer_mm=0.24, walls=2),
    "shell_joiner": dict(orientation="flat", supports="none", infill_pct=40),
}


def box(lx, ly, lz, x=0.0, y=0.0, z=0.0):
    return cq.Workplane("XY").box(lx, ly, lz).translate((x, y, z))


def cyl_y(r, L, x=0.0, z=0.0, y=0.0):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(L / 2, both=True).translate((0, y, 0))


def cyl_x(r, L, y=0.0, z=0.0, x=0.0):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(L / 2, both=True).translate((x, 0, 0))


def cyl_z(r, L, x=0.0, y=0.0, z0=0.0):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(L).translate((0, 0, z0))


# ------------------------------------------------------------------ reference (stock / commercial) parts
def tyre(d=85.0, w=38.0, rim_d=55.0):
    t = cyl_y(d / 2, w).edges().fillet(min(8.0, w / 3))
    return t.cut(cyl_y(rim_d / 2 - 0.1, w + 2))


def rim(d=55.0, w=36.0):
    r = cyl_y(d / 2, w).cut(cyl_y(d / 2 - 3, w - 6))
    return r.union(cyl_y(6.0, w - 2))


def plate(L=260.0, W=80.0, t=3.0):
    return box(L, W, t).edges("|Z").fillet(8)


def gearbox(L=50.0, W=46.0, H=36.0):
    return box(L, W, H).edges("|Y").fillet(6)


def motor_can(d=28.0, L=40.0, shaft=3.175):
    m = cyl_x(d / 2, L).edges().chamfer(1.0)
    return m.union(cyl_x(shaft / 2, 14, x=L / 2 + 7))


def esc_box(L=40.0, W=32.0, H=20.0, fan=False):
    e = box(L, W, H).edges("|Z").fillet(3)
    if fan:
        e = e.union(box(30, 30, 8, z=H / 2 + 4))
    return e


def batt_pack(L=70.0, W=38.0, H=20.0):
    return box(L, W, H).edges().chamfer(1.5)


def servo(L=40.0, W=20.0, H=38.0):
    return box(L, W, H).union(box(54, W, 2.5, z=H / 2 - 8))


def shock(L=60.0, d=10.0):
    s = cyl_z(d / 2, L * 0.6).union(cyl_z(1.6, L * 0.45, z0=L * 0.55))
    return s.translate((0, 0, -L / 2))


def rod(d=6.0, L=100.0):
    return cyl_x(d / 2, L)


def tower(W=150.0, H=55.0, t=4.0):
    return box(t, W, H).edges("|X").fillet(min(10.0, H / 2 - 1))


# ------------------------------------------------------------------ aero shells
def _section(w, h, z0, kind, r=6.0):
    """2-D section (in a YZ workplane at a given x) - returns a closed wire builder."""
    return (w, h, z0, kind, r)


def _loft(stations, kind):
    """stations: list of (x, width, height, z_bottom).  kind: 'rect' (rounded box) or 'ellipse' (half-ellipse dome)."""
    wires = None
    wp = None
    solid = None
    profs = []
    for (x, w, h, zb) in stations:
        pl = cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
        w2 = cq.Workplane(pl)
        if kind == "rect":
            r = min(w, h) * 0.22
            prof = w2.center(0, zb + h / 2).rect(w, h).val()
            prof = cq.Workplane(pl).center(0, zb + h / 2).sketch().rect(w, h).vertices().fillet(r).finalize().val() if False else prof
        else:
            pts = []
            n = 24
            for k in range(n + 1):
                a = math.pi * k / n
                pts.append((w / 2 * math.cos(a), zb + h * math.sin(a)))
            prof = cq.Workplane(pl).polyline(pts).close().val()
        profs.append(prof)
    return cq.Solid.makeLoft(profs, True)


SHELLS = {
    # x stations (front -> rear), width, height, bottom z; kind
    "baseline": dict(kind="rect", st=[(-150, 150, 35, 48), (-95, 205, 48, 48), (-30, 205, 70, 48), (10, 190, 77, 48),
                                     (60, 200, 60, 48), (150, 205, 50, 48)],
                     label="Baseline monster-truck shell (stock-like cab + bed)", cd=0.90),
    "streamlined": dict(kind="ellipse", st=[(-152, 120, 14, 50), (-110, 190, 40, 46), (-40, 205, 66, 44), (30, 200, 68, 44),
                                           (100, 196, 52, 46), (152, 170, 34, 50)],
                        label="Streamlined truggy shell (rounded nose, closed bed, tapered tail)", cd=0.62),
    "low_drag": dict(kind="ellipse", st=[(-155, 170, 22, 36), (-110, 196, 44, 34), (-40, 200, 54, 34), (40, 196, 58, 34),
                                        (110, 186, 54, 36), (155, 160, 42, 40)],
                     label="Low-drag wedge (on-road conversion: lower body, long smooth roof)", cd=0.48),
    "teardrop": dict(kind="ellipse", st=[(-158, 70, 24, 34), (-120, 160, 50, 32), (-60, 194, 58, 30), (0, 196, 60, 30),
                                        (70, 180, 56, 30), (130, 140, 48, 32), (165, 70, 26, 36)],
                     label="Teardrop body with wheel spats (lowest drag; on-road only)", cd=0.38),
}


def shell(shape="baseline", t=1.2, wb=190.0, track=188.0, tyre_d=85.0, tyre_w=38.0, axle_z=42.5, arches=True, spats=False):
    sp = SHELLS[shape]
    outer = _loft(sp["st"], sp["kind"])
    inner_st = [(x, max(w - 2 * t, 4), max(h - t, 2), zb - 0.01) for (x, w, h, zb) in sp["st"]]
    inner_st[0] = (inner_st[0][0] + t, *inner_st[0][1:])
    inner_st[-1] = (inner_st[-1][0] - t, *inner_st[-1][1:])
    inner = _loft(inner_st, sp["kind"])
    s = cq.Workplane().add(outer).cut(cq.Workplane().add(inner))
    if arches:
        for xa in (wb / 2, -wb / 2):
            for ya in (track / 2, -track / 2):
                s = s.cut(cyl_y(tyre_d / 2 + 5, tyre_w + 30, x=xa, z=axle_z, y=ya))
    if spats:
        for xa in (wb / 2, -wb / 2):
            for sy in (1, -1):
                pod = cq.Workplane("XZ").ellipse(tyre_d * 0.62 + t, tyre_d * 0.5 + 6 + t).extrude(tyre_w / 2 + 6, both=True).translate((xa, sy * track / 2, axle_z))
                pod = pod.cut(cq.Workplane("XZ").ellipse(tyre_d * 0.62, tyre_d * 0.5 + 6).extrude(tyre_w / 2 + 6 - t, both=True)
                              .translate((xa, sy * track / 2, axle_z)))
                pod = pod.cut(box(tyre_d * 1.5, tyre_w + 20, tyre_d, x=xa, y=sy * track / 2, z=axle_z - tyre_d / 2 - 6))
                s = s.union(pod)
    if arches:
        for xa in (wb / 2, -wb / 2):
            s = s.cut(box(34, track - tyre_w, 22, x=xa, z=axle_z))      # side slots for driveshafts / arms
    # body-post holes
    for xp in (wb / 2 + 20, -wb / 2 - 20):                    # body posts on the shock towers
        s = s.cut(cyl_z(3.5, 200, x=xp, y=0, z0=0))
    # shell is built nose at -x and turned 180 deg in the vehicle, so vehicle (x, y) -> builder (-x, -y)
    s = s.cut(cyl_z(21.0, 200, x=15, y=-28, z0=0))          # 42 mm GPS-mast hole (vehicle x=-15, y=+28)
    for sy in (1, -1):
        s = s.cut(box(14.0, 7.0, 200, x=wb / 2 + 22, y=-sy * 40 - 0.0, z=100))  # wing-upright slots (vehicle rear)
    return s


def shell_half(shape="baseline", which="front", split_x=0.0, **kw):
    s = shell(shape, **kw)
    keep = box(400, 400, 400, x=(200 + split_x) if which == "rear" else (split_x - 200), z=100)
    return s.intersect(keep)


def shell_joiner(L=60.0, W=12.0, t=1.6):
    return box(W, L, t).edges("|Z").fillet(2).cut(cyl_z(1.2, 5, x=0, y=L / 2 - 6, z0=-3)).cut(cyl_z(1.2, 5, x=0, y=-L / 2 + 6, z0=-3))


# ------------------------------------------------------------------ printable upgrade parts
def fan_mount(can_d=28.0, fan=30.0, t=3.0, h=12.0):
    """Clamp ring round the motor can (axis Z) with a 30 mm fan frame standing beside it (fan blowing
    across the can).  Clamp screw M3 through the ears."""
    ring = cq.Workplane("XY").circle(can_d / 2 + 3).circle(can_d / 2 + 0.2).extrude(h)
    ring = ring.cut(box(can_d + 8, 2.0, h + 2, x=-(can_d / 2), z=h / 2))            # clamp slit
    for sy in (-1, 1):
        ring = ring.union(box(8, 4, h, x=-(can_d / 2 + 4), y=sy * 3.0, z=h / 2))
    ring = ring.cut(cyl_y(1.6, 20, x=-(can_d / 2 + 5), z=h / 2))
    x0 = can_d / 2 + 2.5
    frame = box(t, fan + 4, fan + 4, x=x0 + t / 2, z=(fan + 4) / 2)
    frame = frame.cut(cyl_x(fan / 2 - 1, t + 2, x=x0 + t / 2, z=(fan + 4) / 2))
    for sy in (-1, 1):
        for sz in (-1, 1):
            frame = frame.cut(cyl_x(1.6, t + 2, x=x0 + t / 2, y=sy * (fan / 2 - 3), z=(fan + 4) / 2 + sz * (fan / 2 - 3)))
    return ring.union(frame)


def battery_tray(L=110.0, W=38.0, wall=2.4, h=12.0):
    tr = box(L + 2 * wall, W + 2 * wall, h + 2, z=(h + 2) / 2).cut(box(L, W, h + 2, z=h / 2 + 2))
    for x in (-L / 4, L / 4):
        tr = tr.cut(box(22, W + 10, 3, x=x, z=1.5 + 0.01))                        # strap slots
        tr = tr.cut(cyl_z(1.7, 5, x=x, y=0, z0=-1))
    return tr


def esc_plate(L=60.0, W=45.0, t=3.0):
    p = box(L, W, t, z=t / 2).edges("|Z").fillet(4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cyl_z(1.7, t + 2, x=sx * (L / 2 - 5), y=sy * (W / 2 - 5), z0=-1))
        p = p.cut(box(4, 14, t + 2, x=sx * (L / 2 - 14), z=t / 2))                 # tie-wrap slots
    return p


def motor_adapter(hole_pcd=25.0, bore=12.0, slots=(16.0, 19.0), t=4.0, L=55.0, W=45.0):
    """Adapter plate between a 36 mm motor face (pattern hole_pcd, MEASURE/VERIFY) and the stock
    28 mm-class motor mount slots (16 / 19 mm, MEASURE)."""
    p = box(t, W, L, x=0, z=0).edges("|X").fillet(4)
    p = p.cut(cyl_x(bore / 2, t + 2))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p = p.cut(cyl_x(1.65, t + 2, y=hole_pcd / 2 * math.cos(a), z=hole_pcd / 2 * math.sin(a)))
    for s in slots:
        for sy in (-1, 1):
            p = p.cut(cyl_x(1.65, t + 2, y=sy * s / 2, z=-L / 2 + 8))
    return p


def telemetry_box(L=72.0, W=46.0, H=26.0, wall=1.8):
    b = box(L, W, H, z=H / 2).edges("|Z").fillet(4).cut(box(L - 2 * wall, W - 2 * wall, H, z=H / 2 + wall))
    b = b.cut(cyl_x(3.5, 10, x=L / 2, z=H / 2)).cut(cyl_x(3.5, 10, x=-L / 2, z=H / 2))           # cable glands
    for sx in (-1, 1):
        b = b.union(box(10, W + 14, 2.4, x=sx * (L / 2 - 8), z=1.2)).cut(cyl_z(1.7, 5, x=sx * (L / 2 - 8), y=W / 2 + 4, z0=-1)) \
             .cut(cyl_z(1.7, 5, x=sx * (L / 2 - 8), y=-W / 2 - 4, z0=-1))
    return b


def telemetry_lid(L=72.0, W=46.0, t=1.8):
    return box(L, W, t, z=t / 2).edges("|Z").fillet(4).union(box(L - 4.0, W - 4.0, 2.0, z=t + 1.0)).cut(box(L - 8, W - 8, 4, z=t + 2))


def gps_mast(h=60.0, d=10.0, plate=28.0):
    return cyl_z(d / 2, h).union(box(plate, plate, 2.4, z=h + 1.2)).union(box(26, 26, 3, z=1.5)).cut(cyl_z(1.7, 5, x=9, y=9, z0=-1)).cut(
        cyl_z(1.7, 5, x=-9, y=-9, z0=-1))


def post_extension(d=8.0, h=20.0, bore=5.2):
    return cyl_z(d / 2, h).cut(cyl_z(bore / 2, 10, z0=-0.1)).cut(cyl_z(1.6, h, z0=h - 12))


def wing(span=180.0, chord=45.0, t=6.0):
    pts = []
    for k in range(21):
        xk = chord * (1 - math.cos(math.pi * k / 20)) / 2
        yt = 5 * t / 6 * (0.2969 * math.sqrt(max(xk / chord, 0)) - 0.126 * xk / chord - 0.3516 * (xk / chord) ** 2
                          + 0.2843 * (xk / chord) ** 3 - 0.1015 * (xk / chord) ** 4) * chord / chord * 1.2
        pts.append((xk, yt + 0.02 * xk))
    lower = [(x, -y * 0.4 + 0.02 * x) for (x, y) in pts[::-1]]
    prof = cq.Workplane("XZ").polyline(pts + lower[1:-1]).close().extrude(span / 2, both=True)
    end = box(chord + 6, 2.4, 22, x=chord / 2, z=3)
    return prof.union(end.translate((0, span / 2, 0))).union(end.translate((0, -span / 2, 0)))


def wing_mount(h=45.0, t=4.0, w=12.0):
    m = box(w, t, h, z=h / 2).union(box(w, 18, 3, y=7, z=1.5))
    return m.cut(cyl_y(1.6, 20, z=h - 6)).cut(cyl_z(1.7, 5, y=10, z0=-1))


def cable_clip(d=6.0, w=8.0):
    c = cq.Workplane("XZ").circle(d / 2 + 1.6).circle(d / 2).extrude(w / 2, both=True).translate((0, 0, d / 2 + 1.6))
    c = c.cut(box(d * 0.7, w + 2, d, z=d + 2.5))
    return c.union(box(16, w, 2, z=1)).cut(cyl_z(1.6, 4, x=6, z0=-1))
