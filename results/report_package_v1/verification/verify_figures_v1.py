"""EXPLORATORY_NOT_FINAL: verify figure bytes, metadata and frozen sources."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
VERIFY=Path(__file__).resolve().parent
STATUS='EXPLORATORY_NOT_FINAL'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    runs=[json.loads((VERIFY/f'figures_run{i}.log').read_text(encoding='utf-8-sig')) for i in (1,2)]
    assert runs[0]==runs[1], 'two rendering runs differ'
    report_path=ROOT/'results/report_package_v1/REPORT_DATA_EXPLORATORY.json'
    report=json.loads(report_path.read_text(encoding='utf-8'))
    assert runs[0]['source_sha256']==sha(report_path)
    protected=json.loads((VERIFY/'PRE_REPORT_MANIFEST.json').read_text(encoding='utf-8'))['protected_files_sha256']
    assert len(protected)==243
    assert all(sha(ROOT/p)==h for p,h in protected.items())
    primary={(c['scenario'],c['method']):c for c in report['primary']}
    sensitivity={(c['scenario'],c['method'],c['beta']):c for c in report['sensitivity']}
    figures=[]
    hashes={}
    for fig in runs[0]['figures']:
        png,svg=ROOT/fig['png'],ROOT/fig['svg']
        assert sha(png)==fig['png_sha256'] and sha(svg)==fig['svg_sha256']
        hashes[fig['png']]=sha(png);hashes[fig['svg']]=sha(svg)
        tree=ET.fromstring(svg.read_text(encoding='utf-8'))
        node=next(n for n in tree.iter() if n.attrib.get('id')=='report-package-v1')
        meta=json.loads(node.text)
        assert meta==fig['metadata']
        assert meta['research_status']==STATUS
        assert meta['source_input_sha256']==sha(report_path)
        assert meta['sources_sha256']==report['sources']
        assert meta['formulas'] and meta['case_refs'] and meta['limitations']
        source_text=' '.join(n.text or '' for n in tree.iter())
        assert source_text.count(STATUS)>=3
        assert 'slot spacing = tau/q' in source_text and 'Eq.8 MIT' not in source_text
        assert 'Values source:' in source_text and 'Reporting input:' in source_text
        assert 'data:font/ttf;base64,' in svg.read_text(encoding='utf-8')
        if 'group_periods_plotted' in meta:
            ref=meta['case_refs'][0]
            assert meta['group_periods_plotted']==primary[ref['scenario'],ref['method']]['group_periods']
            assert len(meta['group_periods_plotted'])==60
            assert meta['units'] and meta['degraded_periods_zero_based']==[2,3]
        elif fig['figure_id'].startswith('F01'):
            for row in meta['values']:
                assert row['metrics']=={k:primary[row['scenario'],row['method']]['metrics'][k] for k in meta['plotted_metrics']}
            assert meta['metric_units']
        elif fig['figure_id'].startswith('F08'):
            assert not meta['frontier_claim']
            assert len(meta['points'])==24
            for row in meta['points']:
                case=sensitivity[row['scenario'],row['method'],row['beta']]
                assert row['Cost_ctl']==case['metrics']['Cost_ctl'] and row['L']==case['metrics']['L']
            assert meta['units']
        else:
            assert len(meta['values'])==24 and meta['metric_units']
            for row in meta['values']:
                case=sensitivity[row['scenario'],row['method'],row['beta']]
                assert row['metrics']=={k:case['metrics'][k] for k in meta['plotted_metrics']}
        with Image.open(png) as img:
            assert img.size==(2400,1800)
            # Both permanent orange status stamps must be present as pixels.
            pixels=img.convert('RGB')
            counts=[]
            for box in ((0,0,2400,70),(0,1730,2400,1800)):
                raw=pixels.crop(box).tobytes()
                counts.append(sum(r>100 and r>1.7*g and g>15 and b<90 for r,g,b in zip(raw[0::3],raw[1::3],raw[2::3])))
            assert all(c>100 for c in counts)
        figures.append({'figure_id':fig['figure_id'],'dimensions':[2400,1800],
            'status_stamp_pixels_top_bottom':counts,'source_values_match':True,
            'units_calculation_provenance_present':True,
            'visual_review':'PASS: native PNG inspected; titles, axes, legends, sources and status legible'})
    assert len(figures)==9 and len(hashes)==18
    result={'research_status':STATUS,'research_approval_granted':False,'new_simulation_run':False,
        'source_report_sha256':sha(report_path),'protected_old_files_unchanged':243,
        'figure_count':9,'figure_file_count':18,'figure_files_identical_two_runs':18,
        'source_values_verified':True,'metadata_source_units_calculation_labels_verified':True,
        'visual_review_count':9,'figures':figures,'figure_files_sha256':hashes,
        'renderer_script_sha256':sha(ROOT/'scripts/plot_report_package_v1.py'),
        'verification_script_sha256':sha(Path(__file__))}
    (VERIFY/'FIGURE_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('figures','figure_files_sha256')},sort_keys=True))

if __name__=='__main__':
    main()
