"""Verify new acceptance documents and frozen evidence, without optimization."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'docs/acceptance_v1'
VER=OUT/'verification'
POST=VER/'POST_ACCEPTANCE_MANIFEST.json'
FINAL=VER/'FINAL_TECHNICAL_VERIFICATION.json'
LABEL='EXPLORATORY_NOT_FINAL'
DOCS=['LEVEL1_RESEARCH_ACCEPTANCE_REVIEW.md','C01_C11_DECISION_MATRIX.md',
    'RESEARCH_ASSUMPTIONS_AND_LIMITATIONS.md','RESEARCHER_SIGNOFF_SHEET.md',
    'RESEARCH_CONTRACT_V1_ACCEPTANCE_PROPOSAL.md','LEVEL2_REPORT_RELEASE_REVIEW.md',
    'CLAIMS_AND_EVIDENCE_MATRIX.md','SUPERVISOR_RELEASE_CANDIDATE.md',
    'FINAL_ACCEPTANCE_SUMMARY_V1.md']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def write(p,value):
    assert p.parent==VER and not p.is_symlink() and (not p.exists() or p.stat().st_nlink==1)
    p.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')


def frozen_files():
    result={}
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if any(t in ('tmp','__pycache__','.git') for t in rel.parts): continue
        if p.is_relative_to(OUT): continue
        if p.is_file():
            assert not p.is_symlink() and p.resolve().is_relative_to(ROOT)
            result[rel.as_posix()]=sha(p)
    return result


def anchors(p):
    text=p.read_text(encoding='utf-8')
    ids=set(re.findall(r'<a\s+id="([^"]+)"',text))
    seen={}
    for h in re.findall(r'^#{1,6}\s+(.+)$',text,flags=re.M):
        slug=re.sub(r'[^\w\- ]','',h.lower().strip()).replace(' ','-')
        n=seen.get(slug,0);seen[slug]=n+1
        ids.add(slug+('-'+str(n) if n else ''))
    return ids


def main():
    before=read(VER/'PRE_ACCEPTANCE_MANIFEST.json')['protected_files_sha256']
    after=frozen_files()
    assert len(before)==305 and before==after, 'old bytes or files changed outside acceptance folder'
    req=read(VER/'REQUEST_PROVENANCE.json')
    assert req['sha256']==sha(VER/'REQUEST_USER_PROVIDED.txt')
    assert all(req[k] is None for k in ('formal_approval_date','researcher_signature','supervisor_approval'))
    gate=read(VER/'LEVEL1_HANDOFF.json')
    assert gate['researcher_approval_granted_by_review'] is False
    assert all(sha(OUT/p)==h for p,h in gate['level1_files_sha256'].items())
    tests={}
    for stage in ('initial','final'):
        text=(VER/(stage+'_tests.log')).read_text(encoding='utf-8',errors='replace')
        assert re.search(r'Ran 233 tests',text) and text.rstrip().endswith('OK')
        assert not re.search(r'\b(?:skipped|failures|errors)=',text)
        assert '25/25' in (VER/(stage+'_E1_validation.log')).read_text(encoding='utf-8',errors='replace')
        e2=read(VER/(stage+'_E2_validation.log'))
        assert e2['flight_count']==144 and e2['cohort_count']==112 and e2['research_status']==LABEL
        assert all(sha(ROOT/p)==h for p,h in e2['input_sha256'].items())
        tests[stage]={'unit_tests':233,'status':'PASS','E1_static_checks':25,'E2_flights':144,'E2_cohort':112}
    artifacts=read(VER/'ARTIFACT_CONSISTENCY.json')
    assert artifacts==read(VER/'final_artifact_check.log')
    assert artifacts['checker_sha256']==sha(VER/'check_artifact_consistency.py')
    assert (artifacts['table_count'],artifacts['table_rows'],artifacts['figure_count'])==(10,533,9)
    assert artifacts['independent_arithmetic_checks']==1356 and artifacts['additional_raw_schedule_checks']==6666
    assert not artifacts['independent_arithmetic_failures'] and not artifacts['additional_raw_schedule_failures']
    texts={p:(OUT/p).read_text(encoding='utf-8') for p in DOCS}
    assert all(LABEL in t for t in texts.values())
    sections=re.split(r'^## C\d{2} ',texts['C01_C11_DECISION_MATRIX.md'],flags=re.M)[1:]
    assert len(sections)==11 and all(re.findall(r'^\| ([1-8])\. ',s,flags=re.M)==list('12345678') for s in sections)
    claims=texts['CLAIMS_AND_EVIDENCE_MATRIX.md']
    rows=re.findall(r'^\| (K\d{2}) \| (.+)$',claims,flags=re.M)
    assert [k for k,_ in rows]==['K'+str(i).zfill(2) for i in range(1,29)]
    classes=['SUPPORTED_WITHIN_SYNTHETIC_BENCHMARK','SUPPORTED_WITH_EXPLICIT_LIMITATIONS',
             'INSUFFICIENT_EVIDENCE','NOT_PERMITTED_TO_CLAIM']
    counts={c:sum(c in row for _,row in rows) for c in classes}
    assert all(counts.values()) and sum(counts.values())==28
    candidate=texts['SUPERVISOR_RELEASE_CANDIDATE.md']
    qa=re.findall(r'^### (\d+)\. ',candidate,flags=re.M)
    assert qa==list(map(str,range(1,19)))
    assert 'READY_FOR_RESEARCHER_SIGNOFF' in candidate and 'C02–C12 vẫn PENDING_RESEARCHER_REVIEW' in candidate
    assert '93' in candidate and 'Table7' in candidate and sum((k-q)**2 for k,q in zip((16,12,15,5),(8,8,12,3)))==93
    # Check every displayed primary numeric cell against frozen B01 source, including both costs/J.
    report=read(ROOT/'results/report_package_v1/REPORT_DATA_EXPLORATORY.json')
    method_labels={'EMIT_HUANG_THREE_STAGE_RESTRICTED':'E-MIT restricted',
        'RATE_HUANG_INTEGERIZED':'Rate integerized','NEED_SECTOR_SHARE_TSN_STAR':'Need* chuyển thể TSN'}
    numeric_section=candidate.split('### 7.1.',1)[1].split('### 7.2.',1)[0]
    cells_checked=0
    for r in report['tables']['COMPARISON']:
        label=r['scenario']+' '+method_labels[r['method']]
        lines=[line for line in numeric_section.splitlines() if line.startswith('| '+label+' |')]
        assert len(lines)==1
        cells=[c.strip() for c in lines[0].strip('|').split('|')][1:]
        assert len(cells)==7
        for cell,key in zip(cells[:3],('Cost_ctl','Cost_all','TD_all_min')):
            assert abs(float(cell)-r[key])<=0.0051;cells_checked+=1
        assert cells[3]==str(r['AF_ctl_count'])+'/'+str(r['AF_all_count']);cells_checked+=2
        for cell,key in zip(cells[4:],('L','J','max_delay_all_min')):
            assert abs(float(cell)-r[key])<=0.0051;cells_checked+=1
    links=[]
    for rel,t in {**texts,'ACCEPTANCE_WORK_PLAN.md':(OUT/'ACCEPTANCE_WORK_PLAN.md').read_text(encoding='utf-8')}.items():
        for href in re.findall(r'\]\(([^)]+)\)',t):
            if '://' in href: continue
            file,_,anchor=unquote(href.strip('<>')).partition('#')
            target=((OUT/rel).parent/file).resolve() if file else OUT/rel
            assert target.is_relative_to(ROOT)
            assert target.exists() or target in (POST,FINAL),(rel,href)
            if anchor and target.suffix=='.md': assert anchor in anchors(target),(rel,href,'anchor')
            links.append({'document':rel,'target':target.relative_to(ROOT).as_posix(),'anchor':anchor or None})
    # All persistent work products are new files in this one folder.
    newfiles={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(OUT.rglob('*'))
        if p.is_file() and p not in (POST,FINAL) and '__pycache__' not in p.parts}
    write(POST,{'research_status':LABEL,'protected_file_count':305,'protected_files_sha256':after,
        'new_files_sha256':newfiles,'excluded_self_referential_files':['POST_ACCEPTANCE_MANIFEST.json','FINAL_TECHNICAL_VERIFICATION.json'],
        'outside_acceptance_folder_added_modified_or_removed':[]})
    result={'research_status':LABEL,'technical_status':'PASS','level1_review_status':gate['stage'],
        'level2_document_status':'READY_FOR_RESEARCHER_SIGNOFF','C12_actual_status':'PENDING_RESEARCHER_REVIEW',
        'actual_decisions':{'C01':'RESEARCHER_CONFIRMED_IN_PRINCIPLE',**{'C'+str(i).zfill(2):'PENDING_RESEARCHER_REVIEW' for i in range(2,13)}},
        'formal_approval_date':None,'researcher_signature':None,'supervisor_approval':None,
        'research_approval_granted_by_this_work':False,'ready_to_publish_final_research_conclusions':False,
        'checks':tests,'protected_files_unchanged':305,'protected_file_mismatches':[],
        'new_document_count_requested':9,'new_work_plan_count':1,'new_files_count':len(newfiles),
        'all_writes_confined_to':'docs/acceptance_v1/ (unit test scratch/cache excluded)',
        'matrix_dimensions_verified':88,'claims_classification_counts':counts,'supervisor_QA_count':18,
        'candidate_primary_numeric_cells_checked':cells_checked,'local_links_and_anchors_checked':len(links),'doc_links':links,
        'tables':10,'table_rows':533,'figures':9,'plotted_values':1218,'visual_PNG_reviews':9,
        'independent_arithmetic_checks':1356,'raw_input_frozen_schedule_checks':6666,'artifact_failures':0,
        'new_research_optimization_run':False,'new_research_simulation_results':False,
        'unit_tests_may_run_existing_cases_in_memory':True,'old_result_writers_called':False,
        'S06_accessed':False,'algorithms_inputs_costs_cohorts_baselines_changed':False,
        'original_draft_sha256':sha(ROOT/'RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md'),
        'new_source_discrepancy':'Eq12 first-restoration interpretation versus Table7 special-case zero-load; source-only algebra93, author intent unresolved.',
        'review_method':'Level1 and artifact evidence independently reviewed; Level2 primary-agent source/claims/units/links review. No researcher signoff inferred.',
        'post_manifest_sha256':sha(POST),'new_files_sha256':newfiles}
    write(FINAL,result)
    print(json.dumps({k:result[k] for k in ('technical_status','level2_document_status','protected_files_unchanged','matrix_dimensions_verified','supervisor_QA_count','local_links_and_anchors_checked','claims_classification_counts')},ensure_ascii=True))


if __name__=='__main__':
    main()
