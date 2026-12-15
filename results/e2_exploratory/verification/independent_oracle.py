"""EXPLORATORY_NOT_FINAL: independent exhaustive E2 restricted oracle.

Uses only the Python standard library and raw frozen CSV/JSON inputs. It does
not import tsn_sim, invoke an optimizer, or search the unrestricted Eq6 space.
Only the adjacent independent_oracle.json is written.
"""
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import json
import math


LABEL = "EXPLORATORY_NOT_FINAL"
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = Path(__file__).with_suffix(".json")
BACKUP_MANIFEST = (ROOT.parent.parent / "TSN_SIM_BACKUPS" /
                   "TSN_SIM_before_E2_20261026_c97b615e_manifest.json")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_json(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def read_csv(relative):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def preservation_check():
    expected = json.loads(BACKUP_MANIFEST.read_text(encoding="utf-8"))["pre_E2_files_sha256"]
    differences = [relative for relative, expected_hash in expected.items()
                   if not (ROOT / relative).is_file() or digest(ROOT / relative) != expected_hash]
    return {"file_count": len(expected), "mismatches": differences,
            "all_96_original_files_unchanged": len(expected) == 96 and not differences}


def main():
    before = preservation_check()
    frozen_manifest = read_json("data/e2/INPUT_MANIFEST.json")
    for relative, expected_hash in frozen_manifest["artifact_sha256"].items():
        if digest(ROOT / relative) != expected_hash:
            raise ValueError("Frozen input hash mismatch: " + relative)
    contract = read_json("config/E2_SKEW_EXPLORATORY.json")
    scenario = contract["scenario"]
    caps = scenario["normal_group_caps"]
    groups = tuple(sorted(caps))
    tau = Fraction(str(scenario["period_length_min"]))
    horizon = scenario["total_evaluation_periods"]
    reduced = tuple(scenario["reduced_periods_zero_based"])
    assert reduced == (2, 3) and tau == 60 and horizon == 12
    period_capacity = scenario["reduced_sector_capacity_per_period"]
    assert period_capacity == 12 and sum(caps.values()) == 23
    shared_groups = ("G4", "G5")
    shared_budget = scenario["shared_budget_g4_g5_per_period"]
    flight_rows = read_csv("data/e2/flights_E2_EXPLORATORY.csv")
    cost_rows = read_csv("data/e2/costs_E2_EXPLORATORY.csv")
    cohort = {row["flight_id"] for row in read_csv("data/e2/control_cohort_E2_EXPLORATORY.csv")}
    rates = {row["flight_id"]: Fraction(row["aircraft_cost_per_hour_paper_units"]) +
             Fraction(row["passenger_count_assumed"]) *
             Fraction(row["passenger_cost_per_person_hour_paper_units"])
             for row in cost_rows}
    flights = {g: sorted(((Fraction(row["requested_admission_min"]), row["flight_id"])
                         for row in flight_rows if row["group_id"] == g)) for g in groups}
    assert len(flight_rows) == len(rates) == 144 and len(cohort) == 112

    def direct_group_cost(group, *, total=None, pair=None, scope="ctl"):
        # Build every exact slot directly; each group's FSFS pointer also
        # traverses flights outside the charged cohort.
        slots = []
        for period in range(horizon):
            if total is not None and period == 3:
                continue
            if total is not None and period == 2:
                start, duration, quota = 2 * tau, 2 * tau, total
            else:
                start, duration = period * tau, tau
                quota = pair[period - 2] if pair is not None and period in reduced else caps[group]
            if quota:
                slots.extend(start + duration * slot_index / quota for slot_index in range(quota))
        assert slots == sorted(slots)
        index = 0
        result = Fraction(0)
        for slot in slots:
            if index == len(flights[group]):
                break
            request, flight_id = flights[group][index]
            if request <= slot:
                if scope == "all" or flight_id in cohort:
                    result += rates[flight_id] * (slot - request) / 60
                index += 1
        if index != len(flights[group]):
            raise ValueError("Censored independent schedule: " + group)
        return result

    aggregate_costs = {g: {a: direct_group_cost(g, total=a) for a in range(2 * caps[g] + 1)}
                       for g in groups}
    bounded_total_vectors = 0
    stage1_feasible_vectors = 0
    best_stage1_cost = None
    best_stage1_vectors = []
    for totals in product(*(range(2 * caps[g] + 1) for g in groups)):
        bounded_total_vectors += 1
        if sum(totals) != 2 * period_capacity:
            continue
        stage1_feasible_vectors += 1
        cost = sum((aggregate_costs[g][a] for g, a in zip(groups, totals)), Fraction(0))
        if best_stage1_cost is None or cost < best_stage1_cost:
            best_stage1_cost, best_stage1_vectors = cost, [totals]
        elif cost == best_stage1_cost:
            best_stage1_vectors.append(totals)
    # Lexicographic tie order is applied to exact minima after enumeration.
    selected_totals = min(best_stage1_vectors)
    totals_by_group = dict(zip(groups, selected_totals))

    pairs = {g: [(first, second) for first in range(caps[g] + 1)
                 for second in range(caps[g] + 1) if first + second == totals_by_group[g]]
             for g in groups}
    pair_costs = {g: {pair: direct_group_cost(g, pair=pair) for pair in pairs[g]} for g in groups}
    pair_loads = {g: {pair: (pair[1] - pair[0]) ** 2 + (caps[g] - pair[1]) ** 2
                      for pair in pairs[g]} for g in groups}
    stage3_bounded_combinations = 0
    stage3_feasible_combinations = 0
    best_stage3 = None
    stage3_optima = []
    for rows in product(*(pairs[g] for g in groups)):
        stage3_bounded_combinations += 1
        if any(sum(pair[j] for pair in rows) != period_capacity for j in range(2)):
            continue
        by_group = dict(zip(groups, rows))
        if any(sum(by_group[g][j] for g in shared_groups) > shared_budget for j in range(2)):
            continue
        stage3_feasible_combinations += 1
        cost = sum((pair_costs[g][pair] for g, pair in zip(groups, rows)), Fraction(0))
        load = sum(pair_loads[g][pair] for g, pair in zip(groups, rows))
        objective = cost + load
        if best_stage3 is None or objective < best_stage3[0]:
            best_stage3, stage3_optima = (objective, cost, load), [rows]
        elif objective == best_stage3[0]:
            stage3_optima.append(rows)
    selected_rows = min(stage3_optima)
    selected_by_group = dict(zip(groups, selected_rows))
    all_cost = sum((direct_group_cost(g, pair=pair, scope="all")
                    for g, pair in zip(groups, selected_rows)), Fraction(0))

    saved = read_json("results/e2_exploratory/E2_RESULTS_EXPLORATORY.json")
    saved_stage1, saved_stage3 = saved["optimizer"]["stage1"], saved["optimizer"]["stage3"]
    objective, ctl_cost, load = best_stage3
    checks = {
        "stage1_lex_allocation_matches": saved_stage1["allocations"] == totals_by_group,
        "stage1_cost_matches_export_float": math.isclose(saved_stage1["total_cost"], float(best_stage1_cost), rel_tol=0, abs_tol=1e-6),
        "stage3_lex_allocation_matches": saved_stage3["allocation"] == {g: list(pair) for g, pair in selected_by_group.items()},
        "stage3_cost_matches_export_float": math.isclose(saved_stage3["cost"], float(ctl_cost), rel_tol=0, abs_tol=1e-6),
        "stage3_load_matches_exact": Fraction(str(saved_stage3["load"])) == load,
        "stage3_objective_matches_export_float": math.isclose(saved_stage3["objective"], float(objective), rel_tol=0, abs_tol=1e-6),
        "saved_EMIT_Cost_all_matches_independent_exact_sum": math.isclose(saved["methods"]["EMIT_HUANG_THREE_STAGE_RESTRICTED"]["metrics"]["Cost_all"], float(all_cost), rel_tol=0, abs_tol=1e-6),
    }
    after = preservation_check()
    provenance_paths = ("config/E2_SKEW_EXPLORATORY.json", "data/e2/INPUT_MANIFEST.json",
                        "data/e2/flights_E2_EXPLORATORY.csv", "data/e2/costs_E2_EXPLORATORY.csv",
                        "data/e2/control_cohort_E2_EXPLORATORY.csv",
                        "results/e2_exploratory/E2_RESULTS_EXPLORATORY.json")
    evidence = {
        "research_status": LABEL,
        "status": "PASS" if all(checks.values()) and after["all_96_original_files_unchanged"] else "MISMATCH",
        "scope": "EXHAUSTIVE_STAGE1_THEN_STAGE3_FIXED_STAGE1_TOTALS_ONLY_NOT_GLOBAL_EQ6_OPTIMUM",
        "independence": "Raw CSV/JSON and stdlib only; manual Fraction slot assignment and cost; no tsn_sim imports, DP, search_candidates, PaperObjectiveAdapter or scheduler calls",
        "slot_rule": "start+k*duration/quota, k=0..quota-1; FSFS request<=slot, unused slots expire; all 144 flights scheduled, only frozen112 charged",
        "groups_lex_order": groups,
        "flight_count": len(flight_rows), "cohort_count": len(cohort),
        "stage1": {
            "bounded_vectors_examined": bounded_total_vectors,
            "vectors_satisfying_sum24": stage1_feasible_vectors,
            "grid": "single [120,240) grid with A_i slots; nominal group grids before120 and from240 through720",
            "exact_minimum_Cost_ctl": str(best_stage1_cost),
            "minimum_as_float": float(best_stage1_cost),
            "exact_minimizer_count": len(best_stage1_vectors),
            "all_exact_minimizers_lex_order": sorted(best_stage1_vectors),
            "lex_selected_aggregate_totals": totals_by_group,
        },
        "stage3": {
            "fixed_aggregate_totals": totals_by_group,
            "bounded_pair_counts_by_group": {g: len(pairs[g]) for g in groups},
            "bounded_combinations_examined": stage3_bounded_combinations,
            "sector_and_shared_feasible_combinations": stage3_feasible_combinations,
            "constraints": "q>=0, q<=K; each reduced-period sum=12; G4+G5<=8; each group total fixed at selected Stage1 value",
            "load_formula": "sum_g[(q_g3-q_g2)^2+(K_g-q_g3)^2], zero-based periods; q_g4=K_g; no onset term",
            "exact_minimum_J": str(objective), "J_as_float": float(objective),
            "exact_Cost_ctl_at_selected_minimum": str(ctl_cost),
            "exact_Cost_all_at_selected_minimum": str(all_cost),
            "exact_L_at_selected_minimum": str(load),
            "exact_minimizer_count": len(stage3_optima),
            "all_exact_minimizers_lex_order": sorted(stage3_optima),
            "lex_selected_allocation": selected_by_group,
        },
        "comparison_checks": checks,
        "export_float_tolerance": {"absolute": 1e-6, "relative": 0},
        "mismatches": [key for key, passed in checks.items() if not passed],
        "preexisting_preservation_before": before,
        "preexisting_preservation_after": after,
        "provenance_sha256": {relative: digest(ROOT / relative) for relative in provenance_paths},
        "oracle_script_sha256": digest(Path(__file__)),
        "limitations": ["Validates the declared restricted procedure only; no unrestricted Eq6 search or global-optimum claim", "E2 timing, aircraft rotation, cohort and integerization remain engineering choices pending researcher approval"],
    }
    if OUTPUT.is_symlink() or (OUTPUT.exists() and OUTPUT.stat().st_nlink > 1):
        raise ValueError("Linked oracle output is not allowed")
    if not OUTPUT.resolve().is_relative_to((ROOT / "results/e2_exploratory/verification").resolve()):
        raise ValueError("Oracle output must remain in E2 verification")
    with OUTPUT.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(evidence, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": evidence["status"], "stage1_candidates": stage1_feasible_vectors,
                      "stage3_candidates": stage3_feasible_combinations, "stage1_exact_cost": str(best_stage1_cost),
                      "stage3_exact_J": str(objective), "checks": checks}, sort_keys=True))
    return 0 if evidence["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
