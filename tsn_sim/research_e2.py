"""Independent E2 exploration using the unchanged shared TSN engines."""
import argparse
import csv
from dataclasses import asdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

from .e2_data import load_e2
from .e2_rounding import (rounding_plan, RATE, NEED_STAR, NEED_LITERAL,
    HAMILTON_LEX, HAMILTON_REVERSE_TIES, FLOOR_DIAGNOSTIC, HALF_UP_DIAGNOSTIC)
from .emit import NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, sha256
from .objectives import PaperObjectiveAdapter, quota_load
from .research_trial import all_normal_schedule, dual_metrics
from .scheduler import schedule, validate_quota_plan

LABEL = "EXPLORATORY_NOT_FINAL"
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
NORMAL = "ALL_NORMAL_SAME_E2_REQUESTS_DIAGNOSTIC"
OUT_DIR = "results/e2_exploratory"


def _safe(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: _safe(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_safe(v) for v in value]
    return value


def _objective_signature(inputs):
    """Identical signature is necessary, not sufficient, for a fair comparison."""
    definition = {
        "Cost_ctl_ids": sorted(inputs.cohort), "data_hashes": inputs.hashes,
        "Cost_unit": "PAPER_COST_UNITS", "delay_unit": "MINUTE",
        "event": "ABSTRACT_RESEARCH_GATE", "alpha": 1, "beta": 1,
        "L": "IMBALANCE_PLUS_FIRST_RECOVERY_NO_ONSET",
        "J": "alpha*Cost_ctl+beta*L", "research_status": LABEL,
    }
    return hashlib.sha256(json_text(_safe(definition)).encode("utf-8")).hexdigest()


def _recovery(bundle, outcome, normal, backlog):
    tau = bundle.config.period_length_min
    start = bundle.scenario["reduced_periods_zero_based"][-1] + 1
    horizon = len(bundle.config.sector_capacities)
    actual = {(p.period_id, p.group_id): p.backlog_end for p in outcome.periods}
    reference = {(p.period_id, p.group_id): p.backlog_end for p in normal.periods}
    first_zero = next((j for j in range(start, horizon) if backlog[j]["backlog_end"] == 0), None)
    sustained_excess_clear = next((j for j in range(start, horizon)
        if all(actual[k, g] <= reference[k, g] for k in range(j, horizon)
               for g in bundle.config.group_caps)), None)
    scheduled = [f.scheduled_min for f in outcome.flights if f.scheduled_min is not None]
    return {
        "definition": "SCHEDULER_OBSERVATIONS_NOT_LITERAL_HUANG_RECOVERY_FORMULA",
        "claims_literal_Huang_Eq4": False, "research_status": LABEL,
        "first_zero_backlog_end_period_after_degradation": first_zero,
        "first_zero_backlog_end_boundary_min": None if first_zero is None else (first_zero + 1) * tau,
        "periods_to_first_zero_backlog_end": None if first_zero is None else first_zero + 1 - start,
        "sustained_excess_vs_all_normal_cleared_period": sustained_excess_clear,
        "sustained_excess_clear_boundary_min": None if sustained_excess_clear is None else (sustained_excess_clear + 1) * tau,
        "excess_recovery_duration_min": None if sustained_excess_clear is None else (sustained_excess_clear + 1 - start) * tau,
        "last_observed_scheduled_min": max(scheduled) if scheduled else None,
        "all_flights_completed_min": None if outcome.unfinished_count else max(scheduled, default=0),
    }


def evaluate_plan(inputs, plan, *, normal=None):
    """Same gate, flights, costs, frozen cohort and Eqs.9--12 for every plan."""
    b = inputs.bundle
    plan = validate_quota_plan(b.config, plan)
    outcome = schedule(b.config, b.flights, plan)
    violations = outcome.audit(b.config, b.flights, plan)
    if violations:
        raise ValueError("E2 scheduler invariant failure: " + str(violations))
    metric = dual_metrics(outcome, inputs.attributes, inputs.cohort)
    reduced = tuple(b.scenario["reduced_periods_zero_based"])
    if reduced != (2, 3):
        raise ValueError("E2 preserves the agreed degraded periods 2,3")
    # Eq.12: use the actual first-recovery quota. Declared methods restore K.
    L = sum(quota_load(tuple(plan[j][g] for j in reduced),
                      recovery_cap=plan[4][g],
                      convention="IMBALANCE_PLUS_FIRST_RECOVERY") for g in b.config.group_caps)
    metric.update(L=L, J=None if metric["Cost_ctl"] is None else metric["Cost_ctl"] + L,
                  unfinished_count_at_horizon=outcome.unfinished_count)
    backlog, quotas = [], []
    for j, row in enumerate(plan):
        group_rows = [p for p in outcome.periods if p.period_id == j]
        admitted = sum(p.admitted for p in group_rows)
        backlog.append({
            "period_id": j, "new_demand": sum(p.new_demand for p in group_rows),
            "admitted": admitted, "backlog_end": sum(p.backlog_end for p in group_rows)})
        quotas.append({
            "period_id": j, "group_quotas": dict(row), "sector_quota_total": sum(row.values()),
            "sector_capacity": b.config.sector_capacities[j], "actual_admitted": admitted,
            "unallocated_sector_quota": b.config.sector_capacities[j] - sum(row.values()),
            "unused_allocated_slots": sum(row.values()) - admitted})
    matched = all(sum(plan[j].values()) == b.config.sector_capacities[j] for j in reduced)
    normal = all_normal_schedule(b) if normal is None else normal
    return {
        "research_status": LABEL, "objective_signature": _objective_signature(inputs),
        "metrics": metric, "capacity_matched_to_EMIT": matched,
        "plan": plan, "quotas": quotas, "backlog": backlog,
        "schedule_flights": [asdict(f) for f in outcome.flights],
        "schedule_periods": [asdict(p) for p in outcome.periods],
        "violations": list(violations), "scheduler_audit": "PASS",
        "recovery": _recovery(b, outcome, normal, backlog),
    }


def run(root=PROJECT_ROOT):
    root = inside_project(root)
    inputs = load_e2(root)  # Never create/change a cohort while optimizing.
    b = inputs.bundle
    normal = all_normal_schedule(b)
    reduced = tuple(b.scenario["reduced_periods_zero_based"])
    adapter = PaperObjectiveAdapter(b.config, b.flights, reduced, inputs.attributes,
        cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1", control_flight_ids=inputs.cohort,
        load_convention="IMBALANCE_PLUS_FIRST_RECOVERY")
    optimized = three_stage_emit(b.config.group_caps,
        tuple(b.config.sector_capacities[j] for j in reduced),
        NamedObjective("E2_PRECOMMITTED_COHORT_AGGREGATE_COST", adapter.aggregate_cost),
        NamedObjective("E2_PRECOMMITTED_COHORT_COST", adapter.strategy_cost),
        NamedObjective("E2_EQ12_FIRST_RECOVERY_L", adapter.strategy_load),
        1, 1, PAPER_DISTINCT_SEPARATORS, shared_groups=b.config.shared_groups,
        shared_budget=b.config.shared_budget)
    if optimized.status != "FEASIBLE" or optimized.stage3 is None:
        raise ValueError("E2 restricted optimizer not ready/feasible: " + str(optimized.reason))
    plan = [dict(b.config.group_caps) for _ in b.config.sector_capacities]
    for index, j in enumerate(reduced):
        plan[j] = {g: optimized.stage3.allocation[g][index] for g in b.config.group_caps}
    methods = {EMIT: evaluate_plan(inputs, plan, normal=normal)}
    modes = {}
    for method, mode in ((RATE, HAMILTON_LEX), (NEED_STAR, HAMILTON_LEX),
                         (NEED_LITERAL, HALF_UP_DIAGNOSTIC)):
        rounded = rounding_plan(b, method, mode)
        if rounded.status != "VALID":
            raise ValueError("Primary E2 baseline invalid: " + str(rounded.reason))
        methods[method] = evaluate_plan(inputs, rounded.plan, normal=normal)
        methods[method]["comparison_role"] = rounded.comparison_role
        modes[method] = mode
    primary = methods[EMIT]["metrics"]
    for key, expected in (("Cost_ctl", optimized.stage3.cost), ("L", optimized.stage3.load),
                          ("J", optimized.stage3.objective)):
        if primary[key] is None or not math.isclose(primary[key], expected, rel_tol=0, abs_tol=1e-6):
            raise ValueError("E2 optimizer/post-scheduler mismatch: " + key)
    sensitivity = []
    for method in (RATE, NEED_STAR, NEED_LITERAL):
        rounding_modes = ((HALF_UP_DIAGNOSTIC, FLOOR_DIAGNOSTIC) if method == NEED_LITERAL
                          else (HAMILTON_LEX, HAMILTON_REVERSE_TIES,
                                FLOOR_DIAGNOSTIC, HALF_UP_DIAGNOSTIC))
        for mode in rounding_modes:
            rounded = rounding_plan(b, method, mode)
            case = {
                "method": method, "rounding_mode": mode, "status": rounded.status,
                "reason": rounded.reason, "raw_by_period": rounded.raw_by_period,
                "attempted_plan": rounded.attempted_plan,
                "comparison_role": rounded.comparison_role, "research_status": LABEL,
                "objective_signature": _objective_signature(inputs),
            }
            if rounded.status == "VALID":
                case.update(evaluate_plan(inputs, rounded.plan, normal=normal))
            else:
                case.update(metrics=None, schedule_flights=None, capacity_matched_to_EMIT=False,
                            plan=None, violations=[rounded.reason])
            sensitivity.append(case)
    normal_metrics = dual_metrics(normal, inputs.attributes, inputs.cohort)
    normal_metrics.update(L=None, J=None)
    stages = {"stage1": asdict(optimized.stage1), "stage3": asdict(optimized.stage3)}
    for stage in stages.values():
        stage["research_status"] = LABEL
    return _safe({
        "research_status": LABEL, "scenario": b.scenario, "input_hashes": inputs.hashes,
        "cohort": {"count": len(inputs.cohort), "ids": sorted(inputs.cohort),
                   "rule": "ONSET_AND_SAME_E2_ALL_NORMAL_CARRY_IN_FROZEN_BEFORE_OPTIMIZATION"},
        "comparison_contract": {
            "same_E2_objective_signature": _objective_signature(inputs),
            "Cost_ctl_scope": "FROZEN_E2_INPUT_COHORT", "alpha": 1, "beta": 1,
            "Cost_all_role": "SUPPLEMENTAL_ONLY", "L": "FIRST_RECOVERY_INCLUDED_NO_ONSET",
            "J_arithmetic_shared_within_E2": True, "E1_E2_J_comparable": False,
            "formal_method_fairness_established": False,
            "warning": "Same arithmetic does not approve method validity, integerization or underused-capacity diagnostics"},
        "methods": methods, "primary_rounding_modes": modes,
        "rounding_sensitivity": sensitivity, "normal_same_E2_requests": normal_metrics,
        "normal_schedule_flights": [asdict(f) for f in normal.flights],
        "optimizer": {**stages, "scope": "FIXED_STAGE1_TOTALS_NOT_GLOBAL_EQ6_OPTIMUM"},
        "rounding_explanation": {
            "Rate": "raw=(Cw/Cnormal)*K; E2 (60/23,60/23,60/23,48/23,48/23)",
            "Need_star": "raw=Cw*D/sumD; E2 (10/3,10/3,10/3,4/3,2/3)",
            "literal": "raw=D/sumD*K; E2 (25/18,25/18,25/18,4/9,2/9)",
            "E1_coincidence_not_assumed_for_E2": True,
            "EMIT_rounding_variants": "NOT_APPLICABLE_ALREADY_INTEGER_CANDIDATES",
        },
        "limitations": [
            "Gate delays and frozen onset cohort are TSN adaptations, not CTOT/dynamic Huang F_ctl",
            "Rounding and tie choices are declared exploratory variants, not specified by Huang",
            "Need* beta*Cw differs from printed beta*K_i; literal is a separate diagnostic",
            "Floor/half-up may underuse capacity; invalid over-cap plans are never repaired or scored",
            "Recovery observations are not a literal implementation of Eq4",
            "E2 timing/aircraft-ID/rounding policies require researcher review",
            "No formal superiority, global optimality, operational separation or wake claim"]})


def _write_csv(path, records):
    path = check_output_file(path)
    if not records:
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def write_results(root, report, outdir=OUT_DIR):
    root = inside_project(root)
    out = inside_project(Path(outdir) if Path(outdir).is_absolute() else root / outdir)
    if not any(out.is_relative_to(root / p) for p in (OUT_DIR, "tmp/test_scratch")):
        raise ValueError("E2 output must stay in E2 results or internal test scratch")
    names = ("E2_RESULTS_EXPLORATORY.json", "E2_METRICS_EXPLORATORY.csv",
        "E2_QUOTAS_EXPLORATORY.csv", "E2_BACKLOG_EXPLORATORY.csv",
        "E2_FLIGHTS_EXPLORATORY.csv", "E2_ROUNDING_EXPLORATORY.csv",
        "E2_SENSITIVITY_QUOTAS_EXPLORATORY.csv")
    for name in names:
        check_output_file(out / name)
    inputs = load_e2(root)
    metrics, quotas, backlog, flights, rounding_rows, sensitivity_quotas = [], [], [], [], [], []
    for method, case in report["methods"].items():
        metrics.append({"method": method, **case["metrics"],
            "unfinished_ids": json.dumps(case["metrics"]["unfinished_ids"]),
            **{k: v for k, v in case["recovery"].items() if k not in ("research_status",)},
            "objective_signature": case["objective_signature"],
            "capacity_matched": case["capacity_matched_to_EMIT"],
            "violations": json.dumps(case["violations"]), "research_status": LABEL})
        for row in case["quotas"]:
            quotas.append({"method": method, **{k: v for k, v in row.items() if k != "group_quotas"},
                           **row["group_quotas"], "research_status": LABEL})
        for row in case["schedule_periods"]:
            backlog.append({"method": method, **row, "research_status": LABEL})
        for row in case["schedule_flights"]:
            attr = inputs.attributes[row["flight_id"]]
            hourly = attr.aircraft_per_hour + sum(n * p for n, p in attr.passenger_cohorts)
            cost = None if row["delay_min"] is None else float(hourly * Fraction(str(row["delay_min"])) / 60)
            flights.append({"method": method, **row, "in_Cost_ctl": row["flight_id"] in inputs.cohort,
                            "Cost_all_flight": cost,
                            "Cost_ctl_flight": cost if row["flight_id"] in inputs.cohort else 0,
                            "research_status": LABEL})
    for case in report["rounding_sensitivity"]:
        m = case["metrics"] or {}
        attempted = case["attempted_plan"] or case["plan"]
        rounding_rows.append({
            "method": case["method"], "rounding_mode": case["rounding_mode"],
            "status": case["status"], "reason": case["reason"],
            "comparison_role": case["comparison_role"],
            "q_period2": json.dumps(attempted[2], sort_keys=True) if attempted else None,
            "q_period3": json.dumps(attempted[3], sort_keys=True) if attempted else None,
            "capacity_matched": case["capacity_matched_to_EMIT"],
            **{key: m.get(key) for key in ("Cost_ctl", "Cost_all", "TD_ctl_min", "TD_all_min",
                                          "AF_ctl_count", "AF_all_count", "L", "J")},
            "research_status": LABEL})
        if attempted:
            for j, row in enumerate(attempted):
                sensitivity_quotas.append({"method": case["method"],
                    "rounding_mode": case["rounding_mode"], "status": case["status"],
                    "period_id": j, **row, "quota_sum": sum(row.values()),
                    "sector_capacity": inputs.bundle.config.sector_capacities[j],
                    "research_status": LABEL})
    out.mkdir(parents=True, exist_ok=True)
    (out / names[0]).write_text(json_text(report), encoding="utf-8", newline="\n")
    for name, records in zip(names[1:], (metrics, quotas, backlog, flights, rounding_rows, sensitivity_quotas)):
        _write_csv(out / name, records)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(PROJECT_ROOT))
    args = parser.parse_args(argv)
    try:
        report = run(args.root)
        out = write_results(args.root, report)
        print(json.dumps({"research_status": LABEL, "output_dir": str(out),
            "cohort_count": report["cohort"]["count"],
            "methods": {m: d["metrics"] for m, d in report["methods"].items()}},
            ensure_ascii=True, sort_keys=True, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"status": "NOT_READY_OR_INVALID_E2", "reason": str(exc),
                          "research_status": LABEL}, ensure_ascii=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
