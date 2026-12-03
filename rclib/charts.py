"""All engineering charts (theoretical gearing speed vs realistic speed kept distinct throughout)."""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .style import SERIES, TEXT, TEXT2, CRIT, AXIS, style
from .vehicle import CONFIGS, Config, Motor, RHO, by_key
from .cadparts import SHELLS

TARGET = 100.0
NOTE = "Estimate (analytical model, not measured)."


def _target(ax, horizontal=True):
    if horizontal:
        ax.axhline(TARGET, color=CRIT, lw=1, ls="--")
        ax.text(ax.get_xlim()[0], TARGET + 1.5, " 100 km/h target", color=CRIT, fontsize=7.5, va="bottom")


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def kv_vs_speed(path):
    base = by_key("intermediate")
    kvs = np.linspace(2000, 6000, 41)
    g, r = [], []
    for kv in kvs:
        m = Motor(f"2845 {kv:.0f}KV", kv, base.motor.r_m * (3800 / kv) ** 2, base.motor.i0, base.motor.p_class, base.motor.mass,
                  "2845", 3.175, 3)
        c = base.variant(motor=m)
        g.append(c.gearing_speed()); r.append(c.realistic_speed())
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=140)
    ax.plot(kvs, g, color=SERIES[0], lw=2, label="theoretical (gearing, no load, full 12.6 V)")
    ax.plot(kvs, r, color=SERIES[1], lw=2, label="realistic (power, aero drag, motor heat)")
    ax.set_xlabel("motor velocity constant Kv (rpm/V)"); ax.set_ylabel("speed (km/h)")
    style(ax, "Motor Kv vs vehicle speed (intermediate setup: 2845, 3S, 5.4:1, low-drag shell)", NOTE + " Winding R scaled as 1/Kv^2.")
    _target(ax)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left")
    _save(fig, path)


def voltage_vs_speed(path):
    base = by_key("intermediate")
    cells = [2, 3, 4]
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=140)
    V = np.linspace(6.0, 16.8, 40)
    g = [base.gearing_speed(v) for v in V]
    r = []
    for v in V:
        b = base.battery
        from dataclasses import replace
        bb = replace(b, cells=3, v_nom_cell=v / 3)
        r.append(base.variant(battery=bb).realistic_speed())
    ax.plot(V, g, color=SERIES[0], lw=2, label="theoretical (gearing, no load)")
    ax.plot(V, r, color=SERIES[1], lw=2, label="realistic (power / drag / heat)")
    ax.axvspan(12.6, 16.8, color="#f6d4d4", alpha=0.5, lw=0)
    ax.text(12.8, 20, "beyond the 2-3S rating of the\nverified ESCs and motors:\nnot recommended", fontsize=7.5, color=CRIT)
    for c, lab in ((7.4, "2S"), (11.1, "3S"), (14.8, "4S")):
        ax.axvline(c, color=AXIS, lw=0.8)
        ax.text(c, 5, f" {lab}", fontsize=8, color=TEXT2)
    ax.set_xlabel("battery voltage under load (V)"); ax.set_ylabel("speed (km/h)")
    style(ax, "Battery voltage vs theoretical and realistic speed (intermediate setup)", NOTE)
    _target(ax)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left")
    _save(fig, path)


def gear_ratio(path):
    base = by_key("intermediate")
    R = np.linspace(3.5, 9.0, 45)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), dpi=140)
    torque, gs, rs = [], [], []
    for ratio in R:
        c = base.variant(ratio=ratio)
        st = c.motor_state(0.3)
        torque.append(st["F"] * c.tyre_d / 2 / 4)              # per wheel, N m
        gs.append(c.gearing_speed()); rs.append(c.realistic_speed())
    axs[0].plot(R, torque, color=SERIES[0], lw=2)
    axs[0].set_xlabel("total gear ratio (motor : wheel)"); axs[0].set_ylabel("launch torque per wheel (N m)")
    style(axs[0], "Gear ratio vs wheel torque", "Current-limited launch (ESC / battery burst). " + NOTE)
    axs[1].plot(R, gs, color=SERIES[0], lw=2, label="theoretical (gearing)")
    axs[1].plot(R, rs, color=SERIES[1], lw=2, label="realistic")
    axs[1].axvline(base.ratio, color=AXIS, lw=0.8, ls=":")
    axs[1].set_xlabel("total gear ratio (motor : wheel)"); axs[1].set_ylabel("speed (km/h)")
    style(axs[1], "Gear ratio vs speed", "Too tall a ratio overheats the motor before it reaches its gearing speed")
    _target(axs[1])
    axs[1].legend(frameon=False, fontsize=8)
    _save(fig, path)


def drag_vs_speed(areas, path):
    v = np.linspace(0, 110, 111)
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=140)
    for k, (nm, sp) in enumerate(SHELLS.items()):
        A = areas[nm]
        F = 0.5 * RHO * sp["cd"] * A * (v / 3.6) ** 2
        ax.plot(v, F, color=SERIES[k], lw=2, label=f"{nm}: Cd {sp['cd']:.2f} (assumed) x A {A * 1e4:.0f} cm^2 (CAD)")
    ax.set_xlabel("vehicle speed (km/h)"); ax.set_ylabel("aerodynamic drag (N)")
    style(ax, "Aerodynamic drag vs speed for the four body shells",
          "A measured from the CAD silhouette; Cd from published ranges for similar bodies (no CFD). " + NOTE)
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")
    _save(fig, path)


def power_vs_speed(path):
    v = np.linspace(1, 120, 120)
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=140)
    for k, c in enumerate(CONFIGS):
        P = [c.power_required(x / 3.6) for x in v]
        ax.plot(v, P, color=SERIES[k], lw=2, label=f"{c.key}: required")
        cap = c.BURST * c.motor.p_class
        ax.plot([v[0], v[-1]], [cap, cap], color=SERIES[k], lw=1, ls=":")
    ax.set_ylim(0, 1500)
    ax.set_xlabel("vehicle speed (km/h)"); ax.set_ylabel("shaft power (W)")
    style(ax, "Propulsion power required vs speed (dotted: each motor's short-burst power)",
          "Drag + rolling resistance / drivetrain efficiency. " + NOTE)
    ax.axvline(TARGET, color=CRIT, lw=1, ls="--")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, path)


def wheel_diameter(path):
    base = by_key("intermediate")
    D = np.linspace(0.065, 0.11, 40)
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=140)
    ax.plot(D * 1000, [base.variant(tyre_d=d).gearing_speed() for d in D], color=SERIES[0], lw=2, label="theoretical (gearing)")
    ax.plot(D * 1000, [base.variant(tyre_d=d).realistic_speed() for d in D], color=SERIES[1], lw=2, label="realistic")
    ax.axvline(85, color=AXIS, lw=0.8, ls=":"); ax.text(85, 15, " stock (provisional 85 mm)", fontsize=7.5, color=TEXT2)
    ax.set_xlabel("tyre diameter (mm)"); ax.set_ylabel("speed (km/h)")
    style(ax, "Wheel diameter vs speed (intermediate setup, ratio held)", "Bigger tyres = taller gearing: same trade-off. " + NOTE)
    _target(ax)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left")
    _save(fig, path)


def mass_vs_accel(path):
    masses = np.linspace(1.4, 2.6, 25)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), dpi=140)
    for k, c in enumerate(CONFIGS):
        t50, a0 = [], []
        for m in masses:
            cc = c.variant(mass=m)
            r = cc.accel_run(8)
            hit = np.where(r[:, 1] >= 50)[0]
            t50.append(r[hit[0], 0] if len(hit) else np.nan)
            a0.append(min(cc.motor_state(0.3)["F"], cc.mu * m * 9.81) / (m * 1.08) / 9.81)
        axs[0].plot(masses * 1000, t50, color=SERIES[k], lw=2, label=c.key)
        axs[1].plot(masses * 1000, a0, color=SERIES[k], lw=2, label=c.key)
    axs[0].set_xlabel("vehicle mass (g)"); axs[0].set_ylabel("time 0-50 km/h (s)")
    style(axs[0], "Vehicle mass vs acceleration time", NOTE)
    axs[1].set_xlabel("vehicle mass (g)"); axs[1].set_ylabel("launch acceleration (g)")
    style(axs[1], "Vehicle mass vs launch acceleration", "Flat parts = traction limited (4WD, mu ~0.8-0.9)")
    axs[0].legend(frameon=False, fontsize=8); axs[1].legend(frameon=False, fontsize=8)
    _save(fig, path)


def temperatures(path):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2), dpi=130, sharex=True)
    lims = {"motor": 80, "esc": 90, "battery": 60}
    for k, c in enumerate(CONFIGS):
        t, res, P = c.thermal()
        for ax, key in zip(axs, ("motor", "esc", "battery")):
            ax.plot(t, res[key], color=SERIES[k], lw=2, label=c.key)
    for ax, key in zip(axs, ("motor", "esc", "battery")):
        ax.axhline(lims[key], color=CRIT, ls="--", lw=1)
        ax.text(2, lims[key] + 1, f" {lims[key]} C limit", color=CRIT, fontsize=7.5)
        ax.set_xlabel("time (s)"); ax.set_ylabel("temperature (C)")
        ax.set_ylim(20, min(max(ax.get_ylim()[1], lims[key] + 15), 200))
        style(ax, f"{key}: estimated temperature, one speed pass every 30 s", "ESC current limit as in each config, 25 C ambient. " + NOTE)
    axs[0].legend(frameon=False, fontsize=8)
    _save(fig, path)


def comparison(path, rows):
    keys = [r["key"] for r in rows]
    mets = [("theoretical gearing speed (km/h)", "gearing_kmh"), ("realistic top speed (km/h)", "realistic_kmh"),
            ("motor temp after 5 min of passes (C)", "T_motor"), ("upgrade cost (CAD)", "cost_cad"), ("mass (g)", "mass_g")]
    fig, axes = plt.subplots(1, 5, figsize=(17, 3.9), dpi=130, sharey=True)
    y = np.arange(len(rows))[::-1]
    for ax, (lab, k) in zip(axes, mets):
        v = np.array([r[k] for r in rows], float)
        ax.barh(y, v, color=SERIES[0], height=0.6)
        for yi, vi in zip(y, v):
            ax.text(vi * 1.01, yi, f"{vi:.0f}", va="center", fontsize=8)
        if "speed" in lab:
            ax.axvline(TARGET, color=CRIT, ls="--", lw=1)
        ax.set_xlim(0, max(v.max() * 1.25, 1))
        style(ax, lab)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(y); axes[0].set_yticklabels(keys, fontsize=9)
    fig.suptitle("Upgrade configurations compared (red dashed = 100 km/h target; estimates)", x=0.01, ha="left", fontsize=12, weight="bold")
    _save(fig, path)


def stability(path):
    """Rollover threshold a_y = (track/2) / h_cg  vs CG height, and the turn radius needed to stay below it."""
    h = np.linspace(25, 70, 50)
    track = 0.188
    ay = (track / 2) / (h / 1000)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), dpi=140)
    axs[0].plot(h, ay, color=SERIES[0], lw=2)
    axs[0].axhline(0.85, color=SERIES[2], lw=1, ls="--"); axs[0].text(26, 0.88, " tyre grip ~0.85 g: above this line it slides before it rolls", fontsize=7.5)
    axs[0].set_xlabel("centre-of-gravity height (mm)"); axs[0].set_ylabel("rollover threshold (g)")
    style(axs[0], "Ride / CG height vs rollover threshold (track 188 mm, provisional)", "Static rigid-body estimate, no suspension roll")
    v = np.linspace(20, 110, 50) / 3.6
    for k, (hc, lab) in enumerate(((55, "stock monster truck, CG ~55 mm (assumed)"), (35, "lowered on-road, CG ~35 mm (assumed)"))):
        a = min((track / 2) / (hc / 1000), 0.85) * 9.81
        axs[1].plot(v * 3.6, v ** 2 / a, color=SERIES[k], lw=2, label=lab)
    axs[1].set_xlabel("speed (km/h)"); axs[1].set_ylabel("minimum safe turn radius (m)")
    style(axs[1], "Speed vs minimum turn radius before rolling / sliding", "At 100 km/h even gentle steering needs ~90 m+ of radius")
    axs[1].legend(frameon=False, fontsize=8)
    _save(fig, path)
