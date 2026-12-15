"""Step02 adapters: locked inputs, explicit objectives, reproducible exports."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "tmp/test_scratch").mkdir(parents=True, exist_ok=True)

    def test_locked_inputs_and_provisional_status(self):
        from tsn_sim.io import load_inputs
        bundle = load_inputs(ROOT)
        self.assertEqual(len(bundle.flights), 144)
        self.assertEqual(bundle.config.sector_capacities, (23, 23, 12, 12) + (23,) * 8)
        self.assertEqual(bundle.timing_status, "PROVISIONAL")
        self.assertEqual(len(bundle.hashes), 4)

    def test_explicit_plan_export_determinism_and_no_research_cost(self):
        from tsn_sim.io import load_inputs, export_schedule, read_quota_plan
        from tsn_sim.scheduler import schedule
        bundle = load_inputs(ROOT)
        plan = read_quota_plan(ROOT / "tests/fixtures/TEST_ONLY_E1_quotas.json", bundle.config)
        result = schedule(bundle.config, bundle.flights, plan)
        self.assertEqual(result.audit(bundle.config, bundle.flights, plan), ())
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            out1, out2 = Path(tmp) / "a", Path(tmp) / "b"
            export_schedule(bundle, plan, result, out1, plan_id="TEST_ONLY_FIXED_QUOTAS")
            export_schedule(bundle, plan, result, out2, plan_id="TEST_ONLY_FIXED_QUOTAS")
            self.assertEqual(sorted(p.name for p in out1.iterdir()), sorted(p.name for p in out2.iterdir()))
            for path in out1.iterdir():
                self.assertEqual(path.read_bytes(), (out2 / path.name).read_bytes())
            data = json.loads((out1 / "schedule.json").read_text())
            self.assertEqual(data["research_status"], "ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT")
            self.assertEqual(data["objective_status"], "NOT_READY")
            self.assertIsNone(data["metrics"]["Cost"])
            self.assertIsNone(data["metrics"]["L"])
            self.assertIsNone(data["metrics"]["J"])
            self.assertEqual(data["manifest"]["timing_status"], "PROVISIONAL")
            self.assertEqual(len(data["periods"]), 60)
            self.assertEqual(len(data["flights"]), 144)
            self.assertEqual(data["violations"], [])
            self.assertIn("source_code_sha256", data["manifest"])
            manifest = json.loads((out1 / "manifest.json").read_text())
            self.assertEqual(manifest["research_status"], data["research_status"])

    def test_censored_export_has_no_full_td(self):
        from tsn_sim.io import load_inputs, export_schedule
        from tsn_sim.scheduler import schedule
        bundle = load_inputs(ROOT)
        plan = [{g: 0 for g in bundle.config.group_caps} for _ in range(12)]
        result = schedule(bundle.config, bundle.flights, plan)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            export_schedule(bundle, plan, result, Path(tmp), plan_id="TEST_ONLY_ZERO")
            data = json.loads((Path(tmp) / "schedule.json").read_text())
            self.assertEqual(data["status"], "CENSORED")
            self.assertEqual(data["unfinished_count"], 144)
            self.assertIsNone(data["metrics"]["TD_min"])
            self.assertEqual(data["metrics"]["observed_scheduled_delay_min"], 0)

    def test_plan_bad_period_ids_rejected(self):
        from tsn_sim.io import load_inputs, read_quota_plan
        bundle = load_inputs(ROOT)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            p = Path(tmp) / "plan.json"
            p.write_text(json.dumps({"plan_id": "TEST_ONLY", "periods": [{"period_id": -1, "quotas": {}}]}))
            with self.assertRaises(ValueError):
                read_quota_plan(p, bundle.config)

    def test_missing_e1_objective_is_not_ready(self):
        from tsn_sim.io import optimizer_readiness
        result = optimizer_readiness(load_root=ROOT)
        self.assertEqual(result["status"], "NOT_READY")
        self.assertIsNone(result["Cost"])
        self.assertIsNone(result["L"])
        self.assertIsNone(result["J"])
        self.assertIn("per-flight", " ".join(result["blockers"]))

    def test_changed_locked_input_fails_before_simulation(self):
        from tsn_sim.io import load_inputs, LOCKED_INPUTS
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            copied = Path(tmp)
            for name in (*LOCKED_INPUTS, "docs/STEP01_INPUT_HASH_LOCK.json"):
                target = copied / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            p = copied / "data/groups.csv"
            p.write_bytes(p.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "immutable input hash mismatch"):
                load_inputs(copied)

    def test_cli_e1_not_ready_exit_and_null_metrics(self):
        completed = subprocess.run(
            [sys.executable, "-B", "-m", "tsn_sim", "optimize", "--root", str(ROOT)],
            cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 2, completed.stderr)
        data = json.loads(completed.stdout)
        self.assertEqual(data["status"], "NOT_READY")
        self.assertIsNone(data["J"])

    def test_export_outside_tsn_sim_rejected(self):
        from tsn_sim.io import load_inputs, export_schedule
        from tsn_sim.scheduler import schedule
        bundle = load_inputs(ROOT)
        plan = [{g: 0 for g in bundle.config.group_caps} for _ in range(12)]
        with self.assertRaises(ValueError):
            export_schedule(bundle, plan, schedule(bundle.config, bundle.flights, plan),
                            ROOT.parent / "forbidden_output", plan_id="TEST_ONLY")

    def test_export_cannot_target_source_data_subtrees(self):
        from tsn_sim.io import load_inputs, export_schedule
        from tsn_sim.scheduler import schedule
        bundle = load_inputs(ROOT)
        plan = [{g: 0 for g in bundle.config.group_caps} for _ in range(12)]
        with tempfile.TemporaryDirectory(dir=ROOT / "data") as tmp:
            with self.assertRaisesRegex(ValueError, "engineering_smoke"):
                export_schedule(bundle, plan, schedule(bundle.config, bundle.flights, plan),
                                Path(tmp), plan_id="TEST_ONLY")

    def test_export_rejects_linked_output_before_any_write(self):
        from tsn_sim.io import load_inputs, export_schedule
        from tsn_sim.scheduler import schedule
        bundle = load_inputs(ROOT)
        plan = [{g: 0 for g in bundle.config.group_caps} for _ in range(12)]
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            tmp = Path(tmp)
            sentinel = tmp / "sentinel.txt"
            sentinel.write_text("TEST_ONLY_DO_NOT_CHANGE")
            output = tmp / "output"
            output.mkdir()
            # A hard link works on Windows without privileged symlink creation.
            os.link(sentinel, output / "manifest.json")
            with self.assertRaisesRegex(ValueError, "linked"):
                export_schedule(bundle, plan, schedule(bundle.config, bundle.flights, plan),
                                output, plan_id="TEST_ONLY")
            self.assertEqual(sentinel.read_text(), "TEST_ONLY_DO_NOT_CHANGE")
            self.assertEqual(sorted(p.name for p in output.iterdir()), ["manifest.json"])


if __name__ == "__main__":
    unittest.main()
