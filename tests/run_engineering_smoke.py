"""Reproduce explicitly classified smoke artifacts; never research results."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tsn_sim import RESEARCH_STATUS
from tsn_sim.io import (InputBundle, check_output_file, export_schedule, json_text,
                        load_inputs, optimizer_readiness, read_quota_plan, sha256)
from tsn_sim.scheduler import Flight, FlowConfig, schedule


def main():
    destination = ROOT / "results/engineering_smoke"
    bundle = load_inputs(ROOT)
    plan = read_quota_plan(ROOT / "tests/fixtures/TEST_ONLY_E1_quotas.json", bundle.config)
    e1 = export_schedule(bundle, plan, schedule(bundle.config, bundle.flights, plan),
        destination / "E1_explicit_quota",
        plan_id="TEST_ONLY_FIXED_QUOTAS_NOT_AN_OPTIMIZER_RESULT")

    fixture_path = ROOT / "tests/fixtures/TEST_ONLY_E0_slot_aligned.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    e0_config = FlowConfig(**fixture["config"])
    e0_flights = tuple(Flight(**row) for row in fixture["flights"])
    e0_bundle = InputBundle(ROOT, e0_config, e0_flights,
        {"scenario_id": fixture["fixture_id"]},
        {"tests/fixtures/TEST_ONLY_E0_slot_aligned.json": sha256(fixture_path)},
        "TEST_ONLY_SLOT_ALIGNED_NOT_RESEARCH_APPROVED")
    e0 = export_schedule(e0_bundle, fixture["quota_plan"],
        schedule(e0_config, e0_flights, fixture["quota_plan"]),
        destination / "E0_slot_aligned", plan_id=fixture["fixture_id"])
    assert e0["metrics"]["TD_min"] == 0 and e0["unfinished_count"] == 0

    zero_plan = [{g: 0 for g in bundle.config.group_caps} for _ in range(12)]
    censored = export_schedule(bundle, zero_plan,
        schedule(bundle.config, bundle.flights, zero_plan),
        destination / "TEST_ONLY_zero_quota_censored",
        plan_id="TEST_ONLY_ZERO_QUOTA_CENSORING_EDGE_CASE")
    assert censored["unfinished_count"] == 144 and censored["metrics"]["TD_min"] is None

    status = optimizer_readiness(load_root=ROOT)
    check_output_file(destination / "E1_optimizer_status.json").write_text(
        json_text(status), encoding="utf-8", newline="\n")
    assert status["status"] == "NOT_READY"
    assert load_inputs(ROOT).hashes == bundle.hashes
    print(json_text({
        "research_status": RESEARCH_STATUS,
        "E0": {"status": e0["status"], "TD_min": e0["metrics"]["TD_min"], "flights": len(e0_flights)},
        "E1_explicit_quota": {"status": e1["status"], "unfinished_count": e1["unfinished_count"]},
        "TEST_ONLY_zero_quota": {"status": censored["status"], "unfinished_count": censored["unfinished_count"]},
        "E1_optimizer": status["status"],
        "locked_input_hashes_match": True,
    }), end="")


if __name__ == "__main__":
    main()
