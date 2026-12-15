"""Hướng 3: độ nhạy của kết quả theo giờ yêu cầu của từng chuyến.

    python -B -m mo_rong.do_nhay_gio_yeu_cau --scenario E1 --variant A_DEU_TRONG_KY
    python -B -m mo_rong.do_nhay_gio_yeu_cau --summarize
    python -B -m mo_rong.do_nhay_gio_yeu_cau --all            (chạy tất cả rồi tổng hợp)

Câu hỏi: kết luận "E-MIT có Cost_ctl thấp hơn Rate-based và Need-based*" có phụ
thuộc vào đúng một bộ giờ yêu cầu tổng hợp hay không.

Mỗi mẫu giữ nguyên: mã chuyến, nhóm, kỳ yêu cầu (nên số chuyến theo nhóm và kỳ,
và hạn ngạch Need-based*, không đổi), năng lực, K, ngân sách chung G4+G5, cách
tính chi phí, α = β = 1. Chỉ đổi giờ yêu cầu bên trong kỳ (và ở biến thể AT, đổi
cả loại tàu bay giữa các chuyến cùng nhóm). Tập chuyến tính chi phí được suy lại
cho từng mẫu bằng đúng quy tắc của báo cáo: chuyến được nhận từ phút 120 trở đi
trong lịch năng lực bình thường. Quy tắc này tái tạo đúng 113 (E1) và 112 (E2)
chuyến của bộ gốc, có kiểm tra khi chạy.

Ba biến thể:
  A_DEU_TRONG_KY          giờ yêu cầu ngẫu nhiên đều trong kỳ, bước 0,1 phút.
  B_DICH_PHA_NHOM         giữ mẫu so le của bộ gốc, mỗi nhóm dịch pha ngẫu nhiên
                          (cùng một độ dịch cho mọi kỳ của nhóm đó, quấn trong kỳ).
  AT_DEU_TRONG_KY_XAO_TAU cùng giờ yêu cầu với A ở mẫu cùng số, thêm hoán vị loại
                          tàu bay giữa các chuyến cùng nhóm (giữ số A320/ATR72).

Mẫu số 0 là bộ gốc, chỉ để đối chiếu; không tính vào thống kê. Cùng một mẫu được
giải ở mọi mức năng lực (so sánh ghép cặp giữa các mức C). Hạt ngẫu nhiên là
chuỗi "TSN-H3|<biến thể>|<kịch bản>|<số mẫu>", nên chạy lại trên máy nào cũng ra
cùng số. Mọi mẫu được ghi lại, kể cả khi E-MIT thua hoặc trạng thái không hoàn tất.
Kết quả: mo_rong/outputs/. Không có dấu thời gian trong tệp kết quả.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from tsn_live import engine as E
from tsn_sim.e2_rounding import HAMILTON_LEX, NEED_STAR, RATE, rounding_plan
from tsn_sim.emit import NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from tsn_sim.objectives import PaperObjectiveAdapter
from tsn_sim.research_trial import all_normal_schedule
from tsn_sim.scheduler import Flight

OUT = Path(__file__).resolve().parent / "outputs"
LABEL = "EXPLORATORY_SENSITIVITY_REQUEST_TIMES"
SCENARIOS = ("E1", "E2")
CAPACITIES = (10, 12, 14)
N_DEFAULT = 200
COHORT_START_MIN = 120
VARIANTS = {
    "A_DEU_TRONG_KY": "Giờ yêu cầu ngẫu nhiên đều trong kỳ (bước 0,1 phút)",
    "B_DICH_PHA_NHOM": "Mẫu so le gốc, mỗi nhóm dịch pha ngẫu nhiên",
    "AT_DEU_TRONG_KY_XAO_TAU": "Như A, thêm hoán vị loại tàu bay trong nhóm",
}
FIELDS = ("scenario", "variant", "sample", "capacity", "status", "cohort_size",
          "cost_emit", "cost_rate", "cost_need_star", "L_emit", "J_emit",
          "td_all_emit", "td_all_rate", "td_all_need_star", "plan_k3", "plan_k4",
          "gain_vs_rate", "gain_vs_need_star", "emit_beats_both")


def _rng(variant, scenario, i, salt=""):
    return random.Random(f"TSN-H3|{variant}|{scenario}|{i}{salt}")


def _period(f, tau):
    return int(Fraction(str(f.requested_min)) // tau)


def sample_flights(base_flights, variant, scenario, i, tau=60):
    """Return the flights of sample i. Sample 0 is the original data."""
    if i == 0:
        return tuple(base_flights)
    tau = Fraction(tau)
    out = []
    if variant in ("A_DEU_TRONG_KY", "AT_DEU_TRONG_KY_XAO_TAU"):
        rng = _rng("A_DEU_TRONG_KY", scenario, i)        # AT reuses A's timings
        for f in sorted(base_flights, key=lambda x: x.flight_id):
            j = _period(f, tau)
            t = tau * j + Fraction(rng.randrange(int(tau * 10)), 10)
            out.append(Flight(f.flight_id, f.group_id, float(t)))
    elif variant == "B_DICH_PHA_NHOM":
        rng = _rng(variant, scenario, i)
        groups = sorted({f.group_id for f in base_flights})
        shift = {g: Fraction(rng.randrange(int(tau * 10)), 10) for g in groups}
        for f in sorted(base_flights, key=lambda x: x.flight_id):
            r = Fraction(str(f.requested_min))
            j = _period(f, tau)
            t = tau * j + (r - tau * j + shift[f.group_id]) % tau
            out.append(Flight(f.flight_id, f.group_id, float(t)))
    else:
        raise ValueError("unknown variant " + variant)
    order = {f.flight_id: k for k, f in enumerate(base_flights)}
    return tuple(sorted(out, key=lambda f: order[f.flight_id]))


def sample_costs(base_flights, costs, variant, scenario, i):
    """AT: permute aircraft cost attributes among flights of the same group."""
    if i == 0 or variant != "AT_DEU_TRONG_KY_XAO_TAU":
        return dict(costs)
    rng = _rng(variant, scenario, i, salt="|tau_bay")
    out = dict(costs)
    for g in sorted({f.group_id for f in base_flights}):
        ids = sorted(f.flight_id for f in base_flights if f.group_id == g)
        attrs = [costs[x] for x in ids]
        rng.shuffle(attrs)
        out.update(zip(ids, attrs))
    return out


def cohort_rule(bundle):
    """Flights admitted at or after minute 120 in the all-normal-capacity schedule."""
    nb = all_normal_schedule(bundle)
    if any(f.scheduled_min is None for f in nb.flights):
        raise ValueError("normal schedule left a flight unserved")
    return frozenset(f.flight_id for f in nb.flights if f.scheduled_min >= COHORT_START_MIN)


def _plan_str(plan, j):
    return "/".join(str(plan[j][g]) for g in sorted(plan[j]))


def evaluate(scenario, capacity, flights, costs, cohort):
    """E-MIT (three stages, alpha=beta=1), Rate-based and Need-based* on one sample."""
    st = E._static(scenario)
    b, reduced = E._with_capacity(st["bundle"], capacity)
    b = replace(b, flights=tuple(flights))
    caps = b.config.group_caps
    rc = tuple(b.config.sector_capacities[j] for j in reduced)
    ad = PaperObjectiveAdapter(b.config, b.flights, reduced, costs,
                               cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1",
                               control_flight_ids=cohort, load_convention=E.LOAD_CONVENTION)
    em = three_stage_emit(caps, rc,
                          NamedObjective("Huang_stage1_fixed_cohort_cost_proxy", ad.aggregate_cost),
                          NamedObjective("Huang_stage3_fixed_cohort_cost_proxy", ad.strategy_cost),
                          NamedObjective("Huang_Eq12_recovery_included", ad.strategy_load),
                          1, 1, PAPER_DISTINCT_SEPARATORS,
                          shared_groups=b.config.shared_groups, shared_budget=b.config.shared_budget)
    res = {"status": "COMPLETE", "cohort_size": len(cohort)}
    if em.status != "FEASIBLE" or em.stage3 is None:
        return {**res, "status": "EMIT_" + em.status}
    plan = E._full_plan(b, reduced, em.stage3.allocation)
    me = E._evaluate(b, reduced, plan, costs, cohort, 1, 1, with_detail=False)
    if me["status"] != "COMPLETE":
        return {**res, "status": "EMIT_" + me["status"]}
    m = me["metrics"]
    if abs(m["J"] - em.stage3.objective) > 1e-6:
        raise ValueError("optimizer / post-scheduler mismatch")
    res.update(cost_emit=m["Cost_ctl"], L_emit=m["L"], J_emit=m["J"], td_all_emit=m["TD_all_min"],
               plan_k3=_plan_str(plan, reduced[0]), plan_k4=_plan_str(plan, reduced[1]))
    for key, method in (("rate", RATE), ("need_star", NEED_STAR)):
        rp = rounding_plan(b, method, HAMILTON_LEX)
        if rp.status != "VALID":
            return {**res, "status": key.upper() + "_INVALID_PLAN"}
        mm = E._evaluate(b, reduced, rp.plan, costs, cohort, 1, 1, with_detail=False)
        if mm["status"] != "COMPLETE":
            return {**res, "status": key.upper() + "_" + mm["status"]}
        res["cost_" + key] = mm["metrics"]["Cost_ctl"]
        res["td_all_" + key] = mm["metrics"]["TD_all_min"]
    res["gain_vs_rate"] = 1 - res["cost_emit"] / res["cost_rate"]
    res["gain_vs_need_star"] = 1 - res["cost_emit"] / res["cost_need_star"]
    res["emit_beats_both"] = int(res["cost_emit"] < min(res["cost_rate"], res["cost_need_star"]))
    return res


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.6f}"
    return "" if v is None else str(v)


def run_chunk(scenario, variant, n, capacities=CAPACITIES):
    st = E._static(scenario)
    base = st["bundle"].flights
    rows = []
    for i in range(n + 1):
        flights = sample_flights(base, variant, scenario, i)
        costs = sample_costs(base, st["costs"], variant, scenario, i)
        bj = replace(st["bundle"], flights=tuple(flights))
        cohort = cohort_rule(bj)
        if i == 0 and cohort != st["cohort"]:
            raise ValueError("cohort rule does not reproduce the frozen cohort")
        for c in capacities:
            r = evaluate(scenario, c, flights, costs, cohort)
            if i == 0:   # original data must reproduce the web engine exactly
                ref = E.solve(scenario, c, 1, 1)["methods"]
                for key, method in (("cost_emit", E.EMIT), ("cost_rate", RATE), ("cost_need_star", NEED_STAR)):
                    if abs(r[key] - ref[method]["metrics"]["Cost_ctl"]) > 1e-6:
                        raise ValueError(f"sample 0 mismatch {scenario} C={c} {key}")
            rows.append({"scenario": scenario, "variant": variant, "sample": i, "capacity": c, **r})
    return rows


def _raw_path(scenario, variant):
    return OUT / f"RAW_{scenario}_{variant}.csv"


def write_raw(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: _fmt(r.get(k)) for k in FIELDS})


def _q(values):
    qs = statistics.quantiles(values, n=20, method="inclusive")
    return {"p05": qs[0], "p25": qs[4], "p50": qs[9], "p75": qs[14], "p95": qs[18],
            "mean": statistics.fmean(values), "min": min(values), "max": max(values)}


def summarize():
    out_rows, meta_runs = [], {}
    for scn in SCENARIOS:
        for var in VARIANTS:
            path = _raw_path(scn, var)
            if not path.exists():
                raise FileNotFoundError(f"missing {path.name}; run that chunk first")
            with path.open(encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            meta_runs[path.name] = {"rows": len(rows)}
            for c in CAPACITIES:
                rc = [r for r in rows if int(r["capacity"]) == c]
                base = [r for r in rc if r["sample"] == "0"][0]
                smp = [r for r in rc if r["sample"] != "0"]
                ok = [r for r in smp if r["status"] == "COMPLETE"]
                row = {"scenario": scn, "variant": var, "capacity": c, "n_samples": len(smp),
                       "n_complete": len(ok), "n_emit_beats_both": sum(int(r["emit_beats_both"]) for r in ok)}
                for key in ("gain_vs_rate", "gain_vs_need_star"):
                    vals = [float(r[key]) for r in ok]
                    b = float(base[key])
                    for k, v in _q(vals).items():
                        row[f"{key}_{k}"] = v
                    row[f"{key}_goc"] = b
                    row[f"{key}_goc_hang_phan_tram"] = sum(v <= b for v in vals) / len(vals)
                out_rows.append(row)
    fields = list(out_rows[0])
    with (OUT / "SUMMARY_DO_NHAY_GIO_YEU_CAU.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        for r in out_rows:
            w.writerow({k: _fmt(v) for k, v in r.items()})
    meta = {"label": LABEL, "question": "Kết luận E-MIT < Rate-based và Need-based* có phụ thuộc vào một bộ giờ yêu cầu không",
            "variants": VARIANTS, "scenarios": SCENARIOS, "capacities": CAPACITIES,
            "alpha": 1, "beta": 1, "seed_scheme": "random.Random('TSN-H3|<variant>|<scenario>|<i>'); AT dùng giờ của A, xáo tàu bằng hậu tố '|tau_bay'",
            "cohort_rule": "chuyến được nhận từ phút 120 trong lịch năng lực bình thường; tái tạo đúng 113/112 chuyến của bộ gốc",
            "sample_0": "bộ gốc, chỉ để đối chiếu, khớp engine.solve; không tính vào thống kê",
            "engine_code_sha256": E.code_sha256(),
            "input_sha256": {s: E._static(s)["hashes"] for s in SCENARIOS},
            "raw_files": meta_runs}
    (OUT / "META_DO_NHAY_GIO_YEU_CAU.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True, default=list) + "\n", encoding="utf-8")
    return out_rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--scenario", choices=SCENARIOS)
    p.add_argument("--variant", choices=tuple(VARIANTS))
    p.add_argument("--n", type=int, default=N_DEFAULT)
    p.add_argument("--summarize", action="store_true")
    p.add_argument("--all", action="store_true")
    a = p.parse_args(argv)
    if a.all:
        for s in SCENARIOS:
            for v in VARIANTS:
                write_raw(run_chunk(s, v, a.n), _raw_path(s, v))
                print("xong", s, v, flush=True)
        summarize()
    elif a.summarize:
        summarize()
    elif a.scenario and a.variant:
        write_raw(run_chunk(a.scenario, a.variant, a.n), _raw_path(a.scenario, a.variant))
        print("xong", a.scenario, a.variant)
    else:
        p.error("cần --scenario và --variant, hoặc --summarize, hoặc --all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
