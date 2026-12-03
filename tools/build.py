"""Regenerate every deliverable:  python tools/build.py   (about 5 minutes)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rclib.build import build_all          # noqa: E402
from rclib import validate, wiring, refparts  # noqa: E402

if __name__ == "__main__":
    rows, val = build_all()
    wiring.power_diagram(ROOT / "electronics" / "power_distribution.png")
    wiring.telemetry_wiring(ROOT / "telemetry" / "wiring.png")
    refparts.export_refs()
    res = validate.run(ROOT / "data" / "interference.json")
    for k, r in res.items():
        print(f"{k:13s} parts {r['parts']:3d}  pairs checked {r['pairs_checked']:3d}  interferences {len(r['interferences'])}")
    for r in rows:
        print(f"{r['key']:13s} gearing {r['gearing_kmh']:6.1f}  realistic {r['realistic_kmh']:6.1f} "
              f"({r['realistic_low_kmh']}-{r['realistic_high_kmh']}) km/h")
