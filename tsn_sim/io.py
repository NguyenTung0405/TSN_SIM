"""Read-only locked-input loading and deterministic, workspace-confined export."""
import csv
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from . import RESEARCH_STATUS, __version__
from .scheduler import Flight, FlowConfig, validate_quota_plan

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCKED_INPUTS = (
    "config/scenario.json", "data/groups.csv", "data/capacity_by_period.csv",
    "data/flights_E1_timing_provisional_144.csv",
)


def inside_project(path):
    path = Path(path).resolve()
    if not path.is_relative_to(PROJECT_ROOT):
        raise ValueError("path must remain inside TSN_SIM")
    return path


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"


def check_output_file(path):
    """Reject linked file targets before opening them for writing."""
    path = Path(path)
    if path.is_symlink() or (path.exists() and path.stat().st_nlink > 1):
        raise ValueError("linked output files are not permitted")
    resolved = inside_project(path)
    if resolved.exists() and not resolved.is_file():
        raise ValueError("output target is not a regular file")
    return resolved


def _read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@dataclass(frozen=True)
class InputBundle:
    root: Path
    config: FlowConfig
    flights: tuple[Flight, ...]
    scenario: dict
    hashes: dict
    timing_status: str


def load_inputs(root):
    root = inside_project(root)
    lock = json.loads((root / "docs/STEP01_INPUT_HASH_LOCK.json").read_text(encoding="utf-8"))
    hashes = {}
    for relative in LOCKED_INPUTS:
        path = inside_project(root / relative)
        hashes[relative] = sha256(path)
        if hashes[relative] != lock[relative]["packaged_sha256"]:
            raise ValueError(f"immutable input hash mismatch: {relative}")
    scenario = json.loads((root / LOCKED_INPUTS[0]).read_text(encoding="utf-8"))
    groups = _read_csv(root / LOCKED_INPUTS[1])
    capacities = _read_csv(root / LOCKED_INPUTS[2])
    caps = {g["group_id"]: int(g["nominal_cap_per_period"]) for g in groups}
    if caps != scenario["normal_group_caps"]:
        raise ValueError("group caps disagree with scenario")
    if [int(r["period_id"]) for r in capacities] != list(range(scenario["total_evaluation_periods"])):
        raise ValueError("capacity period coverage mismatch")
    config = FlowConfig(
        period_length_min=scenario["period_length_min"],
        sector_capacities=tuple(int(r["sector_cap_per_period"]) for r in capacities),
        group_caps=caps, shared_groups=("G4", "G5"),
        shared_budget=scenario["shared_budget_g4_g5_per_period"],
    )
    flights = tuple(Flight(r["flight_id"], r["group_id"], float(r["requested_admission_min"]))
                    for r in _read_csv(root / LOCKED_INPUTS[3]))
    return InputBundle(root, config, flights, scenario, hashes, "PROVISIONAL")


def read_quota_plan(path, config):
    """JSON periods must cover exactly 0..H-1; no inferred missing values."""
    value = json.loads(inside_project(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("plan_id"), str) or not value["plan_id"].strip():
        raise ValueError("quota JSON requires named plan_id")
    rows = value.get("periods")
    if not isinstance(rows, list) or len(rows) != len(config.sector_capacities):
        raise ValueError("quota JSON must contain every period")
    by_period = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("invalid quota row")
        period = row.get("period_id")
        if type(period) is not int or not 0 <= period < len(rows) or period in by_period:
            raise ValueError("invalid or duplicate period_id")
        by_period[period] = row.get("quotas")
    plan = tuple(by_period[j] for j in range(len(rows)))
    validate_quota_plan(config, plan)
    return plan


def optimizer_readiness(*, load_root):
    bundle = load_inputs(load_root)
    return {
        "status": "NOT_READY", "research_status": RESEARCH_STATUS,
        "scenario_id": bundle.scenario["scenario_id"], "timing_status": bundle.timing_status,
        "Cost": None, "L": None, "J": None,
        "blockers": [
            "No researcher-approved per-flight aircraft hourly cost or passenger counts/rates.",
            "Cost F_ctl scope, currency and alpha/beta normalization require approval.",
            "L recovery-boundary convention and paper discrepancies require approval.",
            "E1 requested admission timing a_f remains PROVISIONAL.",
        ],
        "input_sha256": bundle.hashes,
    }


def export_schedule(bundle, quota_plan, result, output_dir, *, plan_id):
    """No timestamps/random IDs: same inputs/code/plan produce identical bytes."""
    output_dir = inside_project(output_dir)
    allowed = (inside_project(bundle.root / "results/engineering_smoke"),
               inside_project(bundle.root / "tmp/test_scratch"))
    if not any(output_dir.is_relative_to(base) for base in allowed):
        raise ValueError("export must be under results/engineering_smoke or tmp/test_scratch")
    violations = result.audit(bundle.config, bundle.flights, quota_plan)
    if violations:
        raise ValueError("invariant audit failed: " + "; ".join(violations))
    flights, periods = [asdict(r) for r in result.flights], [asdict(r) for r in result.periods]
    from math import floor
    for row in periods:
        row["mit_count_component_min"] = (
            None if row["quota"] == 0 else floor(bundle.config.period_length_min / (2 * row["quota"])))
        # Eq. (5) full pair MIT is unavailable without pair t_sep. No wake mapping.
        row["mit_interval_min"] = None
    observed_delay = sum(r["delay_min"] for r in flights if r["delay_min"] is not None)
    metrics = {
        "observed_scheduled_delay_min": observed_delay,
        "TD_min": observed_delay if result.unfinished_count == 0 else None,
        "AF_scheduled_count": sum(r["delay_min"] is not None and r["delay_min"] > 0 for r in flights),
        "Cost": None, "L": None, "J": None,
    }
    manifest = {
        "research_status": RESEARCH_STATUS, "objective_status": "NOT_READY",
        "scenario_id": bundle.scenario["scenario_id"],
        "engine_version": __version__, "input_sha256": bundle.hashes,
        "source_code_sha256": {p.name: sha256(p) for p in sorted((PROJECT_ROOT / "tsn_sim").glob("*.py"))},
        "paper_sha256": sha256(bundle.root / "references/Huang_et_al_2019.pdf"),
        "quota_plan_sha256": hashlib.sha256(json_text(list(quota_plan)).encode("utf-8")).hexdigest(),
        "plan_id": plan_id, "timing_status": bundle.timing_status,
        "scope": "EXPLICIT_QUOTA_SCHEDULER_SMOKE_ONLY_NO_OPTIMIZER_RANKING",
        "time_unit": "minute", "ordering": "REQUEST_TIME_THEN_FLIGHT_ID",
        "slot_convention": "EQ8_EXACT_TAU_OVER_QUOTA_LEFT_CLOSED_RIGHT_OPEN",
        "mit_convention": "EQ5_FLOOR_COUNT_COMPONENT_ONLY_PAIR_SEPARATION_UNAVAILABLE",
        "horizon_min": bundle.config.period_length_min * len(bundle.config.sector_capacities),
        "assumptions": [
            "One abstract sector; no trajectories or operational CTOT.",
            "Eq8 exact fractional slots; Fig4 integer 7-minute labels are not adopted.",
            "Eq5 count component is separate; no aircraft pair separation inferred.",
            "No quota transfer or G4/G5 borrowing; backlog carries, unused slots expire.",
            "Cost/L/J not evaluated for E1; full TD null if any flight is unfinished.",
        ],
    }
    data = {
        "research_status": RESEARCH_STATUS, "objective_status": "NOT_READY",
        "status": result.status, "unfinished_count": result.unfinished_count,
        "metrics": metrics, "manifest": manifest,
        "flights": flights, "periods": periods, "violations": list(violations),
    }
    # Check ALL targets first, so rejection cannot leave a partial new export.
    for name in ("schedule.json", "flights.csv", "group_period.csv", "manifest.json"):
        destination = check_output_file(output_dir / name)
        if destination.parent != output_dir:
            raise ValueError("linked output escapes its export directory")
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "schedule.json").write_text(json_text(data), encoding="utf-8", newline="\n")
    for filename, records in (("flights.csv", flights), ("group_period.csv", periods)):
        if records:
            fields = list(records[0]) + ["research_status", "timing_status"]
            with (output_dir / filename).open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
                writer.writeheader()
                writer.writerows(dict(r, research_status=RESEARCH_STATUS, timing_status=bundle.timing_status) for r in records)
    (output_dir / "manifest.json").write_text(json_text(manifest), encoding="utf-8", newline="\n")
    return data
