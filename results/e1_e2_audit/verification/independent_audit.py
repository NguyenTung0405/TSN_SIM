"""Independent, stdlib-only frozen E1 V2/E2 audit. Run with python -B.

Reads raw CSV inputs and saved JSON reports; imports no tsn_sim module.
The only write target is the adjacent independent_audit.json. E-MIT beta
enumeration is conditional on frozen Stage 1 totals, not global Eq.(6).
"""
from __future__ import annotations

import csv
from fractions import Fraction as F
import hashlib
import itertools
import json
import os
from pathlib import Path
import stat


LABEL = "EXPLORATORY_NOT_FINAL"
GROUPS = ("G1", "G2", "G3", "G4", "G5")
CAPS = dict(zip(GROUPS, (5, 5, 5, 4, 4)))
BETAS = (0, 1, 100, 1000)
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
SCRIPT = Path(__file__).absolute()
ROOT = SCRIPT.parents[3]
TARGET = SCRIPT.with_name("independent_audit.json")
FAILURES = []
CHECK_COUNT = 0


def plain_path(path):
    """Reject symlinks, junctions and other Windows reparse points."""
    path = Path(path).absolute()
    for candidate in (path, *path.parents):
        if not os.path.lexists(candidate):
            continue
        info = candidate.lstat()
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0)
                & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
            raise ValueError("linked/reparse path rejected: " + str(candidate))
    return path


def source(relative):
    if Path(relative).is_absolute() or ".." in Path(relative).parts:
        raise ValueError("source must be a workspace-relative path")
    return plain_path(ROOT / relative)


def read_json(relative):
    return json.loads(source(relative).read_text(encoding="utf-8"))


def read_csv(relative):
    with source(relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(actual, expected, context):
    global CHECK_COUNT
    CHECK_COUNT += 1
    if (actual is None or expected is None
            or isinstance(actual, (str, bool, dict, list, tuple))
            or isinstance(expected, (str, bool, dict, list, tuple))):
        equal = actual == expected
    else:
        equal = abs(F(str(actual)) - F(str(expected))) <= F(1, 1000000)
    if not equal:
        FAILURES.append({"context": context, "actual": actual, "expected": expected})


def preservation(manifest):
    entries = manifest["protected_files_sha256"]
    check(len(entries), 133, "protected manifest count")
    mismatches = []
    for relative, expected in entries.items():
        observed = hashlib.sha256(source(relative).read_bytes()).hexdigest()
        check(observed, expected, "protected SHA256: " + relative)
        if observed != expected:
            mismatches.append(relative)
    return {"protected_count": len(entries), "mismatches": mismatches,
            "all_preserved": not mismatches}


def raw_inputs(name):
    if name == "E1":
        paths = ("data/flights_E1_timing_provisional_144.csv",
                 "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
                 "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
                 "results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json")
    else:
        paths = ("data/e2/flights_E2_EXPLORATORY.csv", "data/e2/costs_E2_EXPLORATORY.csv",
                 "data/e2/control_cohort_E2_EXPLORATORY.csv",
                 "results/e2_exploratory/E2_RESULTS_EXPLORATORY.json")
    flights = [{"flight_id": row["flight_id"], "group_id": row["group_id"],
                "request": F(row["requested_admission_min"])} for row in read_csv(paths[0])]
    rates = {row["flight_id"]: F(row["aircraft_cost_per_hour_paper_units"])
             + int(row["passenger_count_assumed"])
             * F(row["passenger_cost_per_person_hour_paper_units"])
             for row in read_csv(paths[1])}
    cohort = {row["flight_id"] for row in read_csv(paths[2])}
    frozen = read_json(paths[3])
    hashes = {p: hashlib.sha256(source(p).read_bytes()).hexdigest() for p in paths}
    check(len(flights), 144, name + " raw flight count")
    check(len(cohort), 113 if name == "E1" else 112, name + " frozen cohort count")
    return flights, rates, cohort, frozen, hashes


def one_group(flights, group, windows):
    ordered = sorted((f for f in flights if f["group_id"] == group),
                     key=lambda f: (f["request"], f["flight_id"]))
    assignment = {f["flight_id"]: None for f in ordered}
    index = 0
    for start, end, quota in windows:
        for k in range(quota):
            slot = F(start) + F((end - start) * k, quota)
            if index < len(ordered) and ordered[index]["request"] <= slot:
                assignment[ordered[index]["flight_id"]] = slot
                index += 1
    return assignment


def cost_of(flights, assignment, rates, cohort):
    total = F(0)
    for f in flights:
        scheduled = assignment[f["flight_id"]]
        if scheduled is None:
            raise ValueError("unexpected censored frozen independent schedule")
        if f["flight_id"] in cohort:
            total += (scheduled - f["request"]) * rates[f["flight_id"]] / 60
    return total


def schedule_plan(flights, plan):
    assignment = {}
    for g in GROUPS:
        assignment.update(one_group(flights, g, [(j * 60, (j + 1) * 60, plan[j][g])
                                                for j in range(12)]))
    periods = []
    for j in range(12):
        for g in GROUPS:
            selected = [f for f in flights if f["group_id"] == g]
            begin = sum(f["request"] < j * 60 and
                        (assignment[f["flight_id"]] is None or assignment[f["flight_id"]] >= j * 60)
                        for f in selected)
            new = sum(j * 60 <= f["request"] < (j + 1) * 60 for f in selected)
            admitted = sum(assignment[f["flight_id"]] is not None
                           and j * 60 <= assignment[f["flight_id"]] < (j + 1) * 60
                           for f in selected)
            periods.append({"group_id": g, "period_id": j, "quota": plan[j][g],
                            "backlog_begin": begin, "new_demand": new, "admitted": admitted,
                            "backlog_end": begin + new - admitted})
    return assignment, periods


def conditional_beta(name, flights, rates, cohort, frozen, audit):
    optimizer = frozen["Huang_algorithm_details" if name == "E1" else "optimizer"]
    totals = optimizer["stage1"]["allocations"]
    check(totals, dict(zip(GROUPS, (6, 5, 6, 4, 3) if name == "E1" else (8, 8, 8, 0, 0))),
          name + " current frozen Stage 1 totals")
    candidates, scores = {}, {}
    for g in GROUPS:
        candidates[g] = [(q, totals[g] - q) for q in range(CAPS[g] + 1)
                         if 0 <= totals[g] - q <= CAPS[g]]
        selected = [f for f in flights if f["group_id"] == g]
        for pair in candidates[g]:
            quotas = [CAPS[g]] * 12
            quotas[2:4] = pair
            assignment = one_group(flights, g, [(j * 60, (j + 1) * 60, q)
                                                for j, q in enumerate(quotas)])
            cost = cost_of(selected, assignment, rates, cohort)
            load = (pair[1] - pair[0]) ** 2 + (CAPS[g] - pair[1]) ** 2
            scores[g, pair] = cost, load
    feasible = []
    for rows in itertools.product(*(candidates[g] for g in GROUPS)):
        if any(sum(pair[j] for pair in rows) != 12 for j in (0, 1)):
            continue
        if any(rows[3][j] + rows[4][j] > 8 for j in (0, 1)):
            continue
        cost = sum((scores[g, pair][0] for g, pair in zip(GROUPS, rows)), F(0))
        load = sum(scores[g, pair][1] for g, pair in zip(GROUPS, rows))
        feasible.append((rows, cost, load))
    check(len(feasible), 362 if name == "E1" else 7, name + " feasible fixed-total combinations")
    results = []
    for beta in BETAS:
        rows, cost, load = min(feasible, key=lambda item: (item[1] + beta * item[2], item[0]))
        case = next(c for c in audit["sensitivity"]
                    if c["scenario"] == name and c["method"] == EMIT and c["beta"] == beta)
        observed = tuple(tuple(next(p["quota"] for p in case["group_periods"]
                                    if p["group_id"] == g and p["period_id"] == j)
                               for j in (2, 3)) for g in GROUPS)
        check(observed, rows, f"{name} beta{beta} independent argmin including lex tie")
        for key, expected in (("Cost_ctl", cost), ("L", load), ("J", cost + beta * load)):
            check(case["metrics"][key], expected, f"{name} beta{beta} {key}")
        results.append({"beta": beta, "rows_G1_to_G5": rows,
                        "Cost_ctl_exact": str(cost), "Cost_ctl": float(cost), "L": load,
                        "J_exact": str(cost + beta * load), "J": float(cost + beta * load)})
    return {"stage1_totals": totals, "feasible_combinations": len(feasible),
            "restricted_minimum_L": min(item[2] for item in feasible), "beta_results": results}


def verify_case(case, inputs):
    flights, rates, cohort, frozen, _ = inputs
    prefix = f"{case['scenario']} {case['method']} beta{case['beta']}"
    plan = [{g: next(p["quota"] for p in case["group_periods"]
                     if p["group_id"] == g and p["period_id"] == j) for g in GROUPS} for j in range(12)]
    if case["beta"] == 1 or case["method"] != EMIT:
        original = frozen["methods"][case["method"]]["schedule_periods"]
        check(plan, [{g: next(p["quota"] for p in original
                              if p["group_id"] == g and p["period_id"] == j) for g in GROUPS}
                     for j in range(12)], prefix + " unchanged frozen primary/baseline plan")
    assignment, periods = schedule_plan(flights, plan)
    normal_assignment, normal_periods = schedule_plan(flights, [dict(CAPS) for _ in range(12)])
    by_id = {f["flight_id"]: f for f in flights}
    for f in case["schedule_flights"]:
        raw = by_id[f["flight_id"]]
        check(f["requested_min"], raw["request"], prefix + " request " + f["flight_id"])
        check(f["scheduled_min"], assignment[f["flight_id"]], prefix + " schedule " + f["flight_id"])
        check(f["delay_min"], assignment[f["flight_id"]] - raw["request"], prefix + " delay " + f["flight_id"])
    for observed in case["group_periods"]:
        raw = next(p for p in periods if (p["group_id"], p["period_id"])
                   == (observed["group_id"], observed["period_id"]))
        for key, expected in raw.items():
            check(observed[key], expected, prefix + " group-period " + key)
        check(observed["unused_allocated_slots"], raw["quota"] - raw["admitted"], prefix + " unused slots")
    for scope in ("all", "ctl"):
        selected = [f for f in flights if scope == "all" or f["flight_id"] in cohort]
        td = sum((assignment[f["flight_id"]] - f["request"] for f in selected), F(0))
        cost = cost_of(selected, assignment, rates, {f["flight_id"] for f in selected})
        af = sum(assignment[f["flight_id"]] > f["request"] for f in selected)
        for key, expected in (("TD_" + scope + "_min", td), ("Cost_" + scope, cost),
                              ("AF_" + scope + "_count", af), ("mean_delay_" + scope + "_min", td / len(selected))):
            check(case["metrics"][key], expected, prefix + " sector " + key)
    for row in case["group_metrics"]:
        selected = [f for f in flights if f["group_id"] == row["group_id"]
                    and (row["scope"] == "all" or f["flight_id"] in cohort)]
        delays = [assignment[f["flight_id"]] - f["request"] for f in selected]
        td = sum(delays, F(0)); af = sum(d > 0 for d in delays)
        cost = cost_of(selected, assignment, rates, {f["flight_id"] for f in selected})
        normal_td = sum((normal_assignment[f["flight_id"]] - f["request"] for f in selected), F(0))
        normal_cost = cost_of(selected, normal_assignment, rates, {f["flight_id"] for f in selected})
        for key, expected in (("flight_count", len(selected)), ("TD_min", td), ("AF_count", af),
                              ("mean_delay_min", td / len(selected) if selected else None),
                              ("mean_affected_delay_min", td / af if af else None),
                              ("max_delay_min", max(delays, default=None)), ("Cost", cost),
                              ("normal_TD_min", normal_td), ("normal_Cost", normal_cost),
                              ("excess_TD_vs_normal_min", td - normal_td),
                              ("excess_Cost_vs_normal", cost - normal_cost)):
            check(row[key], expected, prefix + " group " + row["group_id"] + " " + row["scope"] + " " + key)
    actual = {(p["group_id"], p["period_id"]): p["backlog_end"] for p in periods}
    normal = {(p["group_id"], p["period_id"]): p["backlog_end"] for p in normal_periods}
    for row in case["group_recovery"] + [case["sector_recovery"]]:
        members = GROUPS if row["group_id"] == "SECTOR" else (row["group_id"],)
        zero = next((j for j in range(4, 12) if all(actual[g, j] == 0 for g in members)), None)
        sustained_zero = next((j for j in range(4, 12)
                               if all(actual[g, k] == 0 for k in range(j, 12) for g in members)), None)
        excess = next((j for j in range(4, 12)
                       if all(actual[g, k] <= normal[g, k] for k in range(j, 12) for g in members)), None)
        last = max(assignment[f["flight_id"]] for f in flights if f["group_id"] in members)
        for key, expected in (("first_zero_backlog_end_period", zero),
                              ("first_zero_backlog_end_boundary_min", None if zero is None else (zero + 1) * 60),
                              ("first_zero_duration_from_restore_min", None if zero is None else (zero - 3) * 60),
                              ("sustained_zero_backlog_from_period", sustained_zero),
                              ("sustained_excess_clear_period", excess),
                              ("sustained_excess_clear_boundary_min", None if excess is None else (excess + 1) * 60),
                              ("excess_recovery_duration_min", None if excess is None else (excess - 3) * 60),
                              ("all_flights_completed_min", last), ("unfinished_count", 0)):
            check(row[key], expected, prefix + " recovery " + row["group_id"] + " " + key)
    for row in case["sector_periods"]:
        j = row["period_id"]; detail = [p for p in periods if p["period_id"] == j]
        q = sum(p["quota"] for p in detail); n = sum(p["admitted"] for p in detail); capacity = 12 if j in (2, 3) else 23
        for key, expected in (("quota_total", q), ("admitted", n), ("sector_capacity", capacity),
                              ("unallocated_sector_slots", capacity - q), ("unused_allocated_slots", q - n),
                              ("quota_allocation_rate", F(q, capacity)),
                              ("quota_utilization", F(n, q) if q else None), ("sector_utilization", F(n, capacity))):
            check(row[key], expected, prefix + " sector period " + str(j) + " " + key)
    load = sum((plan[3][g] - plan[2][g]) ** 2 + (plan[4][g] - plan[3][g]) ** 2 for g in GROUPS)
    check(case["metrics"]["L"], load, prefix + " independent Eq12")
    check(case["metrics"]["J"], case["metrics"]["Cost_ctl"] + case["beta"] * load, prefix + " same-beta J")


def main():
    plain_path(SCRIPT)
    plain_path(TARGET)
    if not SCRIPT.is_file() or (TARGET.exists() and not TARGET.is_file()):
        raise ValueError("script and adjacent JSON must be ordinary files")
    manifest = read_json("results/e1_e2_audit/verification/PRE_AUDIT_MANIFEST.json")
    if TARGET.relative_to(ROOT).as_posix() in manifest["protected_files_sha256"]:
        raise ValueError("output cannot be a protected file")
    before = preservation(manifest)
    report = read_json("results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json")
    check(report["research_status"], LABEL, "audit exploratory label")
    check(len(report["primary"]), 8, "primary case count")
    check(len(report["sensitivity"]), 32, "same-beta case count")
    scenarios = {name: raw_inputs(name) for name in ("E1", "E2")}
    beta_results = {name: conditional_beta(name, *scenarios[name][:4], report) for name in scenarios}
    for case in report["sensitivity"]:
        verify_case(case, scenarios[case["scenario"]])
    for primary in report["primary"]:
        twin = next(c for c in report["sensitivity"] if c["scenario"] == primary["scenario"]
                    and c["method"] == primary["method"] and c["beta"] == 1)
        check(primary, twin, "primary equals beta1 " + primary["scenario"] + " " + primary["method"])
    after = preservation(manifest)
    result = {"research_status": LABEL, "status": "PASS" if not FAILURES else "FAIL",
              "scope": "INDEPENDENT_STDLIB_RAW_CSV_FRACTION_FROZEN_STAGE1_TOTALS",
              "claims_global_Huang_Eq6_optimum": False,
              "imports_tsn_sim": False, "writes_only": "independent_audit.json adjacent to this script",
              "check_count": CHECK_COUNT, "failure_count": len(FAILURES), "failures": FAILURES,
              "preservation_before": before, "preservation_after": after,
              "conditional_beta_oracles": beta_results,
              "verified_primary_cases": len(report["primary"]),
              "verified_sensitivity_cases": len(report["sensitivity"]),
              "input_sha256": {name: item[4] for name, item in scenarios.items()},
              "limitations": ["Stage 1 totals are read from frozen reports; no independent Stage 1 optimality claim",
                              "All beta searches are conditional on those totals, never global Eq.(6)",
                              "Frozen schedules are complete; censor/empty-scope helper behavior is reviewed in code/tests",
                              "Recovery is a scheduler observation, not literal Huang Eq.(4)"]}
    plain_path(TARGET)
    TARGET.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"research_status": LABEL, "status": result["status"],
                      "check_count": CHECK_COUNT, "failure_count": len(FAILURES),
                      "output": str(TARGET)}, ensure_ascii=True, sort_keys=True))
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    raise SystemExit(main())
