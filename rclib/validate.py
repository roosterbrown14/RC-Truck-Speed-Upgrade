"""Assembly interference check (manifold3d booleans with an AABB prefilter) for every configuration."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import trimesh

from .truck import Vehicle
from .vehicle import CONFIGS

TOL_MM3 = 1.0
# Intentional pass-throughs: parts that go through holes cut in the shell, and the telemetry lid seated on its box.
ALLOWED = {("telemetry", "telemetry_lid")}   # lid seats on the box rim


def interference(v):
    items = [(p.name, p.mesh) for p in v.parts]
    B = np.array([m.bounds for _, m in items])
    hits, checked = [], 0
    for i in range(len(items)):
        lo, hi = B[i]
        cand = np.where(np.all(B[i + 1:, 0] < hi - 0.05, axis=1) & np.all(B[i + 1:, 1] > lo + 0.05, axis=1))[0] + i + 1
        for j in cand:
            a, b = items[i][0], items[j][0]
            if (a, b) in ALLOWED or (b, a) in ALLOWED:
                continue
            checked += 1
            r = trimesh.boolean.intersection([items[i][1], items[j][1]], engine="manifold")
            vol = abs(r.volume) if len(r.faces) else 0.0
            if vol > TOL_MM3:
                hits.append(dict(a=a, b=b, mm3=round(vol, 1)))
    return dict(pairs_checked=checked, interferences=hits, watertight_parts=int(sum(m.is_watertight for _, m in items)),
                parts=len(items))


def run(out: Path):
    res = {}
    for c in CONFIGS:
        v = Vehicle(c, shell=c.shell, ride_drop=8.0 if c.key == "performance" else 0.0)
        res[c.key] = interference(v)
    out.write_text(json.dumps(res, indent=1))
    return res
