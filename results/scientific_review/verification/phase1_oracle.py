"""Independent exact Huang phase-1 oracle; run from anywhere with python -B.

EXPLORATORY_NOT_FINAL. Reads raw CSV and frozen JSON only; imports no TSN
module and never executes an engine, baseline, writer or operational optimizer.
Its sole output is the adjacent phase1_oracle.json. All 185 pre-review paths
are checked before and after the calculation. Fraction arithmetic is used for
requests, Eq.(8) slots and Eqs.(9)-(11) delay cost.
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
SCRIPT = Path(__file__).absolute()
ROOT = SCRIPT.parents[3]
TARGET = SCRIPT.with_name("phase1_oracle.json")
GROUPS = ("G1", "G2", "G3", "G4", "G5")
CAPS = (5, 5, 5, 4, 4)
SC = 24
MANIFEST = "results/scientific_review/verification/PRE_SCIENTIFIC_MANIFEST.json"
CHECKS = 0
FAILURES = []


def plain(path, *, output=False):
    """Reject symlinks and Windows reparse points at every path component.

    For the only output additionally reject hard links and non-regular files.
    Do not resolve a link and write through it, even if its target is local.
    """
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if os.path.lexists(part):
            info = part.lstat()
            if (stat.S_ISLNK(info.st_mode)
                    or getattr(info, "st_file_attributes", 0)
                    & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
                raise ValueError("linked/reparse path rejected: " + str(part))
    if output and os.path.lexists(path):
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("non-regular/hard-linked output rejected: " + str(path))
    return path


def source(relative):
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("input path must remain relative to the declared root")
    return plain(ROOT / relative)


def read_json(relative):
    return json.loads(source(relative).read_text(encoding="utf-8"))


def read_csv(relative):
    with source(relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(relative):
    return hashlib.sha256(source(relative).read_bytes()).hexdigest()


def check(actual, expected, context):
    global CHECKS
    CHECKS += 1
    if actual != expected:
        FAILURES.append({"context": context, "actual": actual, "expected": expected})


def preservation(entries, when):
    check(len(entries), 185, when + ": protected-file count")
    mismatches = []
    for relative, expected in sorted(entries.items()):
        observed = digest(relative)
        check(observed, expected, when + ": SHA256 " + relative)
        if observed != expected:
            mismatches.append(relative)
    return {"protected_count": len(entries), "mismatches": mismatches,
            "all_preserved": not mismatches}


def assign(ordered, windows):
    """Raw FSFS slot allocation, including every flight before cost filtering."""
    times = {}
    index = 0
    for start, end, count in windows:
        if count < 0 or end <= start:
            raise ValueError("invalid slot window")
        for slot_index in range(count):
            slot = F(start) + (F(end) - F(start)) * F(slot_index, count)
            if index < len(ordered) and ordered[index]["request"] <= slot:
                times[ordered[index]["flight_id"]] = slot
                index += 1
    if index != len(ordered):
        raise ValueError("censored cost is unavailable; unscheduled flights remain")
    return times


def aggregate_windows(cap, total):
    prefix = [(0, 60, cap), (60, 120, cap)]
    recovery = [(60 * period, 60 * (period + 1), cap)
                for period in range(4, 12)]
    return prefix + [(120, 240, total)] + recovery


def cost(ordered, times, rates, cohort):
    # Deliberately filter only here. The preceding schedule contains all flights.
    return sum(((times[row["flight_id"]] - row["request"])
                * rates[row["flight_id"]] / 60
                for row in ordered if row["flight_id"] in cohort), F(0))


def exact(value):
    return {"exact": str(value), "decimal": float(value)}


def raw_inputs(name):
    if name == "E1":
        paths = {
            "flights": "data/flights_E1_timing_provisional_144.csv",
            "costs": "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
            "cohort": "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
            "frozen": "results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json",
        }
    else:
        paths = {
            "flights": "data/e2/flights_E2_EXPLORATORY.csv",
            "costs": "data/e2/costs_E2_EXPLORATORY.csv",
            "cohort": "data/e2/control_cohort_E2_EXPLORATORY.csv",
            "frozen": "results/e2_exploratory/E2_RESULTS_EXPLORATORY.json",
        }
    flights = [{"flight_id": row["flight_id"], "group_id": row["group_id"],
                "request": F(row["requested_admission_min"])}
               for row in read_csv(paths["flights"])]
    cost_rows = read_csv(paths["costs"])
    rates = {}
    type_counts = {}
    atr_by_group = {group: 0 for group in GROUPS}
    for row in cost_rows:
        hourly = (F(row["aircraft_cost_per_hour_paper_units"])
                  + F(row["passenger_count_assumed"])
                  * F(row["passenger_cost_per_person_hour_paper_units"]))
        check(hourly, F(row["total_hourly_delay_cost_paper_units"]),
              name + " hourly cost reconstructed: " + row["flight_id"])
        rates[row["flight_id"]] = hourly
        kind = row["physical_type_assumed"]
        type_counts[kind] = type_counts.get(kind, 0) + 1
        atr_by_group[row["group_id"]] += kind == "ATR72"
    cohort_rows = read_csv(paths["cohort"])
    cohort = {row["flight_id"] for row in cohort_rows}
    ids = {row["flight_id"] for row in flights}
    check(len(flights), 144, name + " all-flight count")
    check(len(ids), 144, name + " unique all-flight count")
    check(len(rates), 144, name + " cost count")
    check(set(rates), ids, name + " raw flight/cost ID coverage")
    check(len(cohort_rows), len(cohort), name + " cohort uniqueness")
    check(len(cohort), 113 if name == "E1" else 112, name + " cohort count")
    check(cohort <= ids, True, name + " cohort belongs to all flights")
    check(type_counts, {"A320": 128, "ATR72": 16}, name + " aircraft counts")
    check(tuple(atr_by_group[g] for g in GROUPS),
          (4, 3, 3, 3, 3) if name == "E1" else (5, 4, 4, 2, 1),
          name + " frozen ATR72 distribution")
    frozen = read_json(paths["frozen"])
    frozen_phase1 = (frozen["Huang_algorithm_details"]["stage1"] if name == "E1"
                     else frozen["optimizer"]["stage1"])
    return flights, rates, cohort, frozen_phase1, paths, type_counts, atr_by_group


def scenario(name, audit_rows, audit_primary):
    flights, rates, cohort, frozen, paths, types, atr = raw_inputs(name)
    values = []
    tables = []
    normal = {}
    # No costs or totals are read from a scheduler. Every v_i(A) is rebuilt.
    for group, cap in zip(GROUPS, CAPS):
        ordered = sorted((row for row in flights if row["group_id"] == group),
                         key=lambda row: (row["request"], row["flight_id"]))
        group_values = []
        normal_times = assign(ordered, [(60 * p, 60 * (p + 1), cap)
                                       for p in range(12)])
        normal[group] = exact(cost(ordered, normal_times, rates, cohort))
        for total in range(2 * cap + 1):
            times = assign(ordered, aggregate_windows(cap, total))
            check(len(times), len(ordered), f"{name}/{group}/{total}: all scheduled")
            check(all(times[row["flight_id"]] >= row["request"] for row in ordered),
                  True, f"{name}/{group}/{total}: no early admission")
            proxy = cost(ordered, times, rates, cohort)
            group_values.append(proxy)
            saved = [row for row in audit_rows if row["scenario"] == name
                     and row["group_id"] == group
                     and int(row["aggregate_quota"]) == total]
            check(len(saved), 1, f"{name}/{group}/{total}: unique saved table row")
            if len(saved) == 1:
                check(proxy, F(saved[0]["cost_exact"]),
                      f"{name}/{group}/{total}: exact saved v_i(A)")
            tables.append({"group_id": group, "aggregate_quota": total,
                           "proxy_cost": exact(proxy),
                           "all_flights_scheduled": len(times),
                           "cohort_flights_costed": sum(row["flight_id"] in cohort
                                                        for row in ordered),
                           "unused_aggregate_slots": total - sum(
                               120 <= slot < 240 for slot in times.values())})
        values.append(group_values)

    bounded_count = 0
    sum24_count = 0
    best = None
    winners = []
    domain_digest = hashlib.sha256()
    feasible_digest = hashlib.sha256()
    # itertools.product order is deterministic lexicographic ascending G1..G5.
    # All bounded vectors are visited. Only sum(A)=SC is a phase-1 candidate.
    for vector in itertools.product(*(range(2 * cap + 1) for cap in CAPS)):
        bounded_count += 1
        encoded = (",".join(map(str, vector)) + "\n").encode("ascii")
        domain_digest.update(encoded)
        if sum(vector) != SC:
            continue
        sum24_count += 1
        objective = sum((values[i][a] for i, a in enumerate(vector)), F(0))
        feasible_digest.update(encoded.rstrip(b"\n") + b":"
                               + str(objective).encode("ascii") + b"\n")
        if best is None or objective < best:
            best = objective
            winners = [vector]
        elif objective == best:
            winners.append(vector)
    check(bounded_count, 107811, name + " exhaustive bounded vector count")
    check(sum24_count, 6258, name + " exact-resource vector count")
    selected = winners[0]
    frozen_vector = tuple(frozen["allocations"][group] for group in GROUPS)
    check(selected, frozen_vector, name + " exact lex choice vs frozen phase1")
    check(abs(best - F(str(frozen["total_cost"]))) <= F(1, 1000000), True,
          name + " exact minimum vs frozen float (absolute tolerance 1e-6)")
    primary = [row for row in audit_primary if row["scenario"] == name
               and row["method"] == "EMIT_HUANG_THREE_STAGE_RESTRICTED"]
    check(len(primary), 1, name + " unique audit primary E-MIT row")
    if len(primary) == 1:
        check(tuple(primary[0]["stage1_totals"][group] for group in GROUPS), selected,
              name + " audit primary selected totals")
    saved_selected = tuple(next(int(row["aggregate_quota"]) for row in audit_rows
                                if row["scenario"] == name and row["group_id"] == group
                                and row["selected"] == "True") for group in GROUPS)
    check(saved_selected, selected, name + " saved table selected totals")
    one_unit = []
    for donor in range(5):
        if selected[donor] == 0:
            continue
        for receiver in range(5):
            if donor == receiver or selected[receiver] == 2 * CAPS[receiver]:
                continue
            loss = values[donor][selected[donor] - 1] - values[donor][selected[donor]]
            benefit = values[receiver][selected[receiver]] - values[receiver][selected[receiver] + 1]
            delta = loss - benefit
            check(delta >= 0, True, f"{name}: selected one-unit {GROUPS[donor]} to {GROUPS[receiver]}")
            one_unit.append({"from": GROUPS[donor], "to": GROUPS[receiver],
                             "donor_cost_increase": exact(loss),
                             "receiver_cost_reduction": exact(benefit),
                             "total_cost_change": exact(delta)})
    if name == "E2":
        check(selected, (8, 8, 8, 0, 0), "E2 frozen zero-resource groups")
        check(values[3][0], F(1688512, 15), "E2 G4 real recovery-only v(0)")
        check(values[4][0], F(448231, 15), "E2 G5 real recovery-only v(0)")
        check(values[4][1], values[4][0], "E2 G5 one slot at120 expires before request152")
        check(values[4][2], F(252931, 15), "E2 G5 two aggregate slots cost")
    zero_explanation = None
    if name == "E2":
        zero_explanation = {
            "reason": "The unique minimum assigns 8 to each high-demand group G1-G3. "
                      "G4/G5 costs remain in the objective through their recovery-only schedules. "
                      "Giving G4 its first unit reduces its proxy cost by 36883, less than the 53104.8, "
                      "53913.4 or 53602.4 lost by taking the eighth unit from G1, G2 or G3. "
                      "The best such one-unit exchange still increases total proxy cost by 16221.8. "
                      "These local exchanges explain the selected result; exhaustive enumeration of 6258 candidates proves "
                      "its phase 1 minimum even when multi-unit exchanges have nonlinear benefits.",
            "G4_v0": exact(values[3][0]),
            "G5_v0": exact(values[4][0]),
            "G5_first_unit": "Its only aggregate start is 120, before the next waiting G5 request at 152, "
                             "so it expires and v_G5(1)=v_G5(0). With 2 starts at 120 and 180 its cost falls to 252931/15.",
            "limitations": "Phase 1 minimizes weighted delay cost only. No minimum service, maximum wait or fairness "
                           "constraint is present; beta in later phases cannot alter these frozen aggregate totals. "
                           "This verifies the declared fixture and does not approve the operational delay burden.",
        }
    return {
        "research_status": LABEL,
        "input_sha256": {path: digest(path) for path in paths.values()},
        "fixture": "BALANCED_V2_FIXED113" if name == "E1" else "FROZEN_E2_FIXED112",
        "all_flights": len(flights), "cost_cohort_count": len(cohort),
        "aircraft_counts": types, "ATR72_by_group": atr,
        "per_group_normal_reference_cost": normal,
        "v_i_A_tables": tables,
        "real_v_i_0": {group: exact(values[i][0]) for i, group in enumerate(GROUPS)},
        "enumeration": {
            "bounds_inclusive_G1_to_G5": [2 * cap for cap in CAPS],
            "resource_equality": "A1+A2+A3+A4+A5=24",
            "all_bounded_vectors_enumerated": bounded_count,
            "sum24_vectors_evaluated": sum24_count,
            "all_bounded_vector_order_sha256": domain_digest.hexdigest(),
            "sum24_vector_and_exact_cost_sha256": feasible_digest.hexdigest(),
            "minimum_proxy_cost": exact(best),
            "all_minimizing_vectors_G1_to_G5": [list(vector) for vector in winners],
            "number_of_minimizers": len(winners),
            "deterministic_lex_selected_G1_to_G5": list(selected),
            "tie_rule": "first exact minimum in lexicographic ascending G1,G2,G3,G4,G5 order",
            "frozen_phase1_G1_to_G5": list(frozen_vector),
            "saved_table_exact_rows_compared": len(tables),
        },
        "one_unit_exchanges_from_selected": one_unit,
        "zero_resource_explanation": zero_explanation,
        "scope_limit": "Exhaustive minimum of phase-1 aggregate delay-cost proxy only. "
                       "No per-period strategies or alternative operational/global J optimizer evaluated.",
    }


def toy_checks():
    """Manually solvable TEST_ONLY examples; no TSN or research inputs."""
    one = [{"flight_id": "TOY1", "request": F(1)}]
    aggregate = assign(one, [(0, 2, 1), (2, 3, 2)])
    per_period = assign(one, [(0, 1, 0), (1, 2, 1), (2, 3, 2)])
    zero = assign(one, [(0, 2, 0), (2, 3, 2)])
    check(aggregate, {"TOY1": F(2)}, "TEST_ONLY aggregate A1 has expired time0 slot")
    check(per_period, {"TOY1": F(1)}, "TEST_ONLY period quotas0,1 admit at1")
    check(zero, {"TOY1": F(2)}, "TEST_ONLY real zero-resource recovery cost")
    aggregate_cost = (aggregate["TOY1"] - 1) * 30
    period_cost = (per_period["TOY1"] - 1) * 30
    zero_cost = (zero["TOY1"] - 1) * 30
    check((aggregate_cost, period_cost, zero_cost), (F(30), F(0), F(30)),
          "TEST_ONLY manual costs (generic time units, cost rate30 per time unit)")
    all_flights = [{"flight_id": "NONCOHORT", "request": F(1, 4)},
                   {"flight_id": "COHORT", "request": F(1, 2)}]
    all_times = assign(all_flights, [(0, 3, 3)])
    filtered_times = assign(all_flights[1:], [(0, 3, 3)])
    proper = (all_times["COHORT"] - F(1, 2)) * 10
    incorrect = (filtered_times["COHORT"] - F(1, 2)) * 10
    check(all_times, {"NONCOHORT": F(1), "COHORT": F(2)},
          "TEST_ONLY all flights consume slots before cohort filtering")
    check((proper, incorrect), (F(15), F(5)), "TEST_ONLY post-schedule cost filtering")
    return [{
        "name": "TEST_ONLY_AGGREGATE_PROXY_DIFFERS_FROM_PERIOD_SCHEDULE_AND_ZERO_RESOURCE_IS_NOT_ZERO",
        "research_status": LABEL, "fixture_kind": "TEST_ONLY",
        "manual_setup": "One request at1; two degraded periods length1; normal recovery K2 starts2; "
                        "cost rate30 per generic time unit. A1 aggregate slot0 expires before request1.",
        "aggregate_A1_slots": ["0"], "aggregate_A1_admission": "2",
        "per_period_quotas": [0, 1], "per_period_admission": "1",
        "manual_expected_costs": {"aggregate_A1": "30", "per_period_0_1": "0", "aggregate_A0": "30"},
        "observed_costs": {"aggregate_A1": str(aggregate_cost), "per_period_0_1": str(period_cost),
                           "aggregate_A0": str(zero_cost)},
        "implication": "An aggregate total does not define the later per-period schedule cost; v(0) must be scheduled.",
    }, {
        "name": "TEST_ONLY_SCHEDULE_ALL_FLIGHTS_BEFORE_COST_COHORT_FILTER",
        "research_status": LABEL, "fixture_kind": "TEST_ONLY",
        "manual_setup": "Slots0,1,2; noncohort request1/4 occupies1; cohort request1/2 occupies2; rate10.",
        "manual_expected_cohort_cost": "15", "observed_cohort_cost": str(proper),
        "incorrect_filter_before_schedule_cost": str(incorrect),
    }]


def json_default(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, (set, tuple)):
        return sorted(value) if isinstance(value, set) else list(value)
    raise TypeError(type(value).__name__)


def write_adjacent(report):
    output = plain(TARGET, output=True)
    if output.parent != plain(SCRIPT.parent) or output.name != "phase1_oracle.json":
        raise ValueError("only the adjacent fixed-name JSON may be written")
    content = (json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2,
                          default=json_default) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(output, flags, 0o600)
    try:
        opened = os.fstat(descriptor)
        current = plain(output, output=True).lstat()
        if (not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1
                or (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino)):
            raise ValueError("output identity/link check failed before writing")
        os.ftruncate(descriptor, 0)
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            stream.write(content)
    finally:
        os.close(descriptor)


def main():
    plain(SCRIPT)
    plain(TARGET, output=True)
    entries = read_json(MANIFEST)["protected_files_sha256"]
    before = preservation(entries, "before")
    if not before["all_preserved"]:
        raise ValueError("pre-existing protected data changed; refusing numerical verification")
    group_rows = read_csv("data/groups.csv")
    check(tuple(row["group_id"] for row in group_rows), GROUPS, "raw group order")
    check(tuple(int(row["nominal_cap_per_period"]) for row in group_rows), CAPS, "raw nominal caps")
    audit_csv = "results/e1_e2_audit/STAGE1_COSTS_EXPLORATORY.csv"
    audit_json = "results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json"
    audit_rows = read_csv(audit_csv)
    audit_primary = read_json(audit_json)["primary"]
    check(len(audit_rows), 102, "saved audit cost table row count")
    toy = toy_checks()
    scenarios = {name: scenario(name, audit_rows, audit_primary) for name in ("E1", "E2")}
    after = preservation(entries, "after")
    report = {
        "research_status": LABEL,
        "verification": "PASS" if not FAILURES else "FAIL",
        "checks": CHECKS, "failure_count": len(FAILURES), "failures": FAILURES,
        "oracle": "INDEPENDENT_STDLIB_RAW_CSV_FRACTION_PHASE1_EXHAUSTIVE",
        "script_sha256": hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        "rerun": "python -B results/scientific_review/verification/phase1_oracle.py",
        "arithmetic": "Exact Fraction from decimal CSV text; hourly aircraft plus passengers converted by /60.",
        "scheduler_contract": {
            "all_flights_scheduled_before_cost_filtering": True,
            "normal_prefix": "[0,60),[60,120), normal K slots each",
            "aggregate_imbalance": "[120,240), A_i starts120+k*120/A_i, k=0..A_i-1; A_i=0 gives no slots",
            "normal_recovery": "[240,720), normal K slots each60-minute period",
            "ordering": "FSFS stable (requested_admission_min, flight_id)",
            "no_early": "request <= slot; unused starts expire; half-open windows",
            "censor": "any unscheduled flight raises; unavailable cost cannot be zero",
            "objective": "sum_i v_i(A_i), fixed cohort after scheduling; phase1 has no L, alpha or beta",
        },
        "paper_scope": {
            "source": "references/Huang_et_al_2019.pdf, printed pp5-7, Eq8-13 and Algorithm1",
            "source_sha256": digest("references/Huang_et_al_2019.pdf"),
            "local_crosschecks": ["docs/E1_E2_AUDIT_REPORT.md", "docs/HUANG_STEP02_DISCREPANCIES.md"],
            "source_supported": "Sec4.1 pools SC and uses uniform T_imb*tau/A slots in the entire imbalance window, "
                                "normal tau/K slots thereafter, and minimizes summed delay-cost proxies.",
            "mathematical_completions": [
                "Algorithm1 does not give numerical V_i(0) initial values; v_i(0) is recovery-only cost here.",
                "A complete DP would use V_0(0)=0, positive V_0(j)=infinity and V_i(0)=sum of real v_k(0). "
                "This oracle avoids those DP states by exhaustively enumerating allocations.",
                "Printed Eq7 strict q<K conflicts with Algorithm1 aggregate guard allowing A<=T_imb*K. "
                "Oracle uses frozen TSN bounds0..2K.",
                "Eq8 exact spacing differs from the paper's illustrated60/8=7; oracle uses exact rational spacing.",
                "Algorithm1 updates on strict improvement and traversal can retain one tie; this oracle records all exact ties "
                "and compares a documented lex representative with the frozen selected vector.",
                "Stable IDs, half-open windows, fixed normal prefix, fixed cohort and horizon720 are TSN engineering conventions.",
                "Neither exact phase1 optimality nor checking every tied aggregate establishes global Eq6 Cost+beta*L optimality.",
            ],
        },
        "comparison_sources_sha256": {path: digest(path) for path in (audit_csv, audit_json, MANIFEST)},
        "preservation_before": before, "preservation_after": after,
        "TEST_ONLY_manual_checks": toy, "scenarios": scenarios,
        "limits": ["No research lock or method ranking follows from this verification.",
                   "No alternative operational optimizer, global J search, fairness/minimum-service rule, or source change was made.",
                   "The sole write is this adjacent JSON, with linked/reparse/hard-linked output rejection."],
    }
    write_adjacent(report)
    print(json.dumps({"research_status": LABEL, "verification": report["verification"],
                      "checks": CHECKS, "failure_count": len(FAILURES),
                      "minima": {name: item["enumeration"] for name, item in scenarios.items()}},
                     ensure_ascii=False, sort_keys=True, default=json_default))
    return bool(FAILURES)


if __name__ == "__main__":
    raise SystemExit(main())
