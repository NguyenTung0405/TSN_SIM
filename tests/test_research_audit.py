"""R1--R6 audit regressions. Contract variants below are TEST_ONLY copies."""
import csv
from contextlib import contextmanager
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TestResearchAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.io import load_inputs
        from tsn_sim.research_trial import run, load_costs, load_frozen_cohort
        (ROOT / "tmp/test_scratch").mkdir(parents=True, exist_ok=True)
        cls.contract = json.loads((ROOT / "config/research_contract_v1_REVIEW.json").read_text())
        cls.bundle = load_inputs(ROOT)
        cls.attrs, _ = load_costs(cls.bundle, ROOT, cls.contract)
        cls.cohort = load_frozen_cohort(cls.bundle, ROOT, cls.contract)
        cls.payload = run(ROOT)

    @contextmanager
    def contract_variant(self, module, mutate):
        """Patch only a TEST_ONLY contract path; never edit the original."""
        contract = json.loads(json.dumps(self.contract))
        mutate(contract)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp/test_scratch") as tmp:
            path = Path(tmp) / "TEST_ONLY_contract.json"
            path.write_text(json.dumps(contract), encoding="utf-8")
            with patch.object(module, "CONTRACT_REL", path.relative_to(ROOT).as_posix()):
                yield contract

    def test_trial_J_obeys_explicit_contract_weights(self):
        from tsn_sim import research_trial as trial
        for alpha, beta in ((2, 1), (1, 1000)):
            with self.subTest(alpha=alpha, beta=beta), self.contract_variant(
                trial, lambda c: c["weights"].update(alpha=alpha, beta=beta)):
                payload = trial.run(ROOT)
                m = payload["E1_quota_candidate_metrics"]
                self.assertAlmostEqual(m["J"], alpha * m["Cost_ctl"] + beta * m["L"])
                self.assertAlmostEqual(m["J"], payload["stage3"]["objective"])

    def test_trial_L_check_uses_the_declared_convention(self):
        from tsn_sim import research_trial as trial
        # TEST_ONLY config consistency check, not approval of this R4 alternative.
        with self.contract_variant(trial, lambda c: c["stability"].update(
            convention="IMBALANCE_ONLY")):
            payload = trial.run(ROOT)
            allocation = payload["stage3"]["allocation"]
            expected = sum((row[1] - row[0]) ** 2 for row in allocation.values())
            self.assertEqual(payload["E1_quota_candidate_metrics"]["L"], expected)

    def test_sensitivity_uses_contract_alpha(self):
        from tsn_sim import research_sensitivity as sensitivity
        with self.contract_variant(sensitivity, lambda c: c["weights"].update(
            alpha=2, sensitivity_beta_trial_only=[1])):
            result = sensitivity.run(ROOT)["results"][0]
            self.assertEqual(result["alpha"], 2)
            self.assertAlmostEqual(result["J"], 2 * result["Cost_ctl_proxy"] + result["L"])

    def test_sensitivity_rejects_unknown_approval_status(self):
        from tsn_sim import research_sensitivity as sensitivity
        with self.contract_variant(sensitivity, lambda c: c.update(status="TEST_ONLY_UNKNOWN")):
            with self.assertRaisesRegex(ValueError, "approval"):
                sensitivity.run(ROOT)

    def test_fixed_scope_cannot_hide_a_censored_noncharged_flight(self):
        from tsn_sim.scheduler import Flight, FlowConfig
        from tsn_sim.objectives import FlightCost, PaperObjectiveAdapter, ObjectiveNotReady
        config = FlowConfig(60, (1, 0, 1), {"G": 1})
        flights = (Flight("TEST_ONLY_CTL", "G", 0), Flight("TEST_ONLY_UNCHARGED", "G", 179))
        adapter = PaperObjectiveAdapter(config, flights, (1,),
            {f.flight_id: FlightCost(60, ()) for f in flights},
            cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1",
            control_flight_ids={"TEST_ONLY_CTL"},
            load_convention="IMBALANCE_PLUS_FIRST_RECOVERY")
        with self.assertRaises(ObjectiveNotReady):
            adapter.strategy_cost("G", (0,))

    def test_review_aircraft_ID_mapping_is_reproducible_but_not_approved(self):
        with (ROOT / self.contract["aircraft_proxy"]["cost_inputs_csv"]).open(
                encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        atr_ids = {r["flight_id"] for r in rows if r["physical_type_assumed"] == "ATR72"}
        self.assertEqual(atr_ids, {f"TSNF{i:03}" for i in range(9, 145, 9)})
        self.assertEqual({g: sum(r["group_id"] == g and r["physical_type_assumed"] == "ATR72"
                                for r in rows) for g in self.bundle.config.group_caps},
                         {"G1": 0, "G2": 0, "G3": 8, "G4": 8, "G5": 0})

    def test_partial_censor_withholds_both_Cost_and_TD_totals(self):
        from tsn_sim.scheduler import schedule
        from tsn_sim.research_trial import dual_metrics
        plan = [dict(self.bundle.config.group_caps) if j < 2 else
                {g: 0 for g in self.bundle.config.group_caps} for j in range(12)]
        outcome = schedule(self.bundle.config, self.bundle.flights, plan)
        self.assertGreater(outcome.unfinished_count, 0)
        self.assertLess(outcome.unfinished_count, 144)
        metrics = dual_metrics(outcome, self.attrs, self.cohort)
        for field in ("Cost_ctl", "Cost_all", "TD_ctl_min", "TD_all_min"):
            self.assertIsNone(metrics[field])

    def test_current_L_includes_38_internal_and_31_recovery(self):
        rows = self.payload["stage3"]["allocation"]
        internal = sum((q[1] - q[0]) ** 2 for q in rows.values())
        recovery = sum((self.bundle.config.group_caps[g] - q[1]) ** 2 for g, q in rows.items())
        self.assertEqual((internal, recovery), (38, 31))
        self.assertEqual(self.payload["E1_quota_candidate_metrics"]["L"], internal + recovery)

    def test_full_E1_restricted_search_matches_independent_cached_oracle(self):
        from tsn_sim.scheduler import FlowConfig, schedule
        groups = sorted(self.bundle.config.group_caps)
        options, scores = {}, {}
        for g in groups:
            cap = self.bundle.config.group_caps[g]
            total = self.payload["stage1"]["allocations"][g]
            options[g] = tuple(q for q in product(range(cap + 1), repeat=2) if sum(q) == total)
            config = FlowConfig(60, self.bundle.config.sector_capacities, {g: cap})
            flights = tuple(f for f in self.bundle.flights if f.group_id == g)
            for q in options[g]:
                plan = [{g: q[j - 2] if j in (2, 3) else cap} for j in range(12)]
                outcome = schedule(config, flights, plan)
                self.assertEqual(outcome.status, "COMPLETE")
                cost = Fraction(0)
                for f in outcome.flights:
                    if f.flight_id in self.cohort:
                        attr = self.attrs[f.flight_id]
                        hourly = attr.aircraft_per_hour + sum(n * rate for n, rate in attr.passenger_cohorts)
                        cost += hourly * Fraction(str(f.delay_min)) / 60
                load = (q[1] - q[0]) ** 2 + (cap - q[1]) ** 2
                scores[g, q] = cost, load
        feasible = []
        for selected in product(*(options[g] for g in groups)):
            if any(sum(q[j] for q in selected) != 12 for j in (0, 1)):
                continue
            c = sum(scores[g, q][0] for g, q in zip(groups, selected))
            l = sum(scores[g, q][1] for g, q in zip(groups, selected))
            feasible.append((c + l, selected, c, l))
        best, selected, cost, load = min(feasible)
        self.assertEqual(dict(zip(groups, selected)), self.payload["stage3"]["allocation"])
        self.assertEqual(float(cost), self.payload["stage3"]["cost"])
        self.assertEqual(load, self.payload["stage3"]["load"])
        self.assertEqual(float(best), self.payload["stage3"]["objective"])


if __name__ == "__main__":
    unittest.main()
