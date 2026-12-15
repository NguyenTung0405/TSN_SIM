"""Vet can: E-MIT co bang nghiem tot nhat toan cuc khong? (kiem tra, khong phai ket qua nghien cuu)

Liet ke MOI ke hoach han ngach hop le cua hai ky suy giam: moi ky tong quota = nang luc ky do
(Eq.7 dang dang thuc), 0 <= q <= K tung nhom (q <= K, quy uoc TSN). Moi ke hoach duoc xep lich
bang CHINH bo lap lich tsn_sim va do bang chinh dual_metrics / quota_load cua tsn_sim, nen day la
kiem tra doc lap ve TIM KIEM (khong phai ve cach danh gia). alpha = beta = 1.

Chay tu thu muc TSN_SIM:
    python -B -m tsn_live.check_global_optimum --scenario E1 --capacity 12 --workers 2
Ghi tsn_live/outputs/ORACLE_<scenario>_cap<capacity>.json. Khong doi tsn_sim, data, config, results.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tsn_live import engine as E  # noqa: E402

_S = {}


def compositions(total, caps):
    out = []

    def rec(i, left, cur):
        if i == len(caps):
            if left == 0:
                out.append(tuple(cur))
            return
        for q in range(0, min(caps[i], left) + 1):
            rec(i + 1, left - q, cur + [q])

    rec(0, total, [])
    return out


def _init(scenario, capacity):
    st = E._static(scenario)
    b, red = E._with_capacity(st["bundle"], capacity)
    _S.update(b=b, red=red, costs=st["costs"], cohort=st["cohort"], groups=sorted(b.config.group_caps))


def _evaluate(pair):
    b, red, groups = _S["b"], _S["red"], _S["groups"]
    alloc = {g: (pair[0][i], pair[1][i]) for i, g in enumerate(groups)}
    try:
        plan = E.validate_quota_plan(b.config, E._full_plan(b, red, alloc))
        outcome = E.schedule(b.config, b.flights, plan)
        metric = E.dual_metrics(outcome, _S["costs"], _S["cohort"])
        caps = b.config.group_caps
        load = sum(E.quota_load(tuple(plan[j][g] for j in red), recovery_cap=caps[g],
                                convention=E.LOAD_CONVENTION) for g in caps)
    except ValueError as exc:
        return pair, None, None, None, str(exc)[:80]
    if metric["status"] != "COMPLETE":
        return pair, None, None, None, metric["status"]
    return pair, metric["Cost_ctl"] + load, metric["Cost_ctl"], load, "COMPLETE"


def run(scenario, capacity, workers):
    _init(scenario, capacity)
    caps = [_S["b"].config.group_caps[g] for g in _S["groups"]]
    comps = compositions(capacity, caps)
    pairs = [(a, c) for a in comps for c in comps]
    t0 = time.time()
    with Pool(workers, initializer=_init, initargs=(scenario, capacity)) as pool:
        res = list(pool.imap(_evaluate, pairs, chunksize=100))
    ok = sorted((r for r in res if r[1] is not None), key=lambda r: (r[1], r[0]))
    solved = E.solve(scenario, capacity, 1, 1)["methods"]
    emit = solved[E.EMIT]["metrics"]
    base = {k: (solved[k]["metrics"] or {}).get("J") for k in (E.RATE, E.NEED_STAR)}
    best = ok[0][1]
    out = {"scenario": scenario, "capacity": capacity, "alpha": 1, "beta": 1,
           "groups": _S["groups"], "plans_enumerated": len(res), "plans_complete": len(ok),
           "global_min_J": best, "global_min_plans": [r[0] for r in ok if abs(r[1] - best) < 1e-9],
           "emit_J": emit["J"], "emit_gap_pct": 100 * (emit["J"] - best) / best,
           "rate_J": base[E.RATE], "need_star_J": base[E.NEED_STAR],
           "seconds": round(time.time() - t0, 1), "code_sha256": E.code_sha256()}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scenario", choices=["E1", "E2"], required=True)
    ap.add_argument("--capacity", type=int, required=True)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    out = run(a.scenario, a.capacity, a.workers)
    dest = Path(__file__).resolve().parent / "outputs" / f"ORACLE_{a.scenario}_cap{a.capacity}.json"
    dest.write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("scenario", "capacity", "plans_enumerated", "global_min_J",
                                           "emit_J", "emit_gap_pct", "seconds")}))


if __name__ == "__main__":
    main()
