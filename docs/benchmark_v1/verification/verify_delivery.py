"""Read-only verification of frozen TSN bytes and host metadata boundaries.

Never opens host simulation files. Only the two previously reviewed generic
routing documents and seven new TSN namespace assets are hashed in the host.
"""
from pathlib import Path
import hashlib
import json
import os
import re
from urllib.parse import unquote
import zipfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
HOST = ROOT.parent.parent / 'beijing_emit'
NEW_PREFIX = 'web/story/tsn-sim/'
NEW_ASSETS = {'index.html','app.js','state.js','styles.css','app.test.js',
              'frozen-data.js','snapshot-info.js'}
NEW_DOCUMENTS = [
    'LOCAL_BENCHMARK_WEB_START_HERE.md',
    'docs/acceptance_v1/RESEARCHER_FINAL_CONDITIONAL_ACCEPTANCE_RECORD_V1.md',
    'docs/HUANG_VS_TSN_SIM_METHOD_MAPPING.md',
    'docs/benchmark_v1/BENCHMARK_VERSION.md',
    'docs/benchmark_v1/IMPLEMENTATION_PLAN.md',
    'docs/benchmark_v1/METRIC_SOURCE_CONTRACT.md',
    'docs/benchmark_v1/WEB_LOCAL_RUN_AND_QA.md',
    'docs/benchmark_v1/WEB_FROZEN_REPLAY_INTEGRATION_REPORT.md',
    'presentation_v1/README.md',
]

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def document_links():
    count = 0
    for relative in NEW_DOCUMENTS:
        source = ROOT/relative
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',source.read_text(encoding='utf-8')):
            if '://' in target:
                continue
            path, _, fragment = target.strip('<>').partition('#')
            destination = (source.parent/unquote(path)).resolve() if path else source
            assert destination.is_relative_to(ROOT), ('link outside TSN',relative,target)
            assert destination.is_file(), ('missing link',relative,target)
            if fragment and destination.suffix == '.md':
                text = destination.read_text(encoding='utf-8')
                anchors = set(re.findall(r'id=[\"\x27]([^\"\x27]+)',text))
                for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$',text,re.M):
                    heading = re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',heading).replace('`','')
                    anchors.add(''.join(c for c in heading.lower() if c.isalnum() or c in '_- ').replace(' ','-'))
                assert unquote(fragment) in anchors, ('missing anchor',relative,target)
            count += 1
    return count

def verify():
    manifest = json.loads((HERE.parent/'BENCHMARK_MANIFEST.json').read_text(encoding='utf-8'))
    frozen = manifest['frozen_files_sha256']
    assert len(frozen) == manifest['frozen_file_count'] == 346
    changed = [p for p,h in frozen.items() if not (ROOT/p).is_file()
               or sha((ROOT/p).read_bytes()) != h]
    assert not changed, ('frozen TSN drift',changed)
    archive = HERE.parent/manifest['snapshot_file']
    assert sha(archive.read_bytes()) == manifest['snapshot_sha256']
    with zipfile.ZipFile(archive) as z:
        assert set(z.namelist()) == set(frozen)
        assert len(z.namelist()) == len(frozen)
        assert all(sha(z.read(p)) == h for p,h in frozen.items())

    before = json.loads((HERE/'HOST_BOUNDARY_BEFORE.json').read_text(encoding='utf-8'))
    old = before['existing_files_metadata_only']
    current = {}
    for directory, dirs, files in os.walk(HOST,followlinks=False):
        # Metadata only; never traverse Git, bytecode caches, junctions or symlinks.
        dirs[:] = [d for d in dirs if d not in {'.git','__pycache__'}
                   and not (Path(directory)/d).is_symlink()
                   and not (hasattr(Path(directory)/d,'is_junction')
                            and (Path(directory)/d).is_junction())]
        for name in files:
            p = Path(directory)/name
            rel = p.relative_to(HOST).as_posix()
            st = p.stat(follow_symlinks=False)
            current[rel] = {'size':st.st_size,'mtime_ns':st.st_mtime_ns}
    changed_metadata = [p for p,v in old.items() if current.get(p) != v]
    added = sorted(set(current)-set(old))
    assert not changed_metadata, ('old host metadata drift',changed_metadata)
    assert added == sorted(NEW_PREFIX+p for p in NEW_ASSETS), ('unexpected host writes',added)
    # Explicit allowlist: no S06 model/data content reads or hashes.
    assert set(before['generic_routing_document_hashes']) == {'README.md','server.py'}
    for rel,h in before['generic_routing_document_hashes'].items():
        assert sha((HOST/rel).read_bytes()) == h
    assets = {name:sha((HOST/NEW_PREFIX/name).read_bytes()) for name in sorted(NEW_ASSETS)}
    decision = json.loads((HERE/'DECISION_PROVENANCE.json').read_text(encoding='utf-8'))
    assert not decision['final_research_release_authorized']
    assert decision['C12'] == 'AUTHORIZED_FOR_SUPERVISOR_DRAFT_DISCUSSION_ONLY'
    assert len(decision['C02_C11']) == 10
    assert set(decision['C02_C11'].values()) == {'RESEARCHER_ACCEPTED_WITH_CONDITIONS'}
    for p,h in decision['incorporated_documents_sha256'].items():
        assert sha((ROOT/p).read_bytes()) == h
    assert sha((HERE/decision['source_file']).read_bytes()) == decision['source_sha256']
    links = document_links()
    return {'status':'PASS','research_status':'EXPLORATORY_NOT_FINAL',
        'frozen_tsn_files_sha256_unchanged':len(frozen),'zip_entries_verified':len(frozen),
        'snapshot_sha256':manifest['snapshot_sha256'],
        'old_host_files_metadata_unchanged':len(old),
        'host_added_files':added,'new_web_asset_sha256':assets,
        'generic_routing_hashes_unchanged':True,
        'current_decision_source_and_incorporated_hashes_valid':True,
        'new_documents_checked':len(NEW_DOCUMENTS),'local_document_links_and_anchors_checked':links,
        'host_simulation_file_contents_read_or_hashed':False,
        'full_host_or_s06_runtime_regression_run':False,
        'boundary_evidence':'TSN content hashes; old host metadata; generic static routing only'}

if __name__ == '__main__':
    print(json.dumps(verify(),ensure_ascii=True,indent=2,sort_keys=True))
