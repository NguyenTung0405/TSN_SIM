"""TSN_SIM exploratory E1 contract trial: frozen-control Cost vs full-horizon Cost.

Never claims real CTOT, ATS separation, or proven three-stage global optimum.
Run as python -B -m tsn_sim.research_trial --root .

This is separate from the original Step02 `optimize` command/status and
keeps the four original locked inputs byte-identical.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from .emit import NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, load_inputs, sha256
from .objectives import FlightCost, ObjectiveNotReady, PaperObjectiveAdapter, delay_cost, quota_load
from .scheduler import FlowConfig, schedule

CONTRACT_REL = "config/research_contract_v1_REVIEW.json"
COHORT_REL = "data/control_cohort_TSNR3_FIXED113_REVIEW.csv"


def _csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load_research_contract(root, relative_path=None):
    """Read the same review-level contract for trial and sensitivity runs."""
    path = inside_project(root / (CONTRACT_REL if relative_path is None else relative_path))
    contract = json.loads(path.read_text(encoding="utf-8"))
    if contract["status"] != "USER_APPROVED_PRINCIPLES_DETAIL_ASSUMPTIONS_UNDER_REVIEW":
        raise ValueError("unknown contract approval level")
    return contract


def all_normal_schedule(bundle):
    """Normal comparator on SAME E1 requests; NEVER E0 slot-aligned fixture."""
    sc = bundle.scenario
    config = FlowConfig(
        bundle.config.period_length_min,
        (sc["normal_sector_capacity_per_period"],) * len(bundle.config.sector_capacities),
        bundle.config.group_caps,
        bundle.config.shared_groups,
        bundle.config.shared_budget,
    )
    normal_quotas = tuple(dict(config.group_caps) for _ in config.sector_capacities)
    result = schedule(config, bundle.flights, normal_quotas)
    assert not result.audit(config, bundle.flights, normal_quotas)
    return result


def freeze_cost_control_cohort(bundle, onset_min):
    """TSN adaptation of F_ctl, fully deterministic and independent of E-MIT choice.

    Include post-onset requests plus flights carried into the onset by a
    predeclared all-normal reference on the same requests (pre-onset carry-in).
    Not claimed identical to Huang's dynamic T_fc-derived F_ctl.
    """
    normal = all_normal_schedule(bundle)
    requested = {f.flight_id: f.requested_min for f in bundle.flights}
    members = {}
    for row in normal.flights:
        if requested[row.flight_id] >= onset_min:
            members[row.flight_id] = "REQUEST_AT_OR_AFTER_ONSET"
        elif row.scheduled_min is not None and row.scheduled_min >= onset_min:
            members[row.flight_id] = "PRE_ONSET_NORMAL_REFERENCE_CARRY_IN"
    return members


def load_frozen_cohort(bundle, root, contract):
    onset = contract["control_cohort"]["onset_min"]
    expected = freeze_cost_control_cohort(bundle, onset)
    rows = _csv(root / COHORT_REL)
    if len(rows) != len(expected) or len({r.get('flight_id') for r in rows}) != len(rows):
        raise ValueError("frozen control cohort row count or unique IDs invalid")
    got = {r["flight_id"]: r["selection_reason"] for r in rows}
    if got != expected:
        raise ValueError("frozen control cohort changed relative to normal reference")
    return frozenset(got)


def load_costs(bundle, root, contract):
    path = root / contract["aircraft_proxy"]["cost_inputs_csv"]
    rows = _csv(path)
    expected = {f.flight_id: f for f in bundle.flights}
    if len(rows) != len(expected) or {r["flight_id"] for r in rows} != set(expected):
        raise ValueError("cost table must match all 144 flight IDs exactly")
    reference = contract["aircraft_proxy"]["physical_types"]
    attrs = {}
    physical = Counter()
    for r in rows:
        fid = r["flight_id"]
        f = expected[fid]
        if r["group_id"] != f.group_id or float(r["requested_admission_min"]) != float(f.requested_min):
            raise ValueError("cost record disagrees with immutable flight: " + fid)
        typ = r["physical_type_assumed"]
        if typ not in reference:
            raise ValueError("unknown synthetic aircraft type")
        t = reference[typ]
        if int(r["aircraft_cost_per_hour_paper_units"]) != t["cost_per_hour"] or int(r["passenger_count_assumed"]) != t["passengers"] or int(r["passenger_cost_per_person_hour_paper_units"]) != t["pax_cost_each_per_hour"]:
            raise ValueError("cost coefficients mismatch contract: " + fid)
        if r["passenger_category_assumed"] != "ORDINARY_SYNTHETIC":
            raise ValueError("passenger category is not approved for this model")
        physical[typ] += 1
        attrs[fid] = FlightCost(int(r["aircraft_cost_per_hour_paper_units"]), ((int(r["passenger_count_assumed"]), int(r["passenger_cost_per_person_hour_paper_units"])),))
    if physical != Counter(contract["aircraft_proxy"]["counts"]):
        raise ValueError("unexpected synthetic aircraft proportions")
    return attrs, dict(physical)


def dual_metrics(outcome, attrs, cohort):
    """R3 user-approved dual reporting; censored totals remain None."""
    missing = [x.flight_id for x in outcome.flights if x.scheduled_min is None or x.delay_min is None]
    if missing:
        return {"status":"CENSORED", "unfinished_ids":missing, "Cost_ctl":None, "Cost_all":None,
                "TD_ctl_min":None, "TD_all_min":None, "AF_ctl_count":None, "AF_all_count":None}
    by_id = {x.flight_id:x for x in outcome.flights}
    ctl_records = [by_id[fid] for fid in sorted(cohort)]
    ctl_cost = delay_cost(ctl_records, attrs)
    all_cost = delay_cost(outcome.flights, attrs)
    assert all_cost >= ctl_cost
    return {
        "status":"COMPLETE", "unfinished_ids": [],
        "Cost_ctl":float(ctl_cost), "Cost_all":float(all_cost),
        "TD_ctl_min":sum(x.delay_min for x in ctl_records),
        "TD_all_min":sum(x.delay_min for x in outcome.flights),
        "AF_ctl_count":sum(x.delay_min>0 for x in ctl_records),
        "AF_all_count":sum(x.delay_min>0 for x in outcome.flights),
    }


def _writing(path, contents):
    path = check_output_file(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json_text(contents),encoding="utf-8",newline="\n")


def run(root=PROJECT_ROOT):
    root = inside_project(root)
    bundle = load_inputs(root)
    contract_path = root / CONTRACT_REL
    contract = load_research_contract(root)
    alpha, beta = contract["weights"]["alpha"], contract["weights"]["beta"]
    control = load_frozen_cohort(bundle, root, contract)
    attrs, physical = load_costs(bundle, root, contract)
    degraded = tuple(bundle.scenario["reduced_periods_zero_based"])
    if degraded != (2,3):
        raise ValueError("this TSN trial only validated for two adjacent degraded periods")
    adapter = PaperObjectiveAdapter(
        bundle.config,bundle.flights,degraded,attrs,
        cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1",control_flight_ids=control,
        load_convention=contract["stability"]["convention"],
    )
    result = three_stage_emit(
        bundle.config.group_caps,
        tuple(bundle.config.sector_capacities[j] for j in degraded),
        NamedObjective("TSN_TEST_STAGE1_FROZEN_FCTL_PROXY_EQ9_11",adapter.aggregate_cost),
        NamedObjective("TSN_TEST_STAGE3_FROZEN_FCTL_PROXY_EQ9_11",adapter.strategy_cost),
        NamedObjective("TSN_TEST_EQ12_INCL_RECOVERY",adapter.strategy_load),
        alpha, beta,
        PAPER_DISTINCT_SEPARATORS,
        shared_groups=bundle.config.shared_groups,
        shared_budget=bundle.config.shared_budget,
    )
    output = {"status": result.status,
        "research_status":"EXPLORATORY_MODEL_DIAGNOSTIC_NOT_FINAL_RESEARCH_RESULT",
        "e1_flight_timing":"USER_APPROVED_SYNTHETIC",
        "stage1":asdict(result.stage1),
        "stage3":None if result.stage3 is None else asdict(result.stage3),
        "stage2_candidates_count":{g:len(v) for g,v in result.stage2_candidates.items()},
        "cohort_count":len(control),"aircraft_distribution":physical,
        "cost_scope":"TSN_FROZEN_ONSET_AND_NORMAL_BASELINE_CARRY_IN_V1",
        "method_scope":"HUANG_RESTRICTED_STAGE1_TOTALS_NOT_GLOBAL_J_OPTIMUM",
        "approvals_pending":[
            "128 A320 and 16 ATR72 deterministic aircraft-ID allocation is a proposed synthetic assumption",
            "F_ctl TSN proxy frozen 113 includes ALL post-onset demands, may exceed Huang dynamic T_fc cohort",
            "Cost units, aircraft proxy map and objective weighting are research assumptions, not real financial costs",
            "No operational MIT pair separation/CTOT/trajectory validation",
        ],
        "input_hashes":bundle.hashes,
        "cost_csv_sha256":sha256(root / contract["aircraft_proxy"]["cost_inputs_csv"]),
        "cohort_csv_sha256":sha256(root / COHORT_REL),
        "contract_sha256":sha256(contract_path),
        "paper_sha256":sha256(root / "references/Huang_et_al_2019.pdf"),
    }
    if result.status == "FEASIBLE":
        quotas=[]
        for j in range(len(bundle.config.sector_capacities)):
            if j in degraded:
                quota={g:result.stage3.allocation[g][degraded.index(j)] for g in bundle.config.group_caps}
            else:
                quota=dict(bundle.config.group_caps)
            quotas.append(quota)
        planned = schedule(bundle.config,bundle.flights,tuple(quotas))
        violations=planned.audit(bundle.config,bundle.flights,tuple(quotas))
        if violations:
            raise ValueError("E1 candidate fails scheduler audit: "+str(violations))
        normal = all_normal_schedule(bundle)
        scenario_metrics=dual_metrics(planned,attrs,control)
        normal_metrics=dual_metrics(normal,attrs,control)
        load=sum(quota_load(result.stage3.allocation[g],recovery_cap=bundle.config.group_caps[g],convention=contract["stability"]["convention"]) for g in bundle.config.group_caps)
        # Huang Eq. (6): use the SAME explicit weights as the optimizer.
        weighted_objective = (None if scenario_metrics["Cost_ctl"] is None else
                              alpha * scenario_metrics["Cost_ctl"] + beta * load)
        if scenario_metrics["status"]=="COMPLETE":
            import math
            if not math.isclose(result.stage3.cost,scenario_metrics["Cost_ctl"],rel_tol=0,abs_tol=1e-7):
                raise ValueError("STAGE3 Cost_ctl does not match actual full scheduler")
            if load!=result.stage3.load:
                raise ValueError("STAGE3 L does not match Eq12 post-schedule")
            if not math.isclose(result.stage3.objective,weighted_objective,rel_tol=0,abs_tol=1e-7):
                raise ValueError("STAGE3 J does not match post-schedule metrics")
        output["candidate_quotas"]=[{"period_id":j,"quotas":q} for j,q in enumerate(quotas)]
        output["E1_quota_candidate_metrics"]={**scenario_metrics,"L":load,
            "J":weighted_objective,
            "unfinished_count":planned.unfinished_count}
        output["E1_same_timetable_all_normal_metrics"]=normal_metrics
        output["Deltas_E1_minus_normal"]={
            k:scenario_metrics[k]-normal_metrics[k] if scenario_metrics[k] is not None and normal_metrics[k] is not None else None
            for k in ("Cost_ctl","Cost_all","TD_ctl_min","TD_all_min","AF_ctl_count","AF_all_count")}
        output["horizon_backlog_by_period"]=[{"period_id":j,
            "backlog_end":sum(p.backlog_end for p in planned.periods if p.period_id==j),
            "admitted":sum(p.admitted for p in planned.periods if p.period_id==j)}
            for j in range(len(bundle.config.sector_capacities))]
        output["scheduler_invariants"]="PASS"
        output["schedule_flights"]=[asdict(x) for x in planned.flights]
        output["schedule_periods"]=[asdict(x) for x in planned.periods]
    return output


def export_csv_companions(root, output, payload):
    """Deterministic, audited CSV views of the exactly same JSON trial."""
    attrs, _ = load_costs(load_inputs(root), root,
        json.loads((root / CONTRACT_REL).read_text(encoding="utf-8")))
    cohort = load_frozen_cohort(load_inputs(root), root,
        json.loads((root / CONTRACT_REL).read_text(encoding="utf-8")))
    base = output.parent
    records = []
    for f in payload.get("schedule_flights",[]):
        spec = attrs[f["flight_id"]]
        rate = spec.aircraft_per_hour + sum(n * price for n, price in spec.passenger_cohorts)
        delay = f["delay_min"]
        records.append({
            "flight_id":f["flight_id"],"group_id":f["group_id"],
            "requested_admission_min":f["requested_min"],"scheduled_admission_min":f["scheduled_min"],
            "delay_min":delay,"cost_scope_Fctl_proxy": "IN_113" if f["flight_id"] in cohort else "OUT_113",
            "hourly_cost_paper_units":rate,
            "flight_cost_all_paper_units":None if delay is None else f"{rate * delay / 60:.8f}",
            "flight_cost_ctl_paper_units":None if delay is None else f"{rate * delay / 60:.8f}" if f["flight_id"] in cohort else "0",
            "research_status":payload["research_status"],
        })
    period_rows = []
    for row in payload.get("schedule_periods",[]):
        period_rows.append({**row,"research_status":payload["research_status"]})
    metric_rows = []
    for metric in ("Cost_ctl","Cost_all","TD_ctl_min","TD_all_min","AF_ctl_count","AF_all_count"):
        a=payload.get("E1_quota_candidate_metrics",{}).get(metric)
        b=payload.get("E1_same_timetable_all_normal_metrics",{}).get(metric)
        metric_rows.append({"metric":metric,"E1_three_stage_quota":a,"same_E1_requests_all_normal_capacity":b,
                            "E1_minus_normal":None if a is None or b is None else a-b,
                            "research_status":payload["research_status"]})
    if payload.get("E1_quota_candidate_metrics"):
        for metric in ("L","J"):
            metric_rows.append({"metric":metric,"E1_three_stage_quota":payload["E1_quota_candidate_metrics"][metric],
                                "same_E1_requests_all_normal_capacity":None,"E1_minus_normal":None,
                                "research_status":payload["research_status"]})
    for name,rows in (("E1_flight_costs_exploratory.csv",records),
                      ("E1_group_period_quotas_exploratory.csv",period_rows),
                      ("E1_cost_scope_comparison_exploratory.csv",metric_rows)):
        if rows:
            path=check_output_file(base/name)
            with path.open("w",encoding="utf-8",newline="") as stream:
                writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
                writer.writeheader();writer.writerows(rows)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=str(PROJECT_ROOT))
    parser.add_argument("--output",default="results/research_trial/TSN_R3_E1_DIAGNOSTIC.json")
    args=parser.parse_args(argv)
    root=inside_project(args.root)
    try:
        outcome=run(root)
        outfile=inside_project(root / args.output)
        if not outfile.is_relative_to(root/"results/research_trial"):
            raise ValueError("trial output must be in results/research_trial")
        _writing(outfile,outcome)
        export_csv_companions(root,outfile,outcome)
        print(json_text({k:v for k,v in outcome.items() if k not in ("schedule_flights","schedule_periods","candidate_quotas","horizon_backlog_by_period")}))
        return 0 if outcome["status"]=="FEASIBLE" else 2
    except (ValueError, KeyError, TypeError, OSError, ObjectiveNotReady) as exc:
        print("NOT_READY_OR_INVALID_TRIAL: "+str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
