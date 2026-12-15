"""Independent slot explanations; small fixtures are explicitly TEST_ONLY."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
import importlib
from pathlib import Path
from types import SimpleNamespace
import unittest

from tsn_sim.baselines import make_baseline_plan
from tsn_sim.e2_data import load_e2
from tsn_sim.scheduler import Flight, FlowConfig, schedule


ROOT = Path(__file__).resolve().parents[1]
LABEL = "EXPLORATORY_NOT_FINAL"


def test_only_bundle(flights=(), *, tau=60, capacities=(3,), caps=None):
    """TEST_ONLY synthetic evidence, never an E1/E2 input replacement."""
    return SimpleNamespace(
        config=FlowConfig(tau, capacities, caps or {"G1": 3}),
        flights=tuple(flights),
        scenario={"scenario_id": "TEST_ONLY_INDEPENDENT_SLOT_TRACE"},
    )


class TestScientificSlots(unittest.TestCase):
    def trace(self, bundle, plan, expected_outcome=None):
        try:
            helper = importlib.import_module("tsn_sim.scientific_slots")
        except ModuleNotFoundError as exc:
            if exc.name != "tsn_sim.scientific_slots":
                raise
            self.fail("Independent trace_slots helper is not implemented")
        return helper.trace_slots(bundle, plan, expected_outcome)

    def test_exact_grid_never_admits_a_request_just_after_a_fractional_slot(self):
        bundle = test_only_bundle(
            (Flight("later", "G1", Fraction(60, 7) + Fraction(1, 10**18)),),
            capacities=(7,), caps={"G1": 7})
        result = self.trace(bundle, ({"G1": 7},))
        self.assertEqual(result["research_status"], LABEL)
        self.assertEqual([r["slot_min_exact"] for r in result["slots"]],
                         ["0", "60/7", "120/7", "180/7", "240/7", "300/7", "360/7"])
        self.assertEqual(result["assignments"], {"later": float(Fraction(120, 7))})
        self.assertEqual(result["slots"][1]["ready_before"], 0)
        self.assertEqual(result["slots"][1]["idle_reason"], "NEXT_REQUEST_AFTER_SLOT")
        self.assertEqual(result["slots"][2]["assigned_flight_id"], "later")

    def test_ready_before_counts_all_waiting_flights_and_each_group_has_its_own_slots(self):
        bundle = test_only_bundle(
            (Flight("z", "G1", 0), Flight("a", "G1", 0),
             Flight("m", "G1", 0), Flight("b", "G2", 0)),
            capacities=(4,), caps={"G1": 3, "G2": 1})
        result = self.trace(bundle, ({"G1": 3, "G2": 1},))
        g1 = [r for r in result["slots"] if r["group_id"] == "G1"]
        self.assertEqual([r["ready_before"] for r in g1], [3, 2, 1])
        self.assertEqual([r["assigned_flight_id"] for r in g1], ["a", "m", "z"])
        self.assertEqual(result["assignments"], {"a": 0.0, "b": 0.0, "m": 20.0, "z": 40.0})
        self.assertEqual(result, self.trace(replace_bundle(bundle, reversed(bundle.flights)),
                                            ({"G1": 3, "G2": 1},)))

    def test_zero_quota_supplies_no_slots_and_does_not_bank_them(self):
        bundle = test_only_bundle(
            (Flight("a", "G1", 0), Flight("b", "G1", 59), Flight("c", "G1", 60)),
            capacities=(3, 3))
        result = self.trace(bundle, ({"G1": 0}, {"G1": 2}))
        self.assertEqual([(r["period_id"], r["slot_min"]) for r in result["slots"]],
                         [(1, 60.0), (1, 90.0)])
        self.assertEqual(result["assignments"], {"a": 60.0, "b": 90.0, "c": None})
        self.assertEqual(result["comparisons"]["total_slots"], 2)

    def test_interior_endpoint_belongs_to_the_next_period(self):
        bundle = test_only_bundle((Flight("a", "G1", 60), Flight("b", "G1", 120)),
                                  capacities=(1, 1, 1), caps={"G1": 1})
        result = self.trace(bundle, ({"G1": 1},) * 3)
        self.assertEqual(result["assignments"], {"a": 60.0, "b": 120.0})
        self.assertEqual(result["slots"][0]["next_request_min_before"], 60.0)
        self.assertEqual(result["slots"][0]["idle_reason"], "NEXT_REQUEST_AFTER_SLOT")
        self.assertEqual([r["period_id"] for r in result["slots"] if r["used"]], [1, 2])

    def test_unused_slots_explain_future_request_and_no_remaining_requests(self):
        bundle = test_only_bundle((Flight("a", "G1", Decimal("0.1")),))
        result = self.trace(bundle, ({"G1": 3},))
        self.assertEqual([r["idle_reason"] for r in result["slots"]],
                         ["NEXT_REQUEST_AFTER_SLOT", "USED", "NO_REMAINING_REQUESTS"])
        self.assertEqual([r["ready_before"] for r in result["slots"]], [0, 1, 0])
        self.assertEqual(result["slots"][0]["next_flight_id_before"], "a")
        self.assertIsNone(result["slots"][2]["next_flight_id_before"])
        self.assertEqual(result["slots"][1]["assigned_delay_min"], 19.9)
        self.assertIsNone(result["slots"][0]["assigned_delay_min"])
        summary = result["comparisons"]
        self.assertEqual((summary["total_slots"], summary["used_slots"], summary["unused_slots"]), (3, 1, 2))
        self.assertEqual(summary["zero_ready_unused_count"], 2)
        self.assertIsNone(summary["matches_expected"])
        self.assertEqual(summary["mismatch_count"], 0)

    def test_all_twelve_periods_and_all_groups_supply_exactly_the_declared_slots(self):
        bundle = test_only_bundle(capacities=(3,) * 12, caps={"G1": 2, "G2": 1})
        plan = ({"G1": 2, "G2": 1},) * 12
        result = self.trace(bundle, plan)
        self.assertEqual(len(result["slots"]), 36)
        self.assertEqual({r["period_id"] for r in result["slots"]}, set(range(12)))
        self.assertEqual(result["comparisons"]["unused_slots"], 36)
        self.assertEqual(result["comparisons"]["zero_ready_unused_count"], 36)
        self.assertTrue(all(r["idle_reason"] == "NO_REMAINING_REQUESTS" for r in result["slots"]))
        for j in range(12):
            self.assertEqual(sum(r["period_id"] == j and r["group_id"] == "G1"
                                 for r in result["slots"]), 2)

    def test_censored_trace_retains_every_flight_including_requests_beyond_the_horizon(self):
        bundle = test_only_bundle((Flight("a", "G1", 1), Flight("b", "G1", 60),
                                   Flight("c", "G1", 61)))
        result = self.trace(bundle, ({"G1": 1},))
        self.assertEqual(result["assignments"], {"a": None, "b": None, "c": None})
        self.assertEqual(result["slots"][0]["next_flight_id_before"], "a")
        self.assertFalse(result["slots"][0]["used"])

    def test_invalid_flight_id_group_or_request_is_rejected_independently(self):
        cases = (
            (Flight("a", "G1", 0), Flight("a", "G1", 1)),
            (Flight("", "G1", 0),), (Flight(7, "G1", 0),),
            (Flight("a", "G9", 0),), (Flight("a", "G1", -1),),
            (Flight("a", "G1", float("nan")),), (Flight("a", "G1", float("inf")),),
            (Flight("a", "G1", Decimal("NaN")),), (Flight("a", "G1", True),),
            (Flight("a", "G1", "1"),), (object(),),
        )
        for flights in cases:
            with self.subTest(flights=flights), self.assertRaises(ValueError):
                self.trace(test_only_bundle(flights), ({"G1": 1},))

    def test_invalid_quota_plan_is_rejected_before_tracing(self):
        bundle = test_only_bundle()
        for plan in ((), ({"G1": -1},), ({"G1": 4},), ({"G9": 1},), ({"G1": True},)):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                self.trace(bundle, plan)

    def test_expected_outcome_comparison_includes_schedule_delay_and_every_period_admission(self):
        bundle = test_only_bundle((Flight("a", "G1", 0), Flight("b", "G1", 61)),
                                  capacities=(2, 2), caps={"G1": 2})
        plan = ({"G1": 0}, {"G1": 2})
        expected = schedule(bundle.config, bundle.flights, plan)
        result = self.trace(bundle, plan, expected)
        self.assertTrue(result["comparisons"]["matches_expected"])
        self.assertEqual(result["comparisons"]["mismatch_count"], 0)
        changed = replace(expected, flights=(replace(expected.flights[0], scheduled_min=61, delay_min=61),
                                            expected.flights[1]),
                          periods=(replace(expected.periods[0], admitted=1), expected.periods[1]))
        bad = self.trace(bundle, plan, changed)
        self.assertFalse(bad["comparisons"]["matches_expected"])
        self.assertEqual(bad["comparisons"]["mismatch_count"], 3)
        self.assertEqual(bad["assignments"], result["assignments"])
        self.assertEqual(changed.flights[0].scheduled_min, 61)

    def test_comparison_detects_missing_duplicate_and_changed_identity_records(self):
        bundle = test_only_bundle((Flight("a", "G1", 0),))
        plan = ({"G1": 1},)
        expected = schedule(bundle.config, bundle.flights, plan)
        corruptions = (
            replace(expected, flights=()),
            replace(expected, flights=(expected.flights[0], expected.flights[0])),
            replace(expected, flights=(replace(expected.flights[0], group_id="G9"),)),
            replace(expected, flights=(replace(expected.flights[0], requested_min=1),)),
            replace(expected, periods=()),
            replace(expected, periods=(expected.periods[0], expected.periods[0])),
        )
        for changed in corruptions:
            with self.subTest(changed=changed):
                result = self.trace(bundle, plan, changed)
                self.assertFalse(result["comparisons"]["matches_expected"])
                self.assertGreater(result["comparisons"]["mismatch_count"], 0)

    def test_comparison_uses_tolerance_for_finite_float_exports_only(self):
        bundle = test_only_bundle((Flight("a", "G1", 0),))
        plan = ({"G1": 1},)
        expected = schedule(bundle.config, bundle.flights, plan)
        close = replace(expected, flights=(replace(expected.flights[0], scheduled_min=5e-10,
                                                   delay_min=5e-10),))
        self.assertTrue(self.trace(bundle, plan, close)["comparisons"]["matches_expected"])
        for bad_value in (float("nan"), float("inf"), True, 2e-9):
            changed = replace(expected, flights=(replace(expected.flights[0], scheduled_min=bad_value),))
            with self.subTest(bad_value=bad_value):
                self.assertFalse(self.trace(bundle, plan, changed)["comparisons"]["matches_expected"])

    def test_input_records_and_plan_are_not_changed(self):
        bundle = test_only_bundle((Flight("a", "G1", 1),))
        plan = [{"G1": 3}]
        before = (bundle.flights, dict(plan[0]), dict(bundle.scenario))
        self.trace(bundle, plan)
        self.assertEqual((bundle.flights, plan[0], bundle.scenario), before)

    def test_frozen_e2_rate_and_need_star_explain_g5_idle_slots_and_match_engine(self):
        bundle = load_e2(ROOT).bundle
        traces = {}
        for method in ("RATE_HUANG_INTEGERIZED", "NEED_SECTOR_SHARE_TSN_STAR"):
            plan = make_baseline_plan(bundle, method)
            expected = schedule(bundle.config, bundle.flights, plan)
            result = self.trace(bundle, plan, expected)
            self.assertTrue(result["comparisons"]["matches_expected"], method)
            self.assertEqual(result["comparisons"]["mismatch_count"], 0, method)
            self.assertEqual(len(result["assignments"]), 144)
            self.assertTrue(all(value is not None for value in result["assignments"].values()))
            self.assertTrue(all(r["ready_before"] == 0 for r in result["slots"] if not r["used"]))
            traces[method] = [r for r in result["slots"] if r["group_id"] == "G5" and r["period_id"] == 2]
        rate = traces["RATE_HUANG_INTEGERIZED"]
        self.assertEqual([r["slot_min"] for r in rate], [120.0, 150.0])
        self.assertEqual([r["ready_before"] for r in rate], [0, 0])
        self.assertEqual([r["next_request_min_before"] for r in rate], [152.0, 152.0])
        self.assertTrue(all(r["idle_reason"] == "NEXT_REQUEST_AFTER_SLOT" for r in rate))
        need = traces["NEED_SECTOR_SHARE_TSN_STAR"]
        self.assertEqual([r["slot_min"] for r in need], [120.0])
        self.assertEqual(need[0]["next_request_min_before"], 152.0)


def replace_bundle(bundle, flights):
    return SimpleNamespace(config=bundle.config, flights=tuple(flights), scenario=dict(bundle.scenario))


if __name__ == "__main__":
    unittest.main()
