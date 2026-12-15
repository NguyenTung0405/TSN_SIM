"""All invented monetary values in these cases are explicitly TEST_ONLY."""
import unittest


class TestPaperObjectives(unittest.TestCase):
    def test_cost_eq9_to_11_minutes_to_hours_and_passenger_cohorts(self):
        from tsn_sim.objectives import FlightCost, delay_cost
        from tsn_sim.scheduler import FlightOutcome
        records = [FlightOutcome("TEST_ONLY_F", "G", 0, 15, 15, "SCHEDULED")]
        attrs = {"TEST_ONLY_F": FlightCost(60, ((2, 30), (1, 60)))}
        # TEST_ONLY: (60 + 2*30 + 1*60) * 15/60 = 45.
        self.assertEqual(delay_cost(records, attrs), 45)

    def test_cost_adapter_keeps_exact_values_before_optimizer_selection(self):
        from fractions import Fraction
        from tsn_sim.objectives import FlightCost, delay_cost
        from tsn_sim.scheduler import FlightOutcome
        record = FlightOutcome("TEST_ONLY_F", "G", 0, 1, 1, "SCHEDULED")
        attrs = {"TEST_ONLY_F": FlightCost(60 * (2 ** 53 + 1), ())}
        value = delay_cost([record], attrs)
        self.assertEqual(value, 2 ** 53 + 1)
        self.assertIsInstance(value, Fraction)

    def test_missing_invalid_or_censored_cost_never_zero(self):
        from tsn_sim.objectives import FlightCost, delay_cost, ObjectiveNotReady
        from tsn_sim.scheduler import FlightOutcome
        record = FlightOutcome("TEST_ONLY_F", "G", 0, 15, 15, "SCHEDULED")
        with self.assertRaises(ObjectiveNotReady):
            delay_cost([record], {})
        unfinished = FlightOutcome("TEST_ONLY_F", "G", 0, None, None, "UNFINISHED")
        with self.assertRaises(ObjectiveNotReady):
            delay_cost([unfinished], {"TEST_ONLY_F": FlightCost(60, ((1, 60),))})
        for bad in [float("nan"), -1, None]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                FlightCost(bad, ((1, 60),))

    def test_L_explicit_boundary_conventions(self):
        from tsn_sim.objectives import quota_load
        self.assertEqual(quota_load((2, 3), recovery_cap=5,
                                   convention="IMBALANCE_PLUS_FIRST_RECOVERY"), 5)
        self.assertEqual(quota_load((2, 3), recovery_cap=5,
                                   convention="IMBALANCE_ONLY"), 1)
        with self.assertRaises(ValueError):
            quota_load((2, 3), recovery_cap=5, convention="UNAPPROVED")

    def test_stage1_grid_is_one_aggregated_window_not_period_split(self):
        from tsn_sim.objectives import schedule_windows
        from tsn_sim.scheduler import Flight
        flights = [Flight("TEST_ONLY_A", "G", 121), Flight("TEST_ONLY_B", "G", 170)]
        result = schedule_windows(flights, ((120, 240, 3), (240, 300, 5)))
        self.assertEqual(result["TEST_ONLY_A"], 160)
        self.assertEqual(result["TEST_ONLY_B"], 200)

    def test_passenger_cohorts_are_snapshotted_not_consumed_or_mutable(self):
        from tsn_sim.objectives import FlightCost, delay_cost
        from tsn_sim.scheduler import FlightOutcome
        record = FlightOutcome("TEST_ONLY_F", "G", 0, 60, 60, "SCHEDULED")
        attr = FlightCost(0, iter(((2, 60),)))
        self.assertEqual(delay_cost([record], {"TEST_ONLY_F": attr}), 120)
        cohorts = [[2, 60]]
        attr = FlightCost(0, cohorts)
        cohorts[0][0] = -2
        self.assertEqual(delay_cost([record], {"TEST_ONLY_F": attr}), 120)
        self.assertEqual(attr.passenger_cohorts, ((2, 60),))

    def test_objective_windows_preserve_decimal_and_fraction_requests(self):
        from decimal import Decimal
        from fractions import Fraction
        from tsn_sim.objectives import schedule_windows
        from tsn_sim.scheduler import Flight
        flights = [Flight("TEST_ONLY_A", "G", Decimal("0.5")),
                   Flight("TEST_ONLY_B", "G", Fraction(3, 4))]
        self.assertEqual(schedule_windows(flights, ((0, 1, 4),)),
                         {"TEST_ONLY_A": Fraction(1, 2), "TEST_ONLY_B": Fraction(3, 4)})

    def test_adapter_rejects_noninteger_degraded_period_ids(self):
        from tsn_sim.objectives import PaperObjectiveAdapter
        from tsn_sim.scheduler import FlowConfig
        config = FlowConfig(1, (2, 2, 2), {"G": 2})
        for degraded in [(False, True), (0.0, 1.0)]:
            with self.subTest(degraded=degraded), self.assertRaises(ValueError):
                PaperObjectiveAdapter(config, (), degraded, {},
                    cost_scope="FULL_HORIZON_TEST_ONLY",
                    load_convention="IMBALANCE_PLUS_FIRST_RECOVERY")

    def test_paper_adapter_and_three_stage_against_global_toy_oracle(self):
        from itertools import product
        from tsn_sim.objectives import PaperObjectiveAdapter, FlightCost
        from tsn_sim.scheduler import Flight, FlowConfig
        from tsn_sim.emit import three_stage_emit, NamedObjective, PAPER_DISTINCT_SEPARATORS
        # TEST_ONLY physical/cost units: 1-minute toy periods, explicit rates.
        config = FlowConfig(1, (1, 1, 4, 4), {"G1": 2, "G2": 2})
        flights = (Flight("TEST_ONLY_A", "G1", 0), Flight("TEST_ONLY_B", "G2", 1))
        adapter = PaperObjectiveAdapter(
            config, flights, (0, 1),
            {"TEST_ONLY_A": FlightCost(60, ()), "TEST_ONLY_B": FlightCost(180, ())},
            cost_scope="FULL_HORIZON_TEST_ONLY",
            load_convention="IMBALANCE_PLUS_FIRST_RECOVERY",
        )
        result = three_stage_emit(config.group_caps, (1, 1),
            NamedObjective("TEST_ONLY_AGGREGATED_PAPER_COST", adapter.aggregate_cost),
            NamedObjective("TEST_ONLY_EQ9_11_COST", adapter.strategy_cost),
            NamedObjective("TEST_ONLY_EQ12_RECOVERY_L", adapter.strategy_load),
            1, 0, PAPER_DISTINCT_SEPARATORS)
        self.assertEqual(result.status, "FEASIBLE")
        self.assertEqual(result.stage1.allocations, {"G1": 0, "G2": 2})
        self.assertEqual(result.stage3.cost, 2)
        global_values = []
        for a, b in product(product(range(3), repeat=2), repeat=2):
            if all(a[j] + b[j] == 1 for j in range(2)):
                global_values.append(adapter.strategy_cost("G1", a) + adapter.strategy_cost("G2", b))
        self.assertEqual(min(global_values), 0)
        self.assertGreater(result.stage3.cost, min(global_values))


if __name__ == "__main__":
    unittest.main()
