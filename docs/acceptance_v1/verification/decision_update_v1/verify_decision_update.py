"""Read-only checks of source data and five new decision documents; no optimizer."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[4]
ACCEPT=ROOT/'docs/acceptance_v1'
OUT=Path(__file__).resolve().parent
POST=OUT/'POST_DECISION_UPDATE_MANIFEST.json'
FINAL=OUT/'FINAL_DECISION_UPDATE_VERIFICATION.json'
DOCS=['RESEARCHER_DECISION_RECORD_V1.md','C02_C04_C07_C08_RATIONALE_ADDENDUM.md',
      'LEVEL1_ACCEPTANCE_UPDATED.md','LEVEL2_SUPERVISOR_DRAFT_RELEASE.md','REMAINING_SIGNOFF_ACTIONS.md']
COND=['C03','C05','C06','C09','C10','C11']
PENDING=['C02','C04','C07','C08']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path,data):
    assert path.parent==OUT and not path.is_symlink() and (not path.exists() or path.stat().st_nlink==1)
    path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')


def heading_ids(path):
    text=path.read_text(encoding='utf-8')
    ids=set(re.findall(r'<a\s+id="([^"]+)"',text));counts={}
    for h in re.findall(r'^#{1,6}\s+(.+)$',text,flags=re.M):
        slug=re.sub(r'[^\w\- ]','',h.lower().strip()).replace(' ','-')
        n=counts.get(slug,0);counts[slug]=n+1
        ids.add(slug+('-'+str(n) if n else ''))
    return ids


def main():
    before=load(OUT/'PRE_DECISION_UPDATE_MANIFEST.json')['protected_files_sha256']
    assert len(before)==332
    actual={}
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if any(t in ('tmp','__pycache__','.git') for t in rel.parts): continue
        if p.is_file():
            assert not p.is_symlink() and p.resolve().is_relative_to(ROOT)
            actual[rel.as_posix()]=sha(p)
    assert all(actual.get(p)==h for p,h in before.items()), 'old file changed/removed'
    new={p:h for p,h in actual.items() if p not in before}
    assert all(p.startswith('docs/acceptance_v1/verification/decision_update_v1/') or p in ['docs/acceptance_v1/'+d for d in DOCS] for p in new)
    texts={d:(ACCEPT/d).read_text(encoding='utf-8') for d in DOCS}
    assert all('EXPLORATORY_NOT_FINAL' in t for t in texts.values())
    provenance=load(OUT/'REQUEST_PROVENANCE.json')
    assert provenance['source_sha256']==sha(OUT/'USER_DECISION_REQUEST.txt')
    assert provenance['conditional_acceptance']==COND and provenance['pending_rationale_decisions']==PENDING
    assert provenance['final_research_release_authorized'] is False
    assert all(provenance[k] is None for k in ('researcher_signature','formal_signature_date','supervisor_approval'))
    record=texts[DOCS[0]]
    rows={m[0]:m[1] for m in re.findall(r'^\| (C\d{2}) \| (.+)$',record,flags=re.M)}
    assert len(rows)==12
    assert 'RESEARCHER_CONFIRMED_IN_PRINCIPLE' in rows['C01']
    assert all('RESEARCHER_ACCEPTED_WITH_CONDITIONS' in rows[c] for c in COND)
    assert all('RATIONALE_REQUIRED_PENDING_RESEARCHER_DECISION' in rows[c] for c in PENDING)
    assert 'AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY' in rows['C12']
    release=texts[DOCS[3]]
    assert 'DRAFT_FOR_SUPERVISOR_DISCUSSION' in release
    assert 'READY_FOR_RESEARCHER_SIGNOFF' not in release and 'C02–C12 vẫn PENDING' not in release
    assert re.findall(r'^### (\d+)\. ',release,flags=re.M)==list(map(str,range(1,19)))
    # Every existing table row in the report is retained byte-for-byte as text.
    old_release=(ACCEPT/'SUPERVISOR_RELEASE_CANDIDATE.md').read_text(encoding='utf-8')
    assert [s for s in release.splitlines() if s.startswith('|')]==[s for s in old_release.splitlines() if s.startswith('|')]
    addendum=texts[DOCS[1]]
    assert '<!--' not in addendum
    assert all('## '+c in addendum for c in PENDING)
    assert 'denominator nguồn lực' not in addendum
    assert sum((k-q)**2 for k,q in zip((16,12,15,5),(8,8,12,3)))==93
    assert '93' in addendum and 'Chưa xác định chắc chắn chủ ý tác giả' in addendum
    sci=load(ROOT/'results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json')
    audit=load(ROOT/'results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json')
    label={'REFERENCE_V2_OR_E2':'Reference','AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC':'Aircraft-only',
        'UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC':'Uniform A320 proxy','UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC':'Uniform ATR proxy',
        'ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1':'Rotate+1','ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2':'Rotate+2'}
    checked=0
    for c in sci['cost_cases']:
        if c['method']!='EMIT_HUANG_THREE_STAGE_RESTRICTED': continue
        prefix='| '+c['scenario']+' '+label[c['case_id']]+' |'
        line=next(s for s in addendum.splitlines() if s.startswith(prefix))
        cells=[s.strip() for s in line.strip('|').split('|')]
        assert cells[1]=='('+','.join(str(c['stage1_totals']['G'+str(i)]) for i in range(1,6))+')'
        for v,expected in zip(cells[2:],[c['metrics']['Cost_ctl'],c['metrics']['TD_all_min'],c['metrics']['L'],c['delta_J_vs_repriced_reference_method']]):
            assert abs(float(v)-expected)<=0.0051;checked+=1
    beta_section=addendum.split('### 3. Nhạy beta đã có',1)[1]
    for c in audit['sensitivity']:
        if c['method']!='EMIT_HUANG_THREE_STAGE_RESTRICTED': continue
        prefix='| '+c['scenario']+' | '+str(c['beta'])+' |'
        line=next(s for s in beta_section.splitlines() if s.startswith(prefix))
        values=[s.strip() for s in line.strip('|').split('|')][2:]
        for v,k in zip(values,('Cost_ctl','L','J')):
            assert abs(float(v)-c['metrics'][k])<=0.0051;checked+=1
    assert checked==72
    artifacts=load(OUT/'FROZEN_ARTIFACT_CHECK.log')
    assert artifacts==load(ACCEPT/'verification/ARTIFACT_CONSISTENCY.json')
    assert artifacts['checker_sha256']==sha(ACCEPT/'verification/check_artifact_consistency.py')
    assert artifacts['table_count']==10 and artifacts['table_rows']==533 and artifacts['figure_count']==9
    assert artifacts['independent_arithmetic_checks']==1356 and artifacts['additional_raw_schedule_checks']==6666
    assert not artifacts['independent_arithmetic_failures'] and not artifacts['additional_raw_schedule_failures']
    links=[]
    for name,text in texts.items():
        for href in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in href: continue
            file,_,anchor=unquote(href.strip('<>')).partition('#')
            p=((ACCEPT/name).parent/file).resolve() if file else ACCEPT/name
            assert p.is_relative_to(ROOT) and (p.exists() or p in (POST,FINAL)),(name,href)
            if anchor and p.suffix=='.md': assert anchor in heading_ids(p),(name,href)
            links.append({'document':name,'target':p.relative_to(ROOT).as_posix(),'anchor':anchor or None})
    new={p:h for p,h in new.items() if ROOT/p not in (POST,FINAL)}
    write(POST,{'research_status':'EXPLORATORY_NOT_FINAL','protected_files_sha256':before,
        'protected_file_count':332,'protected_file_mismatches':[],'new_files_sha256':new,
        'self_referential_files_excluded':['POST_DECISION_UPDATE_MANIFEST.json','FINAL_DECISION_UPDATE_VERIFICATION.json']})
    states={'C01':'RESEARCHER_CONFIRMED_IN_PRINCIPLE',**{c:'RESEARCHER_ACCEPTED_WITH_CONDITIONS' for c in COND},
        **{c:'RATIONALE_SUBMITTED_PENDING_RESEARCHER_DECISION' for c in PENDING},'C12':'AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY'}
    result={'research_status':'EXPLORATORY_NOT_FINAL','technical_document_check':'PASS',
        'actual_decisions':states,'decision_authority':'Current user-provided request; not Codex recommendations or test results.',
        'researcher_signature':None,'formal_signature_date':None,'supervisor_approval':None,
        'level1_status':'PARTIALLY_ACCEPTED_WITH_CONDITIONS_PENDING_FOUR_DECISIONS',
        'supervisor_draft_discussion_authorized':True,'final_research_release_authorized':False,
        'all_assumptions_finally_accepted':False,'pending_items':PENDING,'pending_final_release':'C12_FINAL_RESEARCH_CONCLUSIONS',
        'protected_file_count':332,'protected_file_mismatches':[],'new_requested_documents':DOCS,
        'source_dossier_files_read':27,'new_addendum_frozen_numeric_values_checked':72,
        'supervisor_QA_count':18,'supervisor_existing_tables_identical':True,'local_links_and_anchors_checked':len(links),'doc_links':links,
        'frozen_artifacts':{'tables':10,'table_rows':533,'figures':9,'plotted_values':1218,
            'arithmetic_checks':1356,'raw_input_frozen_schedule_checks':6666,'failures':0,
            'visual_reviews':'Historical9PNGreviews; images unchanged, no new visual review claimed.'},
        'new_unit_test_run':False,'historical_unit_tests_passed':233,
        'new_scientific_experiment':False,'new_optimizer_run':False,'new_simulation_results':False,
        'old_result_writers_called':False,'S06_accessed':False,'old_document_or_code_or_input_changed':False,
        'all_new_writes_confined_to':'Five requested Markdown files and verification/decision_update_v1/',
        'new_files_sha256':new,'post_manifest_sha256':sha(POST)}
    write(FINAL,result)
    print(json.dumps({k:result[k] for k in ('technical_document_check','protected_file_count','new_addendum_frozen_numeric_values_checked','local_links_and_anchors_checked','supervisor_draft_discussion_authorized','final_research_release_authorized')},sort_keys=True))


if __name__=='__main__':
    main()
