"""Explicit secondary beta-sensitivity: exploratory, never published as Huang parameters."""
import argparse
import json
from pathlib import Path
from .research_trial import CONTRACT_REL, load_frozen_cohort, load_costs, load_research_contract
from .io import PROJECT_ROOT, check_output_file, inside_project, json_text, load_inputs
from .objectives import PaperObjectiveAdapter
from .emit import NamedObjective, three_stage_emit, PAPER_DISTINCT_SEPARATORS


def run(root=PROJECT_ROOT):
    root=inside_project(root)
    bundle=load_inputs(root)
    contract=load_research_contract(root, CONTRACT_REL)
    cohort=load_frozen_cohort(bundle,root,contract)
    costs,_=load_costs(bundle,root,contract)
    degraded=tuple(bundle.scenario["reduced_periods_zero_based"])
    if degraded != (2,3):
        raise ValueError("this TSN trial only validated for two adjacent degraded periods")
    alpha=contract["weights"]["alpha"]
    adapter=PaperObjectiveAdapter(bundle.config,bundle.flights,degraded,costs,
        cost_scope='TSN_FIXED_ONSET_CARRY_IN_V1',control_flight_ids=cohort,
        load_convention=contract["stability"]["convention"])
    rows=[]
    for beta in contract['weights']['sensitivity_beta_trial_only']:
        result=three_stage_emit(bundle.config.group_caps,
            tuple(bundle.config.sector_capacities[j] for j in degraded),
            NamedObjective('FCTL_PROXY_STAGE1',adapter.aggregate_cost),
            NamedObjective('FCTL_PROXY_STAGE3',adapter.strategy_cost),
            NamedObjective('HUANG_EQ12_L',adapter.strategy_load),
            alpha=alpha,beta=beta,candidate_mode=PAPER_DISTINCT_SEPARATORS,
            shared_groups=bundle.config.shared_groups,shared_budget=bundle.config.shared_budget)
        rows.append({'alpha':alpha,'beta':beta,'status':result.status,
            'Cost_ctl_proxy':None if result.stage3 is None else result.stage3.cost,
            'L':None if result.stage3 is None else result.stage3.load,
            'J':None if result.stage3 is None else result.stage3.objective,
            'allocation':None if result.stage3 is None else result.stage3.allocation})
    return {'research_status':'EXPLORATORY_SENSITIVITY_NOT_FINAL_RESEARCH_RESULT',
            'units':'Cost_ctl_proxy: paper cost units (input rates per hour); L: squared quota changes; J: weighted mixed-unit score',
            'explanation':'Only alpha=beta=1 is the primary research convention. Beta alternatives are TSN sensitivity, not Huang-calibrated settings.',
            'results':rows}


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('--root',default=str(PROJECT_ROOT))
    p.add_argument('--output',default='results/research_trial/TSN_BETA_SENSITIVITY_DIAGNOSTIC.json')
    a=p.parse_args(argv)
    root=inside_project(a.root)
    out=inside_project(root/a.output)
    if not out.is_relative_to(root/'results/research_trial'):
        raise ValueError('output must be under results/research_trial')
    val=run(root)
    out=check_output_file(out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json_text(val),encoding='utf-8',newline='\n')
    print(json_text(val))
    return 0 if all(r['status']=='FEASIBLE' for r in val['results']) else 2

if __name__=='__main__':
    raise SystemExit(main())
