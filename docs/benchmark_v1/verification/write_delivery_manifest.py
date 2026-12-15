"""Index new task artifacts; never rewrites the frozen research snapshot."""
import json
import os
from pathlib import Path
from verify_delivery import ROOT, HERE, sha, verify

def main():
    checked = verify()
    benchmark_path = HERE.parent/'BENCHMARK_MANIFEST.json'
    frozen = json.loads(benchmark_path.read_text(encoding='utf-8'))['frozen_files_sha256']
    target = HERE.parent/'DELIVERY_MANIFEST.json'
    added = {}
    for directory, dirs, files in os.walk(ROOT,followlinks=False):
        dirs[:] = [d for d in dirs if d not in {'tmp','.git','__pycache__'}
                   and not (Path(directory)/d).is_symlink()
                   and not (Path(directory)/d).is_junction()]
        for name in files:
            p = Path(directory)/name
            rel = p.relative_to(ROOT).as_posix()
            if rel not in frozen and p != target:
                assert not p.is_symlink()
                added[rel] = sha(p.read_bytes())
    manifest = {'benchmark_id':'TSN_SIM_BENCHMARK_V1_CONDITIONAL_20261027',
        'research_status':'EXPLORATORY_NOT_FINAL',
        'release_scope':'DRAFT_SUPERVISOR_DISCUSSION_ONLY',
        'final_research_release_authorized':False,
        'frozen_manifest_sha256':sha(benchmark_path.read_bytes()),
        'new_tsn_files_sha256':dict(sorted(added.items())),
        'new_host_namespace':'beijing_emit/web/story/tsn-sim/',
        'new_host_files_sha256':checked['new_web_asset_sha256'],
        'excluded_from_self_hash':[target.relative_to(ROOT).as_posix()],
        'excluded_temporary_paths':['tmp/**','**/__pycache__/**','.git/**'],
        'old_frozen_tsn_files_unchanged':346,
        'old_host_metadata_files_unchanged':checked['old_host_files_metadata_unchanged'],
        's06_content_reads_hashes_or_runtime_tests':False}
    target.write_text(json.dumps(manifest,ensure_ascii=True,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','new_tsn_artifacts':len(added),
                      'new_host_files':len(checked['new_web_asset_sha256']),
                      'manifest_sha256':sha(target.read_bytes())},sort_keys=True))

if __name__ == '__main__':
    main()
