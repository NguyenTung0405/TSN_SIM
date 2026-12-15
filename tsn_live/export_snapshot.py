"""Export a precomputed snapshot so the web page can be shown with NO Python server.

    python -B -m tsn_live.export_snapshot            (from the TSN_SIM folder)

Writes tsn_live/web/snapshot.js. Every entry is a real solve by the same engine the live
page uses, then stored. The page marks this mode clearly ("so da tinh san, khong tinh lai"):
it only replays these entries and snaps the controls to them. No timestamps, so a rerun on
unchanged code and inputs gives identical bytes.

full  : complete detail (flights, slots, stages) for scenario x capacity (beta = 1) and for
        capacity 12 with the other beta values.
light : only Cost/L/J of the three main methods, for the sensitivity sweeps
        (every capacity 4..22 x every beta).
"""
from __future__ import annotations

import json
from pathlib import Path

from . import engine

OUT = Path(__file__).resolve().parent / "web" / "snapshot.js"
SCENARIOS = ("E1", "E2")
FULL_CAPS = (8, 10, 12, 14, 16, 18, 20)
BETA_CAP = 12
BETAS = (1, 3, 10, 30, 100, 300, 1000)
FULL_BETAS = (1, 10, 100, 300, 1000)
MAIN = (engine.EMIT, engine.RATE, engine.NEED_STAR)


def _clean(r):
    r = dict(r)
    r.pop("cache_hit", None)
    r.pop("timing_ms", None)      # wall-clock differs per run; never replay it as if live
    return r


def build():
    full, light = {}, {}
    for scn in SCENARIOS:
        for cap in FULL_CAPS:
            full[f"{scn}|{cap}|1"] = _clean(engine.solve(scn, cap, 1, 1))
        for beta in FULL_BETAS:
            if beta != 1:
                full[f"{scn}|{BETA_CAP}|{beta}"] = _clean(engine.solve(scn, BETA_CAP, 1, beta))
        for cap in range(engine.CAPACITY_RANGE[0], engine.CAPACITY_RANGE[1] + 1):
            for beta in BETAS:
                r = engine.solve(scn, cap, 1, beta)
                light[f"{scn}|{cap}|{beta}"] = {"methods": {
                    k: {"metrics": None if not r["methods"][k].get("metrics") else {
                        key: r["methods"][k]["metrics"][key] for key in ("Cost_ctl", "L", "J")}}
                    for k in MAIN}}
    return {"note": "Precomputed by tsn_live.engine; replayed offline, not recomputed.",
            "full_caps": list(FULL_CAPS), "beta_cap": BETA_CAP, "full_betas": list(FULL_BETAS),
            "full": full, "light": light}


def main():
    snap = build()
    OUT.write_text("window.TSN_SNAPSHOT=" + json.dumps(snap, separators=(",", ":"), sort_keys=True) + ";\n",
                   encoding="utf-8")
    print(f"{OUT} {OUT.stat().st_size / 1024:.0f} KB, {len(snap['full'])} full, {len(snap['light'])} light")


if __name__ == "__main__":
    main()
