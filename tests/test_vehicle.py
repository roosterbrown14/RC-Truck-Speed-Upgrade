import math

import numpy as np
import pytest

from rclib.vehicle import CONFIGS, by_key, RHO


def test_stock_calibration_matches_published_claim():
    # DEERC advertises 40+ km/h on its standard pack; the model is calibrated so the stock realistic speed sits ~50 km/h.
    s = by_key("stock").realistic_speed()
    assert 40 <= s <= 60


def test_speed_ordering():
    v = [by_key(k).realistic_speed() for k in ("stock", "budget", "intermediate", "performance")]
    assert v == sorted(v)


@pytest.mark.parametrize("c", CONFIGS, ids=lambda c: c.key)
def test_realistic_never_exceeds_gearing(c):
    assert c.realistic_speed() <= c.top_speed()[0] + 1e-6 <= c.gearing_speed() + 1e-6


def test_gearing_speed_formula():
    c = by_key("intermediate")
    V = c.battery.cells * c.battery.v_full_cell if hasattr(c.battery, "v_full_cell") else None
    g = c.gearing_speed()
    # recompute: rpm = Kv*V ; wheel rpm = rpm/ratio ; v = pi*D*rpm/60
    for V in (12.6, 12.0, 11.1):
        expect = c.motor.kv * V / c.ratio * math.pi * c.tyre_d / 60 * 3.6
        if abs(expect - g) / g < 0.002:
            break
    else:
        pytest.fail(f"gearing speed {g} does not match Kv*V/ratio*pi*D for any nominal voltage")


def test_drag_is_quadratic():
    c = by_key("budget")
    f1 = c.resist(10.0) - c.resist(0.0)
    f2 = c.resist(20.0) - c.resist(0.0)
    assert f2 / f1 == pytest.approx(4.0, rel=1e-6)
    assert f1 == pytest.approx(0.5 * RHO * c.cd * c.area * 100.0, rel=1e-6)


def test_power_required_monotonic():
    c = by_key("performance")
    p = [c.power_required(v / 3.6) for v in (20, 50, 80, 100, 120)]
    assert all(b > a for a, b in zip(p, p[1:]))


def test_thermal_rises_and_is_bounded():
    for c in CONFIGS:
        t, res, P = c.thermal()
        for k, T in res.items():
            assert T[0] == pytest.approx(25.0)
            assert np.all(np.diff(T) >= -1e-9)
            assert T[-1] < 150


def test_accel_traction_limited():
    c = by_key("performance")
    r = c.accel_run(1.0, 0.01)
    a = np.diff(r[:, 1] / 3.6) / 0.01
    assert a.max() <= c.mu * 9.81 * 1.001


def test_coastdown_fit_recovers_synthetic_values():
    import importlib.util, pathlib
    p = pathlib.Path(__file__).resolve().parents[1] / "tools" / "coastdown_fit.py"
    spec = importlib.util.spec_from_file_location("cd", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    r = m.demo()
    assert r["CdA"] == pytest.approx(0.0116, rel=0.25)
    assert r["Crr"] == pytest.approx(0.04, rel=0.25)
