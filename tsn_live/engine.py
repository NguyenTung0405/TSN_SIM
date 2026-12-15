"""Live recompute of the TSN E-MIT study for the web demo.

Every number returned here is produced by calling the same verified engine code
(tsn_sim: scheduler, objectives, emit, baselines, e2_rounding) at request time.
Nothing in tsn_sim, data/, config/ or results/ is modified. The only free
parameters are the reduced-period sector capacity, the weights (alpha, beta),
and the scenario (E1 balanced / E2 skewed). Base case (capacity 12, 1:1) must
reproduce the frozen benchmark exactly; tests/ compares it.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import replace
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from tsn_sim.e2_data import load_e2
from tsn_sim.e2_rounding import (HALF_UP_DIAGNOSTIC, HAMILTON_LEX, NEED_LITERAL,
                                 NEED_STAR, RATE, rounding_plan)
from tsn_sim.emit import NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from tsn_sim.io import load_inputs, sha256
from tsn_sim.objectives import PaperObjectiveAdapter, quota_load
from tsn_sim.research_trial import (all_normal_schedule, dual_metrics, load_costs,
                                    load_frozen_cohort)
from tsn_sim.scheduler import schedule, validate_quota_plan

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_V2 = "config/research_contract_v2_BALANCED_REVIEW.json"
LOAD_CONVENTION = "IMBALANCE_PLUS_FIRST_RECOVERY"
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
NORMAL = "ALL_NORMAL_DIAGNOSTIC_NOT_METHOD"
MODE = "LIVE_RECOMPUTED"
STATUS = "EXPLORATORY_NOT_FINAL"
BASE_CAPACITY = 12
CAPACITY_RANGE = (4, 22)       # 23 = no reduction; swept in tests/test_tsn_live.py
SCENARIOS = ("E1", "E2")
METHOD_LABEL = {
    EMIT: "E-MIT (3 giai đoạn)",
    RATE: "Rate-based",
    NEED_STAR: "Need-based*",
    NEED_LITERAL: "Need-based (nguyên văn, chẩn đoán)",
}
METHOD_ORDER = (EMIT, RATE, NEED_STAR, NEED_LITERAL)


# The tsn_sim modules this engine imports (checked against sys.modules). Listed explicitly so the digest
# is the same on any copy of the project, whether or not it holds other tsn_sim files.
HASHED_MODULES = ("__init__", "baselines", "e2_data", "e2_rounding", "emit", "io",
                  "objectives", "research_trial", "scheduler")


def code_sha256():
    """Digest of the code that determines the numbers: the tsn_sim modules above and this engine.

    Tooling around it (server, sweeps, oracle, snapshot export) is deliberately excluded,
    so adding a script does not invalidate the provenance of already generated results.
    """
    h = hashlib.sha256()
    for p in [ROOT / "tsn_sim" / (m + ".py") for m in HASHED_MODULES] + [Path(__file__)]:
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


@lru_cache(maxsize=None)
def _static(scenario):
    """Frozen inputs, validated once (hash locks, frozen cohort)."""
    if scenario == "E1":
        bundle = load_inputs(ROOT)
        contract = json.loads((ROOT / CONTRACT_V2).read_text(encoding="utf-8"))
        if contract["stability"]["convention"] != LOAD_CONVENTION:
            raise ValueError("unexpected load convention")
        cohort = load_frozen_cohort(bundle, ROOT, contract)
        costs, _ = load_costs(bundle, ROOT, contract)
        files = {"cost": contract["aircraft_proxy"]["cost_inputs_csv"],
                 "cohort": "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
                 "contract": CONTRACT_V2}
        hashes = {k: sha256(ROOT / v) for k, v in files.items()}
        hashes.update(bundle.hashes)
        return {"bundle": bundle, "costs": costs, "cohort": frozenset(cohort), "hashes": hashes}
    if scenario == "E2":
        inputs = load_e2(ROOT)
        return {"bundle": inputs.bundle, "costs": dict(inputs.attributes),
                "cohort": frozenset(inputs.cohort), "hashes": dict(inputs.hashes)}
    raise ValueError("scenario must be E1 or E2")


def _num(value, name, lo, hi):
    if isinstance(value, bool):
        raise ValueError(name + " invalid")
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if not isinstance(value, (int, float)) or not (lo <= value <= hi):
        raise ValueError(f"{name} must be a number in [{lo}, {hi}]")
    return value


def _with_capacity(bundle, capacity):
    reduced = tuple(bundle.scenario["reduced_periods_zero_based"])
    caps = list(bundle.config.sector_capacities)
    for j in reduced:
        caps[j] = capacity
    config = replace(bundle.config, sector_capacities=tuple(caps))
    scenario = dict(bundle.scenario, reduced_sector_capacity_per_period=capacity)
    return replace(bundle, config=config, scenario=scenario), reduced


def _slot_rows(b, plan, outcome):
    """Eq.(8) slot grid for every (period, group), with the flight that took it."""
    tau = Fraction(str(b.config.period_length_min))
    taken = {}
    for f in outcome.flights:
        if f.scheduled_min is not None:
            taken.setdefault((f.group_id, f.scheduled_min), []).append(f.flight_id)
    rows, used = [], 0
    for j, row in enumerate(plan):
        for g in sorted(row):
            q = row[g]
            for k in range(q):
                t = float(tau * j + tau * Fraction(k, q))
                fid = taken.get((g, t))
                if fid:
                    if len(fid) != 1:
                        raise ValueError("two flights share one slot")
                    used += 1
                rows.append({"period": j, "group": g, "k": k, "t": t,
                             "flight": fid[0] if fid else None})
    if used != sum(1 for f in outcome.flights if f.scheduled_min is not None):
        raise ValueError("a scheduled flight does not sit on an Eq.8 slot")
    return rows


def _hourly(attr):
    return attr.aircraft_per_hour + sum(n * p for n, p in attr.passenger_cohorts)


def _evaluate(b, reduced, plan, costs, cohort, alpha, beta, *, normal_delay=None, with_detail=True):
    plan = validate_quota_plan(b.config, plan)
    outcome = schedule(b.config, b.flights, plan)
    issues = outcome.audit(b.config, b.flights, plan)
    if issues:
        raise ValueError("scheduler invariant failure: " + "; ".join(issues))
    metric = dual_metrics(outcome, costs, cohort)
    caps = b.config.group_caps
    L = sum(quota_load(tuple(plan[j][g] for j in reduced), recovery_cap=caps[g],
                       convention=LOAD_CONVENTION) for g in caps)
    J = None if metric["status"] != "COMPLETE" else alpha * metric["Cost_ctl"] + beta * L
    horizon = len(b.config.sector_capacities)
    periods, max_backlog = [], 0
    for j in range(horizon):
        rows = [p for p in outcome.periods if p.period_id == j]
        backlog = sum(p.backlog_end for p in rows)
        max_backlog = max(max_backlog, backlog)
        periods.append({"period": j, "capacity": b.config.sector_capacities[j],
                        "quota_sum": sum(plan[j].values()),
                        "new_demand": sum(p.new_demand for p in rows),
                        "admitted": sum(p.admitted for p in rows),
                        "backlog_end": backlog,
                        "by_group": {p.group_id: {"quota": p.quota, "admitted": p.admitted,
                                                  "new": p.new_demand, "backlog_end": p.backlog_end}
                                     for p in rows}})
    if normal_delay is not None and metric["status"] == "COMPLETE":
        # Decision 27/10/2026: replace AF (always = cohort size) with delay in EXCESS of the
        # all-normal-capacity schedule of the same requests. Cohort flights only.
        by_id = {f.flight_id: f for f in outcome.flights}
        excess = {fid: Fraction(str(by_id[fid].delay_min)) - normal_delay[fid] for fid in cohort}
        out_excess = {"TD_excess_ctl_min": float(sum(excess.values())),
                      "AF_excess_ctl_count": sum(1 for v in excess.values() if v > 0),
                      "cohort_size": len(cohort)}
    else:
        out_excess = {}
    after = reduced[-1] + 1
    cleared = next((j for j in range(after, horizon) if periods[j]["backlog_end"] == 0), None)
    out = {"status": metric["status"],
           "metrics": {**{k: v for k, v in metric.items() if k != "unfinished_ids"},
                       "L": L, "J": J, "max_backlog": max_backlog, **out_excess,
                       "backlog_zero_period": cleared,
                       "unfinished_count": outcome.unfinished_count},
           "quota_plan": [dict(sorted(r.items())) for r in plan],
           "periods": periods}
    if with_detail:
        out["flights"] = [{
            "id": f.flight_id, "group": f.group_id, "requested": f.requested_min,
            "scheduled": f.scheduled_min, "delay": f.delay_min,
            "in_ctl": f.flight_id in cohort,
            "rate_per_min": float(Fraction(_hourly(costs[f.flight_id])) / 60),
            "cost": None if f.delay_min is None else
            float(Fraction(_hourly(costs[f.flight_id])) * Fraction(str(f.delay_min)) / 60)}
            for f in outcome.flights]
        out["slots"] = _slot_rows(b, plan, outcome)
    return out


def _emit_detail(result, adapter, caps, reduced_caps):
    """What the three stages actually did, for the 'quá trình giải' panel."""
    groups = sorted(caps)
    total = sum(reduced_caps)
    stage1 = {"total_slots": total, "allocation": dict(result.stage1.allocations),
              "cost": result.stage1.total_cost,
              "value_curves": {g: [{"A": a, "cost": float(adapter.aggregate_cost(g, a))}
                                   for a in range(0, min(total, len(reduced_caps) * caps[g]) + 1)]
                               for g in groups}}
    stage2 = {}
    for g in groups:
        stage2[g] = [{"quotas": list(c), "cost": float(adapter.strategy_cost(g, c)),
                      "load": float(adapter.strategy_load(g, c)),
                      "chosen": tuple(result.stage3.allocation[g]) == tuple(c)}
                     for c in result.stage2_candidates[g]]
    s3 = result.stage3
    stage3 = {"allocation": {g: list(v) for g, v in s3.allocation.items()},
              "cost": s3.cost, "load": s3.load, "objective": s3.objective,
              "alpha": s3.alpha, "beta": s3.beta}
    return {"stage1": stage1, "stage2": stage2, "stage3": stage3}


def _full_plan(b, reduced, alloc):
    nominal = dict(b.config.group_caps)
    plan = []
    for j in range(len(b.config.sector_capacities)):
        if j in reduced:
            plan.append({g: int(alloc[g][reduced.index(j)]) for g in nominal})
        else:
            plan.append(dict(nominal))
    return tuple(plan)


def _solve(scenario, capacity, alpha, beta):
    t0 = time.perf_counter()
    st = _static(scenario)
    b, reduced = _with_capacity(st["bundle"], capacity)
    costs, cohort = st["costs"], st["cohort"]
    caps = b.config.group_caps
    reduced_caps = tuple(b.config.sector_capacities[j] for j in reduced)
    adapter = PaperObjectiveAdapter(b.config, b.flights, reduced, costs,
        cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1", control_flight_ids=cohort,
        load_convention=LOAD_CONVENTION)
    t_solver = time.perf_counter()
    emit = three_stage_emit(caps, reduced_caps,
        NamedObjective("Huang_stage1_fixed_cohort_cost_proxy", adapter.aggregate_cost),
        NamedObjective("Huang_stage3_fixed_cohort_cost_proxy", adapter.strategy_cost),
        NamedObjective("Huang_Eq12_recovery_included", adapter.strategy_load),
        alpha, beta, PAPER_DISTINCT_SEPARATORS,
        shared_groups=b.config.shared_groups, shared_budget=b.config.shared_budget)
    solver_ms = (time.perf_counter() - t_solver) * 1000
    nb = all_normal_schedule(b)
    normal_delay = {f.flight_id: Fraction(str(f.delay_min)) for f in nb.flights if f.delay_min is not None}
    methods = {}
    if emit.status == "FEASIBLE" and emit.stage3 is not None:
        plan = _full_plan(b, reduced, emit.stage3.allocation)
        methods[EMIT] = _evaluate(b, reduced, plan, costs, cohort, alpha, beta, normal_delay=normal_delay)
        methods[EMIT]["role"] = "PRIMARY_METHOD"
        methods[EMIT]["detail"] = _emit_detail(emit, adapter, caps, reduced_caps)
        m = methods[EMIT]["metrics"]
        if m["J"] is not None:   # post-schedule recomputation must equal the optimizer value
            for a, e in ((m["Cost_ctl"], emit.stage3.cost), (m["L"], emit.stage3.load),
                         (m["J"], emit.stage3.objective)):
                if abs(a - e) > 1e-6:
                    raise ValueError("optimizer / post-scheduler mismatch")
    else:
        methods[EMIT] = {"status": "NOT_FEASIBLE", "reason": str(emit.reason), "metrics": None}
    for method, mode, role in ((RATE, HAMILTON_LEX, "PRIMARY_COMPARATOR"),
                               (NEED_STAR, HAMILTON_LEX, "PRIMARY_COMPARATOR"),
                               (NEED_LITERAL, HALF_UP_DIAGNOSTIC, "PAPER_LITERAL_DIAGNOSTIC")):
        rp = rounding_plan(b, method, mode)
        if rp.status != "VALID":
            methods[method] = {"status": "INVALID_PLAN", "reason": rp.reason, "metrics": None,
                               "role": role,
                               "attempted_plan": None if rp.attempted_plan is None else
                               [dict(sorted(r.items())) for r in rp.attempted_plan]}
            continue
        methods[method] = _evaluate(b, reduced, rp.plan, costs, cohort, alpha, beta, normal_delay=normal_delay)
        methods[method]["role"] = role
    # all-normal diagnostic on the same requests (not a method)
    nm = dual_metrics(nb, costs, cohort)
    normal = {"metrics": {k: v for k, v in nm.items() if k != "unfinished_ids"},
              "flights": [{"id": f.flight_id, "scheduled": f.scheduled_min, "delay": f.delay_min}
                          for f in nb.flights]}
    ref_cost = normal["metrics"]["Cost_ctl"]
    for m in methods.values():
        mm = m.get("metrics")
        if mm and mm.get("Cost_ctl") is not None and ref_cost is not None:
            mm["excess_cost_vs_normal"] = mm["Cost_ctl"] - ref_cost
    elapsed = (time.perf_counter() - t0) * 1000
    return {
        "mode": MODE, "research_status": STATUS,
        "label": "Tính trực tiếp bằng solver đã kiểm chứng - không phải kết quả đóng băng",
        "request": {"scenario": scenario, "reduced_capacity": capacity, "alpha": alpha, "beta": beta},
        "is_reference_case": capacity == BASE_CAPACITY and alpha == 1 and beta == 1,
        "scenario_info": {
            "periods": len(b.config.sector_capacities), "tau_min": b.config.period_length_min,
            "reduced_periods": list(reduced), "normal_capacity": b.scenario["normal_sector_capacity_per_period"],
            "group_caps": dict(caps), "flight_count": len(b.flights), "cohort_count": len(cohort),
            "capacities": list(b.config.sector_capacities),
            "demand_by_group": {g: sum(1 for f in b.flights if f.group_id == g) for g in sorted(caps)},
            "demand_first_period": {g: sum(1 for f in b.flights if f.group_id == g
                                           and f.requested_min < b.config.period_length_min)
                                    for g in sorted(caps)}},
        "methods": methods, "method_order": list(METHOD_ORDER), "method_label": METHOD_LABEL,
        "normal": normal,
        "provenance": {"code_sha256": code_sha256(), "input_sha256": st["hashes"],
                       "engine": "tsn_sim (unchanged)", "rounding_for_baselines": "Hamilton (lexicographic ties); literal=half-up diagnostic"},
        "timing_ms": {"solver_3_stage": round(solver_ms, 1), "total": round(elapsed, 1)},
        "limitations": [
            "Dữ liệu tổng hợp (144 chuyến, 5 nhóm trừu tượng); không phải lưu lượng hay năng lực công bố của TSN.",
            "Chi phí là đơn vị theo Bảng 3 của bài báo (A320/ATR72 proxy), không phải tiền thật.",
            "Tối ưu có điều kiện theo tổng slot Giai đoạn 1, không bảo chứng tối ưu toàn cục.",
            "Chậm trễ là chậm tại cổng nghiên cứu trừu tượng, không phải CTOT thực.",
            "Hạn ngạch mỗi nhóm cho phép q ≤ K (Eq.(7) của paper in q < K).",
            "Chi phí và J chỉ tính trên nhóm chuyến cố định (113 ở E1, 112 ở E2), thay cho tập chuyến động F_ctl của paper.",
            "L gồm cả bước khôi phục về mức bình thường: diễn giải của TSN, vì Eq.(12) và Bảng 7 của paper không khớp nhau.",
            "Need-based* là chuyển thể của TSN; bản đúng chữ paper chỉ dùng để chẩn đoán. E-MIT biết đủ thông tin từng chuyến, hai cách đơn giản thì không.",
        ]}


@lru_cache(maxsize=512)
def _cached(scenario, capacity, alpha, beta):
    return _solve(scenario, capacity, alpha, beta)


def solve(scenario="E1", reduced_capacity=BASE_CAPACITY, alpha=1, beta=1):
    if scenario not in SCENARIOS:
        raise ValueError("scenario must be E1 or E2")
    capacity = _num(reduced_capacity, "reduced_capacity", *CAPACITY_RANGE)
    if capacity != int(capacity):
        raise ValueError("reduced_capacity must be an integer")
    hits = _cached.cache_info().hits
    result = _cached(scenario, int(capacity), _num(alpha, "alpha", 0, 10000), _num(beta, "beta", 0, 10000))
    # Never present a replayed in-process result as a fresh computation.
    return dict(result, cache_hit=_cached.cache_info().hits > hits)
