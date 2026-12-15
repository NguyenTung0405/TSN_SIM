"""Read-only E1 V2/E2 beta audit and independent aggregate-proxy checks."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
import importlib
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from tsn_sim.e2_data import load_e2
from tsn_sim.io import load_inputs
from tsn_sim.research_trial import load_costs, load_frozen_cohort


ROOT = Path(__file__).resolve().parents[1]
BETAS = (0, 1, 100, 1000)


def _independent_cost(bundle, costs, cohort, group, *, total=None, strategy=None):
    """Direct exact FSFS slot walk, independent of the objective adapter."""
    cap = bundle.config.group_caps[group]
    tau = Fraction(str(bundle.config.period_length_min))
    windows = [(j * tau, (j + 1) * tau, cap) for j in range(2)]
    if total is not None:
        windows.append((2 * tau, 4 * tau, total))
    else:
        windows.extend((j * tau, (j + 1) * tau, strategy[j - 2]) for j in (2, 3))
    windows.extend((j * tau, (j + 1) * tau, cap)
                   for j in range(4, len(bundle.config.sector_capacities)))
    flights = sorted((f for f in bundle.flights if f.group_id == group),
                     key=lambda f: (f.requested_min, f.flight_id))
    pending = iter(flights)
    flight = next(pending, None)
    cost = Fraction(0)
    for start, end, quota in windows:
        for index in range(quota):
            slot = start + (end - start) * index / quota
            if flight is None or Fraction(str(flight.requested_min)) > slot:
                continue
            if flight.flight_id in cohort:
                attributes = costs[flight.flight_id]
                hourly = Fraction(str(attributes.aircraft_per_hour))
                hourly += sum(count * Fraction(str(rate))
                              for count, rate in attributes.passenger_cohorts)
                cost += hourly * (slot - Fraction(str(flight.requested_min))) / 60
            flight = next(pending, None)
    if flight is not None:
        raise AssertionError("independent fixture unexpectedly censored")
    return cost


class TestAuditBeta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = load_inputs(ROOT)
        contract = json.loads((ROOT / "config/research_contract_v2_BALANCED_REVIEW.json")
                              .read_text(encoding="utf-8"))
        costs, _ = load_costs(bundle, ROOT, contract)
        cohort = load_frozen_cohort(bundle, ROOT, contract)
        e2 = load_e2(ROOT)
        cls.inputs = {"E1": (bundle, costs, cohort),
                      "E2": (e2.bundle, e2.attributes, e2.cohort)}
        cls.saved = {
            "E1": json.loads((ROOT / "results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json")
                             .read_text(encoding="utf-8"))["Huang_algorithm_details"],
            "E2": json.loads((ROOT / "results/e2_exploratory/E2_RESULTS_EXPLORATORY.json")
                             .read_text(encoding="utf-8"))["optimizer"],
        }
        cls.cached_results = {}

    def _api(self):
        self.assertIsNotNone(importlib.util.find_spec("tsn_sim.audit_beta"),
                             "missing additive E1/E2 beta audit API")
        return importlib.import_module("tsn_sim.audit_beta")

    def _results(self, name):
        api = self._api()
        if name not in self.cached_results:
            self.cached_results[name] = api.optimize_weights(*self.inputs[name])
        return self.cached_results[name]

    def test_beta_one_matches_saved_current_v2_and_e2_reports(self):
        for name in self.inputs:
            with self.subTest(scenario=name):
                result = self._results(name)[1]
                saved = self.saved[name]
                self.assertEqual(result.stage1.allocations, saved["stage1"]["allocations"])
                self.assertEqual(result.stage1.total_cost, saved["stage1"]["total_cost"])
                self.assertEqual(result.stage3.allocation,
                                 {g: tuple(q) for g, q in saved["stage3"]["allocation"].items()})
                for field in ("cost", "load", "objective"):
                    self.assertEqual(getattr(result.stage3, field), saved["stage3"][field])

    def test_stage_one_totals_are_preserved_across_beta_and_q_bounds_hold(self):
        from tsn_sim.emit import PAPER_DISTINCT_SEPARATORS
        expected = {"E1": {"G1": 6, "G2": 5, "G3": 6, "G4": 4, "G5": 3},
                    "E2": {"G1": 8, "G2": 8, "G3": 8, "G4": 0, "G5": 0}}
        for name, (bundle, _, _) in self.inputs.items():
            results = self._results(name)
            self.assertEqual(tuple(results), BETAS)
            for beta, result in results.items():
                with self.subTest(scenario=name, beta=beta):
                    self.assertEqual(result.status, "FEASIBLE")
                    self.assertEqual(result.stage1.allocations, expected[name])
                    self.assertEqual(result.candidate_mode, PAPER_DISTINCT_SEPARATORS)
                    self.assertEqual((result.stage3.alpha, result.stage3.beta), (1, beta))
                    for group, q in result.stage3.allocation.items():
                        self.assertEqual(sum(q), expected[name][group])
                        self.assertTrue(all(0 <= x <= bundle.config.group_caps[group] for x in q))
                    for period in (0, 1):
                        self.assertEqual(sum(q[period] for q in result.stage3.allocation.values()), 12)
                        self.assertLessEqual(sum(result.stage3.allocation[g][period]
                                                 for g in bundle.config.shared_groups),
                                             bundle.config.shared_budget)

    def test_e2_zero_groups_remain_zero_for_every_beta(self):
        for beta, result in self._results("E2").items():
            with self.subTest(beta=beta):
                self.assertEqual(result.stage3.allocation["G4"], (0, 0))
                self.assertEqual(result.stage3.allocation["G5"], (0, 0))

    def test_objective_is_exact_cost_plus_beta_load(self):
        for name, (bundle, costs, cohort) in self.inputs.items():
            for beta, result in self._results(name).items():
                with self.subTest(scenario=name, beta=beta):
                    allocation = result.stage3.allocation
                    exact_cost = sum((_independent_cost(bundle, costs, cohort, g, strategy=q)
                                      for g, q in allocation.items()), Fraction(0))
                    load = sum((q[1] - q[0]) ** 2 + (bundle.config.group_caps[g] - q[1]) ** 2
                               for g, q in allocation.items())
                    self.assertEqual(result.stage3.cost, float(exact_cost))
                    self.assertEqual(result.stage3.load, load)
                    self.assertEqual(result.stage3.objective, float(exact_cost + beta * load))

    def test_aggregate_tables_use_real_recovery_cost_and_exact_marginals(self):
        api = self._api()
        for name, (bundle, costs, cohort) in self.inputs.items():
            reference = self._results(name)[1]
            rows, _ = api.stage1_diagnostics(bundle, costs, cohort, reference)
            self.assertEqual(len(rows), sum(2 * cap + 1 for cap in bundle.config.group_caps.values()))
            self.assertEqual([(r["group_id"], r["aggregate_quota"]) for r in rows],
                             [(g, a) for g in sorted(bundle.config.group_caps)
                              for a in range(2 * bundle.config.group_caps[g] + 1)])
            for group in bundle.config.group_caps:
                previous = None
                group_rows = [r for r in rows if r["group_id"] == group]
                self.assertEqual(sum(r["selected"] for r in group_rows), 1)
                for row in group_rows:
                    exact = _independent_cost(bundle, costs, cohort, group,
                                              total=row["aggregate_quota"])
                    self.assertEqual(row["cost_exact"], str(exact))
                    self.assertEqual(row["Cost_ctl_proxy"], float(exact))
                    self.assertEqual(row["selected"],
                                     row["aggregate_quota"] == reference.stage1.allocations[group])
                    expected = None if previous is None else float(previous - exact)
                    self.assertEqual(row["marginal_saving_from_previous"], expected)
                    previous = exact
                self.assertGreater(Fraction(group_rows[0]["cost_exact"]), 0)

    def test_exchange_rows_are_independent_one_unit_aggregate_differences(self):
        api = self._api()
        for name, (bundle, costs, cohort) in self.inputs.items():
            reference = self._results(name)[1]
            _, rows = api.stage1_diagnostics(bundle, costs, cohort, reference)
            selected = reference.stage1.allocations
            expected_pairs = {(donor, receiver) for donor in selected for receiver in selected
                              if donor != receiver and selected[donor] > 0
                              and selected[receiver] < 2 * bundle.config.group_caps[receiver]}
            self.assertEqual({(r["donor_group"], r["receiver_group"]) for r in rows}, expected_pairs)
            self.assertEqual(len(rows), len(expected_pairs))
            for row in rows:
                donor, receiver = row["donor_group"], row["receiver_group"]
                a, b = selected[donor], selected[receiver]
                self.assertEqual((row["selected_donor_total"], row["selected_receiver_total"]), (a, b))
                cost = lambda g, total: _independent_cost(bundle, costs, cohort, g, total=total)
                delta = cost(donor, a - 1) + cost(receiver, b + 1) - cost(donor, a) - cost(receiver, b)
                self.assertEqual(row["delta_proxy_cost_exact"], str(delta))
                self.assertEqual(row["delta_proxy_cost"], float(delta))
                self.assertGreaterEqual(delta, 0)

    def test_beta_choices_reject_empty_duplicate_boolean_and_nonintegers(self):
        api = self._api()
        for choices in ((), [], (1, 1), (True,), (False,), (-1,), (1.0,), ("1",), None, 1):
            with self.subTest(betas=choices):
                with self.assertRaisesRegex(ValueError, "beta"):
                    api.optimize_weights(*self.inputs["E1"], betas=choices)
        result = api.optimize_weights(*self.inputs["E1"], betas=(1000, 0))
        self.assertEqual(tuple(result), (1000, 0))

    def test_only_reduced_periods_two_three_are_supported(self):
        api = self._api()
        bundle, costs, cohort = self.inputs["E1"]
        changed = replace(bundle, scenario={**bundle.scenario, "reduced_periods_zero_based": [1, 2]})
        with self.assertRaisesRegex(ValueError, "2.*3"):
            api.optimize_weights(changed, costs, cohort)
        with self.assertRaisesRegex(ValueError, "2.*3"):
            api.stage1_diagnostics(changed, costs, cohort, self._results("E1")[1])

    def test_failed_or_incomplete_optimizer_result_is_withheld(self):
        api = self._api()
        valid = self._results("E1")[1]
        variants = [replace(valid, status="NOT_READY", reason="TEST_ONLY_NOT_READY"),
                    replace(valid, stage3=None),
                    replace(valid, stage3=replace(valid.stage3, cost=None)),
                    replace(valid, stage3=replace(valid.stage3, load=None)),
                    replace(valid, stage3=replace(valid.stage3, objective=None)),
                    replace(valid, stage3=replace(valid.stage3, allocation=None))]
        for bad in variants:
            with self.subTest(result=bad):
                with patch.object(api, "three_stage_emit", return_value=bad):
                    with self.assertRaisesRegex(ValueError, "beta|FEASIBLE|complete"):
                        api.optimize_weights(*self.inputs["E1"], betas=(1,))

    def test_inputs_and_frozen_files_are_unchanged(self):
        api = self._api()
        paths = [ROOT / "config/research_contract_v2_BALANCED_REVIEW.json",
                 ROOT / "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
                 ROOT / "data/control_cohort_TSNR3_FIXED113_REVIEW.csv"]
        from tsn_sim.e2_data import FROZEN_PATHS
        from tsn_sim.io import LOCKED_INPUTS
        paths.extend(ROOT / p for p in (*LOCKED_INPUTS, *FROZEN_PATHS))
        before = {p: p.read_bytes() for p in paths}
        for name, args in self.inputs.items():
            bundle, costs, cohort = args
            snapshot = lambda: (deepcopy(bundle.scenario), dict(bundle.hashes), dict(costs),
                                tuple(bundle.flights), dict(bundle.config.group_caps), frozenset(cohort))
            saved = snapshot()
            result = api.optimize_weights(*args, betas=(1,))[1]
            api.stage1_diagnostics(*args, result)
            self.assertEqual(snapshot(), saved, name)
        self.assertEqual(before, {p: p.read_bytes() for p in paths})


if __name__ == "__main__":
    unittest.main()
