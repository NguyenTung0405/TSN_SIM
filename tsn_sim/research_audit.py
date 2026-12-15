"""EXPLORATORY_NOT_FINAL: additive group/capacity audit of frozen E1 V2 and E2.

No source input, scheduler, optimizer or baseline is changed. Huang Eqs.9--11
Cost and Eq.12 recovery-inclusive L are evaluated on the original outcomes.
Recovery below is a scheduler observation, not a literal Eq.4 implementation.
"""
import argparse
import csv
from dataclasses import asdict, dataclass
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

from .audit_beta import optimize_weights, stage1_diagnostics
from .baselines import make_baseline_plan, period_demand
from .e2_data import load_e2
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, load_inputs, sha256
from .objectives import quota_load
from .research_trial import all_normal_schedule, dual_metrics, load_costs, load_frozen_cohort
from .scheduler import schedule, validate_quota_plan
from . import research_step03, research_e2

LABEL = 'EXPLORATORY_NOT_FINAL'
OUT_DIR = 'results/e1_e2_audit'
EMIT = research_step03.EMIT
RATE = research_step03.RATE
NEED_STAR = research_step03.NEED_STAR
NEED_LITERAL = research_step03.NEED_LITERAL
METHODS = (EMIT, RATE, NEED_STAR, NEED_LITERAL)
BETAS = (0, 1, 100, 1000)


def _number(value):
    return Fraction(str(value))


def _ratio(numerator, denominator):
    return None if denominator == 0 else numerator / denominator


def _hourly(attr):
    return _number(attr.aircraft_per_hour) + sum(_number(n)*_number(p) for n,p in attr.passenger_cohorts)


def group_delay_metrics(flights, attributes, cohort, groups):
    """TD/N includes zeros; TD/AF is explicitly separate. No censored mean.

    If any group flight is unfinished, both group scopes are withheld; cohort
    filtering cannot hide unfinished service outside the charged scope.
    """
    flights = tuple(flights)
    ids = {f.flight_id for f in flights}
    if len(ids) != len(flights) or set(attributes) != ids or not set(cohort) <= ids:
        raise ValueError('complete unique flight/cost/cohort coverage required')
    if any(f.group_id not in groups for f in flights):
        raise ValueError('unknown audit group')
    rows = []
    for g in groups:
        group = [f for f in flights if f.group_id == g]
        incomplete = any(f.delay_min is None or f.scheduled_min is None for f in group)
        for scope in ('all','ctl'):
            selected = [f for f in group if scope == 'all' or f.flight_id in cohort]
            n = len(selected)
            delays = [] if incomplete else [_number(f.delay_min) for f in selected]
            if any(d < 0 for d in delays):
                raise ValueError('negative audit delay')
            td = None if incomplete else sum(delays, Fraction(0))
            af = None if incomplete else sum(d > 0 for d in delays)
            cost = None if incomplete else sum((_hourly(attributes[f.flight_id])*d/60
                                                for f,d in zip(selected,delays)), Fraction(0))
            rows.append({
                'group_id':g, 'scope':scope, 'flight_count':n,
                'scheduled_count':sum(f.scheduled_min is not None for f in selected),
                'unfinished_count':sum(f.scheduled_min is None for f in selected),
                'status':'CENSORED_GROUP' if incomplete else 'COMPLETE',
                'TD_min':None if td is None else float(td), 'AF_count':af,
                'mean_delay_min':None if incomplete or not n else float(td/n),
                'mean_affected_delay_min':None if incomplete or not af else float(td/af),
                'max_delay_min':float(max(delays)) if delays else None,
                'Cost':None if cost is None else float(cost)})
    return rows


def _recovery(periods, normal_periods, flights, groups, tau, horizon, start):
    actual = {(p.group_id,p.period_id):p.backlog_end for p in periods}
    normal = {(p.group_id,p.period_id):p.backlog_end for p in normal_periods}
    expected = {(g,j) for g in groups for j in range(horizon)}
    if set(actual) != expected or set(normal) != expected:
        raise ValueError('recovery requires complete group-period coverage')

    def one(group_id, members):
        relevant = [f for f in flights if f.group_id in members]
        zero = next((j for j in range(start,horizon)
                     if sum(actual[g,j] for g in members) == 0), None)
        excess = next((j for j in range(start,horizon)
                       if all(actual[g,k] <= normal[g,k]
                              for k in range(j,horizon) for g in members)), None)
        sustained_zero = next((j for j in range(start,horizon)
                              if all(actual[g,k] == 0 for k in range(j,horizon) for g in members)), None)
        observed = [f.scheduled_min for f in relevant if f.scheduled_min is not None]
        unfinished = sum(f.scheduled_min is None for f in relevant)
        boundary = lambda j: None if j is None else (j+1)*tau
        duration = lambda j: None if j is None else (j+1-start)*tau
        return {'group_id':group_id, 'definition':'SCHEDULER_OBSERVATION_NOT_LITERAL_HUANG_EQ4',
            'claims_literal_Huang_Eq4':False,
            'first_zero_backlog_end_period':zero,
            'first_zero_backlog_end_boundary_min':boundary(zero),
            'first_zero_duration_from_restore_min':duration(zero),
            'sustained_zero_backlog_from_period':sustained_zero,
            'sustained_excess_clear_period':excess,
            'sustained_excess_clear_boundary_min':boundary(excess),
            'excess_recovery_duration_min':duration(excess),
            'last_observed_scheduled_min':max(observed,default=None),
            'all_flights_completed_min':None if unfinished else max(observed,default=0),
            'unfinished_count':unfinished}

    return [one(g,(g,)) for g in groups], one('SECTOR',groups)


@dataclass(frozen=True)
class AuditInputs:
    bundle: object
    costs: dict
    cohort: frozenset


def _inputs(root, scenario):
    if scenario == 'E2':
        inputs = load_e2(root)
        return AuditInputs(inputs.bundle, inputs.attributes, inputs.cohort)
    b = load_inputs(root)
    contract = json.loads((root/research_step03.CONTRACT_V2).read_text(encoding='utf-8'))
    cohort = load_frozen_cohort(b,root,contract)
    costs,_ = load_costs(b,root,contract)
    return AuditInputs(b,costs,cohort)


def _role(method):
    if method == NEED_LITERAL:
        return 'PAPER_LITERAL_DIAGNOSTIC'
    return 'RESTRICTED_OPTIMIZATION' if method == EMIT else 'FIXED_PLAN_COMPARATOR_RESCORED_ONLY'


def _scope_id(inputs):
    b = inputs.bundle
    definition = {'requests':[(f.flight_id,f.group_id,str(f.requested_min)) for f in b.flights],
        'costs':{fid:str(_hourly(a)) for fid,a in inputs.costs.items()},
        'cohort':sorted(inputs.cohort), 'L':'EQ12_INCLUDING_FIRST_RECOVERY_NO_ONSET',
        'event':'ABSTRACT_RESEARCH_GATE', 'Cost':'PAPER_COST_UNITS'}
    return hashlib.sha256(json_text(definition).encode('utf-8')).hexdigest()


def _evaluate(inputs, scenario, method, plan, beta, normal):
    b = inputs.bundle
    plan = validate_quota_plan(b.config,plan)
    outcome = schedule(b.config,b.flights,plan)
    violations = outcome.audit(b.config,b.flights,plan)
    if violations:
        raise ValueError('audit schedule invariant failure: '+str(violations))
    metrics = dual_metrics(outcome,inputs.costs,inputs.cohort)
    L_by_group = {g:quota_load((plan[2][g],plan[3][g]),recovery_cap=plan[4][g],
                              convention='IMBALANCE_PLUS_FIRST_RECOVERY') for g in b.config.group_caps}
    metrics.update(L=sum(L_by_group.values()))
    metrics['J'] = None if metrics['Cost_ctl'] is None else metrics['Cost_ctl']+beta*metrics['L']
    metrics['unfinished_count_at_horizon'] = outcome.unfinished_count
    for scope in ('all','ctl'):
        count = len(b.flights) if scope == 'all' else len(inputs.cohort)
        td = metrics['TD_'+scope+'_min']
        metrics['mean_delay_'+scope+'_min'] = None if td is None else _ratio(td,count)
    group_metrics = group_delay_metrics(outcome.flights,inputs.costs,inputs.cohort,b.config.group_caps)
    normal_metrics = {(r['group_id'],r['scope']):r for r in
        group_delay_metrics(normal.flights,inputs.costs,inputs.cohort,b.config.group_caps)}
    for row in group_metrics:
        ref = normal_metrics[row['group_id'],row['scope']]
        row.update(L_group=L_by_group[row['group_id']], normal_TD_min=ref['TD_min'],
                   normal_Cost=ref['Cost'],
                   excess_TD_vs_normal_min=None if row['TD_min'] is None else row['TD_min']-ref['TD_min'],
                   excess_Cost_vs_normal=None if row['Cost'] is None else row['Cost']-ref['Cost'])
    group_periods = [{**asdict(p),'unused_allocated_slots':p.quota-p.admitted} for p in outcome.periods]
    sector = []
    for j,C in enumerate(b.config.sector_capacities):
        detail = [p for p in outcome.periods if p.period_id == j]
        q = sum(p.quota for p in detail)
        n = sum(p.admitted for p in detail)
        sector.append({'period_id':j, 'phase':'DEGRADED' if j in (2,3) else 'PRE_ONSET' if j<2 else 'RECOVERY',
            'sector_capacity':C, 'quota_total':q, 'admitted':n,
            'backlog_begin':sum(p.backlog_begin for p in detail),
            'new_demand':sum(p.new_demand for p in detail),
            'backlog_end':sum(p.backlog_end for p in detail),
            'unallocated_sector_slots':C-q, 'unused_allocated_slots':q-n,
            'quota_allocation_rate':_ratio(q,C), 'quota_utilization':_ratio(n,q),
            'sector_utilization':_ratio(n,C)})
    group_recovery, sector_recovery = _recovery(outcome.periods,normal.periods,outcome.flights,
        tuple(b.config.group_caps),b.config.period_length_min,len(plan),4)
    flights = []
    for f in outcome.flights:
        cost = None if f.delay_min is None else float(_hourly(inputs.costs[f.flight_id])*_number(f.delay_min)/60)
        flights.append({**asdict(f),'in_Cost_ctl':f.flight_id in inputs.cohort,
                        'Cost_all_flight':cost,'Cost_ctl_flight':cost if f.flight_id in inputs.cohort else 0})
    scope_id = _scope_id(inputs)
    signature = hashlib.sha256((scope_id+':alpha1:beta'+str(beta)).encode('ascii')).hexdigest()
    return {'scenario':scenario,'method':method,'alpha':1,'beta':beta,
        'research_status':LABEL,'comparison_role':_role(method),
        'objective_scope_id':scope_id,'objective_signature':signature,
        'metrics':metrics,'group_metrics':group_metrics,'group_periods':group_periods,
        'group_recovery':group_recovery,'sector_recovery':sector_recovery,
        'sector_periods':sector,'schedule_flights':flights,'violations':list(violations)}


def _consistency(inputs, saved, scenario):
    b = inputs.bundle
    caps = b.config.group_caps
    groups = sorted(caps)
    result = []
    for method in (RATE,NEED_STAR,NEED_LITERAL):
        plan = make_baseline_plan(b,method)
        for j in (2,3):
            demand = period_demand(b.flights,j,b.config.period_length_min,caps)
            total = sum(demand.values())
            if method == RATE:
                raw = {g:Fraction(b.config.sector_capacities[j]*caps[g],b.scenario['normal_sector_capacity_per_period']) for g in groups}
                formula = '(Cw/Cnormal)*K_i'
            else:
                raw = {g:Fraction(demand[g]*(caps[g] if method==NEED_LITERAL else b.config.sector_capacities[j]),total) for g in groups}
                formula = '(D_i/sumD)*K_i' if method==NEED_LITERAL else '(D_i/sumD)*Cw_TSN_ADAPTATION'
            if method == NEED_LITERAL:
                expected = {g:(2*v.numerator+v.denominator)//(2*v.denominator) for g,v in raw.items()}
                rounding = 'INDEPENDENT_HALF_UP_PAPER_UNSPECIFIED'
            else:
                expected = {g:v.numerator//v.denominator for g,v in raw.items()}
                left = b.config.sector_capacities[j]-sum(expected.values())
                ranking = sorted(groups,key=lambda g:(-(raw[g]-expected[g]),g))
                for g in ranking[:left]:
                    expected[g] += 1
                rounding = 'HAMILTON_LARGEST_REMAINDER_LEX_PAPER_UNSPECIFIED'
            frozen = saved['methods'][method]['quotas'][j]['group_quotas']
            if expected != plan[j] or expected != frozen:
                raise ValueError('baseline formula/rounding/frozen plan mismatch')
            for g in groups:
                result.append({'scenario':scenario,'method':method,'period_id':j,'group_id':g,
                    'new_demand':demand[g],'total_new_demand':total,'demand_share_exact':str(Fraction(demand[g],total)),
                    'raw_quota_exact':str(raw[g]),'integer_quota':expected[g],
                    'formula':formula,'rounding':rounding,'matches_frozen_plan':True,
                    'capacity_matched':sum(expected.values())==b.config.sector_capacities[j],
                    'comparison_role':_role(method)})
    return result


def run(root=PROJECT_ROOT):
    root = inside_project(root)
    primary, sensitivity, capacity, consistency, costs, exchanges, source_hashes = [],[],[],[],[],[],{}
    identity = {}
    source_paths = {'E1':'results/step03_exploratory/STEP03_EXPLORATORY_COMPARISON.json',
                    'E2':'results/e2_exploratory/E2_RESULTS_EXPLORATORY.json'}
    for scenario, runner in (('E1',research_step03.run),('E2',research_e2.run)):
        path = root/source_paths[scenario]
        saved = json.loads(path.read_text(encoding='utf-8'))
        # Pure recomputation only; never call either existing writer/CLI.
        fresh = runner(root)
        if json_text(fresh).encode('utf-8') != path.read_bytes():
            raise ValueError('frozen '+scenario+' output differs from unchanged runner')
        source_hashes[source_paths[scenario]] = sha256(path)
        inputs = _inputs(root,scenario)
        b = inputs.bundle
        normal = all_normal_schedule(b)
        optimized = optimize_weights(b,inputs.costs,inputs.cohort,BETAS)
        for beta in BETAS:
            for method in METHODS:
                if method == EMIT:
                    result = optimized[beta]
                    plan = [dict(b.config.group_caps) for _ in b.config.sector_capacities]
                    for index,j in enumerate((2,3)):
                        plan[j] = {g:result.stage3.allocation[g][index] for g in b.config.group_caps}
                else:
                    plan = make_baseline_plan(b,method)
                case = _evaluate(inputs,scenario,method,plan,beta,normal)
                case['stage1_totals'] = dict(optimized[beta].stage1.allocations) if method==EMIT else None
                if method==EMIT:
                    for key,expected in (('Cost_ctl',result.stage3.cost),('L',result.stage3.load),('J',result.stage3.objective)):
                        if not math.isclose(case['metrics'][key],expected,rel_tol=0,abs_tol=1e-6):
                            raise ValueError('beta optimizer/post-schedule mismatch: '+key)
                sensitivity.append(case)
                if beta == 1:
                    old = saved['methods'][method]
                    if [asdict_p for asdict_p in case['group_periods']] != [{**p,'unused_allocated_slots':p['quota']-p['admitted']} for p in old['schedule_periods']]:
                        raise ValueError('beta1 audit plan does not reproduce frozen outcomes')
                    for key in ('Cost_ctl','Cost_all','TD_ctl_min','TD_all_min','AF_ctl_count','AF_all_count','L','J'):
                        if not math.isclose(case['metrics'][key],old['metrics'][key],rel_tol=0,abs_tol=1e-6):
                            raise ValueError('beta1 frozen metric mismatch: '+key)
                    primary.append(case)
        for case in [c for c in primary if c['scenario']==scenario]:
            for name,period_ids in (('FULL_HORIZON',list(range(12))),('DEGRADED',[2,3]),('RECOVERY',list(range(4,12)))):
                selected = [p for p in case['sector_periods'] if p['period_id'] in period_ids]
                q,n,C = (sum(p[key] for p in selected) for key in ('quota_total','admitted','sector_capacity'))
                capacity.append({'scenario':scenario,'method':case['method'],'window':name,'period_ids':period_ids,
                    'quota_total':q,'admitted_total':n,'sector_capacity_total':C,
                    'unallocated_sector_slots':C-q,'unused_allocated_slots':q-n,
                    'quota_allocation_rate':_ratio(q,C),'quota_utilization':_ratio(n,q),'sector_utilization':_ratio(n,C)})
        consistency.extend(_consistency(inputs,saved,scenario))
        identity[scenario] = make_baseline_plan(b,RATE)==make_baseline_plan(b,NEED_STAR)
        cr,er = stage1_diagnostics(b,inputs.costs,inputs.cohort,optimized[1])
        costs.extend({'scenario':scenario,**r} for r in cr)
        exchanges.extend({'scenario':scenario,**r} for r in er)
    return {'research_status':LABEL,'primary':primary,'sensitivity':sensitivity,
        'capacity_windows':capacity,'baseline_consistency':consistency,'baseline_plan_identity':identity,
        'stage1_costs':costs,'stage1_exchanges':exchanges,'frozen_output_sha256':source_hashes,
        'definitions':{
            'TD':'sum admission delay minutes; abstract gate, not CTOT',
            'AF':'count delay>0, not incremental affected by degradation',
            'mean_delay':'TD/N includes zero delay; mean_affected_delay=TD/AF is separate',
            'Cost':'Huang Eqs9-11 economic proxy units; same frozen cohort per scenario',
            'L':'Eq12: sum_g[(q3-q2)^2+(q4-q3)^2], q4=K; no onset term',
            'J':'alpha1*Cost_ctl+beta*L, mixed units; only compare same scenario/scope/beta',
            'slots':'quota generated; admitted used; C-n=(C-q)+(q-n)',
            'recovery':'end-period observations from restore240, not literal Huang Eq4',
            'beta':'outer objective weight, distinct from baseline demand share',
            'sensitivity':'E-MIT reoptimized within fixed Stage1 totals; baselines rescored only'},
        'limitations':['EXPLORATORY_NOT_FINAL; no method superiority or operational fairness claim',
            'E1 V2 fixed113 and E2 frozen112 are scenario-specific TSN adaptations',
            'Stage1 cost-only totals prevent beta from reallocating capacity between groups',
            'Need* and Hamilton/tie are explicit TSN adaptations; literal is capacity-underusing diagnostic',
            'E1/E2 differ in timing/type placement/cohort as well as group demand; no single-factor causal claim']}


def write_results(root, report, outdir=OUT_DIR):
    root = inside_project(root)
    out = inside_project(Path(outdir) if Path(outdir).is_absolute() else root/outdir)
    if not any(out.is_relative_to(root/p) for p in (OUT_DIR,'tmp/test_scratch')):
        raise ValueError('audit output must remain in its new results or internal scratch')
    tables = {}
    def metadata(case):
        return {k:case[k] for k in ('scenario','method','alpha','beta')}
    for name,key in (('GROUP_PERIODS','group_periods'),('GROUP_METRICS','group_metrics'),
                     ('GROUP_RECOVERY','group_recovery'),('SECTOR_PERIODS','sector_periods'),
                     ('FLIGHTS','schedule_flights')):
        tables[name] = [{**metadata(c),**r} for c in report['primary'] for r in c[key]]
    tables['SECTOR_METRICS'] = [{**metadata(c),**c['metrics'],**c['sector_recovery'],
        'objective_scope_id':c['objective_scope_id'],'objective_signature':c['objective_signature'],
        'comparison_role':c['comparison_role']} for c in report['primary']]
    tables['CAPACITY_WINDOWS'] = report['capacity_windows']
    tables['BETA_SENSITIVITY'] = [{**metadata(c),**c['metrics'],
        'comparison_role':c['comparison_role'],'stage1_totals':c['stage1_totals'],
        'q_period2':{r['group_id']:r['quota'] for r in c['group_periods'] if r['period_id']==2},
        'q_period3':{r['group_id']:r['quota'] for r in c['group_periods'] if r['period_id']==3},
        'objective_scope_id':c['objective_scope_id'],'objective_signature':c['objective_signature']}
        for c in report['sensitivity']]
    for name,key in (('BETA_GROUP_METRICS','group_metrics'),('BETA_GROUP_PERIODS','group_periods')):
        tables[name] = [{**metadata(c),**r} for c in report['sensitivity'] for r in c[key]]
    for name,key in (('BASELINE_CONSISTENCY','baseline_consistency'),('STAGE1_COSTS','stage1_costs'),('STAGE1_EXCHANGES','stage1_exchanges')):
        tables[name] = report[key]
    targets = [check_output_file(out/'AUDIT_RESULTS_EXPLORATORY.json')]
    targets.extend(check_output_file(out/(name+'_EXPLORATORY.csv')) for name in tables)
    out.mkdir(parents=True,exist_ok=True)
    targets[0].write_text(json_text(report),encoding='utf-8',newline='\n')
    for target,rows in zip(targets[1:],tables.values()):
        records = []
        for row in rows:
            records.append({**{k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list,tuple)) else v for k,v in row.items()},
                            'research_status':LABEL})
        with target.open('w',encoding='utf-8',newline='') as stream:
            writer = csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader();writer.writerows(records)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=str(PROJECT_ROOT))
    args = parser.parse_args(argv)
    try:
        report = run(args.root)
        out = write_results(args.root,report)
        print(json.dumps({'research_status':LABEL,'output_dir':str(out),
            'primary_cases':len(report['primary']),'sensitivity_cases':len(report['sensitivity']),
            'baseline_plan_identity':report['baseline_plan_identity']},ensure_ascii=True,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'research_status':LABEL,'status':'NOT_READY_OR_INVALID_AUDIT','reason':str(exc)},ensure_ascii=True))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
