"""Scientific-review consistency checks; every result remains exploratory."""
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TestScientificReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.research_scientific import run
        cls.report = run(ROOT)

    def test_reference_case_reproduces_frozen_audit_not_legacy_v1(self):
        previous=json.loads((ROOT/'results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json').read_text(encoding='utf-8'))
        self.assertEqual(len(self.report['primary']),8)
        for case in self.report['primary']:
            old=next(c for c in previous['primary'] if c['scenario']==case['scenario'] and c['method']==case['method'])
            self.assertEqual(case['metrics'],old['metrics'])
            self.assertEqual(case['group_periods'],old['group_periods'])
        e1=next(c for c in self.report['primary'] if c['scenario']=='E1' and c['method'].startswith('EMIT_'))
        self.assertAlmostEqual(e1['metrics']['Cost_ctl'],392955.9666666667)

    def test_all_independent_slot_reconstructions_match_and_explain_four_degraded_idle_slots(self):
        self.assertEqual(len(self.report['slot_summary']),8)
        for row in self.report['slot_summary']:
            self.assertTrue(row['matches_expected'])
            self.assertEqual(row['mismatch_count'],0)
            self.assertEqual(row['zero_ready_unused_count'],row['unused_slots'])
        idle=[s for s in self.report['slot_traces'] if not s['used'] and s['period_id'] in (2,3)]
        self.assertEqual(len(idle),4)
        self.assertTrue(all(s['scenario']=='E2' and s['group_id']=='G5' and s['ready_before']==0 for s in idle))
        self.assertEqual(sorted((s['method'],s['slot_min'],s['next_request_min_before']) for s in idle),
                         [('NEED_SECTOR_SHARE_TSN_STAR',120,152),('RATE_HUANG_INTEGERIZED',120,152),
                          ('RATE_HUANG_INTEGERIZED',150,152),('RATE_HUANG_INTEGERIZED',210,212)])

    def test_group_quota_zero_backlog_and_recovery_are_separate_metrics(self):
        row=next(r for r in self.report['primary_groups'] if r['scenario']=='E2' and r['method'].startswith('EMIT_') and r['group_id']=='G4' and r['scope']=='all')
        self.assertEqual((row['zero_quota_minutes_full'],row['zero_quota_minutes_degraded']), (120,120))
        self.assertEqual(row['longest_zero_quota_run_minutes'],120)
        self.assertEqual(row['zero_quota_with_offered_demand_minutes'],120)
        self.assertEqual(row['max_backlog_end_count'],5)
        self.assertIsNone(row['quota_utilization_degraded'])
        self.assertEqual(row['first_zero_backlog_end_boundary_min'],540)
        self.assertEqual(row['sustained_excess_clear_boundary_min'],360)

    def test_six_cases_keep_original_flights_cohort_and_capacity(self):
        self.assertEqual(len(self.report['case_definitions']),12)
        self.assertEqual(len(self.report['cost_cases']),48)
        reference={c['scenario']:c for c in self.report['primary'] if c['method'].startswith('EMIT_')}
        for case in self.report['cost_cases']:
            original=reference[case['scenario']]
            self.assertEqual({(f['flight_id'],f['group_id'],f['requested_min'],f['in_Cost_ctl']) for f in case['schedule_flights']},
                             {(f['flight_id'],f['group_id'],f['requested_min'],f['in_Cost_ctl']) for f in original['schedule_flights']})
            self.assertEqual([r['sector_capacity'] for r in case['sector_periods']], [23,23,12,12]+[23]*8)
            self.assertEqual(sum(f['in_Cost_ctl'] for f in case['schedule_flights']),113 if case['scenario']=='E1' else 112)

    def test_baselines_only_reprice_while_optimizer_is_checked_against_same_case_prices(self):
        for case in self.report['cost_cases']:
            self.assertAlmostEqual(case['metrics']['J'],case['metrics']['Cost_ctl']+case['metrics']['L'])
            if not case['method'].startswith('EMIT_'):
                self.assertFalse(case['schedule_changed_vs_reference_method'])
                self.assertEqual(case['delta_J_vs_repriced_reference_method'],0)
            if case['case_id']=='REFERENCE_V2_OR_E2':
                self.assertEqual(case['delta_J_vs_repriced_reference_method'],0)

    def test_component_costs_and_group_costs_reconcile_for_every_case(self):
        self.assertEqual(len(self.report['cost_components']),96)
        attrs={(r['scenario'],r['case_id'],r['flight_id']):r for r in self.report['cost_attributes']}
        for case in self.report['cost_cases']:
            for scope in ('all','ctl'):
                total=Fraction(0)
                for f in case['schedule_flights']:
                    if scope=='ctl' and not f['in_Cost_ctl']:
                        continue
                    a=attrs[case['scenario'],case['case_id'],f['flight_id']]
                    rate=Fraction(a['aircraft_per_hour_exact'])+Fraction(a['passenger_per_hour_exact'])
                    total+=rate*Fraction(str(f['delay_min']))/60
                self.assertAlmostEqual(float(total),case['metrics']['Cost_'+scope],places=6)
                group=sum(g['Cost'] for g in case['group_metrics'] if g['scope']==scope)
                self.assertAlmostEqual(group,float(total),places=6)
        for row in self.report['cost_components']:
            self.assertTrue(row['component_sum_matches'])
            if row['case_id']=='AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC':
                self.assertEqual(row['passenger_Cost'],0)
                self.assertFalse(row['passenger_component_included'])

    def test_signatures_prevent_cross_case_J_equivalence(self):
        for scenario in ('E1','E2'):
            signatures=[]
            for case_id in sorted({c['case_id'] for c in self.report['cost_cases']}):
                cases=[c for c in self.report['cost_cases'] if c['scenario']==scenario and c['case_id']==case_id]
                self.assertEqual(len({c['objective_signature'] for c in cases}),1)
                signatures.append(cases[0]['objective_signature'])
            self.assertEqual(len(set(signatures)),6)
        self.assertTrue(all(r['all_checks_pass'] for r in self.report['consistency']))

    def test_old_185_files_are_preserved(self):
        pre=json.loads((ROOT/'results/scientific_review/verification/PRE_SCIENTIFIC_MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(len(pre['protected_files_sha256']),185)
        for rel,h in pre['protected_files_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),h,rel)

    def test_trace_mismatch_exposes_details_without_masking_or_repairing_it(self):
        from tsn_sim.research_scientific import run
        failure={'slots':[], 'comparisons':{'matches_expected':False,
                 'mismatches':[{'field':'scheduled_min','trace':120,'expected':180}]}}
        with patch('tsn_sim.research_scientific.trace_slots',return_value=failure):
            with self.assertRaisesRegex(ValueError,'scheduled_min'):
                run(ROOT)

    def test_export_reproducible_labeled_and_rejects_old_output_folders(self):
        from tsn_sim.research_scientific import write_results
        scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            out=write_results(ROOT,self.report,outdir=tmp)
            first={p.name:p.read_bytes() for p in out.iterdir()}
            write_results(ROOT,self.report,outdir=tmp)
            self.assertEqual(first,{p.name:p.read_bytes() for p in out.iterdir()})
            self.assertGreaterEqual(len(first),10)
            for p in out.glob('*.csv'):
                with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
                self.assertTrue(rows,p.name)
                self.assertTrue(all(r['research_status']=='EXPLORATORY_NOT_FINAL' for r in rows),p.name)
            with self.assertRaises(ValueError):
                write_results(ROOT,self.report,outdir=ROOT/'results/e1_e2_audit')


if __name__=='__main__':
    unittest.main()
