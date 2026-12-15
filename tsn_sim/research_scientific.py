"""EXPLORATORY_NOT_FINAL scientific checks on frozen E1 V2 / E2.

This layer never changes an engine or input. Eqs.8--13 are checked through
the original interfaces plus an independent slot reconstruction. Six named
shadow-price cases are diagnostics, not new traffic scenarios or approvals.
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import json
import math
from pathlib import Path

from .audit_beta import optimize_weights, stage1_diagnostics
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, sha256
from .research_audit import (AuditInputs, EMIT, METHODS, _evaluate, _inputs,
                             run as run_previous_audit)
from .research_trial import all_normal_schedule
from .scientific_cost_cases import build_cost_cases, CASE_IDS
from .scientific_slots import trace_slots
from .scheduler import schedule

LABEL = 'EXPLORATORY_NOT_FINAL'
OUT_DIR = 'results/scientific_review'
REFERENCE = CASE_IDS[0]


def _frac(value):
    return Fraction(str(value))


def _passenger_hourly(attr):
    return sum((_frac(n)*_frac(rate) for n,rate in attr.passenger_cohorts),Fraction(0))


def _plan(case, config):
    rows = {(r['period_id'],r['group_id']):r['quota'] for r in case['group_periods']}
    return tuple({g:rows[j,g] for g in config.group_caps} for j in range(len(config.sector_capacities)))


def _add_group_exposure(case, tau):
    """Group exposure is quota-based, not Cost-scope or continuous waiting time."""
    recovery = {r['group_id']:r for r in case['group_recovery']}
    for row in case['group_metrics']:
        g = row['group_id']
        periods = sorted((r for r in case['group_periods'] if r['group_id']==g),key=lambda r:r['period_id'])
        degraded = [r for r in periods if r['period_id'] in (2,3)]
        zeros = [r for r in periods if r['quota']==0]
        longest = run = 0
        for p in periods:
            run = run+1 if p['quota']==0 else 0
            longest = max(longest,run)
        total_q = sum(p['quota'] for p in periods)
        total_n = sum(p['admitted'] for p in periods)
        reduced_q = sum(p['quota'] for p in degraded)
        reduced_n = sum(p['admitted'] for p in degraded)
        row.update({k:v for k,v in recovery[g].items() if k not in ('group_id','unfinished_count')})
        row.update(max_backlog_end_count=max(p['backlog_end'] for p in periods),
            max_backlog_end_degraded_count=max(p['backlog_end'] for p in degraded),
            zero_quota_period_ids=[p['period_id'] for p in zeros],
            zero_quota_minutes_full=len(zeros)*tau,
            zero_quota_minutes_degraded=sum(p['quota']==0 for p in degraded)*tau,
            longest_zero_quota_run_minutes=longest*tau,
            zero_quota_with_offered_demand_minutes=sum(p['backlog_begin']+p['new_demand']>0 for p in zeros)*tau,
            allocated_quota_full=total_q, admitted_full=total_n,
            allocated_quota_degraded=reduced_q, admitted_degraded=reduced_n,
            quota_utilization_full=None if total_q==0 else total_n/total_q,
            quota_utilization_degraded=None if reduced_q==0 else reduced_n/reduced_q)
    return case


def _component_rows(case, definition):
    rows = []
    for scope in ('all','ctl'):
        aircraft = passengers = Fraction(0)
        for f in case['schedule_flights']:
            if scope=='ctl' and not f['in_Cost_ctl']:
                continue
            if f['delay_min'] is None:
                raise ValueError('complete cost-case decomposition unavailable for censored flight')
            a = definition.attributes[f['flight_id']]
            delay = _frac(f['delay_min'])/60
            aircraft += _frac(a.aircraft_per_hour)*delay
            passengers += _passenger_hourly(a)*delay
        total = aircraft+passengers
        expected = case['metrics']['Cost_'+scope]
        matched = math.isclose(float(total),expected,rel_tol=0,abs_tol=1e-6)
        if not matched:
            raise ValueError('cost component/post-scheduler mismatch')
        rows.append({'scenario':case['scenario'],'case_id':case['case_id'],'method':case['method'],
            'scope':scope,'aircraft_Cost':float(aircraft),'passenger_Cost':float(passengers),
            'total_Cost':float(total),'total_Cost_exact':str(total),'Metric_Cost':expected,
            'aircraft_component_included':definition.aircraft_component_included,
            'passenger_component_included':definition.passenger_component_included,
            'component_sum_matches':matched})
    return rows


def _consistency(case, normal):
    m = case['metrics']
    group = case['group_metrics']
    periods = {(r['period_id'],r['group_id']):r for r in case['group_periods']}
    normal_end = {(p.period_id,p.group_id):p.backlog_end for p in normal.periods}
    groups = sorted({r['group_id'] for r in group})
    quotas = lambda j,g:periods[j,g]['quota']
    manual_L = sum((quotas(3,g)-quotas(2,g))**2+(quotas(4,g)-quotas(3,g))**2 for g in groups)
    excess = next((j for j in range(4,12) if all(periods[k,g]['backlog_end']<=normal_end[k,g]
                    for k in range(j,12) for g in groups)),None)
    first_zero = next((j for j in range(4,12) if sum(periods[j,g]['backlog_end'] for g in groups)==0),None)
    checks = {
        'group_Cost_ctl_sum':math.isclose(sum(r['Cost'] for r in group if r['scope']=='ctl'),m['Cost_ctl'],rel_tol=0,abs_tol=1e-6),
        'group_Cost_all_sum':math.isclose(sum(r['Cost'] for r in group if r['scope']=='all'),m['Cost_all'],rel_tol=0,abs_tol=1e-6),
        'group_TD_ctl_sum':sum(r['TD_min'] for r in group if r['scope']=='ctl')==m['TD_ctl_min'],
        'group_TD_all_sum':sum(r['TD_min'] for r in group if r['scope']=='all')==m['TD_all_min'],
        'group_AF_ctl_sum':sum(r['AF_count'] for r in group if r['scope']=='ctl')==m['AF_ctl_count'],
        'group_AF_all_sum':sum(r['AF_count'] for r in group if r['scope']=='all')==m['AF_all_count'],
        'Cost_ctl_subset_all':m['Cost_ctl']<=m['Cost_all'],
        'J_uses_Cost_ctl_same_case':math.isclose(m['J'],m['Cost_ctl']+m['L'],rel_tol=0,abs_tol=1e-6),
        'L_includes_first_recovery':manual_L==m['L'],
        'first_zero_recovery':case['sector_recovery']['first_zero_backlog_end_period']==first_zero,
        'excess_recovery_all_future_groups':case['sector_recovery']['sustained_excess_clear_period']==excess,
        'scheduler_invariants':not case['violations'],
        'all144_complete':m['unfinished_count_at_horizon']==0 and len(case['schedule_flights'])==144,
    }
    if not all(checks.values()):
        raise ValueError('scientific consistency check failed: '+str(checks))
    return {'scenario':case['scenario'],'case_id':case['case_id'],'method':case['method'],
            **checks,'all_checks_pass':all(checks.values()),'objective_signature':case['objective_signature']}


def run(root=PROJECT_ROOT):
    root = inside_project(root)
    old_path = root/'results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json'
    audit = run_previous_audit(root)  # Pure reads and in-memory runs only.
    if json_text(audit).encode('utf-8') != old_path.read_bytes():
        raise ValueError('prior frozen E1/E2 audit does not reproduce byte-exactly')
    primary, cost_cases, definitions, attributes, components, consistency = [],[],[],[],[],[]
    traces, trace_summary, stage1_costs, stage1_results = [],[],[],{}
    for scenario in ('E1','E2'):
        base = _inputs(root,scenario)
        b = base.bundle
        normal = all_normal_schedule(b)
        reference = {c['method']:c for c in audit['primary'] if c['scenario']==scenario}
        plans = {method:_plan(case,b.config) for method,case in reference.items()}
        price_cases = build_cost_cases(b,base.costs)
        ref_types = price_cases[REFERENCE].economic_type_by_id
        for method in METHODS:
            outcome = schedule(b.config,b.flights,plans[method])
            traced = trace_slots(b,plans[method],expected_outcome=outcome)
            if not traced['comparisons']['matches_expected']:
                raise ValueError('independent slot trace does not match scheduler: '+str(traced['comparisons']['mismatches']))
            traces.extend({'scenario':scenario,'method':method,**r} for r in traced['slots'])
            trace_summary.append({'scenario':scenario,'method':method,**traced['comparisons']})
        for case_id,definition in price_cases.items():
            current = AuditInputs(b,definition.attributes,base.cohort)
            optimized = optimize_weights(b,current.costs,current.cohort,(1,))[1]
            allocation = optimized.stage3.allocation
            emit_plan = [dict(b.config.group_caps) for _ in b.config.sector_capacities]
            for index,j in enumerate((2,3)):
                emit_plan[j] = {g:allocation[g][index] for g in b.config.group_caps}
            meta = {'scenario':scenario,'case_id':case_id,'description':definition.description,
                'interpretation':definition.interpretation,
                'aircraft_component_included':definition.aircraft_component_included,
                'passenger_component_included':definition.passenger_component_included,
                'preserves_128_16_type_counts':definition.preserves_128_16_type_counts,
                'economic_proxy_counts':dict(Counter(definition.economic_type_by_id.values())),
                'changed_attributes_count':sum(definition.attributes[fid]!=base.costs[fid] for fid in base.costs),
                'economic_type_changed_identity_count':sum(definition.economic_type_by_id[fid]!=ref_types[fid] for fid in base.costs),
                'physical_source_data_changed':False,'frozen_cohort_count':len(base.cohort),
                'research_status':LABEL}
            definitions.append(meta)
            for f in sorted(b.flights,key=lambda f:f.flight_id):
                a = definition.attributes[f.flight_id]
                aircraft = _frac(a.aircraft_per_hour)
                passenger = _passenger_hourly(a)
                attributes.append({'scenario':scenario,'case_id':case_id,'flight_id':f.flight_id,
                    'group_id':f.group_id,'requested_min':float(f.requested_min),
                    'in_frozen_Cost_ctl':f.flight_id in base.cohort,
                    'source_economic_type':ref_types[f.flight_id],
                    'hypothetical_economic_proxy':definition.economic_type_by_id[f.flight_id],
                    'aircraft_per_hour_exact':str(aircraft),'passenger_per_hour_exact':str(passenger),
                    'total_per_hour_exact':str(aircraft+passenger),
                    'passenger_component_included':definition.passenger_component_included})
            for method in METHODS:
                plan = emit_plan if method==EMIT else plans[method]
                case = _evaluate(current,scenario,method,plan,1,normal)
                case['case_id'] = case_id
                case['stage1_totals'] = dict(optimized.stage1.allocations) if method==EMIT else None
                case['stage1_proxy_Cost_ctl'] = optimized.stage1.total_cost if method==EMIT else None
                # Reference plan is repriced at IDENTICAL case rates/cohort.
                repriced = _evaluate(current,scenario,method,plans[method],1,normal)
                changed = case['group_periods'] != repriced['group_periods']
                case.update(schedule_changed_vs_reference_method=changed,
                    repriced_reference_method_metrics=repriced['metrics'],
                    delta_Cost_ctl_vs_repriced_reference_method=case['metrics']['Cost_ctl']-repriced['metrics']['Cost_ctl'],
                    delta_J_vs_repriced_reference_method=case['metrics']['J']-repriced['metrics']['J'],
                    stage1_changed_vs_reference=(dict(optimized.stage1.allocations)!=reference[EMIT]['stage1_totals']) if method==EMIT else False)
                if method==EMIT:
                    for key,expected in (('Cost_ctl',optimized.stage3.cost),('L',optimized.stage3.load),('J',optimized.stage3.objective)):
                        if not math.isclose(case['metrics'][key],expected,rel_tol=0,abs_tol=1e-6):
                            raise ValueError('cost-case optimizer/post-scheduler mismatch: '+key)
                case = _add_group_exposure(case,b.config.period_length_min)
                cost_cases.append(case)
                components.extend(_component_rows(case,definition))
                consistency.append(_consistency(case,normal))
                if case_id==REFERENCE:
                    if case['metrics']!=reference[method]['metrics'] or case['group_periods']!=reference[method]['group_periods']:
                        raise ValueError('reference economic case differs from frozen E1/E2')
                    primary.append(case)
            if case_id==REFERENCE:
                rows,_ = stage1_diagnostics(b,current.costs,current.cohort,optimized)
                stage1_costs.extend({'scenario':scenario,**r} for r in rows)
                stage1_results[scenario] = {'selected_totals':dict(optimized.stage1.allocations),
                    'Cost_ctl_proxy':optimized.stage1.total_cost,
                    'objective_scope':'ONE_AGGREGATE_GRID120_MINUTES_THEN_NORMAL_RECOVERY_FIXED_COHORT',
                    'not_final_per_period_Cost':True}
    primary_groups = [{**{k:c[k] for k in ('scenario','case_id','method','alpha','beta')},**r}
                      for c in primary for r in c['group_metrics']]
    return {'research_status':LABEL,'primary':primary,'primary_groups':primary_groups,
        'slot_traces':traces,'slot_summary':trace_summary,'stage1_costs':stage1_costs,
        'stage1_by_scenario':stage1_results,'case_definitions':definitions,
        'cost_attributes':attributes,'cost_cases':cost_cases,'cost_components':components,
        'consistency':consistency,'source_audit_sha256':sha256(old_path),
        'paper_sha256':sha256(root/'references/Huang_et_al_2019.pdf'),
        'alpha':1,'beta':1,'new_traffic_scenario_created':False,'ready_to_lock_research_results':False,
        'definitions':{
            'shadow_prices':'Known complete hypothetical prices; original source attributes and physical assumptions untouched',
            'comparison':'J comparable only within same scenario/case/cohort/signature, not across cost cases',
            'repricing':'Original method quota plan evaluated at same case prices to separate allocation changes from price effects',
            'zero_quota_minutes':'Count whole60-minute quota0 periods, not exact continuous pending-flight time',
            'offered_zero_quota_minutes':'Count quota0 periods with backlog_begin+new_demand>0; not continuous waiting time',
            'max_backlog':'Maximum end-period backlog, not a within-period continuous queue peak',
            'quota_utilization':'Admissions/allocated slots; denominator0 is null; report full and degraded separately',
            'cost':'Huang Eqs9-11 aircraft plus passenger per-hour /60, fixed control cohorts',
            'L':'Huang Eq12 includes first recovery, no onset; temporal stability, not intergroup fairness',
            'recovery':'Two scheduler observations: first zero backlog versus sustained excess over same-scenario normal; not literal Eq4'},
        'limitations':['EXPLORATORY_NOT_FINAL, no final method superiority, global optimum or operational claim',
            'Stage1 aggregate proxy fixes the Stage3 search domain and selects one deterministic tie',
            'Shadow economic cases are declared diagnostics, not approved fleet mixes, monetary estimates or E3',
            'Uniform proxies and passenger omission can change scale as well as structure; beta1 is not normalized',
            'Need* sector-share and integer rounding, frozen cohorts and exact-slot conventions are explicit TSN adaptations',
            'No fairness constraint added; zero service and high max delays still require researcher assessment']}


def write_results(root, report, outdir=OUT_DIR):
    root = inside_project(root)
    out = inside_project(Path(outdir) if Path(outdir).is_absolute() else root/outdir)
    if not any(out.is_relative_to(root/p) for p in (OUT_DIR,'tmp/test_scratch')):
        raise ValueError('scientific outputs must stay in separate results or internal scratch')
    meta = lambda c:{k:c[k] for k in ('scenario','case_id','method','alpha','beta')}
    tables = {
        'REFERENCE_GROUP_METRICS':report['primary_groups'],
        'SLOT_TRACE':report['slot_traces'],
        'UNUSED_SLOTS':[r for r in report['slot_traces'] if not r['used']],
        'UNUSED_DEGRADED_SLOTS':[r for r in report['slot_traces'] if not r['used'] and r['period_id'] in (2,3)],
        'SLOT_COMPARISON':report['slot_summary'],
        'STAGE1_REFERENCE_COSTS':report['stage1_costs'],
        'COST_CASE_DEFINITIONS':report['case_definitions'],
        'COST_CASE_ATTRIBUTES':report['cost_attributes'],
        'COST_CASE_RESULTS':[{**meta(c),**c['metrics'],'stage1_totals':c['stage1_totals'],
            'stage1_proxy_Cost_ctl':c['stage1_proxy_Cost_ctl'],
            'schedule_changed_vs_reference_method':c['schedule_changed_vs_reference_method'],
            'stage1_changed_vs_reference':c['stage1_changed_vs_reference'],
            'Cost_ctl_repriced_reference_method':c['repriced_reference_method_metrics']['Cost_ctl'],
            'J_repriced_reference_method':c['repriced_reference_method_metrics']['J'],
            'delta_Cost_ctl_vs_repriced_reference_method':c['delta_Cost_ctl_vs_repriced_reference_method'],
            'delta_J_vs_repriced_reference_method':c['delta_J_vs_repriced_reference_method'],
            'objective_signature':c['objective_signature']} for c in report['cost_cases']],
        'COST_CASE_GROUP_METRICS':[{**meta(c),**r} for c in report['cost_cases'] for r in c['group_metrics']],
        'COST_CASE_GROUP_PERIODS':[{**meta(c),**r} for c in report['cost_cases'] for r in c['group_periods']],
        'COST_COMPONENTS':report['cost_components'],
        'CONSISTENCY_CHECKS':report['consistency'],
    }
    targets = [check_output_file(out/'SCIENTIFIC_RESULTS_EXPLORATORY.json')]
    targets.extend(check_output_file(out/(name+'_EXPLORATORY.csv')) for name in tables)
    out.mkdir(parents=True,exist_ok=True)
    targets[0].write_text(json_text(report),encoding='utf-8',newline='\n')
    for path,rows in zip(targets[1:],tables.values()):
        records = [{**{k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list,tuple)) else v for k,v in r.items()},
                    'research_status':LABEL} for r in rows]
        with path.open('w',encoding='utf-8',newline='') as stream:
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
            'primary_methods':len(report['primary']),'cost_case_methods':len(report['cost_cases']),
            'slot_count':len(report['slot_traces']),'all_consistency_checks_pass':all(r['all_checks_pass'] for r in report['consistency']),
            'ready_to_lock_research_results':False},ensure_ascii=True,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print(json.dumps({'research_status':LABEL,'status':'NOT_READY_OR_INVALID_SCIENTIFIC_REVIEW','reason':str(exc)},ensure_ascii=True))
        return 1


if __name__=='__main__':
    raise SystemExit(main())
