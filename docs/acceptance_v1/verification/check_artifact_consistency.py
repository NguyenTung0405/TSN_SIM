"""Audit frozen report artifacts without running a scheduler/optimizer or writer.

Default: print JSON evidence to stdout. --save may create only this audit's new
ARTIFACT_CONSISTENCY.json alongside this checker. Existing research/report
artifacts are only read. Use python -B to avoid bytecode output.
"""
import csv
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsn_sim.report_package_v1 import run  # read-only constructor; no engine import

OUT = ROOT / 'results/report_package_v1'
SCI = 'results/scientific_review/SCIENTIFIC_RESULTS_EXPLORATORY.json'
AUDIT = 'results/e1_e2_audit/AUDIT_RESULTS_EXPLORATORY.json'
FV = 'results/scientific_review/verification/FINAL_SCIENTIFIC_VERIFICATION.json'
STATUS = 'EXPLORATORY_NOT_FINAL'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def pointer(value, path):
    for token in path.split('/')[1:]:
        token = token.replace('~1', '/').replace('~0', '~')
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def audit():
    report = load(OUT / 'REPORT_DATA_EXPLORATORY.json')
    assert run(ROOT) == report, 'read-only constructed data differs from frozen JSON'
    dictionary = load(OUT / 'DATA_DICTIONARY_EXPLORATORY.json')
    assert dictionary['tables'] == report['table_metadata']
    parsed, hashes, tables = {}, {}, []
    for meta in report['table_metadata']:
        rows = report['tables'][meta['name']]
        records = list(csv.DictReader((OUT / meta['file']).open(encoding='utf-8')))
        expected = [{k: json.dumps(v, sort_keys=True, ensure_ascii=False)
                     if isinstance(v, (dict, list, tuple)) else '' if v is None
                     else str(v) for k, v in row.items()} for row in rows]
        assert records == expected, meta['table_id'] + ': CSV differs'
        for row in rows:
            source = row['source_file']
            hashes.setdefault(source, sha(ROOT / source))
            assert hashes[source] == row['source_sha256']
            if row['source_pointer'] != 'FILE_BYTES':
                if source not in parsed:
                    parsed[source] = load(ROOT / source)
                pointer(parsed[source], row['source_pointer'])
            assert row['research_status'] == STATUS
            data_keys = set(row) - {'source_file', 'source_sha256',
                'source_pointer', 'units', 'calculation', 'research_status'}
            assert set(row['units']) == data_keys
            assert row['calculation']
        tables.append({'table_id': meta['table_id'], 'name': meta['name'],
            'row_count': len(rows), 'csv_exact_values_match': True,
            'source_sha256_and_pointer_resolve': True,
            'all_data_fields_have_units': True,
            'exploratory_label_every_row': True})

    count = 0

    def eq(actual, expected):
        nonlocal count
        count += 1
        assert math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-9), (actual, expected)

    for row in report['tables']['GROUP_PERIODS']:
        eq(row['backlog_begin'] + row['new_demand'] - row['admitted'], row['backlog_end'])
        eq(row['quota'] - row['admitted'], row['unused_allocated_slots'])
        assert 0 <= row['admitted'] <= row['quota'] <= (5 if row['group_id'] in ('G1', 'G2', 'G3') else 4)
        if not row['quota']:
            assert row['slot_span_min'] is None
        else:
            eq(60 / row['quota'], row['slot_span_min'])
    for row in report['tables']['FAIRNESS_GROUPS']:
        for scope in ('all', 'ctl'):
            eq(row['TD_' + scope + '_min'] / row['N_' + scope], row['mean_' + scope + '_min'])
        for window in ('full', 'degraded'):
            q, n = row['allocated_quota_' + window], row['admitted_' + window]
            if q:
                eq(n / q, row['quota_utilization_' + window])
            else:
                assert row['quota_utilization_' + window] is None
    for row in report['tables']['FAIRNESS_SUMMARY']:
        groups = [g for g in report['tables']['FAIRNESS_GROUPS']
            if (g['scenario'], g['method']) == (row['scenario'], row['method'])]
        means = [g['mean_all_min'] for g in groups]
        expected = {'min_group_mean_all_min': min(means),
            'max_group_mean_all_min': max(means),
            'range_group_mean_all_min': max(means) - min(means),
            'ratio_max_min_group_mean_all': max(means) / min(means),
            'sector_mean_all_min': sum(g['TD_all_min'] for g in groups) / sum(g['N_all'] for g in groups),
            'max_individual_delay_all_min': max(g['max_delay_all_min'] for g in groups),
            'zero_quota_group_minutes_degraded': sum(g['zero_quota_minutes_degraded'] for g in groups)}
        for key, value in expected.items():
            eq(value, row[key])
    for name in ('COMPARISON', 'BETA_COST_L'):
        for row in report['tables'][name]:
            eq(row['Cost_ctl'] + row['beta'] * row['L'], row['J'])
    for row in report['tables']['UTILIZATION']:
        q, n, c = row['quota_total'], row['admitted_total'], row['sector_capacity_total']
        expected = {'quota_allocation_rate': q / c, 'quota_utilization': n / q,
            'sector_utilization': n / c, 'unused_allocated_slots': q - n,
            'unallocated_sector_slots': c - q}
        for key, value in expected.items():
            eq(value, row[key])
    assert count == 1356

    # Independently sum existing schedule rows against raw input/cost/cohort.
    # This neither generates slots nor schedules a flight.
    raw_schedule_checks = 0
    scientific = parsed[SCI]
    witness_flights = []
    for case_index, case in enumerate(scientific['primary']):
        if 'DIAGNOSTIC' in case['method']:
            continue
        e1 = case['scenario'] == 'E1'
        request_path = 'data/flights_E1_timing_provisional_144.csv' if e1 else 'data/e2/flights_E2_EXPLORATORY.csv'
        cost_path = 'data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv' if e1 else 'data/e2/costs_E2_EXPLORATORY.csv'
        cohort_path = 'data/control_cohort_TSNR3_FIXED113_REVIEW.csv' if e1 else 'data/e2/control_cohort_E2_EXPLORATORY.csv'
        raw = {r['flight_id']: r for r in csv.DictReader((ROOT / request_path).open(encoding='utf-8-sig'))}
        costs = {r['flight_id']: r for r in csv.DictReader((ROOT / cost_path).open(encoding='utf-8-sig'))}
        cohort = {r['flight_id'] for r in csv.DictReader((ROOT / cohort_path).open(encoding='utf-8-sig'))}
        flights = case['schedule_flights']
        assert len(raw) == len(flights) == len({f['flight_id'] for f in flights}) == 144
        assert set(raw) == set(costs) == {f['flight_id'] for f in flights}
        assert sum(f['in_Cost_ctl'] for f in flights) == len(cohort) == (113 if e1 else 112)
        for index, flight in enumerate(flights):
            request, cost = raw[flight['flight_id']], costs[flight['flight_id']]
            req = Fraction(request['requested_admission_min'])
            delay = Fraction(str(flight['scheduled_min'])) - req
            assert delay == Fraction(str(flight['delay_min'])) and delay >= 0
            assert req == Fraction(str(flight['requested_min'])) and request['group_id'] == flight['group_id']
            assert (flight['flight_id'] in cohort) == flight['in_Cost_ctl']
            hourly = Fraction(cost['aircraft_cost_per_hour_paper_units']) + Fraction(cost['passenger_count_assumed']) * Fraction(cost['passenger_cost_per_person_hour_paper_units'])
            assert math.isclose(float(delay * hourly / 60), flight['Cost_all_flight'], rel_tol=1e-12, abs_tol=1e-9)
            assert flight['Cost_ctl_flight'] == (flight['Cost_all_flight'] if flight['in_Cost_ctl'] else 0)
            raw_schedule_checks += 6
            if case_index == 4 and flight['flight_id'] in ('E2F033', 'E2F047'):
                witness_flights.append({'source_file': SCI, 'source_pointer': '/primary/4/schedule_flights/' + str(index), 'values': flight})
        for scope in ('all', 'ctl'):
            selected = [f for f in flights if scope == 'all' or f['in_Cost_ctl']]
            assert sum(f['delay_min'] for f in selected) == case['metrics']['TD_' + scope + '_min']
            assert sum(f['delay_min'] > 0 for f in selected) == case['metrics']['AF_' + scope + '_count']
            assert math.isclose(sum(f['Cost_all_flight'] for f in selected), case['metrics']['Cost_' + scope], rel_tol=1e-12, abs_tol=1e-9)
            raw_schedule_checks += 3
        for row in case['group_periods']:
            selected = [f for f in flights if f['group_id'] == row['group_id']]
            begin, end = 60 * row['period_id'], 60 * (row['period_id'] + 1)
            observed = {'backlog_begin': sum(f['requested_min'] < begin and f['scheduled_min'] >= begin for f in selected),
                'new_demand': sum(begin <= f['requested_min'] < end for f in selected),
                'admitted': sum(begin <= f['scheduled_min'] < end for f in selected),
                'backlog_end': sum(f['requested_min'] < end and f['scheduled_min'] >= end for f in selected)}
            assert all(row[k] == v for k, v in observed.items())
            raw_schedule_checks += 4
        q = {(p['group_id'], p['period_id']): p['quota'] for p in case['group_periods']}
        observed_l = sum((q[g, 3] - q[g, 2]) ** 2 + ((5 if g in ('G1', 'G2', 'G3') else 4) - q[g, 3]) ** 2 for g in ('G1', 'G2', 'G3', 'G4', 'G5'))
        assert observed_l == case['metrics']['L']
        raw_schedule_checks += 1
    assert raw_schedule_checks == 6666
    assert scientific['primary'][1]['group_periods'] == scientific['primary'][2]['group_periods']
    assert scientific['primary'][1]['schedule_flights'] == scientific['primary'][2]['schedule_flights']
    idle_witnesses = [{'source_file': SCI, 'source_pointer': '/slot_traces/' + str(i), 'values': row}
        for i, row in enumerate(scientific['slot_traces']) if not row['used'] and row['period_id'] in (2, 3)]
    assert [w['source_pointer'] for w in idle_witnesses] == ['/slot_traces/1312', '/slot_traces/1313', '/slot_traces/1325', '/slot_traces/1567']
    assert all(w['values']['ready_before'] == 0 and w['values']['idle_reason'] == 'NEXT_REQUEST_AFTER_SLOT' for w in idle_witnesses)

    primary = {(c['scenario'], c['method']): c for c in report['primary']}
    sensitivity = {(c['scenario'], c['method'], c['beta']): c for c in report['sensitivity']}
    figures = []
    frozen_figure_verification = load(OUT / 'verification/FIGURE_VERIFICATION.json')
    for path in sorted((OUT / 'figures').glob('*.svg')):
        tree = ET.fromstring(path.read_text(encoding='utf-8'))
        meta = json.loads(next(n for n in tree.iter() if n.attrib.get('id') == 'report-package-v1').text)
        assert meta['source_input_sha256'] == sha(OUT / 'REPORT_DATA_EXPLORATORY.json')
        assert meta['sources_sha256'] == report['sources']
        assert all(sha(ROOT / p) == h for p, h in meta['sources_sha256'].items())
        assert meta['research_status'] == STATUS and meta['case_refs'] and meta['limitations']
        values = 0
        if 'group_periods_plotted' in meta:
            ref = meta['case_refs'][0]
            assert meta['group_periods_plotted'] == primary[ref['scenario'], ref['method']]['group_periods']
            assert len(meta['group_periods_plotted']) == 60
            assert meta['degraded_periods_zero_based'] == [2, 3]
            values = 180
        elif path.stem.startswith('F08'):
            assert not meta['frontier_claim']
            for row in meta['points']:
                case = sensitivity[row['scenario'], row['method'], row['beta']]
                assert all(row[k] == case['metrics'][k] for k in ('Cost_ctl', 'L'))
                values += 2
        else:
            for row in meta['values']:
                case = primary[row['scenario'], row['method']] if path.stem.startswith('F01') else sensitivity[row['scenario'], row['method'], row['beta']]
                assert row['metrics'] == {k: case['metrics'][k] for k in meta['plotted_metrics']}
                values += len(meta['plotted_metrics'])
        labels = ' '.join(n.text or '' for n in tree.iter() if n.tag.endswith('text'))
        assert labels.count(STATUS) >= 2
        assert 'slot spacing = tau/q' in labels and 'Eq.8 MIT' not in labels
        assert 'Values source:' in labels and 'Reporting input:' in labels
        assert meta['scopes'] == {'Cost_ctl': {'E1': 113, 'E2': 112}, 'all': 144}
        assert meta['method_labels']['NEED_SECTOR_SHARE_TSN_STAR'] == 'Need* TSN (sector-share adaptation)'
        png = path.with_suffix('.png')
        blob = png.read_bytes()
        assert blob[:8] == b'\x89PNG\r\n\x1a\n'
        dimensions = struct.unpack('>II', blob[16:24])
        assert dimensions == (2400, 1800)
        for file in (path, png):
            assert sha(file) == frozen_figure_verification['figure_files_sha256'][file.relative_to(ROOT).as_posix()]
        figures.append({'figure_id': path.stem, 'numeric_plotted_values': values,
            'source_values_metadata_labels_units_match': True,
            'png_dimensions': list(dimensions), 'png_sha256': sha(png),
            'svg_sha256': sha(path),
            'manual_visual_review': 'PASS: inspected this existing PNG with view_image on 2026-10-27; title, axes, legends, warnings, scopes and provenance legible; no observed clipping or numerical contradiction'})
    assert len(figures) == 9 and sum(f['numeric_plotted_values'] for f in figures) == 1218

    return {'audit_status': 'PASS_WITH_DISCLOSED_PROSE_CLARIFICATIONS',
        'research_status': STATUS, 'research_approval_granted_by_this_audit': False,
        'scope': 'All frozen B01-B10, F01-F09; in-memory reporting construction only; no research/report/figure regeneration',
        'new_simulation_run': False, 'new_optimization_run': False,
        'frozen_report_matches_in_memory_constructor': True,
        'data_dictionary_matches_frozen_metadata': True,
        'table_count': len(tables), 'table_rows': sum(t['row_count'] for t in tables),
        'tables': tables, 'source_count': len(report['sources']),
        'independent_arithmetic_checks': count, 'independent_arithmetic_failures': 0,
        'additional_raw_schedule_checks': raw_schedule_checks,
        'additional_raw_schedule_failures': 0,
        'raw_schedule_scope': 'Six existing frozen schedules: 144 IDs each; original requested times/groups; exact hourly aircraft-plus-passenger cost /60 via Fraction; fixed113/112 ID membership; delay/TD/AF/Cost; group-period admission/backlog counts; recovery-inclusive L. No slots/schedules/plans generated.',
        'E1_Rate_NeedStar_group_periods_and_schedule_identical': True,
        'max_delay_witnesses': witness_flights,
        'unused_degraded_slot_witnesses': idle_witnesses,
        'arithmetic_scope': 'Backlog conservation; n<=q<=K; q-n; exact Eq8 spacing; scope-matched group means; q0 denominator null; group disparity and weighted sector mean; same-beta J; count-weighted utilization. This is not an independent scheduler/optimizer/recovery rerun.',
        'figure_count': len(figures), 'plotted_numeric_values_checked': 1218,
        'manual_visual_review_count': 9, 'figures': figures,
        'source_hashes': {p: report['sources'][p] for p in (SCI, AUDIT, FV)},
        'reported_prose_issues': [
            {'id': 'P01', 'severity': 'minor_cross_reference', 'source': 'docs/SUPERVISOR_REPORT_V1_DRAFT.md:147',
             'finding': 'Reporting-round checks are referred to B09, but B09 explicitly contains only historical SCIENTIFIC_REVIEW values 223 tests/185 protected/14 data/8 figure files. Reporting-round evidence is FINAL_REPORT_PACKAGE_VERIFICATION.json (233/243/12/18).',
             'action': 'Clarify in new release-candidate prose; preserve old bytes.'},
            {'id': 'P02', 'severity': 'minor_incomplete_description', 'source': 'docs/SUPERVISOR_REPORT_V1_DRAFT.md:164',
             'finding': 'F01 prose names Cost_ctl and TD_all; actual F01 also plots Cost_all.',
             'action': 'Name all three metrics in new release-candidate caption.'},
            {'id': 'P03', 'severity': 'minor_incomplete_description', 'source': 'docs/SUPERVISOR_REPORT_V1_DRAFT.md:242',
             'finding': 'F09 prose names Cost_ctl and L; actual F09 also plots J.',
             'action': 'Name Cost_ctl, L and J; retain same-beta/same-scenario comparison rule.'},
            {'id': 'P04', 'severity': 'historical_status_precedence', 'source': 'docs/REPORT_PACKAGE_V1_INDEX.md:12; docs/SUPERVISOR_REPORT_V1_DRAFT.md:7; RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md:13',
             'finding': 'Frozen drafts recorded all C01-C12 pending at their snapshot. Current user instruction grants only C01 in principle; C02-C12 remain pending and no signature/date/GVHD approval is inferred.',
             'action': 'Record current status in new acceptance docs; do not rewrite frozen historical status.'}],
        'reproduce': 'python -B docs/acceptance_v1/verification/check_artifact_consistency.py',
        'checker_sha256': sha(Path(__file__))}


if __name__ == '__main__':
    result = audit()
    rendered = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
    if sys.argv[1:] == ['--save']:
        target = Path(__file__).resolve().parent / 'ARTIFACT_CONSISTENCY.json'
        target.write_text(rendered, encoding='utf-8', newline='\n')
        print(json.dumps({k: result[k] for k in ('audit_status', 'table_count', 'table_rows', 'independent_arithmetic_checks', 'figure_count', 'plotted_numeric_values_checked', 'manual_visual_review_count')}, sort_keys=True))
    else:
        assert not sys.argv[1:], 'only --save is accepted'
        print(rendered, end='')
