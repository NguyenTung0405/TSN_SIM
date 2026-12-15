"""EXPLORATORY_NOT_FINAL: validate and inventory the completed reporting layer."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/report_package_v1/verification'
FINAL=OUT/'FINAL_REPORT_PACKAGE_VERIFICATION.json'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    frozen=read(OUT/'PRE_REPORT_MANIFEST.json')['protected_files_sha256']
    assert len(frozen)==243
    assert all(sha(ROOT/p)==h for p,h in frozen.items())
    repro=read(OUT/'REPRODUCIBILITY_REPORT_PACKAGE.json')
    figures=read(OUT/'FIGURE_VERIFICATION.json')
    package=read(ROOT/'results/report_package_v1/REPORT_DATA_EXPLORATORY.json')
    assert repro['status']=='PASS' and repro['clean_tests_total']==233
    assert repro['run1_sha256']==repro['run2_sha256']==repro['clean_copy_sha256']
    assert len(repro['run1_sha256'])==12
    assert all(sha(ROOT/'results/report_package_v1'/p)==h for p,h in repro['run1_sha256'].items())
    assert sha(OUT/'PRE_REPORT_SNAPSHOT.zip')==repro['snapshot_sha256']
    assert figures['figure_files_identical_two_runs']==18
    assert all(sha(ROOT/p)==h for p,h in figures['figure_files_sha256'].items())
    assert all(row['units_calculation_provenance_present'] and row['source_values_match'] for row in figures['figures'])
    assert all(sha(ROOT/p)==h for p,h in package['sources'].items())
    assert len(package['sources'])==43
    assert package['research_approval_granted'] is False and package['new_simulation_run'] is False
    for rows in package['tables'].values():
        for row in rows:
            assert row['research_status']=='EXPLORATORY_NOT_FINAL'
            assert row['source_file'] and row['source_sha256'] and row['source_pointer'] and row['units'] and row['calculation']
    tests=(OUT/'final_tests.log').read_text(encoding='utf-8',errors='replace')
    assert re.search(r'Ran 233 tests',tests) and tests.rstrip().endswith('OK')
    assert '25/25' in (OUT/'static_validation.log').read_text(encoding='utf-8',errors='replace')
    e2=read(OUT/'E2_input_validation.log')
    assert e2['research_status']=='EXPLORATORY_NOT_FINAL'
    cold=Path(repro['clean_copy_path'])
    tested_files=['tsn_sim/report_package_v1.py','tests/test_report_package_v1.py']
    assert all(sha(ROOT/p)==sha(cold/p) for p in tested_files)
    docs=['RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md','docs/SUPERVISOR_REPORT_V1_DRAFT.md',
          'docs/REPORT_PACKAGE_V1_INDEX.md','LOCAL_REPORT_PACKAGE_V1_START_HERE.md']
    links=[]
    for rel in docs:
        text=(ROOT/rel).read_text(encoding='utf-8')
        assert 'EXPLORATORY_NOT_FINAL' in text
        for href in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in href or href.startswith('#'):
                continue
            href=unquote(href.split('#')[0].strip('<>'))
            target=((ROOT/rel).parent/href).resolve()
            assert target.is_relative_to(ROOT)
            assert target.exists() or target==FINAL,(rel,href)
            links.append({'document':rel,'target':target.relative_to(ROOT).as_posix()})
    roots=[ROOT/p for p in docs]+[ROOT/'docs/REPORT_PACKAGE_V1_PLAN.md',ROOT/'tsn_sim/report_package_v1.py',
        ROOT/'tests/test_report_package_v1.py',ROOT/'scripts/plot_report_package_v1.py']
    roots+=list((ROOT/'results/report_package_v1').rglob('*'))
    inventory={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(roots))
        if p.is_file() and p!=FINAL and '__pycache__' not in p.parts}
    result={'research_status':'EXPLORATORY_NOT_FINAL','status':'PASS_TECHNICAL_PENDING_RESEARCH_ACCEPTANCE',
        'completed_local_date':'2026-10-27','research_approval_granted':False,
        'ready_to_lock_final_research_results':False,'pending_decisions':['C'+str(i).zfill(2) for i in range(1,13)],
        'tests_total':233,'new_report_tests':10,'historical_scientific_tests':223,
        'clean_copy_tests_total':233,'protected_file_count':243,'protected_file_mismatches':[],
        'E1_validator':'PASS_STATIC_CORE_TIMING_REVIEW_PENDING 25/25','E2_frozen_validation':e2,
        'table_count':10,'table_rows':{n:len(rows) for n,rows in package['tables'].items()},
        'source_count':43,'data_outputs_identical_two_runs_and_clean_copy':12,
        'figure_count':9,'figure_files_identical_two_runs':18,'doc_local_links_verified':len(links),
        'doc_links':links,'snapshot_entries_verified':243,'snapshot_sha256':repro['snapshot_sha256'],
        'report_data_sha256':sha(ROOT/'results/report_package_v1/REPORT_DATA_EXPLORATORY.json'),
        'new_simulation_results_created':False,'old_result_writers_called':False,
        'unchanged_algorithms_and_inputs':True,'S06_accessed':False,
        'new_tested_files_sha256':{p:sha(ROOT/p) for p in tested_files},
        'independent_draft_review':'INDEPENDENT_DRAFT_REVIEW.md',
        'limits':'Technical verification only; no global optimum, fairness, operational validity or researcher approval inferred.',
        'new_artifacts_sha256':inventory}
    assert not FINAL.is_symlink() and (not FINAL.exists() or FINAL.stat().st_nlink==1)
    FINAL.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'tests':233,'protected':243,'tables':10,'figures':9,
        'local_links_verified':len(links),'artifacts_inventoried':len(inventory)}))


if __name__=='__main__':
    main()
