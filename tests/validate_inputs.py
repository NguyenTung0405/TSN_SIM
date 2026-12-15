#!/usr/bin/env python3
"""Independent TSN_SIM static input validator. Does not import or modify S06.
Usage: python TSN_SIM/tests/validate_inputs.py --root TSN_SIM [--output QA.json]
"""
import argparse, csv, json, math
from collections import Counter
from pathlib import Path

class DataInputError(ValueError): pass

def _csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def check(root):
    root=Path(root)
    cfg=json.loads((root/'config'/'scenario.json').read_text(encoding='utf-8'))
    groups=_csv(root/'data'/'groups.csv')
    periods=_csv(root/'data'/'capacity_by_period.csv')
    flights=_csv(root/'data'/'flights_E1_timing_provisional_144.csv')
    errors=[]; checks={}
    def assert_true(key,condition,description):
        checks[key]={'pass':bool(condition),'description':description}
        if not condition: errors.append(key+': '+description)
    def num(x):
        try: return float(x)
        except (TypeError,ValueError): return math.nan
    gs=['G1','G2','G3','G4','G5']; expected_caps={'G1':5,'G2':5,'G3':5,'G4':4,'G5':4}; demand={'G1':4,'G2':4,'G3':4,'G4':3,'G5':3}
    assert_true('G01',len(groups)==5 and [r['group_id'] for r in groups]==gs,'Exactly ordered G1..G5 group records')
    by_group={r['group_id']:r for r in groups}
    assert_true('G02',all(g in by_group and num(by_group[g].get('nominal_cap_per_period'))==expected_caps[g] for g in gs),'User-approved group caps 5,5,5,4,4')
    assert_true('G03',all(g in by_group and num(by_group[g].get('new_demand_per_active_period'))==demand[g] for g in gs),'User-approved group new demand 4,4,4,3,3')
    assert_true('G04',all(g in by_group and by_group[g].get('research_gate_id')=='M_'+g for g in gs),'Research gate naming M_Gi')
    assert_true('G05',all(g in by_group and (by_group[g].get('shared_budget_id')=='B45' if g in ('G4','G5') else not by_group[g].get('shared_budget_id')) for g in gs),'Only G4,G5 share B45')
    assert_true('G06',cfg.get('normal_group_caps')==expected_caps and cfg.get('demand_per_active_period_by_group')==demand,'Group values match configuration')
    assert_true('G07',cfg.get('shared_budget_g4_g5_per_period')==8 and cfg.get('split_rho_g4')==0.5 and expected_caps['G4']+expected_caps['G5']==8 and math.floor(cfg.get('split_rho_g4',0)*8)==expected_caps['G4'],'No doubled G4/G5 budget')
    assert_true('T01',cfg.get('period_length_min')==60 and cfg.get('demand_cutoff_min')==480 and cfg.get('evaluation_limit_min')==720 and cfg.get('capacity_restore_min')==240,'60 min, demand cutoff 480, recovery at 240, evaluation 720')
    assert_true('T02',len(periods)==12 and [int(p['period_id']) for p in periods]==list(range(12)),'Twelve ordered zero-based periods')
    ts_ok=all(int(p['start_min'])==60*j and int(p['end_min'])==60*(j+1) for j,p in enumerate(periods)) and len(periods)==12
    assert_true('T03',ts_ok,'Contiguous left-closed/right-open 60-minute periods')
    c_expect=[23,23,12,12]+[23]*8
    assert_true('T04',[int(p['sector_cap_per_period']) for p in periods]==c_expect,'Approved capacity by period')
    assert_true('T05',cfg.get('reduced_periods_zero_based')==[2,3] and cfg.get('normal_sector_capacity_per_period')==23 and cfg.get('reduced_sector_capacity_per_period')==12,'Reduced phase definition matches config')
    assert_true('T06',all(int(p['demand_total'])==(18 if j<8 else 0) and all(int(p['demand_'+g])==(demand[g] if j<8 else 0) for g in gs) for j,p in enumerate(periods)),'Approved demand counts for 8 active plus 4 empty periods')
    assert_true('F01',len(flights)==144 and len(set(f['flight_id'] for f in flights))==144 and all(f['flight_id'] for f in flights),'Exactly 144 unique non-empty flight IDs')
    assert_true('F02',all(f['destination']=='VVTS' and f['group_id'] in gs and f['research_gate_id']=='M_'+f['group_id'] for f in flights),'VVTS and valid groups/gates only')
    assert_true('F03',all(int(f['period_id']) in range(8) and 0<=num(f['requested_admission_min'])<480 and math.isfinite(num(f['requested_admission_min'])) for f in flights),'All flights in active demand window, no NaN')
    assert_true('F04',all(int(f['period_id'])==math.floor(num(f['requested_admission_min'])/60) for f in flights),'Period ID agrees with requested admission [start,end)')
    counts=Counter(f['group_id'] for f in flights)
    assert_true('F05',counts=={'G1':32,'G2':32,'G3':32,'G4':24,'G5':24},'Exact 32,32,32,24,24 flights per group')
    pg=Counter((int(f['period_id']),f['group_id']) for f in flights)
    assert_true('F06',all(pg[(j,g)]==demand[g] for j in range(8) for g in gs) and all(pg[(j,g)]==0 for j in range(8,12) for g in gs),'Period-by-group counts match declared demand')
    assert_true('F07',all(f['timing_rule_id']=='MIDPOINT_STRATIFIED_STAGGER_V02' and f['timing_approval_status']=='PROVISIONAL' for f in flights),'Timing rule explicitly marked provisional')
    offsets={'G1':-2.,'G2':-1.,'G3':0.,'G4':1.,'G5':2.}; formula_ok=True
    for j in range(8):
        for g in gs:
            times=sorted(num(f['requested_admission_min']) for f in flights if f['group_id']==g and int(f['period_id'])==j)
            expect=sorted(60*j+(r+0.5)*60/demand[g]+offsets[g] for r in range(demand[g]))
            formula_ok=formula_ok and len(times)==len(expect) and all(abs(x-y)<1e-9 for x,y in zip(times,expect))
    assert_true('F08',formula_ok,'Every requested time recomputed from disclosed synthetic timing formula')
    assert_true('F09',len(set(num(f['requested_admission_min']) for f in flights))==len(flights),'No identical requested times in the sample')
    assert_true('F10',all('CTOT' not in f and 'ETOT' not in f and 'nominal_travel_time_min' not in f and 'aircraft_class' not in f for f in flights),'No deferred travel/CTOT/aircraft-class fields used')
    assert_true('R01',cfg.get('scope')=='TSN_SIM_ONLY_NO_S06_MODIFICATION' and cfg.get('tau_etot_ctot')=='OUT_OF_SCOPE_IN_FIRST_TSNSIM_RUN','Independent TSN_SIM scope, no CTOT requirements')
    # AIP-based STARs are optional context, not required for the run. Still check five selected references vs 18-star snapshot.
    stars=_csv(root/'references'/'star_library_18.csv')
    active=_csv(root/'references'/'representative_STAR_five_unapproved.csv')
    lookup={(s['star_id'],s['group_id']) for s in stars}
    assert_true('R02',len(stars)==18 and len(active)==5 and all((r['star_id'],r['group_id']) in lookup for r in active),'Five reference STARs map to the approved library of 18')
    err_count=len(errors)
    result={'schema':'TSN_SIM_STATIC_QA_V03', 'status':'PASS_STATIC_CORE_TIMING_REVIEW_PENDING' if err_count==0 else 'FAIL_STATIC_CORE',
            'checks':checks,'errors':errors,'total_checks':len(checks),'passed_checks':len(checks)-err_count,
            'summary':{'flights':len(flights),'groups':dict(counts),'periods':len(periods),
                       'total_demand':sum(int(p['demand_total']) for p in periods),
                       'capacity_by_period':[int(p['sector_cap_per_period']) for p in periods],
                       'nominal_cap_by_group':expected_caps,
                       'demand_by_group_per_active_period':demand,
                       'aggregated_overflow_at_reduction_if_full_usage_each_period':2*(18-12)},
            'not_checked':['E-MIT quota/scheduler/MIT','all-served or backlog by period','Cost/L/J metric definitions','aircraft data','route operational validity','flight plan realism','CTOT feasibility'],
            'technical_gate':'STATIC_INPUT_PASS_ONLY; NOT A CERTIFIED SIMULATION RESULT',
            'research_gate':'TIMING_RULE_IS_PROVISIONAL; MUST REVIEW BEFORE EXPERIMENTAL_LOCK'}
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',required=True);a.add_argument('--output');args=a.parse_args()
    result=check(args.root)
    raw=json.dumps(result,ensure_ascii=False,indent=2)
    if args.output: Path(args.output).write_text(raw+'\n',encoding='utf-8')
    print(result['status'],str(result['passed_checks'])+'/'+str(result['total_checks']))
    for e in result['errors']:print('FAIL',e)
    raise SystemExit(0 if not result['errors'] else 2)
