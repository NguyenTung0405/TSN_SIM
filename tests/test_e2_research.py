"""E2 shared-evaluation and reporting tests; research results remain exploratory."""
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestE2Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.e2_data import generate_e2
        from tsn_sim.research_e2 import run
        cls.inputs = generate_e2(ROOT)
        cls.report = run(ROOT)

    def test_new_cohort_is_computed_for_E2(self):
        r = self.report
        self.assertEqual(r["research_status"], "EXPLORATORY_NOT_FINAL")
        self.assertEqual(r["cohort"]["count"], len(self.inputs.cohort))
        self.assertEqual(r["cohort"]["count"], 112)
        self.assertNotEqual(r["cohort"]["count"], 113)
        self.assertTrue(all(fid.startswith("E2F") for fid in r["cohort"]["ids"]))
        self.assertFalse(r["comparison_contract"]["E1_E2_J_comparable"])

    def test_same_requests_and_objective_signature_for_every_method(self):
        expected = {f.flight_id: f.requested_min for f in self.inputs.bundle.flights}
        signatures = set()
        for method, case in self.report["methods"].items():
            self.assertEqual(case["violations"], [], method)
            self.assertEqual({r["flight_id"]: r["requested_min"] for r in case["schedule_flights"]},
                             expected, method)
            signatures.add(case["objective_signature"])
        self.assertEqual(len(signatures), 1)

    def test_primary_quota_plans_distinguish_rate_and_need_star(self):
        from tsn_sim.research_e2 import RATE, NEED_STAR, NEED_LITERAL
        methods = self.report["methods"]
        rate = methods[RATE]["plan"][2]
        need = methods[NEED_STAR]["plan"][2]
        self.assertEqual(tuple(rate.values()), (3, 3, 2, 2, 2))
        self.assertEqual(tuple(need.values()), (4, 3, 3, 1, 1))
        self.assertNotEqual(rate, need)
        self.assertEqual(sum(methods[NEED_LITERAL]["plan"][2].values()), 3)
        self.assertFalse(methods[NEED_LITERAL]["capacity_matched_to_EMIT"])

    def test_metrics_match_independent_flight_and_quota_sums(self):
        caps = self.inputs.bundle.config.group_caps
        for method, case in self.report["methods"].items():
            costs = dict(all=Fraction(0), ctl=Fraction(0))
            td = dict(all=Fraction(0), ctl=Fraction(0))
            af = dict(all=0, ctl=0)
            for row in case["schedule_flights"]:
                self.assertIsNotNone(row["delay_min"])
                fid = row["flight_id"]
                attr = self.inputs.attributes[fid]
                rate = attr.aircraft_per_hour + sum(n * p for n, p in attr.passenger_cohorts)
                d = Fraction(str(row["delay_min"]))
                for scope in ("all", "ctl"):
                    if scope == "all" or fid in self.inputs.cohort:
                        costs[scope] += rate * d / 60
                        td[scope] += d
                        af[scope] += d > 0
            m = case["metrics"]
            for scope in ("all", "ctl"):
                self.assertAlmostEqual(m["Cost_" + scope], float(costs[scope]), places=6)
                self.assertEqual(m["TD_" + scope + "_min"], td[scope])
                self.assertEqual(m["AF_" + scope + "_count"], af[scope])
            plan = case["plan"]
            L = sum((plan[3][g] - plan[2][g]) ** 2 + (caps[g] - plan[3][g]) ** 2 for g in caps)
            self.assertEqual(m["L"], L, method)
            self.assertAlmostEqual(m["J"], m["Cost_ctl"] + L)
            self.assertEqual(m["unfinished_count_at_horizon"], 0)

    def test_invalid_rounding_is_not_scheduled_or_repaired(self):
        from tsn_sim.research_e2 import RATE
        case = next(c for c in self.report["rounding_sensitivity"]
                    if c["method"] == RATE and c["rounding_mode"] == "HALF_UP_DIAGNOSTIC")
        self.assertEqual(case["status"], "INVALID")
        self.assertIsNone(case["metrics"])
        self.assertIsNone(case["schedule_flights"])
        self.assertEqual(sum(case["attempted_plan"][2].values()), 13)

    def test_floor_diagnostics_are_not_capacity_matched_comparators(self):
        for case in self.report["rounding_sensitivity"]:
            if case["rounding_mode"] == "FLOOR_DIAGNOSTIC":
                self.assertEqual(case["status"], "VALID")
                self.assertFalse(case["capacity_matched_to_EMIT"])
                self.assertIn("DIAGNOSTIC", case["comparison_role"])

    def test_censor_withholds_all_complete_totals_and_recovery_time(self):
        from tsn_sim.research_e2 import evaluate_plan
        b = self.inputs.bundle
        plan = [{g: 0 for g in b.config.group_caps} for _ in b.config.sector_capacities]
        case = evaluate_plan(self.inputs, plan)
        m = case["metrics"]
        for key in ("Cost_ctl", "Cost_all", "TD_ctl_min", "TD_all_min", "J"):
            self.assertIsNone(m[key])
        self.assertEqual(m["unfinished_count_at_horizon"], 144)
        self.assertIsNone(case["recovery"]["all_flights_completed_min"])
        self.assertEqual(len(case["schedule_flights"]), 144)

    def test_recovery_observations_match_period_and_flight_records(self):
        for case in self.report["methods"].values():
            recovery = case["recovery"]
            self.assertFalse(recovery["claims_literal_Huang_Eq4"])
            self.assertEqual(recovery["all_flights_completed_min"],
                             max(f["scheduled_min"] for f in case["schedule_flights"]))
            j = recovery["first_zero_backlog_end_period_after_degradation"]
            self.assertEqual(case["backlog"][j]["backlog_end"], 0)
            self.assertEqual(recovery["first_zero_backlog_end_boundary_min"], (j + 1) * 60)

    def test_exported_results_are_byte_identical_and_classified(self):
        from tsn_sim.research_e2 import write_results
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            write_results(ROOT, self.report, a)
            write_results(ROOT, self.report, b)
            names = sorted(p.name for p in a.iterdir())
            self.assertGreaterEqual(len(names), 6)
            self.assertEqual(names, sorted(p.name for p in b.iterdir()))
            for name in names:
                self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())
                self.assertIn("EXPLORATORY_NOT_FINAL", (a / name).read_text(encoding="utf-8"))
            saved = json.loads((a / "E2_RESULTS_EXPLORATORY.json").read_text())
            self.assertEqual(saved["cohort"]["count"], len(self.inputs.cohort))


if __name__ == "__main__":
    unittest.main()
