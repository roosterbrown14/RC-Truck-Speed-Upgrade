"""Fit Cd*A and Crr from a coast-down log recorded by the telemetry firmware.

    python tools/coastdown_fit.py run003.csv --mass 1.81 --t0 12.4 --t1 19.0

Model:  m_eff dv/dt = -(0.5 rho CdA v^2 + Crr m g),  m_eff = 1.08 m (rotating inertia allowance).
Uses the GPS speed column between t0 and t1 (seconds), throttle released, flat ground, no wind.
Run with --demo to check the fit on synthetic data.
"""
import argparse
import csv

import numpy as np

RHO, G = 1.20, 9.81


def fit(t, v, mass):
    m_eff = 1.08 * mass
    # smooth with a quadratic in t, then differentiate (GPS speed is noisy)
    k = 7
    vs = np.convolve(v, np.ones(k) / k, mode="same")
    a = np.gradient(vs, t)
    sel = slice(k, len(t) - k)
    A = np.column_stack([0.5 * RHO * vs[sel] ** 2, mass * G * np.ones_like(vs[sel])])
    coef, *_ = np.linalg.lstsq(A, -m_eff * a[sel], rcond=None)
    return dict(CdA=coef[0], Crr=coef[1])


def demo():
    m, CdA, Crr = 1.8, 0.0116, 0.04
    t = np.arange(0, 8, 0.1)
    v = [40 / 3.6]
    for _ in t[1:]:
        dv = -(0.5 * RHO * CdA * v[-1] ** 2 + Crr * m * G) / (1.08 * m) * 0.1
        v.append(max(v[-1] + dv, 0))
    v = np.array(v) + np.random.default_rng(1).normal(0, 0.05, len(t))
    r = fit(t, v, m)
    print(f"true CdA {CdA:.4f}  Crr {Crr:.3f}   fitted CdA {r['CdA']:.4f}  Crr {r['Crr']:.3f}")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--mass", type=float, default=1.8)
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=1e9)
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    if a.demo or not a.csv:
        demo()
    else:
        rows = list(csv.DictReader(open(a.csv)))
        t = np.array([float(r["t_ms"]) / 1000 for r in rows])
        v = np.array([float(r["speed_kmh"]) / 3.6 for r in rows])
        s = (t >= a.t0) & (t <= a.t1)
        r = fit(t[s], v[s], a.mass)
        print(f"CdA = {r['CdA']:.4f} m^2   Crr = {r['Crr']:.3f}   (measured: update rclib/vehicle.py and label as MEASURED)")
