"""Local Step03 integration regressions; mutate test rows only, never inputs."""
import copy
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TestStep03LocalIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))

    def assert_rows_rejected(self, rows):
        from tsn_sim import research_step03
        with patch.object(research_step03, "_read_csv", return_value=rows):
            with self.assertRaises(ValueError):
                research_step03.run(ROOT)

    def test_cli_succeeds_with_ASCII_console_and_Unicode_project_path(self):
        env = dict(os.environ, PYTHONIOENCODING="ascii")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "tsn_sim.research_step03", "--root", str(ROOT)],
            cwd=ROOT, env=env, capture_output=True, text=True, encoding="ascii")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual(Path(summary["output_dir"]), ROOT / "results/step03_exploratory")
        self.assertIn("NOT_FINAL", summary["research_status"])

    def test_same_group_period_aircraft_swap_violates_declared_rotation(self):
        rows = copy.deepcopy(self.rows)
        by_id = {row["flight_id"]: row for row in rows}
        original_fields = {"flight_id", "destination", "group_id", "research_gate_id",
                           "period_id", "requested_admission_min"}
        a, b = by_id["TSNF007"], by_id["TSNF002"]
        self.assertEqual((a["group_id"], a["period_id"]), (b["group_id"], b["period_id"]))
        # Both are in the same bucket; swapping economics preserves all counts.
        for field in set(a) - original_fields:
            a[field], b[field] = b[field], a[field]
        self.assert_rows_rejected(rows)

    def test_economic_proxy_must_not_be_a_wake_label(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["economic_cost_class_proxy"] = "LIGHT_WAKE"
        self.assert_rows_rejected(rows)

    def test_displayed_hourly_total_must_match_computed_coefficients(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["total_hourly_delay_cost_paper_units"] = "0"
        self.assert_rows_rejected(rows)

    def test_displayed_minute_rate_must_match_hourly_conversion(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["cost_paper_units_per_delay_min"] = "0"
        self.assert_rows_rejected(rows)

    def test_csv_period_must_match_immutable_flight_request(self):
        rows = copy.deepcopy(self.rows)
        a = next(x for x in rows if x["group_id"] == "G1" and x["period_id"] == "0"
                 and x["physical_type_assumed"] == "A320")
        b = next(x for x in rows if x["group_id"] == "G1" and x["period_id"] == "1"
                 and x["physical_type_assumed"] == "A320")
        a["period_id"], b["period_id"] = b["period_id"], a["period_id"]
        self.assert_rows_rejected(rows)

    def test_literal_need_rejects_negative_or_noninteger_caps(self):
        from tsn_sim.baselines import need_paper_literal_diagnostic
        for cap in (-1, True, 1.5):
            with self.subTest(cap=cap), self.assertRaises(ValueError):
                need_paper_literal_diagnostic(12, {"G1": 1}, {"G1": cap})


if __name__ == "__main__":
    unittest.main()
