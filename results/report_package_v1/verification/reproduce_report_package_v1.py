"""EXPLORATORY_NOT_FINAL: verify frozen-source report extraction only."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid
import zipfile

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/report_package_v1/verification'
PACKAGE=Path('results/report_package_v1')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def target(name):
    p=OUT/name
    if p.is_symlink() or (p.exists() and p.stat().st_nlink>1):
        raise ValueError('linked verification target')
    if not p.resolve().is_relative_to(OUT.resolve()):
        raise ValueError('verification target outside new package')
    return p


def execute(logname,args,cwd=ROOT):
    result=subprocess.run([sys.executable,'-B',*args],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    target(logname).write_bytes(result.stdout)
    if result.returncode:
        raise RuntimeError('verification failed: '+logname)
    return result.stdout.decode('utf-8',errors='replace')


def outputs(root):
    return {p.name:sha(p) for p in sorted((root/PACKAGE).iterdir()) if p.suffix in ('.json','.csv')}


def main():
    protected=json.loads((OUT/'PRE_REPORT_MANIFEST.json').read_text(encoding='utf-8'))['protected_files_sha256']
    assert len(protected)==243
    assert all(sha(ROOT/rel)==h for rel,h in protected.items())
    # Archive exactly the pre-report protected bytes; never include tmp/backups.
    snapshot=target('PRE_REPORT_SNAPSHOT.zip')
    with zipfile.ZipFile(snapshot,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for rel in sorted(protected):
            blob=(ROOT/rel).read_bytes()
            info=zipfile.ZipInfo(rel,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,blob)
    with zipfile.ZipFile(snapshot) as archive:
        assert sorted(archive.namelist())==sorted(protected)
        assert all(hashlib.sha256(archive.read(rel)).hexdigest()==h for rel,h in protected.items())
    execute('static_validation.log',['tests/validate_inputs.py','--root','.'])
    execute('E2_input_validation.log',['-m','tsn_sim.e2_data','validate','--root','.'])
    execute('report_run1.log',['-m','tsn_sim.report_package_v1','--root','.'])
    first=outputs(ROOT)
    assert len(first)==12
    execute('report_run2.log',['-m','tsn_sim.report_package_v1','--root','.'])
    second=outputs(ROOT)
    assert first==second
    scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
    cold=(scratch/('report_clean_'+uuid.uuid4().hex[:8])).resolve()
    assert cold.is_relative_to(scratch.resolve())

    def ignore(directory,names):
        excluded={n for n in names if n in ('tmp','__pycache__','.git')}
        if Path(directory)==ROOT/'results':
            excluded.add('report_package_v1')
        return excluded

    shutil.copytree(ROOT,cold,ignore=ignore)
    cold_ver=cold/PACKAGE/'verification';cold_ver.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(OUT/'PRE_REPORT_MANIFEST.json',cold_ver/'PRE_REPORT_MANIFEST.json')
    tests=execute('clean_full_tests.log',['-m','unittest','discover','-s','tests','-p','test_*.py','-v'],cold)
    count=re.search(r'Ran (\d+) tests',tests)
    assert count and int(count.group(1))==233 and tests.rstrip().endswith('OK')
    execute('clean_report_run.log',['-m','tsn_sim.report_package_v1','--root','.'],cold)
    assert outputs(cold)==first
    assert all(sha(cold/rel)==h for rel,h in protected.items())
    assert all(sha(ROOT/rel)==h for rel,h in protected.items())
    result={'research_status':'EXPLORATORY_NOT_FINAL','status':'PASS',
        'research_approval_granted':False,'new_simulation_results_created':False,
        'protected_file_count':243,'protected_file_mismatches':[],
        'snapshot_file':'PRE_REPORT_SNAPSHOT.zip','snapshot_sha256':sha(snapshot),
        'snapshot_entries_verified':243,'output_count':12,'run1_sha256':first,'run2_sha256':second,
        'clean_copy_sha256':outputs(cold),'clean_copy_path':str(cold),'clean_tests_total':233,
        'clean_copy_policy':'All frozen sources retained; report outputs/tmp/cache excluded; current code/tests copied.',
        'old_result_writers_called':False,'report_extraction_only':True,
        'test_scope_note':'Existing unit tests may simulate toy/frozen cases in memory; report extraction never calls simulation.',
        'clean_test_summary':tests.splitlines()[-4:]}
    target('REPRODUCIBILITY_REPORT_PACKAGE.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','protected':243,'outputs':12,'clean_tests':233,'snapshot_entries_verified':243}))


if __name__=='__main__':
    main()
