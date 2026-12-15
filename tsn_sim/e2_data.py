"""EXPLORATORY_NOT_FINAL: deterministic, independently frozen E2 inputs.

Generate only with ``python -B -m tsn_sim.e2_data generate --root .``.
Loading verifies the frozen design and its E1 provenance without writing files.
No optimizer, GUI, operational CTOT, routes or S06 is used.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
import hashlib
import io as stream_io
import csv
import json
from pathlib import Path

from . import io
from .objectives import FlightCost
from .research_trial import all_normal_schedule, freeze_cost_control_cohort
from .scheduler import Flight

PROJECT_ROOT = io.PROJECT_ROOT
LABEL = "EXPLORATORY_NOT_FINAL"
CONTRACT_REL = "config/E2_SKEW_EXPLORATORY.json"
FLIGHTS_REL = "data/e2/flights_E2_EXPLORATORY.csv"
COSTS_REL = "data/e2/costs_E2_EXPLORATORY.csv"
COHORT_REL = "data/e2/control_cohort_E2_EXPLORATORY.csv"
MANIFEST_REL = "data/e2/INPUT_MANIFEST.json"
FROZEN_PATHS = (CONTRACT_REL, FLIGHTS_REL, COSTS_REL, COHORT_REL, MANIFEST_REL)
SOURCE_PATHS = (*io.LOCKED_INPUTS, "docs/STEP01_INPUT_HASH_LOCK.json",
                "config/research_contract_v1_REVIEW.json",
                "config/research_contract_v2_BALANCED_REVIEW.json",
                "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
                "data/control_cohort_TSNR3_FIXED113_REVIEW.csv")
DEMAND = {"G1": 5, "G2": 5, "G3": 5, "G4": 2, "G5": 1}
ATR_PAIRS = (("G1", "G2"), ("G3", "G1"), ("G2", "G3"), ("G1", "G4"),
             ("G2", "G3"), ("G1", "G5"), ("G2", "G4"), ("G3", "G1"))


@dataclass(frozen=True)
class E2Inputs:
    bundle: io.InputBundle
    attributes: dict[str, FlightCost]
    cohort: frozenset[str]
    contract: dict
    hashes: dict


def _digest(blob):
    return hashlib.sha256(blob).hexdigest()


def _json_bytes(value):
    return io.json_text(value).encode("utf-8")


def _csv_bytes(records):
    target = stream_io.StringIO(newline="")
    writer = csv.DictWriter(target, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return target.getvalue().encode("utf-8")


def _exploratory_copy(value):
    """Retain source assumptions without inheriting a new research approval."""
    if isinstance(value, dict):
        return {k: _exploratory_copy(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_exploratory_copy(v) for v in value]
    if isinstance(value, str):
        return value.replace("USER_APPROVED", LABEL).replace("USER_SELECTED", LABEL)
    return value


def _construct(root):
    """Pure design reconstruction; no writes and no result-driven choices."""
    root = io.inside_project(root)
    source = io.load_inputs(root)
    source_hashes = {relative: io.sha256(io.inside_project(root / relative))
                     for relative in SOURCE_PATHS}
    v2 = json.loads((root / "config/research_contract_v2_BALANCED_REVIEW.json").read_text(encoding="utf-8"))
    if v2["contract_version"] != "TSN_R1_R6_DUAL_COST_v2_BALANCED_REVIEW":
        raise ValueError("E2 requires the declared V2 economic source contract")
    if v2["aircraft_proxy"]["physical_types"] != {
        "A320": {"paper_economic_proxy": "M", "cost_per_hour": 2916,
                 "passengers": 150, "pax_cost_each_per_hour": 50},
        "ATR72": {"paper_economic_proxy": "L_NOT_WAKE", "cost_per_hour": 208,
                  "passengers": 30, "pax_cost_each_per_hour": 50},
    }:
        raise ValueError("E2 economic coefficients must retain the V2 assumptions")
    if v2["weights"]["alpha"] != 1 or v2["weights"]["beta"] != 1:
        raise ValueError("E2 primary weights must retain alpha=beta=1")
    scenario = _exploratory_copy(source.scenario)
    scenario.update({
        "scenario_id": "TSN_E2_SKEW144_EXPLORATORY", "dataset_version": "E2_EXPLORATORY_v1",
        "research_status": LABEL, "input_release_status": LABEL,
        "demand_per_active_period_by_group": dict(DEMAND),
        "aircraft_passenger_cost": "V2_ECONOMIC_ASSUMPTIONS_EXPLORATORY_NOT_FINAL",
    })
    scenario["demand_timing"].update({"approval_status": LABEL,
        "purpose": "INDEPENDENT_E2_EXPLORATORY_NOT_FINAL"})
    groups = sorted(source.config.group_caps)
    if groups != sorted(DEMAND) or scenario["active_demand_periods"] != len(ATR_PAIRS):
        raise ValueError("unexpected E1 group or active-period design")
    tau = Fraction(str(source.config.period_length_min))
    offsets = scenario["demand_timing"]["offset_min_by_group"]
    candidates = []
    for j in range(scenario["active_demand_periods"]):
        for g in groups:
            for rank in range(DEMAND[g]):
                request = tau*j + (Fraction(rank) + Fraction(1, 2))*tau/DEMAND[g] + Fraction(str(offsets[g]))
                if not tau*j <= request < tau*(j+1):
                    raise ValueError("E2 timing escapes its left-closed demand period")
                candidates.append((request, g, rank, j))
    # The rank tie-break is declared even though each group has distinct times.
    candidates.sort(key=lambda row: row[:3])
    flight_rows = [{
        "flight_id": f"E2F{index:03}", "destination": scenario["destination"],
        "group_id": g, "research_gate_id": "M_" + g, "period_id": j,
        "requested_admission_min": float(request),
        "timing_rule_id": scenario["demand_timing"]["rule_id"],
        "timing_approval_status": LABEL, "research_status": LABEL,
    } for index, (request, g, rank, j) in enumerate(candidates, 1)]
    flights = tuple(Flight(r["flight_id"], r["group_id"], r["requested_admission_min"])
                    for r in flight_rows)
    bundle = io.InputBundle(root, source.config, flights, scenario, {}, LABEL)
    buckets = defaultdict(list)
    for row in flight_rows:
        buckets[row["period_id"], row["group_id"]].append(row)
    occurrences, selected = Counter(), set()
    for j, pair in enumerate(ATR_PAIRS):
        for g in pair:
            bucket = sorted(buckets[j, g], key=lambda r: (r["requested_admission_min"], r["flight_id"]))
            rank = (occurrences[g] + groups.index(g)) % DEMAND[g]
            selected.add(bucket[rank]["flight_id"])
            occurrences[g] += 1
    # Hamilton demand-proportional allocation of 16 ATRs: 4,4,4,1,0 floors,
    # then G5, G4 and G1 (G1 wins the equal G1/G2/G3 remainder lex tie).
    if dict(occurrences) != {"G1": 5, "G2": 4, "G3": 4, "G4": 2, "G5": 1} or len(selected) != 16:
        raise ValueError("predeclared E2 pairs disagree with Hamilton group totals")
    attributes, cost_rows = {}, []
    for row in flight_rows:
        fid = row["flight_id"]
        typ = "ATR72" if fid in selected else "A320"
        spec = v2["aircraft_proxy"]["physical_types"][typ]
        hourly = spec["cost_per_hour"] + spec["passengers"] * spec["pax_cost_each_per_hour"]
        attributes[fid] = FlightCost(spec["cost_per_hour"], ((spec["passengers"], spec["pax_cost_each_per_hour"]),))
        cost_rows.append({"flight_id": fid, "group_id": row["group_id"],
            "period_id": row["period_id"], "requested_admission_min": row["requested_admission_min"],
            "physical_type_assumed": typ,
            "economic_cost_class_proxy": ("L" if typ == "ATR72" else "M") + "_ECONOMIC_PROXY_NOT_WAKE",
            "aircraft_cost_per_hour_paper_units": spec["cost_per_hour"],
            "passenger_count_assumed": spec["passengers"], "passenger_category_assumed": "ORDINARY_SYNTHETIC",
            "passenger_cost_per_person_hour_paper_units": spec["pax_cost_each_per_hour"],
            "total_hourly_delay_cost_paper_units": hourly, "cost_paper_units_per_delay_min": hourly / 60,
            "source_evidence": "Huang2019_Table3_Eq11_V2_ECONOMIC_ASSUMPTIONS_NOT_WAKE; E2_DETERMINISTIC_SYNTHETIC",
            "approval_status": LABEL, "research_status": LABEL})
    onset = v2["control_cohort"]["onset_min"]
    normal = all_normal_schedule(bundle)
    if normal.unfinished_count:
        raise ValueError("E2 normal cohort reference must complete within the unchanged horizon")
    reasons = freeze_cost_control_cohort(bundle, onset)
    normal_by_id = {r.flight_id: r for r in normal.flights}
    by_id = {r["flight_id"]: r for r in flight_rows}
    cohort_rows = [{"flight_id": fid, "group_id": by_id[fid]["group_id"],
        "requested_admission_min": by_id[fid]["requested_admission_min"],
        "normal_reference_scheduled_min": normal_by_id[fid].scheduled_min,
        "selection_reason": reasons[fid], "scope_id": "TSN_FIXED_ONSET_CARRY_IN_E2_EXPLORATORY",
        "research_status": LABEL} for fid in sorted(reasons)]
    contract = _exploratory_copy(v2)
    contract.update({"contract_version": "TSN_E2_SKEW_R1_R6_EXPLORATORY_v1", "status": LABEL,
        "research_status": LABEL, "claim_limit": LABEL,
        "scenario": scenario, "source_e1_sha256": source_hashes,
        "input_immutability": "Separate E2 inputs frozen before optimization; source E1 inputs remain unchanged",
        "baseline": "Same E2 requests with all normal capacities 23; diagnostic reference only",
        "decisions": {
            "R1": "EXPLORATORY_NOT_FINAL_INDEPENDENT_E2_SKEW_DEMAND_MIDPOINT_TIMING",
            "R2": "EXPLORATORY_NOT_FINAL_128_A320_16_ATR72_HAMILTON_5_4_4_2_1",
            "R3": "EXPLORATORY_NOT_FINAL_SAME_E2_NORMAL_REFERENCE_COHORT_FROZEN_BEFORE_OPTIMIZATION",
            "R4": "EXPLORATORY_NOT_FINAL_EQ12_FIRST_RECOVERY_NO_ONSET",
            "R5": "EXPLORATORY_NOT_FINAL_ALPHA1_BETA1_MIXED_UNIT_J_NOT_MONEY",
            "R6": "EXPLORATORY_NOT_FINAL_EXPLICIT_TSN_ADAPTATIONS_NOT_OPERATIONAL_CTOT"}})
    contract["control_cohort"] = {
        "policy": "TSN_FROZEN_ONSET_AND_SAME_E2_NORMAL_REFERENCE_CARRY_IN_EXPLORATORY",
        "onset_min": onset, "cohort_inputs_csv": COHORT_REL, "frozen_count": len(reasons),
        "frozen_before_optimization": True,
        "definition": "requested_min>=120 OR same-E2 all-normal scheduled_min>=120; frozen before optimizer",
        "metric_name": "Cost_ctl_proxy_TSN_not_literal_Huang_Fctl",
        "reference_scope_warning": "Includes all post-onset demand; not proven identical to dynamic Huang T_fc/F_ctl"}
    proxy = contract["aircraft_proxy"]
    proxy.update({"cost_inputs_csv": COSTS_REL, "counts": {"A320": 128, "ATR72": 16},
        "counts_by_group": {g: {"A320": DEMAND[g]*scenario["active_demand_periods"] - occurrences[g],
                                "ATR72": occurrences[g]} for g in groups},
        "provenance": "V2 hourly economic/passenger assumptions retained; new independent E2 ID rotation; " + LABEL,
        "assignment": {"ATR72_groups_by_period_zero_based": [list(pair) for pair in ATR_PAIRS],
            "ATR72_group_total_rule": "Hamilton proportional to E2 demand, lexicographic ties: 5,4,4,2,1",
            "flights_per_demand_period": {"ATR72": 2, "A320": 16},
            "selection_rule": "sort (requested_min,flight_id); index=(prior selected occurrences+sorted group index)%group demand"}})
    artifacts = {CONTRACT_REL: _json_bytes(contract), FLIGHTS_REL: _csv_bytes(flight_rows),
                 COSTS_REL: _csv_bytes(cost_rows), COHORT_REL: _csv_bytes(cohort_rows)}
    manifest = {"research_status": LABEL, "schema_version": "E2_FROZEN_INPUT_MANIFEST_v1",
        "scenario_id": scenario["scenario_id"], "source_e1_sha256": source_hashes,
        "artifact_sha256": {p: _digest(b) for p, b in artifacts.items()},
        "flight_count": len(flights), "cohort_count": len(reasons),
        "frozen_before_optimization": True, "generation_rule": "PRECOMMITTED_E2_SKEW_MIDPOINT_ATR_ROTATION_v1"}
    artifacts[MANIFEST_REL] = _json_bytes(manifest)
    hashes = {p: _digest(b) for p, b in artifacts.items()}
    bundle = replace(bundle, hashes=hashes)
    return artifacts, E2Inputs(bundle, attributes, frozenset(reasons), contract, hashes)


def build_inputs(root=PROJECT_ROOT) -> dict[str, bytes]:
    """Return expected frozen bytes without creating directories or files."""
    return _construct(root)[0]


def _targets(root):
    root = io.inside_project(root)
    targets = {}
    for relative in FROZEN_PATHS:
        lexical = root / relative
        resolved = io.check_output_file(lexical)
        if resolved != lexical:
            raise ValueError("linked parent redirects a frozen E2 input")
        targets[relative] = resolved
    return targets


def generate_e2(root=PROJECT_ROOT) -> E2Inputs:
    """Create only missing frozen inputs; never replace differing existing bytes."""
    root = io.inside_project(root)
    targets = _targets(root)
    expected = build_inputs(root)
    # Preflight every target so a conflict never leaves a partial new freeze.
    for relative, path in targets.items():
        if path.exists() and path.read_bytes() != expected[relative]:
            raise ValueError("frozen E2 input differs; refusing replacement: " + relative)
    for relative, path in targets.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            io.check_output_file(path)
            with path.open("xb") as stream:
                stream.write(expected[relative])
    return load_e2(root)


def load_e2(root=PROJECT_ROOT) -> E2Inputs:
    """Validate frozen hashes, source provenance and exact design; never write."""
    root = io.inside_project(root)
    targets = _targets(root)
    if any(not path.is_file() for path in targets.values()):
        raise ValueError("missing frozen E2 input; run the explicit generate command first")
    actual = {relative: path.read_bytes() for relative, path in targets.items()}
    try:
        manifest = json.loads(actual[MANIFEST_REL])
        recorded = manifest["artifact_sha256"]
        if set(recorded) != set(FROZEN_PATHS) - {MANIFEST_REL}:
            raise ValueError("E2 manifest artifact coverage mismatch")
        if any(recorded[p] != _digest(actual[p]) for p in recorded):
            raise ValueError("E2 frozen artifact hash mismatch")
        source_hashes = {relative: io.sha256(io.inside_project(root / relative)) for relative in SOURCE_PATHS}
        if manifest["source_e1_sha256"] != source_hashes:
            raise ValueError("E2 source E1/V2 hash drift")
        expected, inputs = _construct(root)
        if actual != expected:
            raise ValueError("E2 frozen input differs from the predeclared deterministic design")
    except (KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError("invalid frozen E2 manifest or design") from exc
    return inputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "validate"))
    parser.add_argument("--root", default=str(PROJECT_ROOT))
    args = parser.parse_args(argv)
    try:
        inputs = (generate_e2 if args.command == "generate" else load_e2)(args.root)
        print(json.dumps({"research_status": LABEL, "command": args.command,
            "flight_count": len(inputs.bundle.flights), "cohort_count": len(inputs.cohort),
            "input_sha256": inputs.hashes}, ensure_ascii=True, sort_keys=True, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print("INVALID_E2_INPUTS: " + str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
