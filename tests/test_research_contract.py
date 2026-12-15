"""Research-contract R1-R6 regression tests, all results EXPLORATORY."""
import csv
import json
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TestDualCostContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.io import load_inputs
        from tsn_sim.research_trial import load_frozen_cohort, load_costs, run
        cls.bundle = load_inputs(ROOT)
        cls.contract = json.loads((ROOT/"config/research_contract_v1_REVIEW.json").read_text(encoding="utf-8"))
        cls.cohort = load_frozen_cohort(cls.bundle,ROOT,cls.contract)
        cls.attrs, cls.physical = load_costs(cls.bundle,ROOT,cls.contract)
        cls.result = run(ROOT)

    def test_R1_original_input_hashes_untouched(self):
        self.assertEqual(len(self.bundle.hashes),4)
        self.assertEqual(len(self.bundle.flights),144)
        self.assertEqual(len({x.flight_id for x in self.bundle.flights}),144)

    def test_R2_type_counts_maintained_and_costs_mixed(self):
        from tsn_sim.objectives import FlightCost
        self.assertEqual(self.physical,{"A320":128,"ATR72":16})
        actual={f.aircraft_per_hour for f in self.attrs.values()}
        self.assertEqual(actual,{2916,208})
        self.assertTrue(all(isinstance(v,FlightCost) for v in self.attrs.values()))

    def test_R2_cost_example_10_minutes(self):
        from fractions import Fraction
        from tsn_sim.objectives import FlightCost,delay_cost
        from tsn_sim.scheduler import FlightOutcome
        r=FlightOutcome('F','G',0,10,10,'SCHEDULED')
        self.assertEqual(delay_cost([r],{'F':FlightCost(2916,((150,50),))}),1736)
        self.assertEqual(delay_cost([r],{'F':FlightCost(208,((30,50),))}),Fraction(1708,6))

    def test_R3_frozen_cohort_113_includes_5_carry_in(self):
        from tsn_sim.research_trial import freeze_cost_control_cohort
        frozen=freeze_cost_control_cohort(self.bundle,120)
        self.assertEqual(len(frozen),113)
        self.assertEqual(set(frozen),self.cohort)
        self.assertEqual(sum(x=='PRE_ONSET_NORMAL_REFERENCE_CARRY_IN' for x in frozen.values()),5)
        self.assertEqual({fid for fid,x in frozen.items() if x=='PRE_ONSET_NORMAL_REFERENCE_CARRY_IN'},
                         {f'TSNF{i:03}' for i in range(32,37)})

    def test_R3_cost_has_two_distinct_scopes(self):
        m=self.result['E1_quota_candidate_metrics']
        self.assertGreater(m['Cost_all'],m['Cost_ctl'])
        self.assertEqual(m['TD_all_min'],2760.0)
        self.assertAlmostEqual(m['Cost_all']-m['Cost_ctl'],
                               self.result['E1_same_timetable_all_normal_metrics']['Cost_all']-self.result['E1_same_timetable_all_normal_metrics']['Cost_ctl'],places=6)

    def test_R3_no_cost_when_censored(self):
        from tsn_sim.scheduler import schedule
        from tsn_sim.research_trial import dual_metrics
        rows=[{g:0 for g in self.bundle.config.group_caps} for j in self.bundle.config.sector_capacities]
        s=schedule(self.bundle.config,self.bundle.flights,rows)
        m=dual_metrics(s,self.attrs,self.cohort)
        self.assertEqual(m['status'],'CENSORED')
        self.assertIsNone(m['Cost_ctl'])
        self.assertIsNone(m['Cost_all'])
        self.assertEqual(len(m['unfinished_ids']),144)

    def test_R4_exact_paper_L_with_first_recovery(self):
        from tsn_sim.objectives import quota_load
        s=self.result['stage3']['allocation']
        manual=sum((v[1]-v[0])**2+(self.bundle.config.group_caps[g]-v[1])**2 for g,v in s.items())
        by_function=sum(quota_load(s[g],recovery_cap=self.bundle.config.group_caps[g],convention='IMBALANCE_PLUS_FIRST_RECOVERY') for g in s)
        self.assertEqual(manual,by_function)
        self.assertEqual(manual,self.result['E1_quota_candidate_metrics']['L'])

    def test_R5_J_is_weighted_control_cost_not_full_cost(self):
        m=self.result['E1_quota_candidate_metrics']
        self.assertAlmostEqual(m['J'],m['Cost_ctl']+m['L'],places=6)
        self.assertAlmostEqual(m['J'],self.result['stage3']['objective'],places=6)
        self.assertNotAlmostEqual(m['J'],m['Cost_all']+m['L'],places=6)

    def test_stage3_runnable_but_not_official_comparison(self):
        self.assertEqual(self.result['status'],'FEASIBLE')
        self.assertEqual(self.result['scheduler_invariants'],'PASS')
        self.assertEqual(self.result['E1_quota_candidate_metrics']['unfinished_count'],0)
        self.assertEqual(sum(q['quotas']['G4']+q['quotas']['G5'] for q in self.result['candidate_quotas'] if q['period_id'] in (2,3)),
                         sum(self.result['stage3']['allocation']['G4'])+sum(self.result['stage3']['allocation']['G5']))
        self.assertEqual(len(self.result['schedule_flights']),144)
        self.assertIn('NOT_FINAL',self.result['research_status'])

    def test_noncharged_pre_onset_flight_still_consumes_slots(self):
        from tsn_sim.objectives import PaperObjectiveAdapter,FlightCost
        from tsn_sim.scheduler import Flight,FlowConfig
        cfg=FlowConfig(60,(1,1,1),{'G':1})
        flights=(Flight('TEST_EARLY','G',0),Flight('TEST_CONTROL','G',1))
        costs={'TEST_EARLY':FlightCost(60,()),'TEST_CONTROL':FlightCost(60,())}
        adapter=PaperObjectiveAdapter(cfg,flights,(1,),costs,
            cost_scope='TSN_FIXED_ONSET_CARRY_IN_V1',control_flight_ids={'TEST_CONTROL'},
            load_convention='IMBALANCE_PLUS_FIRST_RECOVERY')
        # Early flight uses the 0-minute slot; chosen control flight must wait until >=60.
        self.assertEqual(adapter.strategy_cost('G',(1,)),59)


if __name__=='__main__':
    unittest.main()
