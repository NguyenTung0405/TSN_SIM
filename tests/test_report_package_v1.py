"""Sourced report extraction must not change simulation or approval status."""
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class TestReportPackageV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tsn_sim.report_package_v1 import run
        cls.report=run(ROOT)

    def test_primary_comparison_is_exact_frozen_reference_and_literal_is_separate(self):
        source=json.loads((ROOT/'results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json').read_text(encoding='utf-8'))
        table=self.report['tables']['COMPARISON']
        self.assertEqual(len(table),6)
        self.assertEqual(len(self.report['primary']),6)
        for row in table:
            self.assertNotIn('LITERAL',row['method'])
            case=next(c for c in source['primary'] if c['scenario']==row['scenario'] and c['method']==row['method'])
            for key in ('Cost_ctl','Cost_all','TD_ctl_min','TD_all_min','AF_ctl_count','AF_all_count','L','J'):
                self.assertEqual(row[key],case['metrics'][key],key)
            self.assertEqual(row['cohort_count'],113 if row['scenario']=='E1' else 112)
            self.assertEqual(row['flights_all'],144)

    def test_group_counts_and_identity_are_not_treated_as_two_distinct_e1_results(self):
        rows=self.report['tables']['GROUP_PERIODS']
        self.assertEqual(len(rows),360)
        for scenario in ('E1','E2'):
            rate=[(r['group_id'],r['period_id'],r['quota'],r['admitted'],r['backlog_end']) for r in rows if r['scenario']==scenario and r['method']=='RATE_HUANG_INTEGERIZED']
            need=[(r['group_id'],r['period_id'],r['quota'],r['admitted'],r['backlog_end']) for r in rows if r['scenario']==scenario and r['method']=='NEED_SECTOR_SHARE_TSN_STAR']
            self.assertEqual(rate==need,scenario=='E1')
        self.assertEqual(self.report['baseline_plan_identity'],{'E1':True,'E2':False})

    def test_fairness_is_descriptive_and_sector_mean_is_weighted_by_flights(self):
        groups=self.report['tables']['FAIRNESS_GROUPS']
        summary=self.report['tables']['FAIRNESS_SUMMARY']
        self.assertEqual(len(groups),30)
        for row in summary:
            detail=[r for r in groups if (r['scenario'],r['method'])==(row['scenario'],row['method'])]
            means=[r['mean_all_min'] for r in detail]
            self.assertEqual(row['range_group_mean_all_min'],max(means)-min(means))
            self.assertEqual(row['max_individual_delay_all_min'],max(r['max_delay_all_min'] for r in detail))
            self.assertAlmostEqual(row['sector_mean_all_min'],sum(r['TD_all_min'] for r in detail)/sum(r['N_all'] for r in detail))
            self.assertFalse(row['approved_fairness_score_provided'])
        e2=next(r for r in groups if r['scenario']=='E2' and r['method'].startswith('EMIT') and r['group_id']=='G4')
        self.assertEqual((e2['zero_quota_minutes_degraded'],e2['max_delay_all_min'],e2['max_backlog_end_count']),(120,134,5))
        self.assertIsNone(e2['quota_utilization_degraded'])

    def test_two_recovery_definitions_are_preserved_with_units(self):
        sector=self.report['tables']['RECOVERY_SECTOR']
        e1=next(r for r in sector if r['scenario']=='E1' and r['method'].startswith('EMIT'))
        self.assertEqual(e1['first_zero_backlog_end_boundary_min'],540)
        self.assertEqual(e1['sustained_excess_clear_boundary_min'],420)
        group=next(r for r in self.report['tables']['RECOVERY_GROUP'] if r['scenario']=='E2' and r['method'].startswith('EMIT') and r['group_id']=='G4')
        self.assertEqual((group['first_zero_backlog_end_boundary_min'],group['sustained_excess_clear_boundary_min']),(540,360))
        self.assertFalse(group['claims_literal_Huang_Eq4'])

    def test_beta_points_copy_existing_objectives_with_same_weight(self):
        table=self.report['tables']['BETA_COST_L']
        self.assertEqual(len(table),24)
        for row in table:
            self.assertAlmostEqual(row['J'],row['Cost_ctl']+row['beta']*row['L'])
        for scenario in ('E1','E2'):
            rate=[r for r in table if r['scenario']==scenario and r['method']=='RATE_HUANG_INTEGERIZED']
            self.assertEqual(len({r['Cost_ctl'] for r in rate}),1)
            self.assertEqual(len({r['L'] for r in rate}),1)
            self.assertEqual(len({r['J'] for r in rate}),4)

    def test_every_table_row_has_resolvable_source_hash_units_and_calculation(self):
        self.assertEqual(len(self.report['tables']),10)
        hashes={}
        parsed={}
        for name,rows in self.report['tables'].items():
            self.assertTrue(rows,name)
            for row in rows:
                self.assertEqual(row['research_status'],'EXPLORATORY_NOT_FINAL')
                for key in ('source_file','source_sha256','source_pointer','units','calculation'):
                    self.assertTrue(row[key],(name,key))
                path=ROOT/row['source_file']
                if path not in hashes:
                    hashes[path]=hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(hashes[path],row['source_sha256'])
                self.assertIsInstance(row['units'],dict)
                for field,value in row.items():
                    if isinstance(value,(int,float)) and not isinstance(value,bool):
                        self.assertNotEqual(row['units'].get(field),'identifier/text',(name,field))
                if path.suffix=='.json' and row['source_pointer'].startswith('/'):
                    if path not in parsed:
                        parsed[path]=json.loads(path.read_text(encoding='utf-8'))
                    value=parsed[path]
                    for part in row['source_pointer'].split('/')[1:]:
                        part=part.replace('~1','/').replace('~0','~')
                        value=value[int(part)] if isinstance(value,list) else value[part]
                    self.assertIsNotNone(value)

    def test_historical_verification_counts_are_not_new_research_approval(self):
        rows=self.report['tables']['VERIFICATION_SUMMARY']
        tests=next(r for r in rows if r['check_id']=='SCI_TESTS')
        self.assertEqual(tests['observed_count'],223)
        self.assertEqual(tests['evidence_round'],'SCIENTIFIC_REVIEW')
        self.assertEqual(self.report['approval_status'],'DRAFT_PENDING_RESEARCHER_APPROVAL')
        self.assertFalse(self.report['new_simulation_run'])
        self.assertFalse(self.report['research_approval_granted'])

    def test_all_243_existing_files_are_preserved(self):
        pre=json.loads((ROOT/'results/report_package_v1/verification/PRE_REPORT_MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(len(pre['protected_files_sha256']),243)
        for rel,h in pre['protected_files_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),h,rel)

    def test_exports_are_labeled_sourced_reproducible_and_confined(self):
        from tsn_sim.report_package_v1 import write_results
        scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            out=write_results(ROOT,self.report,outdir=tmp)
            first={p.name:p.read_bytes() for p in out.iterdir()}
            self.assertEqual(len(first),12)
            write_results(ROOT,self.report,outdir=tmp)
            self.assertEqual(first,{p.name:p.read_bytes() for p in out.iterdir()})
            for p in out.glob('*.csv'):
                with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
                self.assertTrue(rows,p.name)
                self.assertTrue(all(r['research_status']=='EXPLORATORY_NOT_FINAL' and r['source_file'] and r['units'] and r['calculation'] for r in rows))
            with self.assertRaises(ValueError):
                write_results(ROOT,self.report,outdir=ROOT/'results/scientific_review')

    def test_linked_output_is_rejected_before_writing(self):
        from tsn_sim.report_package_v1 import write_results
        scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            base=Path(tmp);out=base/'out';out.mkdir()
            target=base/'untouched.txt';target.write_text('known sentinel',encoding='utf-8')
            os.link(target,out/'COMPARISON_EXPLORATORY.csv')
            with self.assertRaises(ValueError):
                write_results(ROOT,self.report,outdir=out)
            self.assertEqual(target.read_text(encoding='utf-8'),'known sentinel')


if __name__=='__main__':
    unittest.main()
