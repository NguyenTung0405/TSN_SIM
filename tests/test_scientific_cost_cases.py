"""EXPLORATORY_NOT_FINAL: predeclared cost cases on unchanged E1/E2 flights."""
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
import importlib
import importlib.util
import json
from pathlib import Path
import unittest

from tsn_sim.e2_data import load_e2
from tsn_sim.io import load_inputs
from tsn_sim.objectives import FlightCost
from tsn_sim.research_trial import load_costs
from tsn_sim.scheduler import Flight, FlowConfig


ROOT = Path(__file__).resolve().parents[1]
CASE_IDS = (
    "REFERENCE_V2_OR_E2",
    "AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC",
    "UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC",
    "UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2",
)


def hourly(attr):
    return Fraction(str(attr.aircraft_per_hour)) + sum(
        count * Fraction(str(rate)) for count, rate in attr.passenger_cohorts)


class TestScientificCostCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        e1 = load_inputs(ROOT)
        contract = json.loads((ROOT / "config/research_contract_v2_BALANCED_REVIEW.json")
                              .read_text(encoding="utf-8"))
        e1_costs, _ = load_costs(e1, ROOT, contract)
        e2 = load_e2(ROOT)
        cls.inputs = {"E1": (e1, e1_costs), "E2": (e2.bundle, e2.attributes)}

    def api(self):
        self.assertIsNotNone(importlib.util.find_spec("tsn_sim.scientific_cost_cases"),
                             "predeclared additive scientific cost cases are missing")
        return importlib.import_module("tsn_sim.scientific_cost_cases")

    def test_predeclared_six_cases_cover_every_original_identity(self):
        api = self.api()
        for name, (bundle, costs) in self.inputs.items():
            with self.subTest(scenario=name):
                cases = api.build_cost_cases(bundle, costs)
                self.assertEqual(tuple(cases), CASE_IDS)
                ids = {f.flight_id for f in bundle.flights}
                for case_id, case in cases.items():
                    self.assertIsInstance(case, api.CostCase)
                    self.assertEqual(case.case_id, case_id)
                    self.assertEqual(set(case.attributes), ids)
                    self.assertEqual(set(case.economic_type_by_id), ids)
                    self.assertIn("EXPLORATORY_NOT_FINAL", case.interpretation)
                    self.assertTrue(case.aircraft_component_included)
                    with self.assertRaises(FrozenInstanceError):
                        case.case_id = "OTHER"

    def test_reference_and_deliberate_component_ablation_use_known_rates(self):
        api = self.api()
        for bundle, costs in self.inputs.values():
            cases = api.build_cost_cases(bundle, costs)
            reference = cases[CASE_IDS[0]]
            component = cases[CASE_IDS[1]]
            self.assertEqual(reference.attributes, costs)
            self.assertTrue(reference.passenger_component_included)
            self.assertFalse(component.passenger_component_included)
            self.assertTrue(component.preserves_128_16_type_counts)
            self.assertEqual(reference.economic_type_by_id, component.economic_type_by_id)
            for fid, attr in component.attributes.items():
                self.assertEqual(attr.aircraft_per_hour, costs[fid].aircraft_per_hour)
                self.assertEqual(attr.passenger_cohorts, ())
                self.assertIn(hourly(attr), (2916, 208))
                self.assertIn(hourly(reference.attributes[fid]), (10416, 1708))

    def test_uniform_proxies_are_complete_hypothetical_economic_assignments(self):
        api = self.api()
        for bundle, costs in self.inputs.values():
            cases = api.build_cost_cases(bundle, costs)
            for case_id, typ, expected in (
                (CASE_IDS[2], "A320", FlightCost(2916, ((150, 50),))),
                (CASE_IDS[3], "ATR72", FlightCost(208, ((30, 50),))),
            ):
                case = cases[case_id]
                self.assertEqual(set(case.attributes.values()), {expected})
                self.assertEqual(set(case.economic_type_by_id.values()), {typ})
                self.assertFalse(case.preserves_128_16_type_counts)
                self.assertTrue(case.passenger_component_included)
                self.assertIn("hypothetical", case.interpretation.lower())
                self.assertIn("economic", case.interpretation.lower())

    def test_rotation_moves_atr_positions_forward_within_original_group_period(self):
        api = self.api()
        for name, (bundle, costs) in self.inputs.items():
            cases = api.build_cost_cases(bundle, costs)
            buckets = defaultdict(list)
            for flight in bundle.flights:
                buckets[flight.group_id, int(Fraction(str(flight.requested_min)) // 60)].append(flight)
            for shift in (1, 2):
                case = cases[CASE_IDS[3 + shift]]
                self.assertTrue(case.preserves_128_16_type_counts)
                self.assertEqual(Counter(case.economic_type_by_id.values()),
                                 {"A320": 128, "ATR72": 16})
                for bucket in buckets.values():
                    ordered = sorted(bucket, key=lambda f: (f.requested_min, f.flight_id))
                    old_atr = [i for i, f in enumerate(ordered)
                               if costs[f.flight_id] == FlightCost(208, ((30, 50),))]
                    expected_ids = {ordered[(i + shift) % len(ordered)].flight_id for i in old_atr}
                    actual_ids = {f.flight_id for f in ordered
                                  if case.economic_type_by_id[f.flight_id] == "ATR72"}
                    self.assertEqual(actual_ids, expected_ids, (name, shift, ordered))
                    self.assertEqual(sum(hourly(costs[f.flight_id]) for f in ordered),
                                     sum(hourly(case.attributes[f.flight_id]) for f in ordered))
                    self.assertEqual(Counter(case.economic_type_by_id[f.flight_id] for f in ordered),
                                     Counter("ATR72" if i in old_atr else "A320"
                                             for i in range(len(ordered))))

    def test_e2_single_g5_atr_wraps_without_changing_identity(self):
        bundle, costs = self.inputs["E2"]
        cases = self.api().build_cost_cases(bundle, costs)
        g5 = {f.flight_id for f in bundle.flights if f.group_id == "G5"}
        self.assertEqual(len(g5), 8)
        atr_ids = {fid for fid in g5 if costs[fid].aircraft_per_hour == 208}
        self.assertEqual(len(atr_ids), 1)
        for case_id in CASE_IDS[4:]:
            self.assertEqual({fid for fid in g5
                              if cases[case_id].economic_type_by_id[fid] == "ATR72"}, atr_ids)

    def test_rotation_uses_request_then_identity_ties_and_moves_multiple_atrs(self):
        bundle, costs = self.inputs["E1"]
        ordered = sorted((f for f in bundle.flights if f.group_id == "G1" and f.requested_min < 60),
                         key=lambda f: (f.requested_min, f.flight_id))
        flights = tuple(replace(f, requested_min=1) if f in ordered else f for f in bundle.flights)
        # Move one ATR from elsewhere into the first bucket, preserving 128/16.
        changed_costs = dict(costs)
        target = ordered[1].flight_id
        donor = next(f.flight_id for f in bundle.flights if f not in ordered
                     and costs[f.flight_id].aircraft_per_hour == 208)
        changed_costs[target] = FlightCost(208, ((30, 50),))
        changed_costs[donor] = FlightCost(2916, ((150, 50),))
        cases = self.api().build_cost_cases(replace(bundle, flights=tuple(reversed(flights))), changed_costs)
        ids = sorted(f.flight_id for f in ordered)
        self.assertEqual([cases[CASE_IDS[4]].economic_type_by_id[fid] for fid in ids],
                         ["A320", "ATR72", "ATR72", "A320"])
        self.assertEqual([cases[CASE_IDS[5]].economic_type_by_id[fid] for fid in ids],
                         ["A320", "A320", "ATR72", "ATR72"])

    def test_deterministic_case_building_does_not_mutate_or_alias_input_mappings(self):
        api = self.api()
        for bundle, costs in self.inputs.values():
            original = (bundle.flights, deepcopy(bundle.scenario), dict(costs))
            cases = api.build_cost_cases(bundle, costs)
            self.assertEqual(cases, api.build_cost_cases(bundle, dict(reversed(tuple(costs.items())))))
            self.assertEqual((bundle.flights, bundle.scenario, costs), original)
            fid = bundle.flights[0].flight_id
            cases[CASE_IDS[0]].attributes.pop(fid)
            cases[CASE_IDS[0]].economic_type_by_id.pop(fid)
            self.assertEqual(costs, original[2])
            self.assertIn(fid, cases[CASE_IDS[1]].attributes)
            self.assertIn(fid, cases[CASE_IDS[1]].economic_type_by_id)

    def test_rejects_incomplete_extra_or_unknown_cost_specs_instead_of_substituting(self):
        api = self.api()
        bundle, costs = self.inputs["E1"]
        fid = bundle.flights[0].flight_id
        candidates = []
        missing = dict(costs)
        missing.pop(fid)
        candidates.append(missing)
        candidates.append({**costs, "UNKNOWN": costs[fid]})
        for invalid in (None, {}, FlightCost(209, ((30, 50),)), FlightCost(208, ()),
                        FlightCost(208, ((30, 51),)), FlightCost(208, ((15, 50), (15, 50))),
                        FlightCost(1708, ())):
            candidates.append({**costs, fid: invalid})
        for attributes in candidates:
            with self.subTest(attributes=attributes.get(fid)):
                with self.assertRaises(ValueError):
                    api.build_cost_cases(bundle, attributes)
        for attributes in (None, [], False):
            with self.assertRaises(ValueError):
                api.build_cost_cases(bundle, attributes)

    def test_rejects_wrong_type_counts_duplicate_or_unknown_flights(self):
        api = self.api()
        bundle, costs = self.inputs["E1"]
        atr = next(fid for fid, attr in costs.items() if attr.aircraft_per_hour == 208)
        with self.assertRaises(ValueError):
            api.build_cost_cases(bundle, {**costs, atr: FlightCost(2916, ((150, 50),))})
        for flights in (bundle.flights[:-1],
                        (*bundle.flights[:-1], bundle.flights[0]),
                        (replace(bundle.flights[0], group_id="UNKNOWN"), *bundle.flights[1:]),
                        (replace(bundle.flights[0], flight_id=""), *bundle.flights[1:])):
            with self.assertRaises(ValueError):
                api.build_cost_cases(replace(bundle, flights=flights), costs)

    def test_rejects_wrong_period_geometry_and_invalid_requests(self):
        api = self.api()
        bundle, costs = self.inputs["E1"]
        for field, value in (("active_demand_periods", 7), ("active_demand_periods", True),
                             ("total_evaluation_periods", 11), ("period_length_min", 30)):
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError):
                    api.build_cost_cases(replace(bundle, scenario={**bundle.scenario, field: value}), costs)
        for value in (True, None, float("nan"), -1, 480):
            changed = (replace(bundle.flights[0], requested_min=value), *bundle.flights[1:])
            with self.subTest(request=value):
                with self.assertRaises(ValueError):
                    api.build_cost_cases(replace(bundle, flights=changed), costs)
        config = FlowConfig(60, (23,) * 11, bundle.config.group_caps,
                            bundle.config.shared_groups, bundle.config.shared_budget)
        with self.assertRaises(ValueError):
            api.build_cost_cases(replace(bundle, config=config), costs)


if __name__ == "__main__":
    unittest.main()
