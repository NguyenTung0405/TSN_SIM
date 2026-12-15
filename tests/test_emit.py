"""Independent toy oracles for Huang's three stages; all costs are TEST_ONLY."""

import importlib
import itertools
import math
from fractions import Fraction
import unittest

try:
    emit = importlib.import_module("tsn_sim.emit")
except ModuleNotFoundError:
    emit = None


class EmitTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(emit, "The independent optimizer is not implemented yet")

    def objective(self, callback, name="TEST_ONLY_toy"):
        return emit.NamedObjective(name, callback)

    def test_dp_matches_exhaustive_total_allocation_oracle(self):
        caps = {"C": 1, "A": 2, "B": 2}
        values = {"A": [20, 12, 9, 4, 0], "B": [30, 25, 8, 7, 3], "C": [11, 5, 1]}
        groups = sorted(caps)
        for total in range(11):
            feasible = [
                (sum(values[g][a] for g, a in zip(groups, allocation)), allocation)
                for allocation in itertools.product(*(range(2 * caps[g] + 1) for g in groups))
                if sum(allocation) == total
            ]
            result = emit.stage1_dp(caps, 2, total, self.objective(lambda g, a: values[g][a]))
            if not feasible:
                self.assertEqual(result.status, "INFEASIBLE")
                self.assertIsNone(result.total_cost)
                continue
            expected_cost, expected_allocation = min(feasible)
            self.assertEqual(result.status, "FEASIBLE")
            self.assertEqual(result.total_cost, expected_cost)
            self.assertEqual(tuple(result.allocations[g] for g in groups), expected_allocation)

    def test_dp_charges_real_zero_resource_cost(self):
        values = {"A": [100, 1], "B": [4, 2]}
        result = emit.stage1_dp({"A": 1, "B": 1}, 1, 1, self.objective(lambda g, a: values[g][a]))
        self.assertEqual(result.allocations, {"A": 1, "B": 0})
        self.assertEqual(result.total_cost, 5)
        zero = emit.stage1_dp({"A": 1, "B": 1}, 1, 0, self.objective(lambda g, a: values[g][a]))
        self.assertEqual(zero.total_cost, 104)

    def test_dp_zero_cap_does_not_create_unreachable_free_states(self):
        result = emit.stage1_dp({"A": 0, "B": 1}, 2, 3, self.objective(lambda g, a: 7))
        self.assertEqual(result.status, "INFEASIBLE")
        self.assertIsNone(result.allocations)

    def test_dp_preserves_distinct_exact_costs_above_float_integer_precision(self):
        # Rounding v_A(0) and v_A(1) before minimization would wrongly choose A=0.
        for low, high in [(2**54, 2**54 + 1),
                          (Fraction(2**54, 3), Fraction(2**54 + 1, 3))]:
            values = {"A": (high, low), "B": (0, 0)}
            result = emit.stage1_dp({"A": 1, "B": 1}, 1, 1, self.objective(lambda g, a: values[g][a]))
            self.assertEqual(result.allocations, {"A": 1, "B": 0})
            self.assertEqual(result.total_cost, float(low))

    def test_dp_does_not_require_costs_of_structurally_unusable_totals(self):
        def aggregate(group, allocation):
            if group == "A":
                return 3 if allocation == 2 else None
            return 2  # B's actual zero-resource cost is still charged.
        result = emit.stage1_dp({"A": 2, "B": 0}, 1, 2, self.objective(aggregate))
        self.assertEqual(result.status, "FEASIBLE")
        self.assertEqual(result.allocations, {"A": 2, "B": 0})
        self.assertEqual(result.total_cost, 5)

    def test_dp_ties_are_stable_in_sorted_group_order(self):
        cost = self.objective(lambda g, a: 1)
        first = emit.stage1_dp({"C": 1, "A": 1, "B": 1}, 2, 3, cost)
        second = emit.stage1_dp({"B": 1, "C": 1, "A": 1}, 2, 3, cost)
        self.assertEqual(first, second)
        self.assertEqual(first.allocations, {"A": 0, "B": 1, "C": 2})

    def test_dp_objectives_missing_unknown_failed_or_nonfinite_are_not_ready(self):
        bad = [emit.NamedObjective("", None), emit.NamedObjective("UNKNOWN", lambda g, a: 0),
               self.objective(lambda g, a: None), self.objective(lambda g, a: math.nan),
               self.objective(lambda g, a: math.inf), self.objective(lambda g, a: True),
               self.objective(lambda g, a: "3")]
        def censored(group, allocation):
            raise emit.ObjectiveNotReady("TEST_ONLY incomplete horizon")
        bad.append(self.objective(censored))
        for objective in bad:
            with self.subTest(objective=objective):
                result = emit.stage1_dp({"A": 1}, 1, 1, objective)
                self.assertEqual(result.status, "NOT_READY")
                self.assertIsNone(result.total_cost)
                self.assertIsNone(result.allocations)

    def test_dp_rejects_invalid_capacity_types_and_period_count(self):
        objective = self.objective(lambda g, a: a)
        for caps, periods, total in [({"A": True}, 2, 1), ({"A": -1}, 2, 1),
                                     ({"A": 1}, 0, 1), ({"A": 1}, 2, 1.5),
                                     ({"A": 1}, 2, -1)]:
            with self.subTest(caps=caps, periods=periods, total=total), self.assertRaises(ValueError):
                emit.stage1_dp(caps, periods, total, objective)

    def test_two_period_separator_mode_covers_every_bounded_split(self):
        for total in range(8):
            expected = tuple((a, total - a) for a in range(4) if 0 <= total - a <= 3)
            for mode in (emit.PAPER_DISTINCT_SEPARATORS, emit.ALL_BOUNDED_INTEGER):
                self.assertEqual(emit.candidate_allocations(total, (3, 3), mode), expected)

    def test_paper_three_period_mode_reproduces_figure_six_six_strategies(self):
        expected = ((0, 1, 2), (0, 2, 1), (0, 3, 0), (1, 1, 1), (1, 2, 0), (2, 1, 0))
        self.assertEqual(emit.candidate_allocations(3, (3, 3, 3), emit.PAPER_DISTINCT_SEPARATORS), expected)
        all_rows = emit.candidate_allocations(3, (3, 3, 3), emit.ALL_BOUNDED_INTEGER)
        self.assertEqual(len(all_rows), 10)
        self.assertIn((3, 0, 0), all_rows)
        self.assertNotIn((3, 0, 0), expected)

    def test_candidate_modes_match_independent_bounded_product_oracle(self):
        for caps in [(0,), (2,), (2, 1, 3), (1, 2, 0, 2)]:
            for total in range(sum(caps) + 2):
                exhaustive = tuple(row for row in itertools.product(*(range(k + 1) for k in caps)) if sum(row) == total)
                self.assertEqual(emit.candidate_allocations(total, caps, emit.ALL_BOUNDED_INTEGER), exhaustive)
                paper = tuple(row for row in exhaustive if all(q > 0 for q in row[1:-1]))
                self.assertEqual(emit.candidate_allocations(total, caps, emit.PAPER_DISTINCT_SEPARATORS), paper)

    def test_zero_total_separator_modes_are_explicit(self):
        self.assertEqual(emit.candidate_allocations(0, (2, 2), emit.PAPER_DISTINCT_SEPARATORS), ((0, 0),))
        self.assertEqual(emit.candidate_allocations(0, (2, 2, 2), emit.PAPER_DISTINCT_SEPARATORS), ())
        self.assertEqual(emit.candidate_allocations(0, (2, 2, 2), emit.ALL_BOUNDED_INTEGER), ((0, 0, 0),))

    def test_candidates_reject_unknown_mode_and_invalid_integer_inputs(self):
        for total, caps, mode in [(1, (2, 2), "UNKNOWN"), (True, (2, 2), emit.ALL_BOUNDED_INTEGER),
                                  (1, (), emit.ALL_BOUNDED_INTEGER), (1, (2, -1), emit.ALL_BOUNDED_INTEGER)]:
            with self.subTest(total=total, caps=caps, mode=mode), self.assertRaises(ValueError):
                emit.candidate_allocations(total, caps, mode)

    def test_layered_search_matches_exhaustive_combined_cost_load_and_budget(self):
        candidates = {"C": ((0, 1), (1, 0)), "B": ((0, 2), (1, 1), (2, 0)),
                      "A": ((0, 2), (1, 1), (2, 0))}
        caps = {"A": 2, "B": 2, "C": 1}
        cost_fn = lambda g, q: {"A": 2, "B": 3, "C": 5}[g] * q[1]
        load_fn = lambda g, q: (q[1] - q[0]) ** 2
        groups = sorted(candidates)
        possible = []
        for rows in itertools.product(*(candidates[g] for g in groups)):
            if tuple(sum(row[j] for row in rows) for j in range(2)) != (2, 3):
                continue
            if any(rows[0][j] + rows[1][j] > 2 for j in range(2)):
                continue
            c = sum(cost_fn(g, q) for g, q in zip(groups, rows))
            l = sum(load_fn(g, q) for g, q in zip(groups, rows))
            possible.append((2 * c + 3 * l, rows, c, l))
        expected_j, rows, expected_c, expected_l = min(possible)
        result = emit.search_candidates(candidates, (2, 3), caps, self.objective(cost_fn, "TEST_ONLY_Cost"),
                                        self.objective(load_fn, "TEST_ONLY_L"), 2, 3, ("A", "B"), 2)
        self.assertEqual(result.status, "FEASIBLE")
        self.assertEqual(tuple(result.allocation[g] for g in groups), rows)
        self.assertEqual((result.cost, result.load, result.objective), (expected_c, expected_l, expected_j))
        self.assertEqual(result.cost_name, "TEST_ONLY_Cost")
        self.assertEqual(result.load_name, "TEST_ONLY_L")

    def test_load_weight_changes_selected_feasible_strategy(self):
        candidates = {"A": ((0, 2), (1, 1)), "B": ((1, 1), (2, 0))}
        cost = self.objective(lambda g, q: 5 if q == (1, 1) else 0)
        load = self.objective(lambda g, q: (q[1] - q[0]) ** 2)
        low = emit.search_candidates(candidates, (2, 2), {"A": 2, "B": 2}, cost, load, 1, 0)
        high = emit.search_candidates(candidates, (2, 2), {"A": 2, "B": 2}, cost, load, 1, 2)
        self.assertEqual(low.allocation, {"A": (0, 2), "B": (2, 0)})
        self.assertEqual(high.allocation, {"A": (1, 1), "B": (1, 1)})

    def test_search_enforces_equality_and_group_cap(self):
        cost = self.objective(lambda g, q: 7)
        load = self.objective(lambda g, q: 2)
        for candidates, sector, cap in [({"A": ((0, 0),)}, (1, 1), 1),
                                        ({"A": ((2, 0),)}, (2, 0), 1)]:
            result = emit.search_candidates(candidates, sector, {"A": cap}, cost, load, 1, 1)
            self.assertEqual(result.status, "INFEASIBLE")
            self.assertIsNone(result.objective)
            self.assertIsNone(result.allocation)
        bound = emit.search_candidates({"A": ((1, 1),)}, (1, 1), {"A": 1}, cost, load, 1, 1)
        self.assertEqual(bound.status, "FEASIBLE")

    def test_shared_budget_cannot_be_spent_twice(self):
        candidates = {"A": ((1, 1),), "B": ((1, 1),)}
        value = self.objective(lambda g, q: 1)
        result = emit.search_candidates(candidates, (2, 2), {"A": 1, "B": 1}, value, value, 1, 1, ("A", "B"), 1)
        self.assertEqual(result.status, "INFEASIBLE")

    def test_search_ties_and_input_permutation_are_deterministic(self):
        value = self.objective(lambda g, q: 1)
        a = emit.search_candidates({"B": ((1, 0), (0, 1)), "A": ((1, 0), (0, 1), (0, 1))},
                                  (1, 1), {"B": 1, "A": 1}, value, value, 1, 1)
        b = emit.search_candidates({"A": ((0, 1), (1, 0)), "B": ((0, 1), (1, 0))},
                                  (1, 1), {"A": 1, "B": 1}, value, value, 1, 1)
        self.assertEqual(a, b)
        self.assertEqual(a.allocation, {"A": (0, 1), "B": (1, 0)})

    def test_search_preserves_distinct_exact_costs_above_float_integer_precision(self):
        candidates = {"A": ((0, 1), (1, 0)), "B": ((0, 1), (1, 0))}
        for low, high in [(2**54, 2**54 + 1),
                          (Fraction(2**54, 3), Fraction(2**54 + 1, 3))]:
            cost = self.objective(lambda g, q: (high if q == (0, 1) else low) if g == "A" else 0)
            result = emit.search_candidates(candidates, (1, 1), {"A": 1, "B": 1}, cost,
                                            self.objective(lambda g, q: 0), 1, 0)
            self.assertEqual(result.allocation, {"A": (1, 0), "B": (0, 1)})
            self.assertEqual(result.cost, float(low))

    def test_search_preserves_exact_fractional_weight_tradeoff(self):
        candidates = {"A": ((0, 1), (1, 0)), "B": ((0, 1), (1, 0))}
        cost = self.objective(lambda g, q: int(g == "A" and q == (0, 1)))
        load = self.objective(lambda g, q: int(g == "A" and q == (1, 0)))
        alpha = 1 + Fraction(1, 2**54)
        result = emit.search_candidates(candidates, (1, 1), {"A": 1, "B": 1}, cost, load, alpha, 1)
        self.assertEqual(result.allocation, {"A": (1, 0), "B": (0, 1)})
        self.assertEqual(result.objective, 1)

    def test_search_missing_objectives_and_nonfinite_weighted_result_are_not_ready(self):
        candidates = {"A": ((1, 0),)}
        good = self.objective(lambda g, q: 1)
        for cost, load, alpha, beta in [(None, good, 1, 1), (good, None, 1, 1),
                                       (self.objective(lambda g, q: math.inf), good, 1, 1),
                                       (good, good, math.nan, 1), (good, good, 1e308, 1e308)]:
            result = emit.search_candidates(candidates, (1, 0), {"A": 1}, cost, load, alpha, beta)
            self.assertEqual(result.status, "NOT_READY")
            self.assertIsNone(result.cost)
            self.assertIsNone(result.load)
            self.assertIsNone(result.objective)

    def test_search_rejects_malformed_candidates_and_shared_group_configuration(self):
        value = self.objective(lambda g, q: 1)
        cases = [({"A": ((1,),)}, {"A": 1}, (), None),
                 ({"A": ((True, 0),)}, {"A": 1}, (), None),
                 ({"A": ((1, 0),)}, {"B": 1}, (), None),
                 ({"A": ((1, 0),)}, {"A": 1}, ("Z",), 1),
                 ({"A": ((1, 0),)}, {"A": 1}, ("A",), None)]
        for candidates, caps, groups, budget in cases:
            with self.subTest(candidates=candidates, groups=groups), self.assertRaises(ValueError):
                emit.search_candidates(candidates, (1, 0), caps, value, value, 1, 1, groups, budget)

    def test_three_stage_pipeline_matches_independent_toy_oracle(self):
        caps = {"A": 2, "B": 2}
        table = {"A": (20, 8, 2, 1, 0), "B": (20, 10, 3, 2, 0)}
        aggregate = self.objective(lambda g, a: table[g][a], "TEST_ONLY_aggregate_slots")
        cost_fn = lambda g, q: (2 if g == "A" else 1) * q[1]
        load_fn = lambda g, q: (q[1] - q[0]) ** 2
        result = emit.three_stage_emit(caps, (2, 2), aggregate, self.objective(cost_fn),
                                      self.objective(load_fn), 1, 3, emit.PAPER_DISTINCT_SEPARATORS)
        best_totals = min((table["A"][a] + table["B"][4-a], (a, 4-a)) for a in range(5))[1]
        feasible = []
        for a in itertools.product(range(3), repeat=2):
            for b in itertools.product(range(3), repeat=2):
                if (sum(a), sum(b)) == best_totals and (a[0]+b[0], a[1]+b[1]) == (2, 2):
                    c = cost_fn("A", a) + cost_fn("B", b)
                    l = load_fn("A", a) + load_fn("B", b)
                    feasible.append((c + 3*l, (a, b)))
        expected_j, expected_rows = min(feasible)
        self.assertEqual(result.status, "FEASIBLE")
        self.assertEqual(tuple(result.stage1.allocations.values()), best_totals)
        self.assertEqual(tuple(result.stage3.allocation.values()), expected_rows)
        self.assertEqual(result.stage3.objective, expected_j)
        self.assertEqual(result.research_status, "ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT")
        self.assertEqual(result.candidate_mode, emit.PAPER_DISTINCT_SEPARATORS)

    def test_fixed_stage_one_totals_can_be_infeasible_without_silent_retry(self):
        aggregate = self.objective(lambda g, a: (a - (2 if g == "A" else 0)) ** 2)
        value = self.objective(lambda g, q: 1)
        result = emit.three_stage_emit({"A": 1, "B": 2}, (2, 0), aggregate, value, value, 1, 1,
                                      emit.ALL_BOUNDED_INTEGER)
        self.assertEqual(result.stage1.allocations, {"A": 2, "B": 0})
        self.assertEqual(result.status, "INFEASIBLE")
        self.assertIsNone(result.stage3.allocation)
        # A feasible strategy exists for different totals, but the pipeline must not retry it.
        alternative = emit.search_candidates({"A": ((0, 0),), "B": ((2, 0),)}, (2, 0),
                                            {"A": 1, "B": 2}, value, value, 1, 1)
        self.assertEqual(alternative.status, "FEASIBLE")

    def test_stage_one_restriction_need_not_attain_full_problem_optimum(self):
        aggregate = self.objective(lambda g, a: 0 if a == 2 else 100)
        cost = self.objective(lambda g, q: 10 if sum(q) == 2 else 0)
        load = self.objective(lambda g, q: (q[0] - q[1]) ** 2)
        result = emit.three_stage_emit({"A": 2, "B": 2}, (2, 2), aggregate, cost, load, 1, 0,
                                      emit.ALL_BOUNDED_INTEGER)
        self.assertEqual(result.stage3.cost, 20)
        full = emit.search_candidates({"A": ((0, 0),), "B": ((2, 2),)}, (2, 2),
                                     {"A": 2, "B": 2}, cost, load, 1, 0)
        self.assertEqual(full.cost, 0)

    def test_pipeline_withholds_objective_diagnostics_if_later_objective_is_unknown(self):
        value = self.objective(lambda g, q: 2)
        result = emit.three_stage_emit({"A": 1}, (1, 0), value, value, self.objective(lambda g, q: None),
                                      1, 1, emit.ALL_BOUNDED_INTEGER)
        self.assertEqual(result.status, "NOT_READY")
        self.assertIsNone(result.stage1.total_cost)
        self.assertIsNone(result.stage3.cost)
        self.assertIsNone(result.stage3.load)
        self.assertIsNone(result.stage3.objective)


if __name__ == "__main__":
    unittest.main()
