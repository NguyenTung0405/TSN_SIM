"""EXPLORATORY_NOT_FINAL independent raw-CSV/Fraction shadow-cost oracle.

Run with python -B from any directory. Imports only the standard library;
does not import or execute TSN modules or another verification script. Its
sole write is the guarded adjacent cost_case_oracle.json. The aggregate
search checks phase 1; the Cost+L search is conditional on its selected totals,
and makes no global Eq.(6), fleet, monetary or operational claim.
"""
from __future__ import annotations

from collections import Counter, defaultdict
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
TARGET = SCRIPT.with_name("cost_case_oracle.json")
MANIFEST = "results/scientific_review/verification/PRE_SCIENTIFIC_MANIFEST.json"
REPORT = "results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json"
ATTRIBUTE_CSV = "results/scientific_review/COST_CASE_ATTRIBUTES_EXPLORATORY.csv"
GROUPS = ("G1", "G2", "G3", "G4", "G5")
CAPS = dict(zip(GROUPS, (5, 5, 5, 4, 4)))
EMIT = "EMIT_HUANG_THREE_STAGE_RESTRICTED"
CASES = (
    "REFERENCE_V2_OR_E2", "AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC",
    "UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC", "UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1", "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2",
)
# Existing economic coefficients only: (proxy label, aircraft/h, passengers/h).
KNOWN = {"A320": ("A320", F(2916), F(150 * 50)),
         "ATR72": ("ATR72", F(208), F(30 * 50))}
CHECKS = 0
FAILURES = []
TOLERANCE = F(1, 1000000)


def plain(path, *, output=False):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if os.path.lexists(part):
            info = part.lstat()
            if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0)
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
        raise ValueError("source must be a root-relative path")
    return plain(ROOT / relative)


def read_json(relative):
    return json.loads(source(relative).read_text(encoding="utf-8"))


def read_csv(relative):
    with source(relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha(relative):
    return hashlib.sha256(source(relative).read_bytes()).hexdigest()


def check(actual, expected, context, *, exact=False):
    global CHECKS
    CHECKS += 1
    numeric = (int, float, F)
    if (not exact and not isinstance(actual, bool) and not isinstance(expected, bool)
            and isinstance(actual, numeric) and isinstance(expected, numeric)):
        matched = abs(F(str(actual)) - F(str(expected))) <= TOLERANCE
    else:
        matched = actual == expected
    if not matched:
        FAILURES.append({"context": context, "actual": actual, "expected": expected})


def preservation(entries, when):
    check(len(entries), 185, when + " protected manifest count", exact=True)
    changed = []
    for path, expected in sorted(entries.items()):
        observed = sha(path)
        check(observed, expected, when + " protected SHA256 " + path, exact=True)
        if observed != expected:
            changed.append(path)
    return {"protected_count": len(entries), "changed_paths": changed, "all_preserved": not changed}


def load_raw(name):
    paths = (
        ("data/flights_E1_timing_provisional_144.csv",
         "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
         "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
         "results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json")
        if name == "E1" else
        ("data/e2/flights_E2_EXPLORATORY.csv", "data/e2/costs_E2_EXPLORATORY.csv",
         "data/e2/control_cohort_E2_EXPLORATORY.csv",
         "results/e2_exploratory/E2_RESULTS_EXPLORATORY.json")
    )
    flights = [(row["flight_id"], row["group_id"], F(row["requested_admission_min"]))
               for row in read_csv(paths[0])]
    by_id = {f[0]: f for f in flights}
    check(len(flights), 144, name + " raw flight count", exact=True)
    check(len(by_id), 144, name + " unique raw flight IDs", exact=True)
    cohorts = read_csv(paths[2])
    cohort = {row["flight_id"] for row in cohorts}
    check(len(cohorts), len(cohort), name + " unique frozen cohort", exact=True)
    check(len(cohort), 113 if name == "E1" else 112, name + " frozen cohort size", exact=True)
    check(cohort <= set(by_id), True, name + " cohort is subset", exact=True)
    specs = {}
    cost_rows = read_csv(paths[1])
    for row in cost_rows:
        fid, typ = row["flight_id"], row["physical_type_assumed"]
        aircraft = F(row["aircraft_cost_per_hour_paper_units"])
        passengers = int(row["passenger_count_assumed"])
        passenger_rate = F(row["passenger_cost_per_person_hour_paper_units"])
        spec = (typ, aircraft, passengers * passenger_rate)
        check(spec, KNOWN.get(typ), name + " full approved economic coefficients " + fid, exact=True)
        check((fid, row["group_id"], F(row["requested_admission_min"])), by_id.get(fid),
              name + " raw cost flight alignment " + fid, exact=True)
        specs[fid] = spec
    check(len(cost_rows), 144, name + " raw cost row count", exact=True)
    check(set(specs), set(by_id), name + " raw exact cost coverage", exact=True)
    check(Counter(spec[0] for spec in specs.values()), {"A320": 128, "ATR72": 16},
          name + " approved base type counts", exact=True)
    check(set(int(f[2] // 60) for f in flights), set(range(8)), name + " eight active periods", exact=True)
    return flights, specs, cohort, read_json(paths[3]), {p: sha(p) for p in paths}


def build_cases(flights, original):
    """Reconstruct assignments from original CSV types; never from new report."""
    maps = {CASES[0]: dict(original),
            CASES[1]: {fid: (typ, aircraft, F(0)) for fid, (typ, aircraft, _) in original.items()},
            CASES[2]: {fid: KNOWN["A320"] for fid in original},
            CASES[3]: {fid: KNOWN["ATR72"] for fid in original}}
    buckets = defaultdict(list)
    for fid, group, request in flights:
        buckets[group, int(request // 60)].append((request, fid))
    for shift, name in ((1, CASES[4]), (2, CASES[5])):
        rotated = dict(original)
        for bucket in buckets.values():
            ids = [fid for _, fid in sorted(bucket)]
            positions = [i for i, fid in enumerate(ids) if original[fid][0] == "ATR72"]
            targets = {(i + shift) % len(ids) for i in positions}
            for i, fid in enumerate(ids):
                rotated[fid] = KNOWN["ATR72" if i in targets else "A320"]
            check(Counter(rotated[fid][0] for fid in ids), Counter(original[fid][0] for fid in ids),
                  name + " per-bucket type counts " + str(ids), exact=True)
            check(sum(sum(rotated[fid][1:]) for fid in ids), sum(sum(original[fid][1:]) for fid in ids),
                  name + " per-bucket full hourly total " + str(ids), exact=True)
        maps[name] = rotated
    return maps


def assign(ordered, windows):
    index, assignment = 0, {}
    for start, end, quota in windows:
        for k in range(quota):
            slot = F(start) + (F(end) - start) * F(k, quota)
            if index < len(ordered) and ordered[index][2] <= slot:
                assignment[ordered[index][0]] = slot
                index += 1
    if index != len(ordered):
        raise ValueError("independent schedule censored; cost is unavailable")
    return assignment


def group_flights(flights, group):
    return sorted((f for f in flights if f[1] == group), key=lambda f: (f[2], f[0]))


def cost(flights, assignment, specs, cohort):
    return sum(((assignment[fid] - request) * sum(specs[fid][1:]) / 60
                for fid, _, request in flights if fid in cohort), F(0))


def windows(cap, *, total=None, pair=None):
    middle = [(120, 240, total)] if total is not None else [(120, 180, pair[0]), (180, 240, pair[1])]
    return [(0, 60, cap), (60, 120, cap)] + middle + [(j * 60, (j + 1) * 60, cap) for j in range(4, 12)]


def extract_plan(case):
    rows = {(p["period_id"], p["group_id"]): p["quota"] for p in case["group_periods"]}
    check(len(case["group_periods"]), 60, "complete 60 group-period rows", exact=True)
    check(len(rows), 60, "unique group-period rows", exact=True)
    return tuple({g: rows[j, g] for g in GROUPS} for j in range(12))


def stage_search(name, case_id, flights, specs, cohort, observed):
    prefix = name + " " + case_id
    values, value_rows = {}, []
    for g in GROUPS:
        selected = group_flights(flights, g)
        for total in range(2 * CAPS[g] + 1):
            times = assign(selected, windows(CAPS[g], total=total))
            values[g, total] = cost(selected, times, specs, cohort)
            value_rows.append({"group_id": g, "aggregate_total": total,
                               "Cost_ctl_exact": str(values[g, total])})
    check(len(value_rows), 51, prefix + " aggregate proxy value count", exact=True)
    vectors = [v for v in itertools.product(*(range(2 * CAPS[g] + 1) for g in GROUPS)) if sum(v) == 24]
    check(len(vectors), 6258, prefix + " bounded sum24 vectors", exact=True)
    ranked = [(sum((values[g, v[i]] for i, g in enumerate(GROUPS)), F(0)), v) for v in vectors]
    minimum = min(value for value, _ in ranked)
    ties = sorted(v for value, v in ranked if value == minimum)
    totals = dict(zip(GROUPS, ties[0]))
    check(observed["stage1_totals"], totals, prefix + " exact phase1 lex winner", exact=True)
    check(observed["stage1_proxy_Cost_ctl"], minimum, prefix + " phase1 minimum proxy cost")
    choices, scores = {}, {}
    for g in GROUPS:
        choices[g] = [(a, totals[g] - a) for a in range(CAPS[g] + 1) if 0 <= totals[g] - a <= CAPS[g]]
        selected = group_flights(flights, g)
        for pair in choices[g]:
            times = assign(selected, windows(CAPS[g], pair=pair))
            c = cost(selected, times, specs, cohort)
            load = (pair[1] - pair[0]) ** 2 + (CAPS[g] - pair[1]) ** 2
            scores[g, pair] = c, load
    feasible, cartesian_count = [], 0
    for rows in itertools.product(*(choices[g] for g in GROUPS)):
        cartesian_count += 1
        if any(sum(pair[j] for pair in rows) != 12 for j in (0, 1)):
            continue
        if any(rows[3][j] + rows[4][j] > 8 for j in (0, 1)):
            continue
        c = sum((scores[g, pair][0] for g, pair in zip(GROUPS, rows)), F(0))
        load = sum(scores[g, pair][1] for g, pair in zip(GROUPS, rows))
        feasible.append((c + load, rows, c, load))
    best = min(feasible)
    minimum_j, pairs, minimum_cost, minimum_load = best
    period_ties = [rows for j, rows, _, _ in feasible if j == minimum_j]
    plan = extract_plan(observed)
    chosen_pairs = tuple((plan[2][g], plan[3][g]) for g in GROUPS)
    check(chosen_pairs, pairs, prefix + " exact conditional Cost+L lex winner", exact=True)
    for field, expected in (("Cost_ctl", minimum_cost), ("L", minimum_load), ("J", minimum_j)):
        check(observed["metrics"][field], expected, prefix + " conditional minimum " + field)
    return {"scenario": name, "case_id": case_id, "aggregate_proxy_values": value_rows,
            "aggregate_vector_count": len(vectors), "phase1_minimum_Cost_ctl_exact": str(minimum),
            "phase1_exact_tie_count": len(ties), "phase1_exact_ties_G1_to_G5": ties,
            "phase1_selected_totals": totals, "pair_cartesian_count": cartesian_count,
            "conditional_feasible_pair_vectors": len(feasible), "conditional_exact_J_tie_count": len(period_ties),
            "conditional_exact_J_ties_G1_to_G5": sorted(period_ties), "conditional_selected_pairs_G1_to_G5": pairs,
            "conditional_minimum_Cost_ctl_exact": str(minimum_cost), "conditional_minimum_L": minimum_load,
            "conditional_minimum_J_exact": str(minimum_j), "claims_global_Eq6_optimum": False}


def verify_attributes(report, csv_rows, scenarios, maps):
    check(len(report["case_definitions"]), 12, "exactly twelve scenario-case definitions", exact=True)
    check([(d["scenario"], d["case_id"]) for d in report["case_definitions"]],
          [(name, case_id) for name in scenarios for case_id in CASES],
          "case definitions retain the six predeclared cases and order", exact=True)
    for definition in report["case_definitions"]:
        name, case_id = definition["scenario"], definition["case_id"]
        original, current = scenarios[name][1], maps[name][case_id]
        expected = {
            "aircraft_component_included": True, "passenger_component_included": case_id != CASES[1],
            "preserves_128_16_type_counts": case_id not in CASES[2:4],
            "economic_proxy_counts": dict(Counter(spec[0] for spec in current.values())),
            "changed_attributes_count": sum(current[fid] != original[fid] for fid in original),
            "economic_type_changed_identity_count": sum(current[fid][0] != original[fid][0] for fid in original),
            "physical_source_data_changed": False, "frozen_cohort_count": len(scenarios[name][2]),
            "research_status": LABEL,
        }
        for key, value in expected.items():
            check(definition[key], value, name + " " + case_id + " definition " + key, exact=True)
    expected_keys = {(name, case_id, fid) for name in scenarios for case_id in CASES for fid, _, _ in scenarios[name][0]}
    for format_name, rows in (("JSON", report["cost_attributes"]), ("CSV", csv_rows)):
        indexed = {(r["scenario"], r["case_id"], r["flight_id"]): r for r in rows}
        check(len(rows), 1728, format_name + " cost attribute row count", exact=True)
        check(set(indexed), expected_keys, format_name + " exact attribute identities", exact=True)
        for name, case_id, fid in sorted(expected_keys):
            row = indexed[name, case_id, fid]
            typ, aircraft, passenger = maps[name][case_id][fid]
            f = next(f for f in scenarios[name][0] if f[0] == fid)
            expected = {"group_id": f[1], "requested_min": f[2],
                        "in_frozen_Cost_ctl": fid in scenarios[name][2],
                        "source_economic_type": scenarios[name][1][fid][0],
                        "hypothetical_economic_proxy": typ,
                        "aircraft_per_hour_exact": str(aircraft), "passenger_per_hour_exact": str(passenger),
                        "total_per_hour_exact": str(aircraft + passenger),
                        "passenger_component_included": case_id != CASES[1]}
            for key, value in expected.items():
                actual = row[key]
                if format_name == "CSV" and isinstance(value, bool):
                    check(actual, str(value), f"{format_name} {name} {case_id} {fid} {key}", exact=True)
                elif key == "requested_min":
                    check(F(str(actual)), value, f"{format_name} {name} {case_id} {fid} {key}", exact=True)
                else:
                    check(actual, value, f"{format_name} {name} {case_id} {fid} {key}", exact=True)
            if format_name == "CSV":
                check(row["research_status"], LABEL, format_name + " attribute exploratory label", exact=True)


def verify_schedule(case, inputs, specs, components):
    name, case_id, method = case["scenario"], case["case_id"], case["method"]
    prefix = name + " " + case_id + " " + method
    flights, _, cohort, frozen, _ = inputs
    by_id = {f[0]: f for f in flights}
    plan = extract_plan(case)
    original_rows = frozen["methods"][method]["schedule_periods"]
    original_plan = tuple({g: next(p["quota"] for p in original_rows if p["period_id"] == j and p["group_id"] == g)
                           for g in GROUPS} for j in range(12))
    if method != EMIT or case_id == CASES[0]:
        check(plan, original_plan, prefix + " unchanged baseline/reference plan", exact=True)
    assignment = {}
    for g in GROUPS:
        assignment.update(assign(group_flights(flights, g), [(j * 60, (j + 1) * 60, plan[j][g]) for j in range(12)]))
    for j, row in enumerate(plan):
        check(sum(row.values()) <= (12 if j in (2, 3) else 23), True, prefix + " sector cap", exact=True)
        check(all(type(row[g]) is int and 0 <= row[g] <= CAPS[g] for g in GROUPS), True, prefix + " group caps", exact=True)
        check(row["G4"] + row["G5"] <= 8, True, prefix + " shared cap", exact=True)
        if method == EMIT and j in (2, 3):
            check(sum(row.values()), 12, prefix + " EMIT fills degraded sector", exact=True)
        if j not in (2, 3):
            check(row, CAPS, prefix + " normal/recovery quotas", exact=True)
    check(len(case["schedule_flights"]), 144, prefix + " complete flight row count", exact=True)
    check({f["flight_id"] for f in case["schedule_flights"]}, set(by_id), prefix + " exact schedule IDs", exact=True)
    for row in case["schedule_flights"]:
        fid = row["flight_id"]
        raw = by_id[fid]
        delay = assignment[fid] - raw[2]
        total_cost = delay * sum(specs[fid][1:]) / 60
        for key, value in (("group_id", raw[1]), ("requested_min", raw[2]), ("scheduled_min", assignment[fid]),
                           ("delay_min", delay), ("in_Cost_ctl", fid in cohort), ("status", "SCHEDULED"),
                           ("Cost_all_flight", total_cost), ("Cost_ctl_flight", total_cost if fid in cohort else F(0))):
            check(row[key], value, prefix + " flight " + fid + " " + key)
    for scope in ("all", "ctl"):
        selected = [f for f in flights if scope == "all" or f[0] in cohort]
        delays = [assignment[fid] - request for fid, _, request in selected]
        td, af = sum(delays, F(0)), sum(d > 0 for d in delays)
        aircraft = sum(((assignment[fid] - request) * specs[fid][1] / 60 for fid, _, request in selected), F(0))
        passenger = sum(((assignment[fid] - request) * specs[fid][2] / 60 for fid, _, request in selected), F(0))
        for key, value in (("Cost_" + scope, aircraft + passenger), ("TD_" + scope + "_min", td),
                           ("AF_" + scope + "_count", af), ("mean_delay_" + scope + "_min", td / len(selected))):
            check(case["metrics"][key], value, prefix + " sector " + key)
        component = components[name, case_id, method, scope]
        for key, value in (("aircraft_Cost", aircraft), ("passenger_Cost", passenger),
                           ("total_Cost", aircraft + passenger), ("Metric_Cost", aircraft + passenger),
                           ("aircraft_component_included", True), ("passenger_component_included", case_id != CASES[1]),
                           ("component_sum_matches", True)):
            check(component[key], value, prefix + " " + scope + " component " + key)
        check(F(component["total_Cost_exact"]), aircraft + passenger,
              prefix + " " + scope + " exact component sum from raw prices", exact=True)
    check(case["metrics"]["status"], "COMPLETE", prefix + " complete status", exact=True)
    check(case["metrics"]["unfinished_ids"], [], prefix + " no censored IDs", exact=True)
    check(case["metrics"]["unfinished_count_at_horizon"], 0, prefix + " no censored count", exact=True)
    normal = {}
    for g in GROUPS:
        normal.update(assign(group_flights(flights, g), [(j * 60, (j + 1) * 60, CAPS[g]) for j in range(12)]))
    check(len(case["group_metrics"]), 10, prefix + " all/ctl group metric row count", exact=True)
    check({(r["group_id"], r["scope"]) for r in case["group_metrics"]},
          {(g, scope) for g in GROUPS for scope in ("all", "ctl")}, prefix + " exact group scopes", exact=True)
    for row in case["group_metrics"]:
        g, scope = row["group_id"], row["scope"]
        selected = [f for f in flights if f[1] == g and (scope == "all" or f[0] in cohort)]
        ids = {f[0] for f in selected}
        delays = [assignment[fid] - request for fid, _, request in selected]
        td, af = sum(delays, F(0)), sum(d > 0 for d in delays)
        group_cost = cost(selected, assignment, specs, ids)
        normal_td = sum((normal[fid] - request for fid, _, request in selected), F(0))
        normal_cost = cost(selected, normal, specs, ids)
        for key, value in (("flight_count", len(selected)), ("scheduled_count", len(selected)), ("unfinished_count", 0),
                           ("TD_min", td), ("AF_count", af), ("Cost", group_cost),
                           ("mean_delay_min", td / len(selected) if selected else None),
                           ("mean_affected_delay_min", td / af if af else None), ("max_delay_min", max(delays, default=None)),
                           ("normal_TD_min", normal_td), ("normal_Cost", normal_cost),
                           ("excess_TD_vs_normal_min", td - normal_td), ("excess_Cost_vs_normal", group_cost - normal_cost)):
            check(row[key], value, prefix + " " + g + " " + scope + " group metric " + key)
    load = sum((plan[3][g] - plan[2][g]) ** 2 + (CAPS[g] - plan[3][g]) ** 2 for g in GROUPS)
    check(case["metrics"]["L"], load, prefix + " independent recovery-inclusive Eq12", exact=True)
    check(case["metrics"]["J"], cost(flights, assignment, specs, cohort) + load, prefix + " independent Cost_ctl+L")
    check(case["alpha"], 1, prefix + " alpha", exact=True)
    check(case["beta"], 1, prefix + " beta", exact=True)
    check(case["research_status"], LABEL, prefix + " exploratory label", exact=True)
    repriced = {}
    for g in GROUPS:
        repriced.update(assign(group_flights(flights, g), [(j * 60, (j + 1) * 60, original_plan[j][g]) for j in range(12)]))
    reference_cost = cost(flights, repriced, specs, cohort)
    reference_load = sum((original_plan[3][g] - original_plan[2][g]) ** 2 + (CAPS[g] - original_plan[3][g]) ** 2 for g in GROUPS)
    check(case["repriced_reference_method_metrics"]["Cost_ctl"], reference_cost, prefix + " independently repriced reference Cost_ctl")
    check(case["repriced_reference_method_metrics"]["J"], reference_cost + reference_load, prefix + " independently repriced reference J")
    check(case["delta_Cost_ctl_vs_repriced_reference_method"], cost(flights, assignment, specs, cohort) - reference_cost,
          prefix + " allocation-only same-price Cost delta")
    check(case["delta_J_vs_repriced_reference_method"], cost(flights, assignment, specs, cohort) + load - reference_cost - reference_load,
          prefix + " allocation-only same-price J delta")
    return {"scenario": name, "case_id": case_id, "method": method, "scheduled_count": len(assignment),
            "frozen_cohort_count": len(cohort), "Cost_ctl_exact": str(cost(flights, assignment, specs, cohort)),
            "Cost_all_exact": str(cost(flights, assignment, specs, set(by_id))), "L": load,
            "J_exact": str(cost(flights, assignment, specs, cohort) + load)}


def main():
    plain(SCRIPT)
    plain(TARGET, output=True)
    entries = read_json(MANIFEST)["protected_files_sha256"]
    if TARGET.relative_to(ROOT).as_posix() in entries:
        raise ValueError("output cannot overwrite a protected path")
    before = preservation(entries, "before")
    report, attribute_csv = read_json(REPORT), read_csv(ATTRIBUTE_CSV)
    check(report["research_status"], LABEL, "scientific report label", exact=True)
    check(report["new_traffic_scenario_created"], False, "no new traffic scenario", exact=True)
    scenarios = {name: load_raw(name) for name in ("E1", "E2")}
    maps = {name: build_cases(inputs[0], inputs[1]) for name, inputs in scenarios.items()}
    verify_attributes(report, attribute_csv, scenarios, maps)
    check(len(report["cost_cases"]), 48, "reported method-case count", exact=True)
    check(len(report["cost_components"]), 96, "reported scope-component count", exact=True)
    cases = {(c["scenario"], c["case_id"], c["method"]): c for c in report["cost_cases"]}
    components = {(c["scenario"], c["case_id"], c["method"], c["scope"]): c for c in report["cost_components"]}
    check(len(cases), 48, "unique method cases", exact=True)
    check(len(components), 96, "unique components", exact=True)
    searches = [stage_search(name, case_id, scenarios[name][0], maps[name][case_id], scenarios[name][2], cases[name, case_id, EMIT])
                for name in scenarios for case_id in CASES]
    schedules = [verify_schedule(c, scenarios[c["scenario"]], maps[c["scenario"]][c["case_id"]], components)
                 for c in report["cost_cases"]]
    after = preservation(entries, "after")
    result = {
        "research_status": LABEL, "verification": "PASS" if not FAILURES else "FAIL",
        "oracle": "INDEPENDENT_STDLIB_RAW_CSV_FRACTION_ALL_SIX_COST_CASES",
        "checks": CHECKS, "failure_count": len(FAILURES), "failures": FAILURES,
        "imports_tsn_sim": False, "executes_an_engine": False, "claims_global_Huang_Eq6_optimum": False,
        "rerun": "python -B results/scientific_review/verification/cost_case_oracle.py",
        "writes_only": "adjacent guarded cost_case_oracle.json",
        "script_sha256": hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        "preservation_before": before, "preservation_after": after,
        "source_sha256": {name: inputs[4] for name, inputs in scenarios.items()},
        "comparison_sha256": {path: sha(path) for path in (MANIFEST, REPORT, ATTRIBUTE_CSV)},
        "verified_counts": {"scenario_cost_cases": 12, "attribute_rows_JSON": 1728, "attribute_rows_CSV": 1728,
                            "aggregate_proxy_values": 612, "sum24_aggregate_vectors": 75096,
                            "conditional_EMIT_allocations": 12, "reported_method_schedules": 48,
                            "flight_schedule_rows": 6912, "scope_component_rows": 96},
        "arithmetic": "Exact Fraction from raw decimal CSV requests/rates; exact eligible slots and hourly cost /60; exported floats compared at absolute tolerance1e-6.",
        "phase1_and_conditional_searches": searches, "reported_schedule_checks": schedules,
        "case_assignment_counts": [
            {"scenario": name, "case_id": case_id, "frozen_cohort_count": len(scenarios[name][2]),
             "all_economic_proxy_counts": dict(Counter(spec[0] for spec in maps[name][case_id].values())),
             "cohort_economic_proxy_counts": dict(Counter(maps[name][case_id][fid][0] for fid in scenarios[name][2])),
             "cohort_hourly_aircraft_exact": str(sum((maps[name][case_id][fid][1] for fid in scenarios[name][2]), F(0))),
             "cohort_hourly_passenger_exact": str(sum((maps[name][case_id][fid][2] for fid in scenarios[name][2]), F(0)))}
            for name in scenarios for case_id in CASES
        ],
        "interpretation": [
            "All original flights are scheduled before selecting the original frozen113/112 cost cohort.",
            "Phase1 values include normal prefix, one pooled120-minute imbalance grid, and normal recovery through720.",
            "Phase1 enumerates every bounded aggregate vector with sum24 and records all exact ties; the engine selects its lexicographically first vector.",
            "Conditional phase3 enumerates all bounded two-period splits of that selected vector, enforces sum12 per period and shared cap8, then minimizes exact Cost_ctl+recovery-inclusive L with a lex tie.",
            "No alternate aggregate totals are searched for J; this is not a global Eq6 optimization.",
            "Uniform proxies are hypothetical economic coefficients; neither these nor rotations assert a physical fleet or wake category.",
            "Frozen cohort identities do not imply frozen economic composition inside that cohort: rotations preserve group-period totals but may move a proxy across the original cohort boundary.",
            "The empty passenger component is the deliberate aircraft-only diagnostic, never missing-cost substitution.",
            "Component exact-string totals equal the oracle's exact raw-price sums; numeric float exports alone use the stated tolerance.",
        ],
    }
    plain(TARGET, output=True).write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"research_status": LABEL, "verification": result["verification"], "checks": CHECKS,
                      "failure_count": len(FAILURES), "verified_counts": result["verified_counts"],
                      "selected_totals": [{"scenario": r["scenario"], "case_id": r["case_id"],
                                           "totals": r["phase1_selected_totals"], "tie_count": r["phase1_exact_tie_count"]}
                                          for r in searches]}, sort_keys=True))
    return bool(FAILURES)


if __name__ == "__main__":
    raise SystemExit(main())
