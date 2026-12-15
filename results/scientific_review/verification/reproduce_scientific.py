"""EXPLORATORY_NOT_FINAL: verify new scientific outputs, never rewrite old ones."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'results/scientific_review/verification'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(logname,args,cwd=ROOT):
    result = subprocess.run([sys.executable,'-B',*args],cwd=cwd,
                            stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    target = OUT/logname
    if target.is_symlink() or (target.exists() and target.stat().st_nlink>1):
        raise ValueError('linked verification log target')
    assert target.resolve().is_relative_to(OUT.resolve())
    target.write_bytes(result.stdout)
    if result.returncode:
        raise RuntimeError('verification command failed: '+logname)
    return result.stdout.decode('utf-8',errors='replace')


def output_hashes(root):
    return {p.name:digest(p) for p in sorted((root/'results/scientific_review').iterdir())
            if p.suffix in ('.csv','.json')}


def main():
    manifest=json.loads((OUT/'PRE_SCIENTIFIC_MANIFEST.json').read_text(encoding='utf-8'))
    protected=manifest['protected_files_sha256']
    assert len(protected)==185
    assert all(digest(ROOT/rel)==h for rel,h in protected.items())
    execute('static_validation.log',['tests/validate_inputs.py','--root','.'])
    execute('E2_input_validation.log',['-m','tsn_sim.e2_data','validate','--root','.'])
    execute('scientific_run1.log',['-m','tsn_sim.research_scientific','--root','.'])
    first=output_hashes(ROOT)
    assert len(first)==14
    execute('scientific_run2.log',['-m','tsn_sim.research_scientific','--root','.'])
    second=output_hashes(ROOT)
    assert first==second
    scratch=ROOT/'tmp/test_scratch';scratch.mkdir(parents=True,exist_ok=True)
    cold=(scratch/('scientific_clean_'+uuid.uuid4().hex[:8])).resolve()
    assert cold.is_relative_to(scratch.resolve())

    def ignore(directory,names):
        excluded={n for n in names if n in ('tmp','__pycache__','.git')}
        if Path(directory)==ROOT/'results':
            excluded.add('scientific_review')
        return excluded

    shutil.copytree(ROOT,cold,ignore=ignore)
    cold_ver=cold/'results/scientific_review/verification'
    cold_ver.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(OUT/'PRE_SCIENTIFIC_MANIFEST.json',cold_ver/'PRE_SCIENTIFIC_MANIFEST.json')
    tests=execute('clean_full_tests.log',['-m','unittest','discover','-s','tests','-p','test_*.py','-v'],cold)
    execute('clean_scientific_run.log',['-m','tsn_sim.research_scientific','--root','.'],cold)
    assert output_hashes(cold)==first
    assert all(digest(cold/rel)==h for rel,h in protected.items())
    assert all(digest(ROOT/rel)==h for rel,h in protected.items())
    result={'research_status':'EXPLORATORY_NOT_FINAL','status':'PASS',
        'protected_file_count':len(protected),'protected_file_mismatches':[],
        'output_count':len(first),'run1_sha256':first,'run2_sha256':second,
        'clean_copy_sha256':output_hashes(cold),'clean_copy_path':str(cold),
        'clean_copy_policy':'retain all frozen old E1/E2/audit sources, exclude new scientific outputs and tmp',
        'clean_test_summary':tests.splitlines()[-4:],
        'old_result_writers_called':False}
    target=OUT/'REPRODUCIBILITY_SCIENTIFIC.json'
    assert not target.is_symlink() and (not target.exists() or target.stat().st_nlink==1)
    target.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','protected':len(protected),'outputs':len(first),
                      'clean_test_summary':result['clean_test_summary']},ensure_ascii=True))


if __name__=='__main__':
    main()
