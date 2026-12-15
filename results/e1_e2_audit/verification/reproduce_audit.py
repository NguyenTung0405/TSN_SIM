"""EXPLORATORY_NOT_FINAL: reproducibility without rewriting E1/E2 outputs.

Run from this TSN_SIM: python -B results/e1_e2_audit/verification/reproduce_audit.py
The clean copy retains frozen E1/E2 reports because the audit reads them as
source evidence. New audit outputs and test scratch are excluded from copying.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'results/e1_e2_audit/verification'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(name, args, cwd=ROOT):
    result = subprocess.run([sys.executable,'-B',*args],cwd=cwd,
                            stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    path = OUT/name
    if path.is_symlink() or (path.exists() and path.stat().st_nlink>1):
        raise ValueError('linked verification log target')
    assert path.resolve().is_relative_to(OUT.resolve())
    path.write_bytes(result.stdout)
    if result.returncode:
        raise RuntimeError('verification failed: '+name)
    return result.stdout.decode('utf-8',errors='replace')


def outputs(root):
    base = root/'results/e1_e2_audit'
    return {p.name:sha(p) for p in sorted(base.iterdir()) if p.suffix in ('.json','.csv')}


def main():
    manifest = json.loads((OUT/'PRE_AUDIT_MANIFEST.json').read_text(encoding='utf-8'))
    protected = manifest['protected_files_sha256']
    assert len(protected)==133
    assert all(sha(ROOT/rel)==expected for rel,expected in protected.items())
    execute('static_validation.log',['tests/validate_inputs.py','--root','.'])
    execute('E2_input_validation.log',['-m','tsn_sim.e2_data','validate','--root','.'])
    execute('audit_run1.log',['-m','tsn_sim.research_audit','--root','.'])
    first = outputs(ROOT)
    assert len(first)==14
    execute('audit_run2.log',['-m','tsn_sim.research_audit','--root','.'])
    second = outputs(ROOT)
    assert first==second
    scratch = ROOT/'tmp/test_scratch'
    scratch.mkdir(parents=True,exist_ok=True)
    cold = (scratch/('E1_E2_audit_clean_'+uuid.uuid4().hex[:8])).resolve()
    assert cold.is_relative_to(scratch.resolve())

    def ignore(directory,names):
        ignored = {name for name in names if name in ('tmp','__pycache__','.git')}
        if Path(directory)==ROOT/'results':
            ignored.add('e1_e2_audit')
        return ignored

    shutil.copytree(ROOT,cold,ignore=ignore)
    cold_verification = cold/'results/e1_e2_audit/verification'
    cold_verification.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(OUT/'PRE_AUDIT_MANIFEST.json',cold_verification/'PRE_AUDIT_MANIFEST.json')
    tests = execute('clean_full_tests.log',['-m','unittest','discover','-s','tests','-p','test_*.py','-v'],cold)
    execute('clean_audit_run.log',['-m','tsn_sim.research_audit','--root','.'],cold)
    assert outputs(cold)==first
    assert all(sha(cold/rel)==expected for rel,expected in protected.items())
    assert all(sha(ROOT/rel)==expected for rel,expected in protected.items())
    report = {'research_status':'EXPLORATORY_NOT_FINAL','status':'PASS',
        'protected_file_count':len(protected),'protected_file_mismatches':[],
        'audit_output_count':len(first),'run1_sha256':first,'run2_sha256':second,
        'clean_copy_sha256':outputs(cold),'clean_copy_path':str(cold),
        'clean_copy_policy':'retain frozen E1/E2 evidence; exclude new audit outputs and tmp',
        'clean_test_summary':tests.splitlines()[-4:],
        'scope':'No existing runner writer invoked; current E1/E2 reports recomputed in memory and compared byte-exact'}
    path = OUT/'REPRODUCIBILITY_AUDIT.json'
    assert not path.is_symlink() and (not path.exists() or path.stat().st_nlink==1)
    path.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','protected':len(protected),'outputs':len(first),
                      'clean_test_summary':report['clean_test_summary']},ensure_ascii=True))


if __name__=='__main__':
    main()
