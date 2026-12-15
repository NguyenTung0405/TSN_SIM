"""TSN research Step 03: reproducible, deliberately provisional comparison.

Uses new v2 balanced cost data and a frozen TSN onset cohort, NEVER S06.
Rate / Need methods use the same E1 requests, cost coefficients, scheduler,
sector/group/shared constraints and 12-period censoring policy as E-MIT.
The two Need variants MUST NOT be conflated: paper-literal diagnostic versus
explicit TSN sector-share adaptation. See docs/STEP03_METHOD_DECISIONS.md.

Run: python -B -m tsn_sim.research_step03 --root .
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

from .baselines import make_baseline_plan
from .emit import NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, load_inputs, sha256
from .objectives import PaperObjectiveAdapter, quota_load
from .research_trial import all_normal_schedule, dual_metrics, load_costs, load_frozen_cohort
from .scheduler import schedule, validate_quota_plan

CONTRACT_V2 = "config/research_contract_v2_BALANCED_REVIEW.json"
OUT_DIR = "results/step03_exploratory"
LABEL = "ENGINEERING_PRELIMINARY_NOT_FINAL_HUANG_METHOD_COMPARISON"
RATE = "RATE_HUANG_INTEGERIZED"
NEED_STAR = "NEED_SECTOR_SHARE_TSN_STAR"
NEED_LITERAL = "NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC"
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
NORMAL = "ALL_NORMAL_DIAGNOSTIC_NOT_METHOD"


def _validate_balanced_rows(bundle, rows, contract):
    """Check the declared synthetic assignment, without generating/replacing data.

    Counts alone cannot detect two economic records exchanged within a bucket.
    Reconstruct V2's declared group/period rotation from immutable requests.
    """
    flights = {f.flight_id: f for f in bundle.flights}
    if len(rows) != len(flights) or {r["flight_id"] for r in rows} != set(flights):
        raise ValueError("balanced cost roster does not match immutable flights")
    groups = sorted(bundle.config.group_caps)
    tau = Fraction(str(bundle.config.period_length_min))
    buckets = {}
    for f in bundle.flights:
        j = int(Fraction(str(f.requested_min)) // tau)
        buckets.setdefault((j, f.group_id), []).append(f)
    for bucket in buckets.values():
        bucket.sort(key=lambda f: (f.requested_min, f.flight_id))
    assignment = contract["aircraft_proxy"]["assignment"]
    pairs = assignment["ATR72_groups_by_period_zero_based"]
    if len(pairs) != bundle.scenario["active_demand_periods"]:
        raise ValueError("balanced assignment has incorrect demand-period coverage")
    occurrences = Counter()
    selected = set()
    for j, pair in enumerate(pairs):
        if len(set(pair)) != len(pair):
            raise ValueError("balanced group pair contains duplicates")
        for g in pair:
            if g not in groups or (j, g) not in buckets:
                raise ValueError("unknown or empty balanced assignment bucket")
            bucket = buckets[j, g]
            index = (occurrences[g] + groups.index(g)) % len(bucket)
            selected.add(bucket[index].flight_id)
            occurrences[g] += 1
    for row in rows:
        f = flights[row["flight_id"]]
        expected_period = int(Fraction(str(f.requested_min)) // tau)
        if (int(row["period_id"]) != expected_period or row["group_id"] != f.group_id
                or Fraction(row["requested_admission_min"]) != Fraction(str(f.requested_min))):
            raise ValueError("balanced row changes immutable flight attributes")
        typ = "ATR72" if f.flight_id in selected else "A320"
        if row["physical_type_assumed"] != typ:
            raise ValueError("balanced aircraft ID differs from declared rotation")
        proxy = "L" if typ == "ATR72" else "M"
        if row["economic_cost_class_proxy"] != proxy + "_ECONOMIC_PROXY_NOT_WAKE":
            raise ValueError("economic cost proxy label must not imply a wake class")
        spec = contract["aircraft_proxy"]["physical_types"][typ]
        hourly = spec["cost_per_hour"] + spec["passengers"] * spec["pax_cost_each_per_hour"]
        if Fraction(row["total_hourly_delay_cost_paper_units"]) != hourly:
            raise ValueError("displayed hourly cost differs from contract coefficients")
        if not math.isclose(float(row["cost_paper_units_per_delay_min"]), hourly / 60,
                            rel_tol=0, abs_tol=1e-9):
            raise ValueError("displayed minute rate differs from hourly conversion")


def _full_quotas(bundle, reduced_allocations):
    reduced = tuple(bundle.scenario["reduced_periods_zero_based"])
    nominal = dict(bundle.config.group_caps)
    plan = []
    for j in range(len(bundle.config.sector_capacities)):
        if j in reduced:
            row = {g:int(reduced_allocations[g][reduced.index(j)]) for g in nominal}
        else:
            row = dict(nominal)
        plan.append(row)
    return validate_quota_plan(bundle.config, tuple(plan))


def _L_from_quotas(bundle, quotas):
    reduced = tuple(bundle.scenario["reduced_periods_zero_based"])
    if reduced != (2,3):
        raise ValueError("v2 Step03 comparison requires reduced periods 2,3")
    return sum(quota_load(tuple(quotas[j][g] for j in reduced),
        recovery_cap=bundle.config.group_caps[g],
        convention="IMBALANCE_PLUS_FIRST_RECOVERY") for g in bundle.config.group_caps)


def _backlog_stats(outcome, bundle):
    rows = []
    for j in range(len(bundle.config.sector_capacities)):
        period = [p for p in outcome.periods if p.period_id == j]
        rows.append({"period_id": j,"admitted":sum(p.admitted for p in period),
             "new_demand":sum(p.new_demand for p in period),
             "backlog_end":sum(p.backlog_end for p in period)})
    start_recovery = bundle.scenario["reduced_periods_zero_based"][-1] + 1
    recovery_cleared = next((j for j in range(start_recovery,len(rows))
                           if rows[j]["backlog_end"]==0), None)
    return rows, {
        "max_backlog": max(row["backlog_end"] for row in rows),
        "all_backlog_first_zero_period_after_degradation": recovery_cleared,
        "unfinished_count_at_horizon":outcome.unfinished_count,
    }


def _evaluate(bundle, plan, costs, cohort, alpha, beta):
    plan = validate_quota_plan(bundle.config, plan)
    outcome = schedule(bundle.config, bundle.flights, plan)
    issues = outcome.audit(bundle.config, bundle.flights, plan)
    if issues:
        raise ValueError("plan violates scheduler invariants: " + str(issues))
    metric = dual_metrics(outcome, costs, cohort)
    L = _L_from_quotas(bundle, plan)
    J = None if metric["status"] != "COMPLETE" else alpha*metric["Cost_ctl"]+beta*L
    backlog, summary = _backlog_stats(outcome,bundle)
    quotas = [{"period_id":j,"group_quotas":dict(q),"sector_quota_total":sum(q.values()),
               "sector_capacity":bundle.config.sector_capacities[j],"unallocated_sector_slots":bundle.config.sector_capacities[j]-sum(q.values())}
              for j,q in enumerate(plan)]
    return {"metrics":{**metric,"L":L,"J":J,**summary},
            "quotas":quotas,"backlog":backlog,"schedule_flights":[asdict(f) for f in outcome.flights],
            "schedule_periods":[asdict(p) for p in outcome.periods],
            "scheduler_audit":"PASS"}


def run(root=PROJECT_ROOT):
    root = inside_project(root)
    bundle = load_inputs(root)
    contract_file = root / CONTRACT_V2
    contract = json.loads(contract_file.read_text(encoding="utf-8"))
    if contract.get("contract_version") != "TSN_R1_R6_DUAL_COST_v2_BALANCED_REVIEW":
        raise ValueError("unexpected TSN v2 research contract")
    if contract["status"] != "USER_APPROVED_BALANCED_R2_FIXED113_TSN_PROVISIONAL_BASELINE_RULES":
        raise ValueError("unexpected approval status: " + contract["status"])
    cohort = load_frozen_cohort(bundle,root,contract)
    if len(cohort) != 113:
        raise ValueError("fixed control cohort must have 113 precommitted IDs")
    costs, physical_counts = load_costs(bundle,root,contract)
    balanced = Counter()
    atr_periods = Counter()
    cost_rows = _read_csv(root / contract["aircraft_proxy"]["cost_inputs_csv"])
    _validate_balanced_rows(bundle, cost_rows, contract)
    for row in cost_rows:
        if row["physical_type_assumed"]=="ATR72":
            balanced[row["group_id"]] += 1
            atr_periods[int(row["period_id"])] += 1
    if dict(balanced) != {"G1":4,"G2":3,"G3":3,"G4":3,"G5":3}:
        raise ValueError("ATR72 distribution differs from approved group layout")
    if dict(atr_periods) != {j:2 for j in range(8)}:
        raise ValueError("ATR72 distribution differs from 2 flights per demand period")
    degraded = tuple(bundle.scenario["reduced_periods_zero_based"])
    adapter = PaperObjectiveAdapter(bundle.config,bundle.flights,degraded,costs,
        cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1", control_flight_ids=cohort,
        load_convention=contract["stability"]["convention"])
    alpha, beta = contract["weights"]["alpha"], contract["weights"]["beta"]
    if (alpha,beta)!=(1,1):
        raise ValueError("primary v2 study expects paper-oriented weights 1:1")
    e = three_stage_emit(bundle.config.group_caps,
          tuple(bundle.config.sector_capacities[j] for j in degraded),
          NamedObjective("Huang_stage1_fixed113_cost_proxy",adapter.aggregate_cost),
          NamedObjective("Huang_stage3_fixed113_cost_proxy",adapter.strategy_cost),
          NamedObjective("Huang_Eq12_recovery_included",adapter.strategy_load),
          alpha,beta,PAPER_DISTINCT_SEPARATORS,
          shared_groups=bundle.config.shared_groups,shared_budget=bundle.config.shared_budget)
    if e.status!="FEASIBLE" or e.stage3 is None:
        raise ValueError("E-MIT returned non-feasible status; cannot evaluate comparisons")
    plans={EMIT:_full_quotas(bundle,e.stage3.allocation)}
    for method in (RATE,NEED_STAR,NEED_LITERAL):
        plans[method] = make_baseline_plan(bundle,method)
    evaluated={method:_evaluate(bundle,plan,costs,cohort,alpha,beta)
               for method,plan in plans.items()}
    normal=all_normal_schedule(bundle)
    normal_issues=normal.audit(bundle.config.__class__(
        bundle.config.period_length_min,
        (bundle.scenario["normal_sector_capacity_per_period"],)*len(bundle.config.sector_capacities),
        bundle.config.group_caps,bundle.config.shared_groups,bundle.config.shared_budget),
        bundle.flights,tuple(dict(bundle.config.group_caps) for _ in bundle.config.sector_capacities))
    if normal_issues:
        raise ValueError("normal schedule audit failed")
    normal_metrics=dual_metrics(normal,costs,cohort)
    em= evaluated[EMIT]["metrics"]
    if em["status"]=="COMPLETE":
        for actual, expected, label in ((em["Cost_ctl"],e.stage3.cost,"Cost"),
                (em["L"],e.stage3.load,"L"),(em["J"],e.stage3.objective,"J")):
            if not math.isclose(actual,expected,rel_tol=0,abs_tol=1e-6):
                raise ValueError("post-schedule three-stage " + label + " mismatch")
    output={
        "research_status":LABEL,
        "scientific_status":"NOT_FINAL_NEED_BASELINE_EQ_ROUNDING_AND_REPORTING_ASSUMPTIONS_STILL_DOCUMENTED",
        "method_roles":{
            EMIT:"Huang-inspired three-stage E-MIT, optimum conditional on Stage1 totals",
            RATE:"Huang Sec6.2(i) with deterministic integer rounding",
            NEED_STAR:"Researcher-reviewed TSN adaptation q=beta*Cw, not printed Huang equation",
            NEED_LITERAL:"Literal printed Huang Sec6.2(ii) q=beta*K_i with half-up integer rounding; may leave capacity unused",
            NORMAL:"Identical 144 requests with all periods at normal capacity; diagnostic, not allocation baseline",
        },
        "scope":"144 synthetic TSN flights, fixed113 Cost_ctl proxy, same E1 requests all methods",
        "economic_type_counts":physical_counts,"economic_ATR72_group_counts":dict(balanced),
        "cohort_count":len(cohort),"cohort_id_sha256":sha256(root / "data/control_cohort_TSNR3_FIXED113_REVIEW.csv"),
        "source_input_sha256":bundle.hashes,
        "cost_v2_sha256":sha256(root / contract["aircraft_proxy"]["cost_inputs_csv"]),
        "contract_sha256":sha256(contract_file),
        "Huang_paper_sha256":sha256(root / "references/Huang_et_al_2019.pdf"),
        "three_stage_scope":"restricted Stage1 totals; no global optimum guarantee",
        "methods":evaluated,
        "normal_capacity_same_requests_metrics":normal_metrics,
        "Huang_algorithm_details":{"stage1":asdict(e.stage1),"stage3":asdict(e.stage3),
            "stage2_candidates_count":{g:len(a) for g,a in e.stage2_candidates.items()}},
        "limitations":[
            "A320/ATR72 are synthetic cost proxies; ATR72 L is NOT wake turbulence classification",
            "Slotting delays and 5 pre-onset carry-ins included in fixed113 frozen cohort",
            "TSN abstract gate admission delay is NOT Huang's operational CTOT ground delay",
            "Rate-based requires an integerization method not fixed in paper",
            "Need-based* q=beta*Cw modifies the paper's printed q=beta*K_i expression; both are provided, neither silently substituted",
            "G4/G5 shared budget is redundant under fixed caps 4+4=8",
            "No real TSN 3D sector capacity, separation, speed profile, FPL/CTOT validation",
            "Single balanced E1 does not establish method superiority; E2 skew and scientific comparison review are needed",
        ]}
    return output


def _read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _write_csv(path, records):
    if not records:
        return
    path=check_output_file(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def write_results(root, report, outdir=OUT_DIR):
    root=inside_project(root)
    base=inside_project(root/outdir)
    if not base.is_relative_to(root/"results"):
        raise ValueError("research output must stay under results")
    base.mkdir(parents=True,exist_ok=True)
    target=check_output_file(base/"STEP03_EXPLORATORY_COMPARISON.json")
    target.write_text(json_text(report),encoding="utf-8",newline="\n")
    normal=report["normal_capacity_same_requests_metrics"]
    method_rows=[];quota_rows=[];period_rows=[];flight_rows=[]
    for method, d in report["methods"].items():
        m=d["metrics"]
        method_rows.append({"method":method,"role":report["method_roles"][method],
           "Cost_ctl":m["Cost_ctl"],"Cost_all":m["Cost_all"],"TD_ctl_min":m["TD_ctl_min"],
           "TD_all_min":m["TD_all_min"],"AF_ctl":m["AF_ctl_count"],"AF_all":m["AF_all_count"],
           "L":m["L"],"J":m["J"],"max_backlog":m["max_backlog"],
           "recovery_backlog_zero_period":m["all_backlog_first_zero_period_after_degradation"],
           "unfinished":m["unfinished_count_at_horizon"],
           "vs_normal_Cost_ctl":None if m["Cost_ctl"] is None or normal["Cost_ctl"] is None else m["Cost_ctl"]-normal["Cost_ctl"],
           "research_status":report["research_status"]})
        for q in d["quotas"]:
            quota_rows.append({"method":method,"period_id":q["period_id"],"capacity":q["sector_capacity"],
                 **q["group_quotas"],"quota_sum":q["sector_quota_total"],
                 "unused_quota":q["unallocated_sector_slots"],
                 "research_status":report["research_status"]})
        for p in d["backlog"]:
            period_rows.append({"method":method,**p,"research_status":report["research_status"]})
        for f in d["schedule_flights"]:
            flight_rows.append({"method":method,**f,"research_status":report["research_status"]})
    _write_csv(base/"STEP03_METHOD_METRICS_EXPLORATORY.csv",method_rows)
    _write_csv(base/"STEP03_QUOTA_PLANS_EXPLORATORY.csv",quota_rows)
    _write_csv(base/"STEP03_PERIOD_BACKLOG_EXPLORATORY.csv",period_rows)
    _write_csv(base/"STEP03_FLIGHT_SCHEDULES_EXPLORATORY.csv",flight_rows)
    return base


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=str(PROJECT_ROOT))
    args=parser.parse_args(argv)
    try:
        report=run(args.root)
        path=write_results(args.root,report)
        reduced={name:item["metrics"] for name,item in report["methods"].items()}
        # Escape only console output: Windows stdout may not encode Vietnamese
        # project paths. Saved JSON/CSV remain UTF-8 and byte-compatible.
        print(json.dumps({"research_status":LABEL,"output_dir":str(path),
            "summary":reduced,"normal":report["normal_capacity_same_requests_metrics"]},
            ensure_ascii=True, sort_keys=True, indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("NOT_READY_OR_INVALID_STEP03: "+str(exc))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
