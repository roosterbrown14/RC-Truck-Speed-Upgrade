"""Wiring and power-distribution diagrams (matplotlib block diagrams)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from .style import TEXT, TEXT2, CRIT

RED, BLK, YEL, BLU, GRN, ORG = "#c0392b", "#222222", "#d4a017", "#2471a3", "#1e8449", "#d35400"


def _box(ax, x, y, w, h, title, lines=(), fc="#f4f6f7"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=fc, ec="#555", lw=1))
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=9, weight="bold", color=TEXT)
    for i, l in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.65 - 0.32 * i, l, ha="left", va="top", fontsize=7, family="monospace", color=TEXT)


def _wire(ax, pts, c, lw=1.8, label=None, lpos=0.5):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round")
    if label:
        i = max(0, min(len(pts) - 2, int(lpos * (len(pts) - 1))))
        ax.text((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2 + 0.12, label, fontsize=6.5, color=c, ha="center")


def power_diagram(path):
    fig, ax = plt.subplots(figsize=(13, 6.5), dpi=130)
    ax.set_xlim(0, 20); ax.set_ylim(0, 10); ax.axis("off")
    _box(ax, 0.5, 4.0, 3.2, 2.4, "3S LiPo", ["11.1 V nom / 12.6 V full", "hard case, XT60", "balance lead -> divider"], "#fdebd0")
    _box(ax, 5.5, 3.6, 3.4, 3.2, "ESC (2-3S)", ["10BL60 G2 or MAX10 G2", "LVC 3.3 V/cell", "temp cut-off ON", "BEC 6 V -> RX"], "#eaf2f8")
    _box(ax, 11.0, 3.6, 3.0, 3.2, "Brushless motor", ["2845 3800KV  or", "3660SL 3700KV", "3 phase wires A B C", "(swap 2 to reverse)"], "#eaf2f8")
    _box(ax, 5.5, 7.6, 3.4, 1.9, "2.4 GHz receiver", ["CH1 steering servo", "CH2 ESC throttle", "failsafe: throttle neutral"], "#e9f7ef")
    _box(ax, 11.0, 7.6, 3.0, 1.9, "Steering servo", ["stock (spec unknown)", "powered by ESC BEC"])
    _box(ax, 5.5, 0.4, 3.4, 2.4, "Telemetry (optional)", ["ESP32 DevKit", "LISTEN ONLY: no link", "to RX / ESC signals", "5 V from BEC or 1S+boost"], "#f5eef8")
    _box(ax, 15.6, 3.6, 3.9, 3.2, "Physical switch / E-stop", ["ESC power switch, plus", "XT60 pull-out = hard", "disconnect (E-stop)", "radio failsafe tested"], "#fadbd8")
    _wire(ax, [(3.7, 5.6), (5.5, 5.6)], RED, 3, "+ 12.6 V (XT60, 12 AWG)")
    _wire(ax, [(3.7, 4.6), (5.5, 4.6)], BLK, 3, "- GND")
    for k, c in enumerate((YEL, BLU, ORG)):
        _wire(ax, [(8.9, 4.4 + 0.6 * k), (11.0, 4.4 + 0.6 * k)], c, 2.6, ["A", "B", "C"][k])
    _wire(ax, [(7.2, 6.8), (7.2, 7.6)], BLK, 1.2, "3-pin: S + -")
    _wire(ax, [(8.9, 8.6), (11.0, 8.6)], BLK, 1.2, "3-pin servo lead")
    _wire(ax, [(7.2, 3.6), (7.2, 2.8)], RED, 1.2, "BEC 5-6 V (via 5 V reg)")
    _wire(ax, [(2.1, 4.0), (2.1, 1.6), (5.5, 1.6)], GRN, 1.2, "balance top tap -> 47k/10k divider")
    _wire(ax, [(14.0, 5.2), (15.6, 5.2)], CRIT, 1.0)
    ax.text(10, 9.85, "Power distribution and control (estimates of wire sizing; follow the ESC manual)", ha="center", fontsize=11,
            weight="bold", color=TEXT)
    ax.text(0.5, 0.05, "The vehicle is driven ONLY by the commercial radio. The ESP32 logs data and has no path to throttle or steering.",
            fontsize=8, color=CRIT)
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def telemetry_wiring(path):
    fig, ax = plt.subplots(figsize=(13, 7), dpi=130)
    ax.set_xlim(0, 20); ax.set_ylim(0, 11); ax.axis("off")
    _box(ax, 7.5, 2.0, 4.2, 7.0, "ESP32 DevKit V1", ["VIN  <- 5 V", "GND", "3V3  -> sensors", "GPIO16 RX2 <- GPS TX", "GPIO17 TX2 -> GPS RX",
                                                   "GPIO21 SDA", "GPIO22 SCL", "GPIO4  1-Wire", "GPIO34 ADC  Vbatt", "GPIO5  SD CS",
                                                   "GPIO18 SCK  19 MISO", "GPIO23 MOSI"], "#f5eef8")
    _box(ax, 0.5, 7.4, 4.5, 2.4, "u-blox NEO-M8N GPS", ["VCC 3V3, GND", "TX -> GPIO16", "RX <- GPIO17", "set 10 Hz / 57600 by sketch"])
    _box(ax, 0.5, 4.4, 4.5, 2.2, "MPU-6050 IMU", ["VCC 3V3, GND", "SDA GPIO21  SCL GPIO22", "+-8 g range, addr 0x68"])
    _box(ax, 0.5, 1.2, 4.5, 2.4, "2 x DS18B20", ["data GPIO4, 4.7 k to 3V3", "#0 taped to motor can", "#1 on ESC heatsink"])
    _box(ax, 14.5, 7.4, 5.0, 2.4, "Battery voltage divider", ["top balance tap - 47 k - node", "node - 10 k - GND", "node -> GPIO34, 100 nF", "12.6 V -> 2.21 V at ADC"])
    _box(ax, 14.5, 4.4, 5.0, 2.2, "micro-SD module (SPI)", ["CS 5  SCK 18", "MISO 19  MOSI 23", "3V3 (or 5 V module)"])
    _box(ax, 14.5, 1.2, 5.0, 2.4, "Power", ["ESC BEC 6 V -> 5 V buck -> VIN", "or 1S 18650 + 5 V boost", "common GND with sensors"])
    for y in (8.6, 8.2):
        _wire(ax, [(5.0, y), (7.5, y - 1.0)], BLU, 1.4)
    _wire(ax, [(5.0, 5.6), (7.5, 5.4)], GRN, 1.4, "I2C")
    _wire(ax, [(5.0, 2.4), (7.5, 4.6)], YEL, 1.4, "1-Wire")
    _wire(ax, [(14.5, 8.6), (11.7, 4.2)], ORG, 1.4, "ADC")
    _wire(ax, [(14.5, 5.5), (11.7, 3.4)], BLU, 1.4, "SPI")
    _wire(ax, [(14.5, 2.4), (11.7, 8.4)], RED, 1.4, "5 V")
    ax.text(10, 10.6, "Telemetry wiring (ESP32; logging only)", ha="center", fontsize=11, weight="bold", color=TEXT)
    ax.text(0.5, 0.25, "Divider: 47 k / 10 k keeps 12.6 V at 2.21 V (<3.1 V ADC limit at 11 dB). Calibrate VREF_CAL with a multimeter.",
            fontsize=8, color=TEXT2)
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)
