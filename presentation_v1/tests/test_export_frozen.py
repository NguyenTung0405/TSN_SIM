"""Source equality, fail-closed integrity and write-boundary tests for presentation."""
import ast
import importlib
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[2]
REPORT='results/report_package_v1/REPORT_DATA_EXPLORATORY.json'
METHODS=('EMIT_HUANG_THREE_STAGE_RESTRICTED','RATE_HUANG_INTEGERIZED','NEED_SECTOR_SHARE_TSN_STAR')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


class TestFrozenExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=load(ROOT/REPORT)
        cls.manifest=load(ROOT/'docs/benchmark_v1/BENCHMARK_MANIFEST.json')
        cls.scratch=ROOT/'tmp/test_scratch'
        cls.scratch.mkdir(parents=True,exist_ok=True)
        assert cls.scratch.resolve().is_relative_to(ROOT.resolve())

    def module(self):
        return importlib.import_module('presentation_v1.export_frozen')

    def test_export_module_is_available(self):
        self.assertIsNotNone(importlib.util.find_spec('presentation_v1.export_frozen'),'frozen presentation exporter has not been implemented')

    def test_exactly_six_reference_cases_and_three_named_methods(self):
        payload=self.module().build_payload(ROOT)
        self.assertEqual(len(payload['cases']),6)
        self.assertEqual([m['id'] for m in payload['methods']],list(METHODS))
        self.assertEqual({(c['scenario'],c['method']) for c in payload['cases']},{(s,m) for s in ('E1','E2') for m in METHODS})
        self.assertFalse(any('LITERAL' in c['method'] for c in payload['cases']))

    def test_all_display_rows_are_exact_copies_of_frozen_tables(self):
        payload=self.module().build_payload(ROOT)
        names={'group_periods':'GROUP_PERIODS','groups':'FAIRNESS_GROUPS','group_recovery':'RECOVERY_GROUP','utilization':'UTILIZATION'}
        for c in payload['cases']:
            same=lambda row:(row['scenario'],row['method'])==(c['scenario'],c['method'])
            self.assertEqual(c['metrics'],next(row for row in self.report['tables']['COMPARISON'] if same(row)))
            self.assertEqual(c['recovery'],next(row for row in self.report['tables']['RECOVERY_SECTOR'] if same(row)))
            for key,table in names.items():
                self.assertEqual(c[key],[row for row in self.report['tables'][table] if same(row)],key)
            source=next(row for row in self.report['primary'] if same(row))
            self.assertEqual(c['sector_periods'],source['sector_periods'])
            self.assertEqual(c['stage1_totals'],source['stage1_totals'])

    def test_period_grid_and_scopes_are_complete(self):
        for c in self.module().build_payload(ROOT)['cases']:
            self.assertEqual(len(c['group_periods']),60)
            self.assertEqual({(p['group_id'],p['period_id']) for p in c['group_periods']},{(g,j) for g in ('G1','G2','G3','G4','G5') for j in range(12)})
            self.assertEqual(len(c['sector_periods']),12)
            self.assertEqual(c['metrics']['cohort_count'],113 if c['scenario']=='E1' else 112)
            self.assertEqual(c['metrics']['flights_all'],144)
            self.assertEqual(c['metrics']['beta'],1)

    def test_e2_zero_quota_and_burden_remain_visible(self):
        c=next(c for c in self.module().build_payload(ROOT)['cases'] if c['scenario']=='E2' and c['method']==METHODS[0])
        for g,max_delay in [('G4',134),('G5',88)]:
            periods=[p for p in c['group_periods'] if p['group_id']==g and p['period_id'] in (2,3)]
            self.assertEqual([(p['quota'],p['admitted']) for p in periods],[(0,0),(0,0)])
            summary=next(p for p in c['groups'] if p['group_id']==g)
            self.assertEqual(summary['max_delay_all_min'],max_delay)
            self.assertEqual(summary['zero_quota_minutes_degraded'],120)
            self.assertIsNone(summary['quota_utilization_degraded'])

    def test_scenario_metadata_matches_current_v2_and_e2(self):
        p=self.module().build_payload(ROOT)
        self.assertEqual(p['scenario_definitions']['E1']['demand_by_group'],[4,4,4,3,3])
        self.assertEqual(p['scenario_definitions']['E2']['demand_by_group'],[5,5,5,2,1])
        for scenario,atr in [('E1',[4,3,3,3,3]),('E2',[5,4,4,2,1])]:
            d=p['scenario_definitions'][scenario]
            self.assertEqual(d['atr_by_group'],atr)
            self.assertEqual(d['group_caps'],[5,5,5,4,4])
            self.assertEqual(d['capacity_by_period'],[23,23,12,12]+[23]*8)
            self.assertEqual(d['aircraft_counts'],{'A320':128,'ATR72':16})
            self.assertEqual(d['period_minutes'],60)

    def test_sources_warnings_and_release_scope_are_preserved(self):
        p=self.module().build_payload(ROOT)
        self.assertEqual(p['benchmark_id'],self.manifest['benchmark_id'])
        self.assertEqual(p['research_status'],'EXPLORATORY_NOT_FINAL')
        self.assertEqual(p['release_scope'],'DRAFT_SUPERVISOR_DISCUSSION_ONLY')
        self.assertIn('E-MIT restricted không được chứng minh tối ưu toàn cục.',p['warnings'])
        self.assertIn('Không mô phỏng phân cách an toàn hoặc CTOT thực.',p['warnings'])
        self.assertEqual(set(p['sources']),{'report_data','scientific','audit'})
        for source in p['sources'].values():
            self.assertEqual(hashlib.sha256((ROOT/source['path']).read_bytes()).hexdigest(),source['sha256'])

    def test_deterministic_wrappers_hash_and_json_roundtrip(self):
        mod=self.module()
        with tempfile.TemporaryDirectory(dir=self.scratch) as tmp:
            out=Path(tmp)
            result=mod.export_frozen(ROOT,out)
            first={p.name:p.read_bytes() for p in out.iterdir()}
            mod.export_frozen(ROOT,out)
            self.assertEqual(first,{p.name:p.read_bytes() for p in out.iterdir()})
            self.assertEqual(set(first),{'frozen-data.js','snapshot-info.js'})
            data=first['frozen-data.js'].decode('utf-8')
            self.assertTrue(data.startswith('export default ') and data.endswith(';\n'))
            self.assertEqual(json.loads(data[len('export default '):-2]),mod.build_payload(ROOT))
            info=first['snapshot-info.js'].decode('utf-8')
            manifest=json.loads(info[len('export default '):-2])
            self.assertEqual(manifest['data_sha256'],hashlib.sha256(first['frozen-data.js']).hexdigest())
            self.assertEqual(result['data_sha256'],manifest['data_sha256'])

    def test_old_source_output_path_is_rejected(self):
        with self.assertRaises(ValueError):
            self.module().export_frozen(ROOT,ROOT/'results/report_package_v1')

    def test_linked_output_is_rejected_without_partial_writes(self):
        mod=self.module()
        with tempfile.TemporaryDirectory(dir=self.scratch) as tmp:
            base=Path(tmp);out=base/'out';out.mkdir()
            sentinel=base/'sentinel.txt';sentinel.write_text('untouched',encoding='utf-8')
            os.link(sentinel,out/'snapshot-info.js')
            with self.assertRaises(ValueError):mod.export_frozen(ROOT,out)
            self.assertEqual(sentinel.read_text(encoding='utf-8'),'untouched')
            self.assertFalse((out/'frozen-data.js').exists())

    def test_broken_reparse_metadata_is_rejected_without_following_target(self):
        # Windows junctions can have lstat metadata even if the destination is missing.
        with patch.object(Path,'exists',return_value=False),patch.object(Path,'is_symlink',return_value=False),patch.object(Path,'lstat',return_value=SimpleNamespace(st_file_attributes=0x400,st_nlink=1)):
            with self.assertRaises(ValueError):self.module()._reject_link(self.scratch/'missing-junction')

    def test_changed_source_in_internal_clone_is_rejected(self):
        mod=self.module()
        with tempfile.TemporaryDirectory(dir=self.scratch) as tmp:
            clone=Path(tmp)/'source';clone.mkdir()
            with zipfile.ZipFile(ROOT/'docs/benchmark_v1'/self.manifest['snapshot_file']) as z:
                for name in z.namelist():
                    target=(clone/name).resolve()
                    self.assertTrue(target.is_relative_to(clone.resolve()))
                    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(name))
            manifest=clone/'docs/benchmark_v1/BENCHMARK_MANIFEST.json'
            manifest.parent.mkdir(parents=True,exist_ok=True)
            manifest.write_bytes((ROOT/'docs/benchmark_v1/BENCHMARK_MANIFEST.json').read_bytes())
            target=clone/'data/e2/costs_E2_EXPLORATORY.csv'
            target.write_bytes(target.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'frozen source'):
                mod.build_payload(clone)

    def test_no_scientific_or_host_imports_and_all_frozen_bytes_unchanged(self):
        mod=self.module()
        tree=ast.parse(Path(mod.__file__).read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            names=[node.module or ''] if isinstance(node,ast.ImportFrom) else [n.name for n in node.names] if isinstance(node,ast.Import) else []
            self.assertFalse(any(n.startswith(('tsn_sim','beijing_emit')) for n in names))
        self.assertEqual(mod.verify_frozen(ROOT)['frozen_file_count'],346)
        for path,h in self.manifest['frozen_files_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),h,path)


if __name__=='__main__':unittest.main()
