"""Independent hand-calculated cases for the abstract Huang Eq. (8) scheduler."""
import json
import math
import unittest
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

from tsn_sim.scheduler import (
    Flight, FlowConfig, audit_schedule, mit_interval, schedule, validate_quota_plan,
)


class TestScheduler(unittest.TestCase):
    def test_exhaustive_tiny_cases_match_feasible_slot_subset_oracle(self):
        """Catch skipped feasible slots, wrong ties, early service, or lost queues.

        Enumerate all prefix admissions and all increasing slot subsets. The
        oracle maximizes admitted count and then chooses the earliest tuple;
        it does not replay the implementation's slot/flight cursor loop.
        """
        config = FlowConfig(4, (3, 3), {"G1": 2, "G2": 1})
        requests = (0, 2, Fraction(39, 10), 4, 6, Fraction(79, 10))
        row_options = tuple({"G1": a, "G2": b} for a in range(3) for b in range(2))
        case_count = 0
        for demand, plan in product(combinations_with_replacement(requests, 2),
                                    product(row_options, repeat=2)):
            flights = tuple(Flight(g + suffix, g, request)
                            for g in ("G2", "G1")
                            for suffix, request in zip(("z", "a"), demand))
            expected = {}
            for g in ("G1", "G2"):
                ordered = sorted((f for f in flights if f.group_id == g),
                                 key=lambda f: (f.requested_min, f.flight_id))
                slots = tuple(Fraction(4 * j) + Fraction(4 * k, row[g])
                              for j, row in enumerate(plan) for k in range(row[g]))
                feasible = [(-n, subset) for n in range(3)
                            for subset in combinations(slots, n)
                            if all(ordered[i].requested_min <= s for i, s in enumerate(subset))]
                best = min(feasible)[1]
                for i, f in enumerate(ordered):
                    expected[f.flight_id] = best[i] if i < len(best) else None
            result = schedule(config, flights, plan)
            with self.subTest(demand=demand, plan=plan):
                self.assertEqual({f.flight_id: f.scheduled_min for f in result.flights},
                                 {fid: float(s) if s is not None else None
                                  for fid, s in expected.items()})
                for p in result.periods:
                    start, end = 4 * p.period_id, 4 * (p.period_id + 1)
                    group = [f for f in flights if f.group_id == p.group_id]
                    self.assertEqual(p.admitted, sum(expected[f.flight_id] is not None
                                                     and start <= expected[f.flight_id] < end
                                                     for f in group))
                    self.assertEqual(p.backlog_end, sum(f.requested_min < end
                                                       and (expected[f.flight_id] is None
                                                            or expected[f.flight_id] >= end)
                                                       for f in group))
                self.assertEqual(result.audit(config, flights, plan), ())
            case_count += 1
        self.assertEqual(case_count, 756)

    def test_requests_just_after_fractional_slot_do_not_round_back(self):
        config = FlowConfig(1, (3, 3), {"G1": 3})
        requested = Fraction(1, 3) + Fraction(1, 10**20)
        flights = (Flight("a", "G1", requested),)
        result = schedule(config, flights, ({"G1": 3}, {"G1": 3}))
        self.assertEqual(result.flights[0].scheduled_min, 2 / 3)
        self.assertEqual(result.flights[0].delay_min, float(Fraction(1, 3) - Fraction(1, 10**20)))
        self.assertEqual(result.audit(config, flights, ({"G1": 3}, {"G1": 3})), ())

    def test_decimal_period_boundary_uses_exact_arithmetic(self):
        config = FlowConfig(Decimal("0.1"), (2, 2), {"G1": 2})
        flights = (Flight("a", "G1", Decimal("0.05")),
                   Flight("b", "G1", Decimal("0.1")))
        result = schedule(config, flights, ({"G1": 2}, {"G1": 2}))
        self.assertEqual([f.scheduled_min for f in result.flights], [0.05, 0.1])
        self.assertEqual([p.new_demand for p in result.periods], [1, 1])
        self.assertEqual([f.delay_min for f in result.flights], [0, 0])

    def test_unrounded_fractional_slots_and_exact_boundary(self):
        config = FlowConfig(1, (3, 3), {"G1": 3})
        flights = (
            Flight("third", "G1", Fraction(2, 3)),
            Flight("first", "G1", 0),
            Flight("boundary", "G1", 1),
            Flight("second", "G1", Fraction(1, 3)),
        )
        plan = ({"G1": 3}, {"G1": 3})
        result = schedule(config, flights, plan)
        self.assertEqual([f.flight_id for f in result.flights],
                         ["first", "second", "third", "boundary"])
        self.assertEqual([f.scheduled_min for f in result.flights],
                         [0.0, 1 / 3, 2 / 3, 1.0])
        self.assertEqual([f.delay_min for f in result.flights], [0.0] * 4)
        self.assertEqual([p.new_demand for p in result.periods], [3, 1])
        self.assertEqual([p.admitted for p in result.periods], [3, 1])
        self.assertEqual(result.audit(config, flights, plan), ())

    def test_zero_quota_carries_backlog_without_carrying_slots(self):
        config = FlowConfig(60, (2, 2), {"G1": 2})
        flights = (Flight("a", "G1", 0), Flight("b", "G1", 59))
        result = schedule(config, flights, ({"G1": 0}, {"G1": 2}))
        self.assertEqual([f.scheduled_min for f in result.flights], [60, 90])
        self.assertEqual([f.delay_min for f in result.flights], [60, 31])
        self.assertEqual([(p.admitted, p.backlog_begin, p.new_demand, p.backlog_end)
                          for p in result.periods], [(0, 0, 2, 2), (2, 2, 0, 0)])
        self.assertIsNone(result.periods[0].slot_span_min)
        self.assertEqual(result.status, "COMPLETE")

    def test_late_arrival_cannot_reuse_expired_quota(self):
        config = FlowConfig(60, (2, 2), {"G1": 2})
        flights = (Flight("late", "G1", 59), Flight("boundary", "G1", 60))
        plan = ({"G1": 2}, {"G1": 1})
        result = schedule(config, flights, plan)
        self.assertEqual([p.admitted for p in result.periods], [0, 1])
        self.assertEqual([p.backlog_end for p in result.periods], [1, 1])
        self.assertEqual([f.scheduled_min for f in result.flights], [60, None])
        self.assertEqual(result.unfinished_count, 1)
        self.assertEqual(result.status, "CENSORED")
        self.assertIsNone(result.flights[1].delay_min)
        self.assertEqual(result.flights[1].status, "UNFINISHED")
        self.assertEqual(audit_schedule(config, flights, plan, result), ())

    def test_flight_ties_use_id_and_groups_have_independent_slots(self):
        config = FlowConfig(60, (3,), {"G2": 1, "G1": 2})
        flights = (Flight("z", "G1", 0), Flight("a", "G1", 0),
                   Flight("b", "G2", 0))
        plan = ({"G1": 2, "G2": 1},)
        result = schedule(config, flights, plan)
        self.assertEqual([(f.flight_id, f.scheduled_min) for f in result.flights],
                         [("a", 0), ("b", 0), ("z", 30)])
        self.assertEqual([p.group_id for p in result.periods], ["G1", "G2"])
        self.assertEqual(result, schedule(config, tuple(reversed(flights)), plan))

    def test_horizon_stops_after_period_eleven(self):
        config = FlowConfig(60, (1,) * 12, {"G1": 1})
        flights = (Flight("last", "G1", 719),)
        result = schedule(config, flights, ({"G1": 1},) * 12)
        self.assertEqual(len(result.periods), 12)
        self.assertEqual(result.periods[-1].period_id, 11)
        self.assertEqual(result.periods[-1].backlog_end, 1)
        self.assertEqual(result.status, "CENSORED")
        self.assertEqual(result.unfinished_count, 1)
        self.assertIsNone(result.flights[0].scheduled_min)

    def test_empty_demand_is_complete_with_all_period_records(self):
        config = FlowConfig(60, (0, 1), {"G1": 1})
        result = schedule(config, (), ({"G1": 0}, {"G1": 1}))
        self.assertEqual(result.flights, ())
        self.assertEqual(len(result.periods), 2)
        self.assertEqual(result.status, "COMPLETE")
        self.assertEqual(result.unfinished_count, 0)

    def test_slot_aligned_e0_has_no_avoidable_delay(self):
        path = Path(__file__).parent / "fixtures" / "TEST_ONLY_E0_slot_aligned.json"
        fixture = json.loads(path.read_text(encoding="utf-8"))
        config = FlowConfig(**fixture["config"])
        flights = tuple(Flight(**row) for row in fixture["flights"])
        self.assertEqual(dict(config.group_caps), {"G1": 5, "G2": 5, "G3": 5, "G4": 4, "G5": 4})
        self.assertEqual(config.sector_capacities, (23,) * 12)
        self.assertEqual(len(flights), 144)
        self.assertEqual(config.shared_groups, ("G4", "G5"))
        self.assertEqual(config.shared_budget, 8)
        for period in range(12):
            expected_demand = (4, 4, 4, 3, 3) if period < 8 else (0,) * 5
            self.assertEqual(tuple(sum(f.group_id == g and period * 60 <= f.requested_min < (period + 1) * 60
                                       for f in flights) for g in sorted(config.group_caps)), expected_demand)
        result = schedule(config, flights, fixture["quota_plan"])
        self.assertEqual(result.status, "COMPLETE")
        self.assertTrue(all(f.delay_min == 0 for f in result.flights))
        self.assertEqual(result.audit(config, flights, fixture["quota_plan"]), ())

    def test_flight_record_is_frozen(self):
        flight = Flight("a", "G1", 0)
        with self.assertRaises(FrozenInstanceError):
            flight.requested_min = 2

    def test_mit_floor_and_pair_separation_are_separate_from_slot_span(self):
        self.assertEqual(mit_interval(60, 8, 1), 3)
        self.assertEqual(mit_interval(60, 12, 1), 2)
        self.assertEqual(mit_interval(60, 8, Fraction(7, 2)), 3.5)
        self.assertIsNone(mit_interval(60, 0, 1))
        result = schedule(FlowConfig(60, (8,), {"G1": 8}), (), ({"G1": 8},))
        self.assertEqual(result.periods[0].slot_span_min, 7.5)

    def test_quota_plan_rejects_bad_shapes(self):
        config = FlowConfig(60, (2, 2), {"G1": 2})
        for plan in ([], [{"G1": 1}], [{"G1": 1}] * 3,
                     {0: {"G1": 1}, 1: {"G1": 1}},
                     [{"G1": 1}, {}], [{"G1": 1}, {"G1": 1, "G9": 0}],
                     [{"G1": 1}, [1]]):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                validate_quota_plan(config, plan)

    def test_quota_values_are_strict_nonnegative_integers(self):
        config = FlowConfig(60, (2,), {"G1": 2})
        for q in (-1, 1.5, 1.0, True, False, "1", None, math.nan, math.inf):
            with self.subTest(q=q), self.assertRaises(ValueError):
                schedule(config, (), ({"G1": q},))

    def test_group_and_sector_caps_are_enforced(self):
        for config, plan in (
            (FlowConfig(60, (5,), {"G1": 2}), ({"G1": 3},)),
            (FlowConfig(60, (3,), {"G1": 2, "G2": 2}), ({"G1": 2, "G2": 2},)),
        ):
            with self.subTest(config=config), self.assertRaises(ValueError):
                validate_quota_plan(config, plan)

    def test_shared_budget_enforced_without_group_borrowing(self):
        config = FlowConfig(60, (10,), {"G4": 5, "G5": 5}, ("G4", "G5"), 8)
        with self.assertRaises(ValueError):
            schedule(config, (), ({"G4": 5, "G5": 4},))
        config = FlowConfig(60, (8,), {"G4": 4, "G5": 4}, ("G4", "G5"), 8)
        with self.assertRaises(ValueError):
            schedule(config, (), ({"G4": 3, "G5": 5},))
        self.assertEqual(schedule(config, (), ({"G4": 4, "G5": 4},)).status,
                         "COMPLETE")

    def test_invalid_flights_are_rejected(self):
        config = FlowConfig(60, (2,), {"G1": 2})
        invalid_sets = [
            (Flight("a", "G1", 0), Flight("a", "G1", 1)),
            (Flight("a", "G9", 0),), (Flight("", "G1", 0),),
            (Flight(1, "G1", 0),), (Flight("a", "G1", -1),),
            (Flight("a", "G1", 60),), (Flight("a", "G1", 61),),
            (Flight("a", "G1", True),), (Flight("a", "G1", "1"),),
            (Flight("a", "G1", math.nan),), (Flight("a", "G1", math.inf),),
            (Flight("a", "G1", -math.inf),),
        ]
        for flights in invalid_sets:
            with self.subTest(flights=flights), self.assertRaises(ValueError):
                schedule(config, flights, ({"G1": 2},))

    def test_invalid_config_is_rejected(self):
        invalid = [
            (0, (1,), {"G1": 1}), (-1, (1,), {"G1": 1}),
            (True, (1,), {"G1": 1}), (math.nan, (1,), {"G1": 1}),
            (math.inf, (1,), {"G1": 1}), (60, (), {"G1": 1}),
            (60, (-1,), {"G1": 1}), (60, (True,), {"G1": 1}),
            (60, (1.5,), {"G1": 1}), (60, (1,), {}),
            (60, (1,), {"G1": -1}), (60, (1,), {"G1": True}),
            (60, (1,), {"G1": 1.0}), (60, (1,), {"": 1}),
            (60, (1,), {"G1": 1}, ("G9",), 1),
            (60, (1,), {"G1": 1}, ("G1", "G1"), 1),
            (60, (1,), {"G1": 1}, ("G1",), None),
            (60, (1,), {"G1": 1}, (), 1),
            (60, (1,), {"G1": 1}, ("G1",), True),
        ]
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                config = FlowConfig(*args)
                schedule(config, (), ({"G1": 0},) * len(config.sector_capacities))

    def test_invalid_mit_inputs_rejected_even_for_zero_quota(self):
        for args in ((60, True, 1), (60, -1, 1), (60, 1.0, 1),
                     (0, 1, 1), (60, 0, -1), (60, 0, math.nan)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                mit_interval(*args)

    def test_audit_detects_dropped_duplicate_and_changed_identities(self):
        config = FlowConfig(60, (2,), {"G1": 2})
        flights = (Flight("a", "G1", 0), Flight("b", "G1", 0))
        plan = ({"G1": 2},)
        result = schedule(config, flights, plan)
        corruptions = (
            replace(result, flights=result.flights[:1]),
            replace(result, flights=(result.flights[0], result.flights[0])),
            replace(result, flights=(replace(result.flights[0], group_id="G9"),
                                     result.flights[1])),
            replace(result, flights=(replace(result.flights[0], requested_min=1),
                                     result.flights[1])),
        )
        for bad in corruptions:
            with self.subTest(bad=bad):
                self.assertTrue(audit_schedule(config, flights, plan, bad))

    def test_audit_detects_early_off_grid_duplicate_slot_and_wrong_delay(self):
        config = FlowConfig(60, (2,), {"G1": 2})
        flights = (Flight("a", "G1", 1), Flight("b", "G1", 2))
        plan = ({"G1": 2},)
        result = schedule(config, flights, plan)
        for altered in (replace(result.flights[0], scheduled_min=0),
                        replace(result.flights[0], scheduled_min=31),
                        replace(result.flights[0], delay_min=0),
                        replace(result.flights[1], scheduled_min=30, delay_min=28,
                                status="SCHEDULED")):
            records = tuple(altered if f.flight_id == altered.flight_id else f
                            for f in result.flights)
            with self.subTest(altered=altered):
                self.assertTrue(result.__class__(records, result.periods,
                                                result.status, result.unfinished_count)
                                .audit(config, flights, plan))

    def test_audit_detects_backlog_admissions_quota_and_status_tampering(self):
        config = FlowConfig(60, (1, 1), {"G1": 1})
        flights = (Flight("a", "G1", 59),)
        plan = ({"G1": 1}, {"G1": 1})
        result = schedule(config, flights, plan)
        for field, value in (("quota", 0), ("admitted", 1), ("backlog_begin", 1),
                             ("new_demand", 0), ("backlog_end", 0),
                             ("slot_span_min", 30)):
            bad = replace(result, periods=(replace(result.periods[0], **{field: value}),
                                           result.periods[1]))
            with self.subTest(field=field):
                self.assertTrue(bad.audit(config, flights, plan))
        self.assertTrue(replace(result, periods=result.periods[:1]).audit(config, flights, plan))
        self.assertTrue(replace(result, status="CENSORED").audit(config, flights, plan))
        self.assertTrue(replace(result, unfinished_count=1).audit(config, flights, plan))

    def test_audit_rejects_nonfinite_and_boolean_numeric_metadata(self):
        config = FlowConfig(1, (1,), {"G1": 1})
        flights = (Flight("a", "G1", 0),)
        plan = ({"G1": 1},)
        result = schedule(config, flights, plan)
        for field in ("requested_min", "scheduled_min", "delay_min"):
            for value in (math.nan, math.inf, -math.inf, False, True):
                bad = replace(result, flights=(replace(result.flights[0], **{field: value}),))
                with self.subTest(field=field, value=value):
                    self.assertTrue(bad.audit(config, flights, plan))
        for field in ("period_id", "quota", "admitted", "backlog_begin", "new_demand",
                      "backlog_end", "slot_span_min"):
            for value in (math.nan, math.inf, -math.inf, False, True):
                bad = replace(result, periods=(replace(result.periods[0], **{field: value}),))
                with self.subTest(field=field, value=value):
                    self.assertTrue(bad.audit(config, flights, plan))
        self.assertTrue(replace(result, periods=(replace(result.periods[0], period_id=0.0),))
                        .audit(config, flights, plan))

    def test_audit_detects_legal_but_unnecessarily_late_slots(self):
        config = FlowConfig(60, (3,), {"G1": 3})
        flights = (Flight("a", "G1", 0), Flight("b", "G1", 0))
        plan = ({"G1": 3},)
        result = schedule(config, flights, plan)
        bad = replace(result, flights=(replace(result.flights[0], scheduled_min=20, delay_min=20),
                                       replace(result.flights[1], scheduled_min=40, delay_min=40)))
        self.assertTrue(bad.audit(config, flights, plan))


if __name__ == "__main__":
    unittest.main()
