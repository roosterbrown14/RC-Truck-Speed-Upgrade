"""Plot a telemetry CSV (speed, acceleration, temperatures, battery voltage):  python tools/plot_log.py run003.csv"""
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(path, out=None):
    rows = list(csv.DictReader(open(path)))
    col = lambda k: np.array([float(r[k]) if r[k] not in ("nan", "") else np.nan for r in rows])
    t = col("t_ms") / 1000
    fig, axs = plt.subplots(4, 1, figsize=(10, 9), sharex=True, dpi=120)
    axs[0].plot(t, col("speed_kmh"), lw=1.5); axs[0].set_ylabel("GPS speed (km/h)")
    for k in ("ax_g", "ay_g", "az_g"):
        axs[1].plot(t, col(k), lw=1, label=k)
    axs[1].set_ylabel("acceleration (g)"); axs[1].legend(frameon=False, fontsize=8)
    axs[2].plot(t, col("T_motor_C"), label="motor"); axs[2].plot(t, col("T_esc_C"), label="ESC")
    axs[2].set_ylabel("temperature (C)"); axs[2].legend(frameon=False, fontsize=8)
    axs[3].plot(t, col("V_batt")); axs[3].set_ylabel("battery (V)"); axs[3].set_xlabel("time (s)")
    fig.suptitle(f"MEASURED telemetry: {Path(path).name}  (max {np.nanmax(col('speed_kmh')):.1f} km/h)", x=0.01, ha="left")
    for a in axs:
        a.grid(alpha=0.3)
    fig.tight_layout()
    out = out or Path(path).with_suffix(".png")
    fig.savefig(out)
    return out


if __name__ == "__main__":
    print(plot(sys.argv[1]))
