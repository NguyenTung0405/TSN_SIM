"""EXPLORATORY_NOT_FINAL: reporting only, from frozen E1/E2 evidence.

No scheduler, objective adapter, optimizer or simulation runner is imported or
executed. Numeric outputs are copied from sourced results or transparently
aggregated as descriptive statistics. This module cannot grant approval.
"""
from copy import deepcopy
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT_DIR='results/report_package_v1'
LABEL='EXPLORATORY_NOT_FINAL'
SCI='results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json'
AUDIT='results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json'
FV='results/scientific_review/verification/FINAL_SCIENTIFIC_VERIFICATION.json'
PAPER='references/Huang_et_al_2019.pdf'
EMIT='EMIT_HUANG_THREE_STAGE_RESTRICTED'
RATE='RATE_HUANG_INTEGERIZED'
NEED='NEED_SECTOR_SHARE_TSN_STAR'
METHODS=(EMIT,RATE,NEED)


def _inside(path):
    p=Path(path).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError('report paths must remain inside TSN_SIM')
    return p


def _target(path):
    p=Path(path)
    if p.is_symlink() or (p.exists() and p.stat().st_nlink>1):
        raise ValueError('linked report output is not allowed')
    p=_inside(p)
    if p.exists() and not p.is_file():
        raise ValueError('report target must be a regular file')
    return p


def _json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _group_case(case):
    return {(g['group_id'],g['scope']):g for g in case['group_metrics']}


def run(root=ROOT):
    root=_inside(root)
    pre_path=root/OUT_DIR/'verification/PRE_REPORT_MANIFEST.json'
    protected=json.loads(pre_path.read_text(encoding='utf-8'))['protected_files_sha256']
    if len(protected)!=243 or any(_sha(_inside(root/p))!=h for p,h in protected.items()):
        raise ValueError('the 243 frozen pre-report source files must remain unchanged')
    specs={
        SCI:('FROZEN_PRIMARY_RESULTS','Reference E1 V2 and E2; six price diagnostics are not primary methods'),
        AUDIT:('FROZEN_AUDIT_RESULTS','E1 balanced V2 / E2; primary beta1 and four sampled betas'),
        FV:('HISTORICAL_TECHNICAL_EVIDENCE','Scientific round223 tests,185 protected files; not current approval'),
        'results/scientific_review/verification/phase1_oracle.json':('INDEPENDENT_ORACLE','Aggregate proxy; not global J'),
        'results/scientific_review/verification/cost_case_oracle.json':('INDEPENDENT_ORACLE','Twelve shadow-price cases, conditional searches only'),
        'results/scientific_review/verification/REPRODUCIBILITY_SCIENTIFIC.json':('REPRODUCIBILITY_EVIDENCE','Frozen outputs, two runs and clean copy'),
        'results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json':('FROZEN_E1_V2','Current E1 costs balanced V2, fixed113'),
        'results/e2_exploratory/E2_RESULTS_EXPLORATORY.json':('FROZEN_E2','Frozen E2, fixed112; exploratory'),
        'config/scenario.json':('LOCKED_MODEL_INPUT','Synthetic TSN abstract gate, not published operational capacity'),
        'config/research_contract_v2_BALANCED_REVIEW.json':('CURRENT_E1_REVIEW_CONTRACT','V2 supersedes V1 aircraft-ID layout; no new approval granted'),
        'config/E2_SKEW_EXPLORATORY.json':('CURRENT_E2_EXPLORATORY_CONTRACT','Deterministic E2; not operational traffic'),
        'data/groups.csv':('LOCKED_REFERENCE_GROUPS','Five TSN ARR reference flow groups; not operational certification'),
        'data/flights_E1_timing_provisional_144.csv':('LOCKED_E1_REQUESTS','144 original IDs, timing retains PROVISIONAL label'),
        'data/e2/flights_E2_EXPLORATORY.csv':('LOCKED_E2_REQUESTS','144 E2 IDs; not E1 fixed113'),
        'data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv':('CURRENT_E1_ECONOMIC_ATTRIBUTES','128/16 economic proxies, not wake categories'),
        'data/e2/costs_E2_EXPLORATORY.csv':('CURRENT_E2_ECONOMIC_ATTRIBUTES','128/16 E2 economic assignment'),
        'data/control_cohort_TSNR3_FIXED113_REVIEW.csv':('FROZEN_E1_COHORT','113 ID TSN onset/carry-in proxy; not literal dynamic Huang F_ctl'),
        'data/e2/control_cohort_E2_EXPLORATORY.csv':('FROZEN_E2_COHORT','112 ID TSN onset/carry-in proxy'),
        'docs/SCIENTIFIC_REVIEW_REPORT.md':('CURRENT_SCIENTIFIC_REPORT','Technical checks pass; scientific assumptions pending'),
        'docs/SCIENTIFIC_RESEARCH_ACCEPTANCE_PENDING.md':('CURRENT_PENDING_DECISIONS','No automatic research approval'),
        'docs/E1_E2_AUDIT_REPORT.md':('CURRENT_AUDIT_REPORT','Groups, utilization, beta and recovery definitions'),
        'docs/E2_RESEARCH_REPORT.md':('CURRENT_E2_REPORT','Frozen generation and methodological caveats'),
        'docs/STEP03_METHOD_DECISIONS.md':('CURRENT_V2_METHOD_DECISIONS','Need* adaptation and literal diagnostic separated'),
        'docs/HUANG_STEP02_DISCREPANCIES.md':('PAPER_AUDIT_WITH_HISTORY','Equation/example and method ambiguities; later V2 status takes precedence'),
        'docs/TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md':('HISTORICAL_PRINCIPLES','V1 ATR layout superseded; not the V2 primary cost table'),
        PAPER:('ORIGINAL_PAPER','Huang2019 DOI10.1155/2019/6059608; pp3-9, Eqs1-14, Algorithms1/2, Figures4/7'),
    }
    # Read/catalog the complete existing Markdown dossier without treating
    # superseded prompts/reports as current numeric sources.
    for rel in sorted(protected):
        if rel.startswith('docs/') and rel.endswith('.md') and rel not in specs:
            specs[rel]=('RETAINED_HISTORY_OR_PROCESS','Context only; current scientific/V2/E2 sources take precedence')
    sources={}
    parsed={}
    for rel in specs:
        path=_inside(root/rel)
        blob=path.read_bytes()
        sources[rel]=hashlib.sha256(blob).hexdigest()
        if path.suffix=='.json':
            parsed[rel]=json.loads(blob)
        elif path.suffix in ('.md','.csv'):
            blob.decode('utf-8-sig')
    sci,audit,fv=parsed[SCI],parsed[AUDIT],parsed[FV]
    if sci['source_audit_sha256']!=sources[AUDIT] or sci['paper_sha256']!=sources[PAPER]:
        raise ValueError('frozen scientific source provenance mismatch')
    if fv['source_scientific_results_sha256']!=sources[SCI]:
        raise ValueError('final scientific evidence does not match frozen result bytes')
    for rel,h in audit['frozen_output_sha256'].items():
        if sources.get(rel)!=h:
            raise ValueError('frozen E1/E2 report provenance mismatch: '+rel)
    if sci['research_status']!=LABEL or len(sci['primary'])!=8 or len(audit['sensitivity'])!=32:
        raise ValueError('unexpected frozen source schema or scope')
    primary=[deepcopy(c) for c in sci['primary'] if c['method'] in METHODS]
    sensitivity=[deepcopy(c) for c in audit['sensitivity'] if c['method'] in METHODS]
    indices={(c['scenario'],c['method']):i for i,c in enumerate(sci['primary'])}
    beta_indices={(c['scenario'],c['method'],c['beta']):i for i,c in enumerate(audit['sensitivity'])}
    if len(primary)!=6 or len(sensitivity)!=24:
        raise ValueError('report requires exactly three existing methods on E1/E2')
    for c in primary:
        previous=next(p for p in audit['primary'] if (p['scenario'],p['method'])==(c['scenario'],c['method']))
        if c['metrics']!=previous['metrics'] or c['group_periods']!=previous['group_periods']:
            raise ValueError('primary sources disagree')
        if c['alpha']!=1 or c['beta']!=1 or c['metrics']['unfinished_count_at_horizon']:
            raise ValueError('primary comparison requires complete frozen alpha1/beta1 cases')
    tables={name:[] for name in ('COMPARISON','GROUP_PERIODS','FAIRNESS_GROUPS','FAIRNESS_SUMMARY',
        'RECOVERY_SECTOR','RECOVERY_GROUP','BETA_COST_L','UTILIZATION','VERIFICATION_SUMMARY','SOURCE_CATALOG')}
    table_metadata=[]

    def register(name,table_id,title,description,calculation,scope_note):
        table_metadata.append({'table_id':table_id,'name':name,'file':name+'_EXPLORATORY.csv',
            'title_vi':title,'description':description,'calculation':calculation,
            'scope_note':scope_note,'research_status':LABEL})

    def add(name,data,source,pointer,units,calculation):
        if source not in sources or not pointer or not calculation:
            raise ValueError('every report row requires exact sourced provenance')
        units={'alpha':'dimensionless','beta':'dimensionless',**units}
        tables[name].append({**data,'source_file':source,'source_sha256':sources[source],
            'source_pointer':pointer,'units':{k:units.get(k,'identifier/text') for k in data},
            'calculation':calculation,'research_status':LABEL})

    money={'Cost_ctl':'paper_cost_units','Cost_all':'paper_cost_units','J':'mixed_weighted_score_NOT_MONEY',
        'L':'squared_quota_change','TD_ctl_min':'minute','TD_all_min':'minute','AF_ctl_count':'flight',
        'AF_all_count':'flight','mean_ctl_min':'minute/flight','mean_all_min':'minute/flight',
        'max_delay_ctl_min':'minute','max_delay_all_min':'minute','alpha':'dimensionless','beta':'dimensionless',
        'cohort_count':'flight','flights_all':'flight','unfinished_count':'flight'}
    register('COMPARISON','B01','So sánh chính E1/E2','Ba phương pháp, cùng alpha=beta1 trong mỗi scenario',
        'Copy frozen metrics; mean=TD/N; max from matching group/scope',
        'Cost_ctl113 E1/112 E2; Cost_all144; no cross-scenario causal ranking')
    register('GROUP_PERIODS','B02','Quota, actual admitted và backlog','Từng nhóm/kỳ của sáu phương án',
        'Copy q,n,backlog; period boundaries=60*j,60*(j+1); no simulation',
        'Counts at abstract gate; backlog at period end, not continuous peak')
    register('FAIRNESS_GROUPS','B03','Phân bố gánh nặng theo nhóm','All/ctl costs and delays plus quota exposure',
        'Copy sourced group metrics; no fairness score or constraint',
        'Compare per-flight means and max separately; absolute TD/Cost depend on group size and type')
    register('FAIRNESS_SUMMARY','B04','Độ phân tán mô tả giữa nhóm','Min/max/range/ratio group mean and max individual delay',
        'range=max(mean_g)-min(mean_g); ratio=max/min if min>0; sector mean=sumTD/sumN',
        'Descriptive disparity only; no approved fairness standard, no method-fairness ranking')
    register('RECOVERY_SECTOR','B05','Hai định nghĩa hồi phục sector','First-zero versus sustained-excess plus last admission',
        'Copy frozen end-period observations, duration from restored capacity at240',
        'Not literal Huang Eq4 or CTOT; all groups and future periods checked for excess')
    register('RECOVERY_GROUP','B06','Hai định nghĩa hồi phục từng nhóm','Thirty group/method/scenario observations',
        'Copy same group-specific end-boundary observations',
        'Zero backlog can precede future requests; last admission is separate')
    register('BETA_COST_L','B07','Cost-L và nhạy beta','24 existing sampled cases, not a fitted frontier',
        'Copy audit beta0/1/100/1000; J=Cost_ctl+beta*L; fixed baselines rescored only',
        'Compare J only at same scenario/scope/beta; no new optimization or Pareto claim')
    register('UTILIZATION','B08','Sử dụng quota và năng lực','Full/degraded/recovery windows',
        'Copy counts; n/q, q/C, n/C; C-n=(C-q)+(q-n)',
        'Unused allocated slots differ from unallocated capacity; full-horizon ratios hide timing')
    register('VERIFICATION_SUMMARY','B09','Bằng chứng kiểm thử và kiểm toán','Historical scientific round, not researcher approval',
        'Read exact final scientific verification fields; no test-count invention',
        'Reporting-round verification is separate in verification/FINAL_REPORT_PACKAGE_VERIFICATION.json')
    register('SOURCE_CATALOG','B10','Danh mục nguồn và phiên bản','Full current dossier catalog plus historical context',
        'SHA256 of frozen file bytes; role/version notes prevent V1/V2 confusion',
        'Historical sources are not silently treated as current numeric inputs')
    recovery_units={'first_zero_backlog_end_period':'period_id_zero_based',
        'first_zero_backlog_end_boundary_min':'minute_from_time_origin',
        'first_zero_duration_from_restore_min':'minute_from_restore240',
        'sustained_zero_backlog_from_period':'period_id_zero_based',
        'sustained_excess_clear_period':'period_id_zero_based',
        'sustained_excess_clear_boundary_min':'minute_from_time_origin',
        'excess_recovery_duration_min':'minute_from_restore240',
        'last_observed_scheduled_min':'minute_from_time_origin','all_flights_completed_min':'minute_from_time_origin',
        'unfinished_count':'flight','capacity_restored_min':'minute_from_time_origin'}
    for c in primary:
        context={k:c[k] for k in ('scenario','method','alpha','beta')}
        pointer='/primary/'+str(indices[c['scenario'],c['method']])
        gm=_group_case(c)
        data={**context,'cohort_count':113 if c['scenario']=='E1' else 112,'flights_all':144,
            **{k:c['metrics'][k] for k in ('Cost_ctl','Cost_all','TD_ctl_min','TD_all_min','AF_ctl_count','AF_all_count','L','J')},
            'mean_ctl_min':c['metrics']['mean_delay_ctl_min'],'mean_all_min':c['metrics']['mean_delay_all_min'],
            'max_delay_ctl_min':max(g['max_delay_min'] for g in c['group_metrics'] if g['scope']=='ctl'),
            'max_delay_all_min':max(g['max_delay_min'] for g in c['group_metrics'] if g['scope']=='all'),
            'unfinished_count':c['metrics']['unfinished_count_at_horizon'],
            'objective_scope_id':c['objective_scope_id'],'objective_signature':c['objective_signature']}
        add('COMPARISON',data,SCI,pointer,money,'Copy matching frozen case; means use all144 or fixed113/112, maxima use matching scope')
        for i,p in enumerate(c['group_periods']):
            row={**context,**p,'period_start_min':p['period_id']*60,'period_end_min':(p['period_id']+1)*60}
            units={k:'flight' for k in ('backlog_begin','new_demand','backlog_end','unused_allocated_slots')}
            units.update(quota='flight/period',admitted='flight/period',slot_span_min='minute',
                         period_id='period_id_zero_based',period_start_min='minute',period_end_min='minute')
            add('GROUP_PERIODS',row,SCI,pointer+'/group_periods/'+str(i),units,
                'Copy Eq8-grid outcomes: B_end=B_begin+D-n; n<=q; q0 has no slots')
        descriptive=[]
        for g in ('G1','G2','G3','G4','G5'):
            a,t=gm[g,'all'],gm[g,'ctl']
            row={**context,'group_id':g,'N_all':a['flight_count'],'N_ctl':t['flight_count'],
                'TD_all_min':a['TD_min'],'TD_ctl_min':t['TD_min'],'AF_all_count':a['AF_count'],'AF_ctl_count':t['AF_count'],
                'Cost_all':a['Cost'],'Cost_ctl':t['Cost'],'mean_all_min':a['mean_delay_min'],'mean_ctl_min':t['mean_delay_min'],
                'max_delay_all_min':a['max_delay_min'],'max_delay_ctl_min':t['max_delay_min'],
                **{k:a[k] for k in ('max_backlog_end_count','zero_quota_minutes_degraded','longest_zero_quota_run_minutes',
                    'allocated_quota_full','admitted_full','allocated_quota_degraded','admitted_degraded',
                    'quota_utilization_full','quota_utilization_degraded')},
                'first_zero_backlog_end_boundary_min':a['first_zero_backlog_end_boundary_min'],
                'sustained_excess_clear_boundary_min':a['sustained_excess_clear_boundary_min']}
            units={**money,**recovery_units,'N_all':'flight','N_ctl':'flight','max_backlog_end_count':'flight_at_period_end',
                'zero_quota_minutes_degraded':'minute_counted_in_whole_periods','longest_zero_quota_run_minutes':'minute',
                'allocated_quota_full':'slot','admitted_full':'flight','allocated_quota_degraded':'slot',
                'admitted_degraded':'flight','quota_utilization_full':'fraction_n_over_q','quota_utilization_degraded':'fraction_n_over_q_or_null_if_q0'}
            add('FAIRNESS_GROUPS',row,SCI,pointer,units,'Copy group all/ctl metrics and exposure; mean=TD/N, max=end-scope delay; no fairness score')
            descriptive.append(row)
        means=[r['mean_all_min'] for r in descriptive]
        summary={**context,'min_group_mean_all_min':min(means),'max_group_mean_all_min':max(means),
            'range_group_mean_all_min':max(means)-min(means),
            'ratio_max_min_group_mean_all':None if min(means)<=0 else max(means)/min(means),
            'sector_mean_all_min':sum(r['TD_all_min'] for r in descriptive)/sum(r['N_all'] for r in descriptive),
            'max_individual_delay_all_min':max(r['max_delay_all_min'] for r in descriptive),
            'groups_with_zero_quota_degraded':sum(r['zero_quota_minutes_degraded']>0 for r in descriptive),
            'zero_quota_group_minutes_degraded':sum(r['zero_quota_minutes_degraded'] for r in descriptive),
            'longest_group_zero_quota_run_min':max(r['longest_zero_quota_run_minutes'] for r in descriptive),
            'approved_fairness_score_provided':False}
        units={k:'minute/flight' for k in ('min_group_mean_all_min','max_group_mean_all_min','range_group_mean_all_min','sector_mean_all_min')}
        units.update(ratio_max_min_group_mean_all='dimensionless_descriptive_ratio',max_individual_delay_all_min='minute',
            groups_with_zero_quota_degraded='group',zero_quota_group_minutes_degraded='group_minute_NOT_wall_clock',longest_group_zero_quota_run_min='minute')
        add('FAIRNESS_SUMMARY',summary,SCI,pointer,units,'Descriptive min/max/range/ratio of five group means; sector mean=sumTD/sumN; no approved fairness score')
        add('RECOVERY_SECTOR',{**context,**c['sector_recovery'],'capacity_restored_min':240},SCI,
            pointer+'/sector_recovery',recovery_units,'Copy two end-period recovery observations; durations from240, not literal Huang Eq4')
        for i,row in enumerate(c['group_recovery']):
            add('RECOVERY_GROUP',{**context,**row,'capacity_restored_min':240},SCI,
                pointer+'/group_recovery/'+str(i),recovery_units,'Copy group-specific first-zero and sustained-excess definitions; future demand may remain')
    for c in sensitivity:
        context={k:c[k] for k in ('scenario','method','alpha','beta')}
        row={**context,**{k:c['metrics'][k] for k in ('Cost_ctl','Cost_all','TD_ctl_min','TD_all_min','AF_ctl_count','AF_all_count','L','J')},
            'stage1_totals':c['stage1_totals'],'comparison_role':c['comparison_role'],
            'objective_scope_id':c['objective_scope_id'],'objective_signature':c['objective_signature']}
        add('BETA_COST_L',row,AUDIT,'/sensitivity/'+str(beta_indices[c['scenario'],c['method'],c['beta']]),money,
            'Copy sampled beta outcome; J=Cost_ctl+beta*L; baselines have fixed schedules and are rescored, not optimized')
    for i,row in enumerate(audit['capacity_windows']):
        if row['method'] not in METHODS:
            continue
        units={'quota_total':'slot','admitted_total':'flight','sector_capacity_total':'slot',
            'unallocated_sector_slots':'slot','unused_allocated_slots':'slot',
            'quota_allocation_rate':'fraction_q_over_C','quota_utilization':'fraction_n_over_q','sector_utilization':'fraction_n_over_C',
            'period_ids':'period_ids_zero_based'}
        add('UTILIZATION',deepcopy(row),AUDIT,'/capacity_windows/'+str(i),units,'Copy window count sums and ratios; do not average group ratios or infer timing efficiency from full-horizon ratio')
    evidence=(
        ('SCI_TESTS','Kiểm thử nguồn scientific','tests_total','test'),
        ('SCI_PROTECTED','Tệp cũ được bảo toàn ở lượt scientific','protected_file_count','file'),
        ('SCI_DATA_REPRO','Data output giống hai lần và clean copy','data_outputs_identical_two_runs_and_clean_copy','file'),
        ('SCI_FIGURE_REPRO','Hình giống hai lần','figure_files_identical_two_runs','file'),
        ('SCI_PHASE1_ORACLE','Oracle pha1','independent_phase1_checks','check'),
        ('SCI_COST_ORACLE','Oracle cost cases','independent_cost_case_checks','check'),
        ('SCI_ORACLE_FAILURES','Số đối chiếu oracle thất bại','oracle_failures','failure'),
        ('SCI_CASE_METHODS','Ca phương pháp/giá đã kiểm','method_case_results','case'),
    )
    for cid,title,key,unit in evidence:
        add('VERIFICATION_SUMMARY',{'check_id':cid,'check_name_vi':title,'evidence_round':'SCIENTIFIC_REVIEW',
            'observed_count':fv[key],'count_unit':unit,'evidence_status':'PASS_TECHNICAL_NOT_RESEARCH_APPROVAL'},
            FV,'/'+key,{'observed_count':unit},'Copy historical final scientific verification field; do not relabel as reporting-round approval')
    for cid,key,title in (('SCI_E1_STATIC','E1_validator','Validator E1'),('SCI_E2_INPUT','E2_frozen_validation','Frozen input E2')):
        add('VERIFICATION_SUMMARY',{'check_id':cid,'check_name_vi':title,'evidence_round':'SCIENTIFIC_REVIEW',
            'observed_count':None,'count_unit':'status','evidence_status':fv[key]},FV,'/'+key,
            {'observed_count':'not_applicable_status_only'},'Copy status exactly; no count or approval inferred')
    for i,(path,(role,note)) in enumerate(specs.items(),1):
        add('SOURCE_CATALOG',{'source_id':'S'+str(i).zfill(2),'file_path':path,'sha256':sources[path],
            'role':role,'version_note':note},path,'FILE_BYTES',{'sha256':'SHA256_hex'},'SHA256 of actual frozen bytes; source role/version note controls interpretation')
    for item in table_metadata:
        item['row_count']=len(tables[item['name']])
        item['source_files']=sorted({row['source_file'] for row in tables[item['name']]})
        item['units_by_field']=deepcopy(tables[item['name']][0]['units'])
    return {'research_status':LABEL,'approval_status':'DRAFT_PENDING_RESEARCHER_APPROVAL',
        'research_approval_granted':False,'new_simulation_run':False,'primary':primary,'sensitivity':sensitivity,
        'tables':tables,'table_metadata':table_metadata,'sources':sources,
        'source_audit_path':AUDIT,'source_results_path':SCI,'baseline_plan_identity':audit['baseline_plan_identity'],
        'report_scope':'Existing E1 V2 and E2, three primary methods; literal Need separate diagnostic in source dossier',
        'fairness_scope':'Descriptive group disparities only; no new fairness score/constraint/approval',
        'objective_scope':'J only comparable at same scenario, cost/cohort scope and beta; mixed unit score',
        'contract_draft':'RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md',
        'narrative_draft':'docs/SUPERVISOR_REPORT_V1_DRAFT.md'}


def write_results(root,report,outdir=OUT_DIR):
    root=_inside(root)
    out=_inside(Path(outdir) if Path(outdir).is_absolute() else root/outdir)
    if not any(out.is_relative_to(root/p) for p in (OUT_DIR,'tmp/test_scratch')):
        raise ValueError('report outputs must stay in new package or internal scratch')
    targets=[_target(out/'REPORT_DATA_EXPLORATORY.json'),_target(out/'DATA_DICTIONARY_EXPLORATORY.json')]
    targets.extend(_target(out/(name+'_EXPLORATORY.csv')) for name in report['tables'])
    out.mkdir(parents=True,exist_ok=True)
    targets[0].write_text(_json(report),encoding='utf-8',newline='\n')
    targets[1].write_text(_json({'research_status':LABEL,'approval_status':report['approval_status'],
        'tables':report['table_metadata'],'common_metadata_columns':{
            'source_file':'Workspace-relative exact source','source_sha256':'SHA256 of source bytes',
            'source_pointer':'RFC6901 pointer or FILE_BYTES','units':'JSON map per data field',
            'calculation':'Copy/aggregation method and caveat','research_status':LABEL}}),encoding='utf-8',newline='\n')
    for target,rows in zip(targets[2:],report['tables'].values()):
        records=[{k:json.dumps(v,sort_keys=True,ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else v for k,v in row.items()} for row in rows]
        with target.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader();writer.writerows(records)
    return out


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=str(ROOT));args=parser.parse_args(argv)
    try:
        report=run(args.root);out=write_results(args.root,report)
        print(json.dumps({'research_status':LABEL,'approval_status':report['approval_status'],
            'output_dir':str(out),'table_count':len(report['tables']),'primary_rows':6,'beta_rows':24,
            'new_simulation_run':False},ensure_ascii=True,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'research_status':LABEL,'status':'INVALID_OR_DRIFTED_REPORT_SOURCE','reason':str(exc)},ensure_ascii=True))
        return 1


if __name__=='__main__':
    raise SystemExit(main())
