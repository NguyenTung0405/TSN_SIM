"""Audit regressions are exploratory checks, not research-method approval."""
import csv
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tsn_sim.objectives import FlightCost
from tsn_sim.scheduler import FlightOutcome

ROOT = Path(__file__).resolve().parents[1]


class TestGroupAuditMetrics(unittest.TestCase):
    def metric_function(self):
        from tsn_sim.research_audit import group_delay_metrics
        return group_delay_metrics

    def test_denominators_include_zero_delay_and_keep_affected_mean_separate(self):
        fn = self.metric_function()
        flights = [FlightOutcome('A', 'G1', 0, 0, 0, 'SCHEDULED'),
                   FlightOutcome('B', 'G1', 0, 6, 6, 'SCHEDULED')]
        rows = fn(flights, {'A': FlightCost(60, ()), 'B': FlightCost(120, ())}, {'B'}, ('G1', 'G2'))
        all_row = next(r for r in rows if r['group_id'] == 'G1' and r['scope'] == 'all')
        ctl = next(r for r in rows if r['group_id'] == 'G1' and r['scope'] == 'ctl')
        self.assertEqual((all_row['flight_count'], all_row['TD_min'], all_row['AF_count']), (2, 6, 1))
        self.assertEqual((all_row['mean_delay_min'], all_row['mean_affected_delay_min'], all_row['max_delay_min']), (3, 6, 6))
        self.assertEqual(all_row['Cost'], 12)
        self.assertEqual((ctl['flight_count'], ctl['mean_delay_min'], ctl['Cost']), (1, 6, 12))
        empty = next(r for r in rows if r['group_id'] == 'G2' and r['scope'] == 'all')
        self.assertEqual(empty['flight_count'], 0)
        self.assertIsNone(empty['mean_delay_min'])
        self.assertIsNone(empty['max_delay_min'])

    def test_group_censor_is_not_hidden_by_cohort_filter(self):
        fn = self.metric_function()
        flights = [FlightOutcome('A', 'G1', 0, 6, 6, 'SCHEDULED'),
                   FlightOutcome('B', 'G1', 1, None, None, 'UNFINISHED')]
        rows = fn(flights, {'A': FlightCost(60, ()), 'B': FlightCost(60, ())}, {'A'}, ('G1',))
        for r in rows:
            self.assertEqual(r['status'], 'CENSORED_GROUP')
            for k in ('TD_min', 'AF_count', 'mean_delay_min', 'max_delay_min', 'Cost'):
                self.assertIsNone(r[k], k)

    def test_missing_cost_is_an_error_even_outside_cohort(self):
        fn = self.metric_function()
        with self.assertRaises(ValueError):
            fn([FlightOutcome('A', 'G1', 0, 0, 0, 'SCHEDULED')], {}, set(), ('G1',))


class TestResearchAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.research_audit import run
        cls.report = run(ROOT)

    def test_primary_cases_reconcile_to_frozen_reports(self):
        sources = {'E1': 'results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json',
                   'E2': 'results/e2_exploratory/E2_RESULTS_EXPLORATORY.json'}
        self.assertEqual(len(self.report['primary']), 8)
        for case in self.report['primary']:
            saved = json.loads((ROOT / sources[case['scenario']]).read_text(encoding='utf-8'))
            expected = saved['methods'][case['method']]
            for scope in ('all', 'ctl'):
                group = [r for r in case['group_metrics'] if r['scope'] == scope]
                self.assertEqual(sum(r['flight_count'] for r in group), 144 if scope == 'all' else saved.get('cohort_count', saved.get('cohort', {}).get('count')))
                for group_key, total_key in (('Cost', 'Cost_'+scope), ('TD_min', 'TD_'+scope+'_min'), ('AF_count', 'AF_'+scope+'_count')):
                    self.assertAlmostEqual(sum(r[group_key] for r in group), expected['metrics'][total_key], places=6)
            self.assertEqual(case['group_periods'], [{**r, 'unused_allocated_slots': r['quota']-r['admitted']} for r in expected['schedule_periods']])

    def test_group_and_sector_period_conservation(self):
        for case in self.report['primary']:
            for r in case['group_periods']:
                self.assertEqual(r['backlog_end'], r['backlog_begin']+r['new_demand']-r['admitted'])
                self.assertGreaterEqual(r['unused_allocated_slots'], 0)
            for r in case['sector_periods']:
                detail = [x for x in case['group_periods'] if x['period_id'] == r['period_id']]
                self.assertEqual(r['quota_total'], sum(x['quota'] for x in detail))
                self.assertEqual(r['admitted'], sum(x['admitted'] for x in detail))
                self.assertEqual(r['unused_allocated_slots'], r['quota_total']-r['admitted'])
                self.assertEqual(r['unallocated_sector_slots'], r['sector_capacity']-r['quota_total'])

    def test_capacity_window_usage_is_weighted_counts_not_average_of_rates(self):
        for row in self.report['capacity_windows']:
            case = next(c for c in self.report['primary'] if c['scenario']==row['scenario'] and c['method']==row['method'])
            records = [r for r in case['sector_periods'] if r['period_id'] in row['period_ids']]
            self.assertEqual(row['admitted_total'], sum(r['admitted'] for r in records))
            self.assertAlmostEqual(row['quota_utilization'], row['admitted_total']/row['quota_total'])
            if row['window'] == 'DEGRADED':
                self.assertEqual(row['sector_capacity_total'], 24)

    def test_recovery_distinguishes_normal_slotting_backlog_from_excess(self):
        emit = next(c for c in self.report['primary'] if c['scenario']=='E1' and c['method'].startswith('EMIT_'))
        self.assertEqual(emit['sector_recovery']['first_zero_backlog_end_boundary_min'], 540)
        self.assertEqual(emit['sector_recovery']['sustained_excess_clear_boundary_min'], 420)
        e2 = next(c for c in self.report['primary'] if c['scenario']=='E2' and c['method'].startswith('EMIT_'))
        g4 = next(r for r in e2['group_recovery'] if r['group_id']=='G4')
        self.assertEqual(g4['first_zero_backlog_end_boundary_min'], 540)
        self.assertEqual(g4['sustained_excess_clear_boundary_min'], 360)
        self.assertFalse(g4['claims_literal_Huang_Eq4'])

    def test_baseline_consistency_and_literal_classification(self):
        self.assertEqual(self.report['baseline_plan_identity'], {'E1': True, 'E2': False})
        self.assertTrue(all(r['matches_frozen_plan'] for r in self.report['baseline_consistency']))
        literal = [c for c in self.report['primary'] if c['method']=='NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC']
        self.assertTrue(all(c['comparison_role']=='PAPER_LITERAL_DIAGNOSTIC' for c in literal))

    def test_beta_rescores_baselines_without_reoptimizing_them(self):
        self.assertEqual(len(self.report['sensitivity']), 32)
        for case in self.report['sensitivity']:
            m = case['metrics']
            self.assertAlmostEqual(m['J'], m['Cost_ctl']+case['beta']*m['L'])
            if not case['method'].startswith('EMIT_'):
                primary=next(c for c in self.report['primary'] if c['scenario']==case['scenario'] and c['method']==case['method'])
                self.assertEqual(case['group_periods'], primary['group_periods'])
                self.assertEqual(m['Cost_ctl'], primary['metrics']['Cost_ctl'])

    def test_runtime_has_no_write_side_effect_on_133_protected_files(self):
        manifest=json.loads((ROOT/'results/e1_e2_audit/verification/PRE_AUDIT_MANIFEST.json').read_text(encoding='utf-8'))
        for rel, expected in manifest['protected_files_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(), expected, rel)

    def test_exports_are_reproducible_and_labeled_and_confined(self):
        from tsn_sim.research_audit import write_results, OUT_DIR
        scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            out=write_results(ROOT,self.report,outdir=tmp)
            before={p.name:p.read_bytes() for p in out.iterdir()}
            write_results(ROOT,self.report,outdir=tmp)
            self.assertEqual(before,{p.name:p.read_bytes() for p in out.iterdir()})
            self.assertGreaterEqual(len(before), 10)
            for p in out.glob('*.csv'):
                with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
                self.assertTrue(rows,p.name)
                self.assertTrue(all(r['research_status']=='EXPLORATORY_NOT_FINAL' for r in rows),p.name)
            with self.assertRaises(ValueError):
                write_results(ROOT,self.report,outdir=ROOT/'results/step03_exploratory')


if __name__ == '__main__':
    unittest.main()
