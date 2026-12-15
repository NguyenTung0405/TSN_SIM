"""Regression tests for independent input validator, with destructive edits only to temporary copies."""
import csv, json, shutil, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from validate_inputs import check

class TestTSNInput(unittest.TestCase):
    def setUp(self):
        original=Path(__file__).resolve().parents[1]
        # Keep destructive test copies inside the sole authorized workspace.
        # Exclude scratch/output trees to avoid recursively copying this copy.
        scratch=original/'tmp'/'test_scratch'
        scratch.mkdir(parents=True,exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=scratch)
        self.root=Path(self.temp.name)/'TSN_SIM'
        shutil.copytree(original,self.root,
                        ignore=shutil.ignore_patterns('__pycache__','tmp','results'))
    def tearDown(self):self.temp.cleanup()
    def table(self,name):
        p=self.root/'data'/name
        with p.open(encoding='utf-8-sig',newline='') as f:
            dr=csv.DictReader(f); rows=list(dr); fields=dr.fieldnames
        return p,fields,rows
    def write(self,p,fields,rows):
        with p.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    def assert_bad(self,key):
        r=check(self.root)
        self.assertEqual(r['status'],'FAIL_STATIC_CORE')
        self.assertIn(key,[e.split(':')[0] for e in r['errors']])
    def test_baseline_valid(self):
        r=check(self.root)
        self.assertEqual(r['errors'],[])
        self.assertEqual(r['summary']['flights'],144)
    def test_duplicate_id_rejected(self):
        p,fields,rows=self.table('flights_E1_timing_provisional_144.csv')
        rows[1]['flight_id']=rows[0]['flight_id'];self.write(p,fields,rows)
        self.assert_bad('F01')
    def test_outside_period_rejected(self):
        p,fields,rows=self.table('flights_E1_timing_provisional_144.csv')
        rows[0]['requested_admission_min']='65.5';self.write(p,fields,rows)
        self.assert_bad('F04')
    def test_period_gap_rejected(self):
        p,fields,rows=self.table('capacity_by_period.csv')
        rows[3]['start_min']='185';self.write(p,fields,rows)
        self.assert_bad('T03')
    def test_shared_budget_rejected(self):
        p=self.root/'config'/'scenario.json'
        js=json.loads(p.read_text());js['shared_budget_g4_g5_per_period']=9;p.write_text(json.dumps(js))
        self.assert_bad('G07')
    def test_wrong_group_demand_rejected(self):
        p,fields,rows=self.table('flights_E1_timing_provisional_144.csv')
        rows[0]['group_id']='G4';rows[0]['research_gate_id']='M_G4';self.write(p,fields,rows)
        self.assert_bad('F06')
    def test_undisclosed_time_change_rejected(self):
        p,fields,rows=self.table('flights_E1_timing_provisional_144.csv')
        rows[0]['requested_admission_min']='5.6';self.write(p,fields,rows)
        self.assert_bad('F08')
if __name__=='__main__':unittest.main()
