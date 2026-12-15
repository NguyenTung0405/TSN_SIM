"""Generate the report tables for the capacity and beta sensitivity analysis.

    python -B -m tsn_live.make_sensitivity            (from the TSN_SIM folder)

Every row is one live solve by the same engine the web uses. Output goes only to
tsn_live/outputs/ (never to results/ or the frozen benchmark). No timestamps, so a
rerun on unchanged code and inputs produces identical bytes.
"""
import csv
import json
from pathlib import Path

from . import engine

OUT = Path(__file__).resolve().parent / "outputs"
LABEL = "EXPLORATORY_NOT_FINAL_LIVE_RECOMPUTED"
METHODS = (engine.EMIT, engine.RATE, engine.NEED_STAR, engine.NEED_LITERAL)
SHORT = {engine.EMIT: "EMIT", engine.RATE: "RATE", engine.NEED_STAR: "NEED_STAR", engine.NEED_LITERAL: "NEED_LITERAL_DIAG"}
BETAS = (1, 3, 10, 30, 100, 300, 1000)


def _row(scn, cap, beta, r, method):
    m = r["methods"][method]
    x = m.get("metrics")
    base = {"scenario": scn, "reduced_capacity": cap, "beta": beta, "method": SHORT[method],
            "role": m.get("role", "PRIMARY_METHOD"), "status": m["status"]}
    if not x:
        return {**base, "Cost_ctl": "", "L": "", "J": "", "TD_ctl_min": "", "TD_excess_ctl_min": "",
                "AF_excess_ctl": "", "cohort": "", "max_backlog": "", "backlog_zero_period_1based": "",
                "plan_k3": "", "plan_k4": "", "note": (m.get("reason") or "")[:120]}
    z = x["backlog_zero_period"]
    q = m["quota_plan"]
    return {**base, "Cost_ctl": x["Cost_ctl"], "L": x["L"], "J": x["J"], "TD_ctl_min": x["TD_ctl_min"],
            "TD_excess_ctl_min": x["TD_excess_ctl_min"], "AF_excess_ctl": x["AF_excess_ctl_count"],
            "cohort": x["cohort_size"], "max_backlog": x["max_backlog"],
            "backlog_zero_period_1based": "" if z is None else z + 1,
            "plan_k3": "/".join(str(q[2][g]) for g in sorted(q[2])),
            "plan_k4": "/".join(str(q[3][g]) for g in sorted(q[3])), "note": ""}


def main():
    OUT.mkdir(exist_ok=True)
    cap_rows, beta_rows, prov = [], [], None
    lo, hi = engine.CAPACITY_RANGE
    for scn in engine.SCENARIOS:
        for cap in range(lo, hi + 1):
            r = engine.solve(scn, cap, 1, 1)
            prov = prov or r["provenance"]
            cap_rows += [_row(scn, cap, 1, r, m) for m in METHODS]
        for beta in BETAS:
            r = engine.solve(scn, engine.BASE_CAPACITY, 1, beta)
            beta_rows += [_row(scn, engine.BASE_CAPACITY, beta, r, m) for m in METHODS[:3]]
    for name, rows in (("SENSITIVITY_CAPACITY_E1_E2.csv", cap_rows), ("SENSITIVITY_BETA_E1_E2.csv", beta_rows)):
        with (OUT / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    (OUT / "SENSITIVITY_PROVENANCE.json").write_text(json.dumps({
        "research_status": LABEL, "alpha": 1, "decision_record": "docs/DECISIONS_20261027_TSN_LIVE.md",
        "capacity_sweep": {"scenarios": list(engine.SCENARIOS), "capacity": [lo, hi], "beta": 1},
        "beta_sweep": {"capacity": engine.BASE_CAPACITY, "betas": list(BETAS), "methods": ["EMIT", "RATE", "NEED_STAR"]},
        "metrics_note": "Cost_ctl/L/J on the frozen control cohort; *_excess = vs all-normal schedule of the same requests (replaces AF).",
        "code_sha256": prov["code_sha256"], "input_sha256": prov["input_sha256"],
    }, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {len(cap_rows)} capacity rows, {len(beta_rows)} beta rows to {OUT}")


if __name__ == "__main__":
    main()
