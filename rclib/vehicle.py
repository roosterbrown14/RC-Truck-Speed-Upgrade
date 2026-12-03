"""Longitudinal vehicle model: motor + ESC + battery + gearing + tyres + aero.

Every input is tagged:
  VERIFIED  - stated by the manufacturer / product listing (source URL in SOURCES)
  INFERRED  - derived from verified figures (derivation given)
  ASSUMED   - typical value for this class of part, used until measured
              (see docs/measurement-checklist.md)

Physics (steady state, flat ground, no wind):
  F_drag = 0.5 rho Cd A v^2,  F_roll = Crr m g,  F_wheel = eta T_motor G / r_w
  Motor:  T = Kt (I - I0),  V_term = V_batt - I R_batt - I R_esc,  omega = Kv (V_term_eff - I R_m)
  ESC current limit, battery current limit (C rating) and the motor's thermal power class cap I.
Top speed = the speed where the available wheel force equals drag + rolling resistance (power limited),
or the no-load gearing speed reduced by load, whichever is lower.  Acceleration is traction-limited
(mu m g with 4WD) below the power-limited force.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

RHO = 1.20          # kg/m^3 air
G = 9.81

SOURCES = {
    "deerc_1611": "https://deerctoy.com/rc-cars/1611/",
    "amazon_1611": "https://www.amazon.com/DEERC-14210-Extreme-Brushless-Batteries/dp/B0CCLB8Z5F",
    "walmart_1205": "https://www.walmart.com/ip/DEERC-1-14-Fast-Brushless-RC-Car-Adults-43-MPH-High-Speed-4x4-Off-Road-RC-Truck-Waterproof-Monster-Truggy-Terrain-Remote-Control-Drift-Car-Boys-8-12/17560260541",
    "gadgeteer": "https://the-gadgeteer.com/2024/12/08/deerc-9005e-114-all-terrain-fast-rc-car-review-my-need-for-speed-comes-in-a-small-package",
    "geardiary_1205": "https://geardiary.com/2026/06/04/deerc-1205-brushless-rc-car-review/",
    "surpass_2845_3100": "https://www.racer.lt/item/surpass-hobby-platinum-series-2845-3100kv-28-47mm-brushless-motor-for-1-12-1-14-rc-car-parts-12654.html",
    "surpass_kk2845_5900": "https://hobbyking.com/rocket-surpass-kk2845-5900kv-1-12-14th-scale-waterproof-car-truck-sensorless-brushless-motor.html",
    "hw_wp10bl60g2": "https://www.hobbywing.com/en/products/quicrunwp10bl60g2",
    "hw_3660sl_g2": "https://www.hobbywing.com/en/products/quicrun3652",
    "hw_3660sl_3700": "https://www.cmldistribution.co.uk/product/HW30404501/hobbywing-quicrun-3660sl-3700kv-g2-motor-black",
    "hw_max10g2": "https://www.hobbywing.com/en/products/ezrun-max10-g2260",
    "hw_max10g2s": "https://www.hobbywing.com/en/products/ezrun-max10-g2s",
}


@dataclass
class Battery:
    name: str
    cells: int
    chem: str                 # "Li-ion" | "LiPo"
    capacity_Ah: float
    r_cell: float             # ohm per cell (internal)
    i_max: float              # A, continuous rating
    mass: float               # kg
    v_nom_cell: float = 3.7
    v_full_cell: float = 4.2
    tag: str = "ASSUMED"
    note: str = ""

    @property
    def v_nom(self):
        return self.cells * self.v_nom_cell

    @property
    def v_full(self):
        return self.cells * self.v_full_cell

    @property
    def r_int(self):
        return self.cells * self.r_cell


@dataclass
class Motor:
    name: str
    kv: float                 # rpm/V
    r_m: float                # ohm line-to-line
    i0: float                 # A no-load at ~8 V
    p_class: float            # W, continuous power class (thermal)
    mass: float
    can: str
    shaft_mm: float
    cells_max: int
    tag: str = "VERIFIED"
    note: str = ""
    src: str = ""

    @property
    def kt(self):
        return 60 / (2 * math.pi * self.kv)


@dataclass
class ESC:
    name: str
    i_cont: float
    cells_max: int
    r_on: float = 0.004
    mass: float = 0.06
    tag: str = "VERIFIED"
    src: str = ""


@dataclass
class Config:
    key: str
    title: str
    motor: Motor
    esc: ESC
    battery: Battery
    ratio: float              # total reduction motor -> wheel
    tyre_d: float             # m
    mass: float               # kg ready to run (incl. battery)
    cd: float
    area: float               # m^2 frontal
    crr: float
    eta: float                # drivetrain efficiency
    mu: float                 # tyre-road friction (asphalt)
    shell: str = "baseline"
    i_limit: float = 0.0      # A, ESC punch / current-limit setting used for launches (0 = ESC rating)
    rth_motor: float = 4.5    # K/W motor can to air (4.5 bare 28 mm can, ~2.5 with the printed fan mount)
    tyre: str = "stock monster-truck"
    notes: list = field(default_factory=list)
    cost_cad: float = 0.0

    # ------------------------------------------------------------------ motor/battery operating point
    def motor_state(self, v_ms, throttle=1.0):
        """Current, wheel force and electrical state at vehicle speed v (full throttle)."""
        r_w = self.tyre_d / 2
        omega_m = v_ms / r_w * self.ratio
        bemf = omega_m / (self.motor.kv * 2 * math.pi / 60)
        R = self.motor.r_m + self.battery.r_int + self.esc.r_on
        V = self.battery.v_nom * throttle
        I = max((V - bemf) / R, 0.0)
        lim = self.i_limit or self.esc.i_cont
        I = min(I, lim, self.battery.i_max * 1.5)          # ESC current limit (punch setting) / battery burst
        T_m = max(self.motor.kt * (I - self.motor.i0), 0.0)
        F = self.eta * T_m * self.ratio / r_w
        return dict(I=I, F=F, P_elec=V * I, P_mech=T_m * omega_m, bemf=bemf, V_sag=I * self.battery.r_int,
                    P_loss_m=I ** 2 * self.motor.r_m + self.motor.i0 * bemf, rpm=omega_m * 60 / (2 * math.pi))

    def resist(self, v):
        return 0.5 * RHO * self.cd * self.area * v ** 2 + self.crr * self.mass * G

    def gearing_speed(self, volts=None):
        """No-load theoretical speed from gearing: Kv x V x wheel circumference / ratio (km/h)."""
        V = self.battery.v_full if volts is None else volts
        return self.motor.kv * V / self.ratio * math.pi * self.tyre_d * 60 / 1000

    def top_speed(self):
        """Power/gearing-limited steady top speed (km/h), plus the state there."""
        lo, hi = 0.1, 80.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if self.motor_state(mid)["F"] > self.resist(mid):
                lo = mid
            else:
                hi = mid
        st = self.motor_state(lo)
        return lo * 3.6, st

    BURST = 2.0      # short speed runs may use ~2x the motor's continuous power class (calibrated: stock truck on
                     # 3S then reaches 68-69 km/h, matching the advertised "42+ MPH with 3S")

    def realistic_speed(self):
        """Top speed when the motor's shaft power is capped at BURST x its continuous power class
        (component durability); also capped by the electrical (power/aero) limit."""
        P_cap = self.BURST * self.motor.p_class
        lo, hi = 0.1, 80.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            st = self.motor_state(mid)
            F = min(st["F"], self.eta * P_cap / mid)
            if F > self.resist(mid):
                lo = mid
            else:
                hi = mid
        return lo * 3.6

    def limiting_factor(self):
        g = self.gearing_speed()
        e, _ = self.top_speed()
        r = self.realistic_speed()
        if r < e - 0.5:
            return "motor power / heat (durability)"
        if e < 0.9 * g:
            return "battery + motor resistance vs aero drag (power)"
        return "gearing (no-load speed)"

    def power_required(self, v):
        return self.resist(v) * v / self.eta          # W at the motor shaft

    def accel_run(self, t_end=8.0, dt=0.005):
        v, x, t = 0.0, 0.0, 0.0
        out = []
        m_eff = self.mass * 1.08                       # rotating inertia allowance
        while t < t_end:
            st = self.motor_state(v)
            F = min(st["F"], self.mu * self.mass * G)  # 4WD traction limit
            a = (F - self.resist(v)) / m_eff
            v = max(v + a * dt, 0.0)
            x += v * dt
            t += dt
            out.append((t, v * 3.6, x, st["I"], st["P_loss_m"]))
        return np.array(out)

    def thermal(self, duration=300.0, period=30.0, hold=2.0, dt=0.5):
        """Lumped motor / ESC / battery temperatures for repeated speed passes: one pass every `period` s =
        full-throttle acceleration to 95 % of top speed + `hold` s at top speed, then coasting.  Average loss
        power = energy lost per pass / period."""
        v_top, _ = self.top_speed()
        run = self.accel_run(t_end=10.0, dt=0.01)
        k = np.where(run[:, 1] >= 0.95 * v_top)[0]
        t_acc = run[k[0], 0] if len(k) else run[-1, 0]
        sel = run[:, 0] <= t_acc
        st = self.motor_state(v_top / 3.6 * 0.98)
        E_m = np.sum(run[sel, 4]) * 0.01 + st["P_loss_m"] * hold
        E_i2 = np.sum(run[sel, 3] ** 2) * 0.01 + st["I"] ** 2 * hold
        P_m = E_m / period
        P_esc = E_i2 * self.esc.r_on * 2 / period + 0.4
        P_bat = E_i2 * self.battery.r_int / period
        nodes = {"motor": (P_m, self.rth_motor, 60.0 if "3660" not in self.motor.can else 120.0),
                 "esc": (P_esc, 8.0, 25.0), "battery": (P_bat, 4.0, 200.0)}
        t = np.arange(0, duration + dt, dt)
        res = {}
        for key, (P, Rth, C) in nodes.items():
            res[key] = 25.0 + P * Rth * (1 - np.exp(-t / (Rth * C)))
        return t, res, dict(P_motor=P_m, P_esc=P_esc, P_bat=P_bat, t_acc=t_acc)

    def variant(self, **kw):
        return replace(self, **kw)


# =============================================================== components
STOCK_MOTOR = Motor("Stock 2840 4000KV (DEERC 1611)", 4000, 0.040, 1.2, 62.0, 0.090, "2840", 3.175, 2,
                    tag="VERIFIED size/KV/62 W; R, I0, shaft ASSUMED",
                    note="Listings disagree: 2840 (DEERC page) vs 2847 (other listings). Shaft not stated.",
                    src=SOURCES["deerc_1611"])
SURPASS_3800 = Motor("Surpass Hobby KK2845 3800KV", 3800, 0.022, 1.4, 300.0, 0.120, "2845", 3.175, 3,
                     tag="KV, size, shaft VERIFIED (listings); R, I0, power class ASSUMED",
                     note="KV options 2600-5900 listed; 3100KV listing: 116 g, 47 A max, <17 V, 3.175 mm shaft, M3 at 16/19 mm",
                     src=SOURCES["surpass_2845_3100"])
HW_3660_3700 = Motor("Hobbywing QuicRun 3660SL G2 3700KV", 3700, 0.012, 6.5 / 2.0, 700.0, 0.250, "3660", 5.0, 3,
                     tag="KV, 2-3S, 5 mm shaft, ~250 g, no-load 6.5 A VERIFIED (retailers); R ASSUMED",
                     note="1/10-scale motor: will NOT fit the 1/14 mount without a printed adapter; 5 mm shaft needs 5 mm-bore pinion",
                     src=SOURCES["hw_3660sl_3700"])
STOCK_ESC = ESC("Stock 45 A waterproof ESC", 45.0, 3, 0.006, 0.05, tag="45 A VERIFIED; 3S support implied by '3S upgrade ready', not stated",
                src=SOURCES["deerc_1611"])
HW_WP10BL60 = ESC("Hobbywing QuicRun WP 10BL60 G2", 60.0, 3, 0.004, 0.083, src=SOURCES["hw_wp10bl60g2"])
HW_MAX10G2 = ESC("Hobbywing EzRun MAX10 G2 80A", 80.0, 3, 0.003, 0.120, src=SOURCES["hw_max10g2"])

STOCK_BATT = Battery("Stock 2S 7.4 V 2000 mAh Li-ion (x2 supplied)", 2, "Li-ion", 2.0, 0.045, 15.0, 0.095,
                     tag="2S 7.4 V 2000 mAh VERIFIED (DEERC page); internal R, current, mass ASSUMED",
                     note="One listing says 3S 11.1 V Li-ion: check the label on your packs")
LIPO_3S = Battery("3S 11.1 V 2200 mAh 50C LiPo (hard case)", 3, "LiPo", 2.2, 0.008, 60.0, 0.180,
                  tag="ASSUMED typical (choose a pack that fits the measured tray)")
LIPO_3S_HV = Battery("3S 11.4 V 3300 mAh 60C HV-LiPo", 3, "LiPo", 3.3, 0.006, 90.0, 0.240, v_nom_cell=3.8,
                     v_full_cell=4.35, tag="ASSUMED typical")

# Tyre diameter and ratio are not published.  INFERRED baseline: an 85 mm tyre (typical 1/14 truggy) and the
# advertised 50 km/h on 2S give a total ratio of about 7.6 : 1 (see docs/vehicle-investigation.md).
TYRE_STOCK = 0.085
RATIO_STOCK = 7.6
MASS_STOCK = 1.726        # VERIFIED item weight 1725.6 g

CONFIGS = [
    Config("stock", "Stock (as supplied)", STOCK_MOTOR, STOCK_ESC, STOCK_BATT, RATIO_STOCK, TYRE_STOCK, MASS_STOCK,
           cd=0.90, area=0.0241, crr=0.040, eta=0.80, mu=0.80, shell="baseline", cost_cad=0.0, i_limit=30.0,
           notes=["Advertised 50 km/h on the supplied 2S Li-ion packs (DEERC page)"]),
    Config("budget", "Budget: 3S LiPo + streamlined shell + taller pinion", STOCK_MOTOR, STOCK_ESC, LIPO_3S, 6.3, TYRE_STOCK,
           MASS_STOCK + 0.085, cd=0.62, area=0.0187, crr=0.040, eta=0.80, mu=0.80, shell="streamlined", cost_cad=95.0, i_limit=30.0,
           notes=["Relies on the stock ESC accepting 3S ('3S upgrade ready' - verify on the ESC label)",
                  "Stock 62 W motor is over-driven: watch the temperature (thermal chart)"]),
    Config("intermediate", "Intermediate: 2845 3800KV + 60 A ESC + 3S + low-drag shell + on-road tyres", SURPASS_3800, HW_WP10BL60,
           LIPO_3S, 5.4, 0.080, MASS_STOCK + 0.150, cd=0.48, area=0.0151, crr=0.025, eta=0.82, mu=0.85, shell="low_drag",
           tyre="belted on-road 80 mm", cost_cad=235.0, i_limit=40.0, rth_motor=2.5,
           notes=["2845 is the same diameter class as the stock 2840/2847: mount pattern must still be MEASURED"]),
    Config("performance", "Higher performance: 3660 3700KV + 80 A ESC + 3S HV + teardrop shell + lowered on-road setup",
           HW_3660_3700, HW_MAX10G2, LIPO_3S_HV, 4.6, 0.080, MASS_STOCK + 0.380, cd=0.38, area=0.0161, crr=0.022, eta=0.84,
           mu=0.90, shell="teardrop", tyre="belted on-road 80 mm, balanced", cost_cad=420.0, i_limit=60.0, rth_motor=1.8,
           notes=["Needs a printed 1/10-motor adapter plate and a 5 mm-bore pinion of the stock module (both unverified fits)",
                  "Stock diffs / dogbones are unlikely to survive this power: metal-gear upgrades assumed"]),
]


def by_key(k):
    return {c.key: c for c in CONFIGS}[k]
