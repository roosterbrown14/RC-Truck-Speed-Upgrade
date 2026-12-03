import json
from pathlib import Path

import numpy as np
import pytest
import trimesh

from rclib.geometry import CQ, mesh_of
from rclib.cadparts import SHELLS

ROOT = Path(__file__).resolve().parents[1]
PRINTABLE = [("fan_mount", {}), ("fan_mount", {"can_d": 36.0}), ("esc_plate", {}), ("motor_adapter", {}), ("battery_tray", {}),
             ("telemetry_box", {}), ("telemetry_lid", {}), ("gps_mast", {}), ("post_extension", {}), ("wing", {}),
             ("wing_mount", {}), ("cable_clip", {}), ("shell_joiner", {})]


@pytest.mark.parametrize("b,kw", PRINTABLE, ids=[p[0] + str(p[1]) for p in PRINTABLE])
def test_printable_parts_are_watertight_and_fit(b, kw):
    m = mesh_of(CQ(b, **kw))
    assert m.is_watertight
    assert m.extents.max() <= 245.0


@pytest.mark.parametrize("name", list(SHELLS))
def test_shell_halves_fit_printer(name):
    for half in ("front", "rear"):
        m = mesh_of(CQ("shell_half", shape=name, which=half, spats=name == "teardrop"))
        assert m.extents.max() <= 245.0, (name, half, m.extents)
        assert m.volume > 0


def test_exported_stls_valid():
    stls = list(ROOT.glob("subsystems/*/stl/*.stl"))
    if not stls:
        pytest.skip("run tools/build.py first")
    for p in stls:
        if "full_reference" in p.name:
            continue
        m = trimesh.load(p)
        assert m.extents.max() <= 245.0, p.name


def test_validation_record_clean():
    f = ROOT / "data" / "validation.json"
    if not f.exists():
        pytest.skip("run tools/build.py first")
    v = json.loads(f.read_text())
    for g, d in v.items():
        for k, r in d.items():
            assert r["watertight"] and r["fits_245"], (g, k)
