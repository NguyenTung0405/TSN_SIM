"""Export an exact, source-pinned presentation copy; no research calculation.

This module imports only the standard library. The 346 frozen scientific and
historical files are checked before/after reads and exports. Only two new JS
data assets can be written, either to the new host namespace or internal test
scratch. The JS wrapper is parsed as JSON by the frontend, never evaluated.
"""
from copy import deepcopy
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT=ROOT.parent.parent/'beijing_emit/web/story/tsn-sim'
BENCHMARK='docs/benchmark_v1/BENCHMARK_MANIFEST.json'
BENCHMARK_ID='TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027'
REPORT='results/report_package_v1/REPORT_DATA_EXPLORATORY.json'
SCI='results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json'
AUDIT='results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json'
METHODS=('EMIT_HUANG_THREE_STAGE_RESTRICTED','RATE_HUANG_INTEGERIZED','NEED_SECTOR_SHARE_TSN_STAR')
GROUPS=('G1','G2','G3','G4','G5')
STATUS='EXPLORATORY_NOT_FINAL'
RELEASE='DRAFT_SUPERVISOR_DISCUSSION_ONLY'
SCHEMA='TSN_FROZEN_WEB_V1'
PREFIX='export default '
WARNINGS=[
    'SYNTHETIC TSN ARR RESEARCH MODEL',
    'EXPLORATORY_NOT_FINAL',
    'Không phải hệ thống điều hành bay thực tế.',
    'Không mô phỏng phân cách an toàn hoặc CTOT thực.',
    'E-MIT restricted không được chứng minh tối ưu toàn cục.',
]


def _sha(blob):
    return hashlib.sha256(blob).hexdigest()


def _json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)


def _root(root):
    path=Path(root).resolve()
    if path!=ROOT and not path.is_relative_to(ROOT/'tmp/test_scratch'):
        raise ValueError('source root must be TSN_SIM or its internal test scratch')
    return path


def _reject_link(path):
    try:
        st=path.lstat()
    except FileNotFoundError:
        return
    if path.is_symlink() or getattr(st,'st_file_attributes',0)&0x400:
        raise ValueError('linked/reparse path is not allowed')
    if path.is_file() and st.st_nlink>1:
        raise ValueError('hardlinked path is not allowed')


def _read(root,relative):
    rel=PurePosixPath(relative)
    if rel.is_absolute() or '..' in rel.parts or '\\' in relative or ':' in relative:
        raise ValueError('invalid source-relative path')
    path=root
    for part in rel.parts:
        path=path/part;_reject_link(path)
    if not path.resolve().is_relative_to(root) or not path.is_file():
        raise ValueError('frozen source file is missing or outside TSN_SIM: '+relative)
    return path.read_bytes()


def _load(root,relative):
    return json.loads(_read(root,relative))


def verify_frozen(root=ROOT):
    """Fail closed on any missing/drifted frozen byte, including old reports."""
    root=_root(root)
    manifest=_load(root,BENCHMARK)
    frozen=manifest.get('frozen_files_sha256',{})
    if (manifest.get('benchmark_id')!=BENCHMARK_ID or manifest.get('frozen_file_count')!=346
            or len(frozen)!=346 or manifest.get('research_status')!=STATUS
            or manifest.get('release_scope')!=RELEASE
            or manifest.get('scientific_final_release_authorized') is not False):
        raise ValueError('unexpected frozen source manifest/scope')
    for rel,expected in frozen.items():
        if _sha(_read(root,rel))!=expected:
            raise ValueError('frozen source hash mismatch: '+rel)
    return manifest


def _rows(report,name,scenario,method):
    return [deepcopy(row) for row in report['tables'][name]
            if row.get('scenario')==scenario and row.get('method')==method]


def _one(report,name,scenario,method):
    rows=_rows(report,name,scenario,method)
    if len(rows)!=1:
        raise ValueError('expected one frozen '+name+' row')
    return rows[0]


def build_payload(root=ROOT):
    """Copy six reference cases and their metadata; no metrics are recomputed."""
    root=_root(root);manifest=verify_frozen(root)
    report=_load(root,REPORT)
    if (report.get('research_status')!=STATUS or len(report.get('primary',[]))!=6
            or report.get('new_simulation_run') is not False):
        raise ValueError('unexpected frozen report source schema')
    sources={key:{'path':path,'sha256':_sha(_read(root,path))}
             for key,path in [('report_data',REPORT),('scientific',SCI),('audit',AUDIT)]}
    if any(sources[key]['sha256']!=report['sources'][path] for key,path in [('scientific',SCI),('audit',AUDIT)]):
        raise ValueError('frozen report source provenance disagrees')
    for path,expected in report['sources'].items():
        if _sha(_read(root,path))!=expected:
            raise ValueError('frozen report source provenance mismatch: '+path)
    cases=[]
    for scenario in ('E1','E2'):
        for method in METHODS:
            matches=[(i,c) for i,c in enumerate(report['primary'])
                     if (c['scenario'],c['method'])==(scenario,method)]
            if len(matches)!=1:
                raise ValueError('missing or duplicated frozen reference case')
            index,source=matches[0]
            metrics=_one(report,'COMPARISON',scenario,method)
            if metrics['alpha']!=1 or metrics['beta']!=1 or metrics['unfinished_count']!=0:
                raise ValueError('only complete alpha1/beta1 frozen reference cases are presented')
            item={'scenario':scenario,'method':method,'metrics':metrics,
                'group_periods':_rows(report,'GROUP_PERIODS',scenario,method),
                'groups':_rows(report,'FAIRNESS_GROUPS',scenario,method),
                'recovery':_one(report,'RECOVERY_SECTOR',scenario,method),
                'group_recovery':_rows(report,'RECOVERY_GROUP',scenario,method),
                'utilization':_rows(report,'UTILIZATION',scenario,method),
                'sector_periods':deepcopy(source['sector_periods']),
                'stage1_totals':deepcopy(source['stage1_totals']),
                'source':{'path':REPORT,'sha256':sources['report_data']['sha256'],
                          'pointer':'/primary/'+str(index),'scientific_pointer':metrics['source_pointer']}}
            if (len(item['group_periods'])!=60 or len(item['groups'])!=5
                    or len(item['group_recovery'])!=5 or len(item['utilization'])!=3
                    or len(item['sector_periods'])!=12):
                raise ValueError('incomplete frozen period/group coverage')
            cases.append(item)
    e1_contract=_load(root,'config/research_contract_v2_BALANCED_REVIEW.json')
    e2_contract=_load(root,'config/E2_SKEW_EXPLORATORY.json')
    scenario_definitions={}
    for scenario,contract,settings in [('E1',e1_contract,_load(root,'config/scenario.json')),
                                        ('E2',e2_contract,e2_contract['scenario'])]:
        source=next(c for c in cases if c['scenario']==scenario and c['method']==METHODS[0])
        groups={g['group_id']:g for g in source['groups']}
        scenario_definitions[scenario]={
            'label':'E1 · balanced V2' if scenario=='E1' else 'E2 · nhu cầu lệch frozen',
            'description':('Timing E1 giữ nhãn PROVISIONAL; traffic tổng hợp xác định.' if scenario=='E1'
                           else 'Nhu cầu lệch tổng hợp; timing, roster và cohort riêng, không phải phép thử chỉ đổi một biến.'),
            'demand_by_group':[settings['demand_per_active_period_by_group'][g] for g in GROUPS],
            'flights_by_group':[groups[g]['N_all'] for g in GROUPS],
            'group_caps':[settings['normal_group_caps'][g] for g in GROUPS],
            'cohort_count':source['metrics']['cohort_count'],
            'aircraft_counts':deepcopy(contract['aircraft_proxy']['counts']),
            'atr_by_group':[contract['aircraft_proxy']['counts_by_group'][g]['ATR72'] for g in GROUPS],
            'capacity_by_period':[p['sector_capacity'] for p in source['sector_periods']],
            'period_minutes':settings['period_length_min'],
        }
    payload={'schema_version':SCHEMA,'benchmark_id':BENCHMARK_ID,'research_status':STATUS,
        'release_scope':RELEASE,'warnings':deepcopy(WARNINGS),'sources':sources,
        'scenario_definitions':scenario_definitions,
        'methods':[
            {'id':METHODS[0],'label':'E-MIT restricted','notes':'Ba pha giữ selected totals; không chứng minh tối ưu toàn cục.'},
            {'id':METHODS[1],'label':'Rate-based integerized','notes':'Tỷ lệ capacity; Hamilton và tie G1–G5.'},
            {'id':METHODS[2],'label':'Need-based* TSN','notes':'Chuyển thể TSN dùng new-demand share × capacity; Hamilton và tie G1–G5.'},
        ],'cases':cases,'frozen_replay_only':True,'editable_research_inputs':False,
        'global_optimality_proven':False,'operational_system':False,
        'source_benchmark_manifest':{'path':BENCHMARK,'sha256':_sha(_read(root,BENCHMARK)),
                                     'frozen_file_count':manifest['frozen_file_count']}}
    verify_frozen(root)
    return payload


def _output_dir(directory):
    raw=Path(directory).absolute()
    # Inspect metadata only, including ancestors, before resolving junctions.
    for p in reversed((raw,*raw.parents)):
        _reject_link(p)
    path=raw.resolve()
    if path!=DEFAULT_OUTPUT.resolve() and not path.is_relative_to(ROOT/'tmp/test_scratch'):
        raise ValueError('output is limited to the new TSN web namespace or internal test scratch')
    for name in ('frozen-data.js','snapshot-info.js'):
        target=path/name;_reject_link(target)
        if target.exists() and not target.is_file():
            raise ValueError('output target must be a regular file')
    return path


def export_frozen(root=ROOT,output_dir=DEFAULT_OUTPUT):
    root=_root(root);out=_output_dir(output_dir)
    payload=build_payload(root)
    blob=(PREFIX+_json(payload)+';\n').encode('utf-8')
    data_sha=_sha(blob)
    snapshot={'schema_version':SCHEMA,'benchmark_id':BENCHMARK_ID,'research_status':STATUS,
        'release_scope':RELEASE,'file':'frozen-data.js','data_sha256':data_sha,
        'source_report_sha256':payload['sources']['report_data']['sha256'],
        'source_benchmark_manifest_sha256':payload['source_benchmark_manifest']['sha256'],
        'source_paths':deepcopy(payload['sources']),'immutable_frozen_file_count':346,
        'frozen_replay_only':True,'final_research_release_authorized':False}
    info=(PREFIX+_json(snapshot)+';\n').encode('utf-8')
    out.mkdir(parents=True,exist_ok=True)
    (out/'frozen-data.js').write_bytes(blob)
    (out/'snapshot-info.js').write_bytes(info)
    verify_frozen(root)
    return {'benchmark_id':BENCHMARK_ID,'data_sha256':data_sha,'snapshot_info_sha256':_sha(info),
            'case_count':6,'group_period_rows':360,'frozen_file_count':346,
            'output_dir':str(out),'research_status':STATUS,'new_simulation_run':False}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=str(ROOT));parser.add_argument('--output-dir',default=str(DEFAULT_OUTPUT))
    args=parser.parse_args(argv)
    try:
        result=export_frozen(args.root,args.output_dir)
        print(json.dumps(result,ensure_ascii=True,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'status':'INVALID_OR_DRIFTED_FROZEN_SOURCE','reason':str(exc)},ensure_ascii=True));return 1


if __name__=='__main__':raise SystemExit(main())
