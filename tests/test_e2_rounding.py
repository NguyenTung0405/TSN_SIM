"""TEST_ONLY hand calculations for the exploratory E2 quota rules."""
from fractions import Fraction
from itertools import product
from pathlib import Path
from types import SimpleNamespace
import unittest

from tsn_sim import e2_rounding as rounding
from tsn_sim.baselines import make_baseline_plan
from tsn_sim.io import load_inputs
from tsn_sim.scheduler import Flight, FlowConfig


ROOT = Path(__file__).resolve().parents[1]
RATE = "RATE_HUANG_INTEGERIZED"
NEED_STAR = "NEED_SECTOR_SHARE_TSN_STAR"
NEED_LITERAL = "NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC"
CAPS = {"G1": 5, "G2": 5, "G3": 5, "G4": 4, "G5": 4}
TEST_ONLY_E2_DEMAND = {"G1": 5, "G2": 5, "G3": 5, "G4": 2, "G5": 1}
LEX = "HAMILTON_LEX"
REVERSE = "HAMILTON_REVERSE_TIES"
FLOOR = "FLOOR_DIAGNOSTIC"
HALF_UP = "HALF_UP_DIAGNOSTIC"


def make_test_only_bundle(demand=TEST_ONLY_E2_DEMAND, caps=CAPS, capacity=12,
                     normal_periods=True, shared_budget=None):
    """Synthetic small fixture; not an E2 generated input or research result."""
    normal = sum(caps.values())
    j = 1 if normal_periods else 0
    shared = ("G4", "G5") if set(CAPS) == set(caps) else ()
    if shared_budget is not None:
        shared = tuple(sorted(caps))
    elif shared:
        shared_budget = 8
    config = FlowConfig(60, (normal, capacity, normal) if normal_periods else (capacity,),
                        caps, shared, shared_budget)
    flights = tuple(Flight(f"TEST_ONLY_{g}_{rank}", g, 60 * j + rank + 1)
                    for g in sorted(demand) for rank in range(demand[g]))
    return SimpleNamespace(
        config=config, flights=flights,
        scenario={"normal_sector_capacity_per_period": normal,
                  "reduced_periods_zero_based": [j]},
    )


class TestExactRawTargets(unittest.TestCase):
    def test_rate_uses_lambda_times_nominal_cap(self):
        self.assertEqual(
            rounding.raw_targets(12, 23, CAPS, TEST_ONLY_E2_DEMAND, RATE),
            {"G1": Fraction(60, 23), "G2": Fraction(60, 23),
             "G3": Fraction(60, 23), "G4": Fraction(48, 23),
             "G5": Fraction(48, 23)},
        )

    def test_need_sector_share_and_literal_have_distinct_denominators(self):
        self.assertEqual(
            rounding.raw_targets(12, 23, CAPS, TEST_ONLY_E2_DEMAND, NEED_STAR),
            {"G1": Fraction(10, 3), "G2": Fraction(10, 3),
             "G3": Fraction(10, 3), "G4": Fraction(4, 3),
             "G5": Fraction(2, 3)},
        )
        self.assertEqual(
            rounding.raw_targets(12, 23, CAPS, TEST_ONLY_E2_DEMAND, NEED_LITERAL),
            {"G1": Fraction(25, 18), "G2": Fraction(25, 18),
             "G3": Fraction(25, 18), "G4": Fraction(4, 9),
             "G5": Fraction(2, 9)},
        )

    def test_large_integer_weights_stay_exact(self):
        demand = {"A": 10**40 + 1, "B": 10**40}
        result = rounding.raw_targets(1, 2, {"A": 1, "B": 1}, demand, NEED_STAR)
        self.assertEqual(result["A"], Fraction(10**40 + 1, 2 * 10**40 + 1))
        self.assertTrue(all(type(value) is Fraction for value in result.values()))

    def test_zero_demand_is_zero_for_both_need_formulas(self):
        for method in (NEED_STAR, NEED_LITERAL):
            self.assertEqual(
                rounding.raw_targets(12, 23, CAPS, dict.fromkeys(CAPS, 0), method),
                dict.fromkeys(CAPS, Fraction(0)),
            )

    def test_bad_scalar_and_mapping_inputs_are_rejected(self):
        for capacity in (True, -1, 1.5, "12"):
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                rounding.raw_targets(capacity, 23, CAPS, TEST_ONLY_E2_DEMAND, RATE)
        for normal in (True, 0, -1, 22, 23.0):
            with self.subTest(normal=normal), self.assertRaises(ValueError):
                rounding.raw_targets(12, normal, CAPS, TEST_ONLY_E2_DEMAND, RATE)
        for caps, demand in (({}, {}), ({"A": 1}, {"B": 1}),
                             ({"A": True}, {"A": 1}),
                             ({"A": 1}, {"A": -1}),
                             ({"A": 1}, {"A": 1.0}),
                             ({"": 1}, {"": 1}),
                             ({1: 1}, {1: 1}), (None, {})):
            with self.subTest(caps=caps, demand=demand), self.assertRaises(ValueError):
                rounding.raw_targets(0, 1, caps, demand, NEED_STAR)

    def test_rate_rejects_capacity_expansion(self):
        with self.assertRaises(ValueError):
            rounding.raw_targets(24, 23, CAPS, TEST_ONLY_E2_DEMAND, RATE)

    def test_unknown_method_is_rejected(self):
        with self.assertRaises(ValueError):
            rounding.raw_targets(12, 23, CAPS, TEST_ONLY_E2_DEMAND, "UNKNOWN")


class TestRoundingPlans(unittest.TestCase):
    def test_e2_primary_rate_and_need_have_hand_calculated_quotas(self):
        bundle = make_test_only_bundle()
        for method, expected in (
            (RATE, {"G1": 3, "G2": 3, "G3": 2, "G4": 2, "G5": 2}),
            (NEED_STAR, {"G1": 4, "G2": 3, "G3": 3, "G4": 1, "G5": 1}),
        ):
            with self.subTest(method=method):
                result = rounding.rounding_plan(bundle, method, LEX)
                self.assertEqual(result.status, "VALID")
                self.assertEqual(result.plan[1], expected)
                self.assertEqual(result.plan, make_baseline_plan(bundle, method))
                self.assertTrue(result.capacity_filling)
                self.assertEqual(result.comparison_role, "PRIMARY_COMPARATOR")
                self.assertEqual(result.research_status, "EXPLORATORY_NOT_FINAL")
                self.assertIsNone(result.reason)

    def test_reverse_ties_change_only_the_tied_group_priority(self):
        bundle = make_test_only_bundle()
        for method, expected in (
            (RATE, {"G1": 2, "G2": 3, "G3": 3, "G4": 2, "G5": 2}),
            (NEED_STAR, {"G1": 3, "G2": 3, "G3": 3, "G4": 2, "G5": 1}),
        ):
            with self.subTest(method=method):
                result = rounding.rounding_plan(bundle, method, REVERSE)
                self.assertEqual(result.status, "VALID")
                self.assertEqual(result.plan[1], expected)
                self.assertTrue(result.capacity_filling)
                self.assertEqual(result.comparison_role, "ROUNDING_SENSITIVITY_COMPARATOR")

    def test_rate_half_up_is_invalid_without_capacity_repair(self):
        result = rounding.rounding_plan(make_test_only_bundle(), RATE, HALF_UP)
        self.assertEqual(result.status, "INVALID")
        self.assertIsNone(result.plan)
        self.assertEqual(result.attempted_plan[1],
                         {"G1": 3, "G2": 3, "G3": 3, "G4": 2, "G5": 2})
        self.assertEqual(sum(result.attempted_plan[1].values()), 13)
        self.assertIn("sector capacity", result.reason)
        self.assertFalse(result.capacity_filling)

    def test_need_half_up_leaves_one_unused_slot(self):
        result = rounding.rounding_plan(make_test_only_bundle(), NEED_STAR, HALF_UP)
        self.assertEqual(result.status, "VALID")
        self.assertEqual(result.plan[1], {"G1": 3, "G2": 3, "G3": 3, "G4": 1, "G5": 1})
        self.assertFalse(result.capacity_filling)
        self.assertEqual(result.comparison_role, "ROUNDING_DIAGNOSTIC")

    def test_independent_floor_keeps_underuse_instead_of_filling(self):
        for method, expected in (
            (RATE, {"G1": 2, "G2": 2, "G3": 2, "G4": 2, "G5": 2}),
            (NEED_STAR, {"G1": 3, "G2": 3, "G3": 3, "G4": 1, "G5": 0}),
        ):
            with self.subTest(method=method):
                result = rounding.rounding_plan(make_test_only_bundle(), method, FLOOR)
                self.assertEqual(result.status, "VALID")
                self.assertEqual(result.plan[1], expected)
                self.assertEqual(sum(result.plan[1].values()), 10)
                self.assertFalse(result.capacity_filling)

    def test_literal_is_only_an_independent_rounding_diagnostic(self):
        bundle = make_test_only_bundle()
        for mode in (HALF_UP, FLOOR):
            with self.subTest(mode=mode):
                result = rounding.rounding_plan(bundle, NEED_LITERAL, mode)
                self.assertEqual(result.status, "VALID")
                self.assertEqual(result.plan[1], {"G1": 1, "G2": 1, "G3": 1, "G4": 0, "G5": 0})
                self.assertEqual(sum(result.plan[1].values()), 3)
                self.assertEqual(result.comparison_role, "PAPER_LITERAL_DIAGNOSTIC")
                self.assertFalse(result.capacity_filling)
        for mode in (LEX, REVERSE):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                rounding.rounding_plan(bundle, NEED_LITERAL, mode)

    def test_half_integer_rounding_is_half_up_not_bankers_rounding(self):
        bundle = make_test_only_bundle({"A": 1, "B": 1}, {"A": 1, "B": 1}, 1, False)
        result = rounding.rounding_plan(bundle, NEED_LITERAL, HALF_UP)
        self.assertEqual(result.status, "INVALID")
        self.assertEqual(result.attempted_plan, ({"A": 1, "B": 1},))
        self.assertEqual(rounding.rounding_plan(bundle, NEED_LITERAL, FLOOR).plan,
                         ({"A": 0, "B": 0},))

    def test_all_normal_periods_use_full_caps_in_every_allowed_mode(self):
        for method in (RATE, NEED_STAR, NEED_LITERAL):
            for mode in ((FLOOR, HALF_UP) if method == NEED_LITERAL else (LEX, REVERSE, FLOOR, HALF_UP)):
                with self.subTest(method=method, mode=mode):
                    result = rounding.rounding_plan(make_test_only_bundle(), method, mode)
                    rows = result.plan if result.plan is not None else result.attempted_plan
                    self.assertEqual(rows[0], CAPS)
                    self.assertEqual(rows[2], CAPS)
                    self.assertEqual(result.raw_by_period[0], {g: Fraction(k) for g, k in CAPS.items()})

    def test_zero_new_demand_does_not_receive_need_quota(self):
        bundle = make_test_only_bundle(dict.fromkeys(CAPS, 0))
        for method in (NEED_STAR, NEED_LITERAL):
            for mode in ((FLOOR, HALF_UP) if method == NEED_LITERAL else (LEX, REVERSE, FLOOR, HALF_UP)):
                with self.subTest(method=method, mode=mode):
                    result = rounding.rounding_plan(bundle, method, mode)
                    self.assertEqual(result.status, "VALID")
                    self.assertEqual(result.plan[1], dict.fromkeys(CAPS, 0))
                    self.assertFalse(result.capacity_filling)

    def test_raw_period_targets_count_only_current_period_requests(self):
        bundle = make_test_only_bundle({"A": 1, "B": 1}, {"A": 2, "B": 2}, 2)
        bundle.flights = (Flight("TEST_ONLY_BEFORE", "A", 59),
                          Flight("TEST_ONLY_AT_START", "B", 60),
                          Flight("TEST_ONLY_AT_END", "A", 120))
        result = rounding.rounding_plan(bundle, NEED_STAR, LEX)
        self.assertEqual(result.raw_by_period[1], {"A": Fraction(0), "B": Fraction(2)})
        self.assertEqual(result.plan[1], {"A": 0, "B": 2})

    def test_binding_cap_reverse_is_explicitly_unsupported_but_primary_unchanged(self):
        bundle = make_test_only_bundle({"A": 1, "B": 10}, {"A": 5, "B": 1}, 4, False)
        primary = rounding.rounding_plan(bundle, NEED_STAR, LEX)
        self.assertEqual(primary.plan, ({"A": 3, "B": 1},))
        reverse = rounding.rounding_plan(bundle, NEED_STAR, REVERSE)
        self.assertEqual(reverse.status, "INVALID")
        self.assertIsNone(reverse.plan)
        self.assertIsNone(reverse.attempted_plan)
        self.assertIn("unsupported", reverse.reason)
        self.assertIn("group cap", reverse.reason)

    def test_diagnostics_reject_group_cap_overflow_without_clipping(self):
        bundle = make_test_only_bundle({"A": 10, "B": 1}, {"A": 1, "B": 5}, 4, False)
        for mode, expected in ((FLOOR, {"A": 3, "B": 0}), (HALF_UP, {"A": 4, "B": 0})):
            with self.subTest(mode=mode):
                result = rounding.rounding_plan(bundle, NEED_STAR, mode)
                self.assertEqual(result.status, "INVALID")
                self.assertIsNone(result.plan)
                self.assertEqual(result.attempted_plan, (expected,))
                self.assertIn("group cap", result.reason)

    def test_shared_budget_validation_is_not_replaced_by_sector_validation(self):
        bundle = make_test_only_bundle({"A": 1, "B": 1}, {"A": 3, "B": 3}, 4, False, 3)
        for mode in (LEX, REVERSE, FLOOR, HALF_UP):
            with self.subTest(mode=mode):
                result = rounding.rounding_plan(bundle, NEED_STAR, mode)
                self.assertEqual(result.status, "INVALID")
                self.assertIsNone(result.plan)
                self.assertEqual(result.attempted_plan, ({"A": 2, "B": 2},))
                self.assertIn("shared group budget", result.reason)

    def test_e1_primary_compatibility_and_all_valid_e2_caps(self):
        e1 = load_inputs(ROOT)
        for method, mode in ((RATE, LEX), (NEED_STAR, LEX), (NEED_LITERAL, HALF_UP)):
            with self.subTest(method=method):
                self.assertEqual(rounding.rounding_plan(e1, method, mode).plan,
                                 make_baseline_plan(e1, method))
        for method in (RATE, NEED_STAR, NEED_LITERAL):
            for mode in ((FLOOR, HALF_UP) if method == NEED_LITERAL else (LEX, REVERSE, FLOOR, HALF_UP)):
                result = rounding.rounding_plan(make_test_only_bundle(), method, mode)
                if result.plan is None:
                    continue
                for row in result.plan:
                    self.assertTrue(all(0 <= row[g] <= CAPS[g] for g in CAPS))
                    self.assertLessEqual(row["G4"] + row["G5"], 8)

    def test_unknown_mode_or_method_fails_before_comparison(self):
        for method, mode in ((RATE, "UNKNOWN"), ("UNKNOWN", LEX), (RATE, None)):
            with self.subTest(method=method, mode=mode), self.assertRaises(ValueError):
                rounding.rounding_plan(make_test_only_bundle(), method, mode)

    def test_hamilton_toys_match_independent_exhaustive_apportionments(self):
        # Enumerate legal floor/ceiling allocations and maximize awarded
        # remainder mass, then prefer the requested lexicographic quota row.
        # This oracle does not call the production target or rounding helpers.
        groups = ("A", "B", "C")
        caps = dict.fromkeys(groups, 3)
        cases = 0
        for weights in product(range(3), repeat=3):
            total = sum(weights)
            if not total:
                continue
            for capacity in range(1, 5):
                raw = tuple(Fraction(capacity * w, total) for w in weights)
                if any(value > 3 for value in raw):
                    continue
                floors = tuple(value.numerator // value.denominator for value in raw)
                candidates = []
                for row in product(*(range(n, n + (value != n) + 1) for n, value in zip(floors, raw))):
                    if sum(row) == capacity:
                        mass = sum((value - n) * (q - n) for value, n, q in zip(raw, floors, row))
                        candidates.append((mass, row))
                bundle = make_test_only_bundle(dict(zip(groups, weights)), caps, capacity, False)
                for mode, priority in ((LEX, (0, 1, 2)), (REVERSE, (2, 1, 0))):
                    expected = max(candidates, key=lambda item: (item[0], tuple(item[1][i] for i in priority)))[1]
                    result = rounding.rounding_plan(bundle, NEED_STAR, mode)
                    self.assertEqual(result.status, "VALID", (weights, capacity, mode))
                    self.assertEqual(tuple(result.plan[0][g] for g in groups), expected,
                                     (weights, capacity, mode))
                cases += 1
        self.assertGreater(cases, 80)


if __name__ == "__main__":
    unittest.main()
