"""Regression and scientific-scope tests for 2026 TSN research Step03 trial."""
import csv
import hashlib
import json
import math
import unittest
from collections import Counter
from pathlib import Path

from tsn_sim.baselines import (
    largest_remainder, make_baseline_plan, need_based_tsn_star,
    need_paper_literal_diagnostic, period_demand, rate_based,
)
from tsn_sim.io import load_inputs
from tsn_sim.research_step03 import (
    EMIT, NEED_LITERAL, NEED_STAR, RATE, LABEL, run,
)
from tsn_sim.research_trial import load_costs, load_frozen_cohort

ROOT=Path(__file__).resolve().parents[1]


class TestBaselinesAlgorithms(unittest.TestCase):
    def setUp(self):
        self.caps = {"G1":5,"G2":5,"G3":5,"G4":4,"G5":4}
        self.balanced = {"G1":4,"G2":4,"G3":4,"G4":3,"G5":3}

    def test_rate_quota_hamilton(self):
        self.assertEqual(rate_based(12,23,self.caps),{"G1":3,"G2":3,"G3":2,"G4":2,"G5":2})

    def test_need_star_balanced_equals_rate(self):
        self.assertEqual(need_based_tsn_star(12,self.balanced,self.caps),rate_based(12,23,self.caps))

    def test_paper_need_literal_not_full_capacity(self):
        self.assertEqual(need_paper_literal_diagnostic(12,self.balanced,self.caps),dict.fromkeys(self.caps,1))

    def test_need_star_distinguishes_skew(self):
        skew={"G1":10,"G2":1,"G3":1,"G4":1,"G5":1}
        self.assertNotEqual(need_based_tsn_star(12,skew,self.caps),rate_based(12,23,self.caps))
        self.assertEqual(sum(need_based_tsn_star(12,skew,self.caps).values()),12)

    def test_group_cap_and_zero_demand(self):
        self.assertEqual(largest_remainder(12,dict.fromkeys(self.caps,0),self.caps),dict.fromkeys(self.caps,0))
        res=largest_remainder(12,{"G1":100,"G2":1,"G3":1,"G4":0,"G5":0},self.caps)
        self.assertEqual(sum(res.values()),12)
        self.assertLessEqual(res['G1'],5)
        self.assertEqual(res['G4'],0)

    def test_invalid_weights(self):
        with self.assertRaises(ValueError):
            largest_remainder(12,{"G1":4},self.caps)
        with self.assertRaises(ValueError):
            need_paper_literal_diagnostic(0,self.balanced,self.caps)

    def test_baselines_two_reduced_periods_same_flights(self):
        b=load_inputs(ROOT)
        for m in (RATE,NEED_STAR,NEED_LITERAL):
            plan=make_baseline_plan(b,m)
            self.assertEqual(len(plan),12)
            self.assertEqual(plan[0],self.caps)
            self.assertEqual(plan[4],self.caps)
            self.assertEqual(plan[2],plan[3])
            self.assertLessEqual(sum(plan[2].values()),12)

    def test_period_demand(self):
        b=load_inputs(ROOT)
        self.assertEqual(period_demand(b.flights,2,60,self.caps),self.balanced)


class TestStep03ResearchScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=load_inputs(ROOT)
        cls.contract=json.loads((ROOT/'config/research_contract_v2_BALANCED_REVIEW.json').read_text(encoding='utf-8'))
        cls.cohort=load_frozen_cohort(cls.bundle,ROOT,cls.contract)
        cls.costs,cls.counts=load_costs(cls.bundle,ROOT,cls.contract)
        cls.results=run(ROOT)

    def test_balanced_type_total(self):
        self.assertEqual(self.counts,{'A320':128,'ATR72':16})

    def test_balanced_by_group(self):
        path=ROOT/self.contract['aircraft_proxy']['cost_inputs_csv']
        with path.open(encoding='utf-8',newline='') as stream:
            rows=list(csv.DictReader(stream))
        self.assertEqual(Counter(r['group_id'] for r in rows if r['physical_type_assumed']=='ATR72'),
                         {'G1':4,'G2':3,'G3':3,'G4':3,'G5':3})
        self.assertEqual(Counter(r['period_id'] for r in rows if r['physical_type_assumed']=='ATR72'),
                         {str(j):2 for j in range(8)})
        self.assertEqual({r['flight_id'] for r in rows},{f.flight_id for f in self.bundle.flights})

    def test_cost_proxy_not_wake_type(self):
        self.assertEqual(self.costs['TSNF001'].aircraft_per_hour,208)  # G1 period 0 deliberately sampled ATR72
        self.assertIn('NOT_WAKE', (ROOT/self.contract['aircraft_proxy']['cost_inputs_csv']).read_text(encoding='utf-8'))

    def test_frozen_113_unchanged(self):
        self.assertEqual(len(self.cohort),113)
        self.assertEqual(len({f.flight_id for f in self.bundle.flights}-self.cohort),31)
        for fid in ('TSNF032','TSNF033','TSNF034','TSNF035','TSNF036'):
            self.assertIn(fid,self.cohort)

    def test_all_methods_same_flight_set(self):
        expected={f.flight_id for f in self.bundle.flights}
        for name,r in self.results['methods'].items():
            self.assertEqual({f['flight_id'] for f in r['schedule_flights']},expected,name)
            self.assertEqual(r['scheduler_audit'],'PASS')
            self.assertEqual(r['metrics']['unfinished_count_at_horizon'],0)
            self.assertEqual(r['metrics']['status'],'COMPLETE')

    def test_dual_cost_separated(self):
        for name,r in self.results['methods'].items():
            m=r['metrics']
            self.assertGreaterEqual(m['Cost_all'],m['Cost_ctl'],name)
            self.assertGreaterEqual(m['TD_all_min'],m['TD_ctl_min'],name)
            self.assertTrue(math.isclose(m['J'],m['Cost_ctl']+m['L'],abs_tol=1e-6))

    def test_l_includes_first_recovery(self):
        e=self.results['methods'][EMIT]
        p3=e['quotas'][2]['group_quotas'];p4=e['quotas'][3]['group_quotas']
        recomputed=sum((p4[g]-p3[g])**2+(self.bundle.config.group_caps[g]-p4[g])**2 for g in p3)
        self.assertEqual(e['metrics']['L'],recomputed)

    def test_tsn_need_and_rate_equal_due_balanced_demand(self):
        self.assertEqual(self.results['methods'][RATE]['quotas'],self.results['methods'][NEED_STAR]['quotas'])
        self.assertEqual(self.results['methods'][RATE]['metrics'],self.results['methods'][NEED_STAR]['metrics'])

    def test_need_literal_does_not_exhaust_sector(self):
        rows=self.results['methods'][NEED_LITERAL]['quotas']
        self.assertEqual(rows[2]['sector_quota_total'],5)
        self.assertEqual(rows[3]['unallocated_sector_slots'],7)

    def test_no_research_claim(self):
        self.assertEqual(self.results['research_status'],LABEL)
        self.assertIn('NOT_FINAL',self.results['scientific_status'])
        self.assertEqual(self.results['cohort_count'],113)

    def test_input_lock_sha256(self):
        lock=json.loads((ROOT/'docs/STEP01_INPUT_HASH_LOCK.json').read_text(encoding='utf-8'))
        for key in ('config/scenario.json','data/groups.csv','data/capacity_by_period.csv','data/flights_E1_timing_provisional_144.csv'):
            self.assertEqual(hashlib.sha256((ROOT/key).read_bytes()).hexdigest(),lock[key]['before_sha256'])


if __name__=='__main__':
    unittest.main()
