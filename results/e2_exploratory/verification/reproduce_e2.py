"""Re-run local evidence; all E2 outputs remain EXPLORATORY_NOT_FINAL.

Usage: python -B results/e2_exploratory/verification/reproduce_e2.py
       --backup-manifest <pre-E2 backup manifest JSON>
Only this TSN_SIM tree is writable. The external backup is read only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/e2_exploratory/verification"
sys.path.insert(0, str(ROOT))
from tsn_sim.e2_data import build_inputs, load_e2
from tsn_sim.io import check_output_file


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(name, args, cwd=ROOT):
    result = subprocess.run([sys.executable, "-B", *args], cwd=cwd,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check_output_file(OUT / name).write_bytes(result.stdout)
    if result.returncode:
        raise RuntimeError("verification command failed: " + name)
    return result.stdout.decode("utf-8", errors="replace")


def result_hashes(root):
    return {p.name: digest(p) for p in sorted((root / "results/e2_exploratory").glob("E2_*"))
            if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup-manifest", required=True)
    args = parser.parse_args()
    manifest = json.loads(Path(args.backup_manifest).read_text(encoding="utf-8"))
    protected = manifest["pre_E2_files_sha256"]
    backup = Path(manifest["backup"])
    assert digest(backup) == manifest["backup_sha256"]
    with zipfile.ZipFile(backup) as z:
        assert z.testzip() is None
        for rel, expected in protected.items():
            assert hashlib.sha256(z.read("TSN_SIM/" + rel)).hexdigest() == expected, rel
    assert all(digest(ROOT / rel) == expected for rel, expected in protected.items())
    a, b = build_inputs(ROOT), build_inputs(ROOT)
    assert a == b
    assert all((ROOT / rel).read_bytes() == blob for rel, blob in a.items())
    inputs = load_e2(ROOT)
    validator = execute("static_validation.log", ["tests/validate_inputs.py", "--root", "."])
    execute("e2_run_1.log", ["-m", "tsn_sim.research_e2", "--root", "."])
    first = result_hashes(ROOT)
    assert len(first) == 7
    execute("e2_run_2.log", ["-m", "tsn_sim.research_e2", "--root", "."])
    second = result_hashes(ROOT)
    assert first == second
    execute("e1_rerun.log", ["-m", "tsn_sim.research_step03", "--root", "."])
    prefix = "results/step03_exploratory/"
    e1 = {rel: expected for rel, expected in protected.items()
          if rel.startswith(prefix) and "/" not in rel[len(prefix):]}
    assert len(e1) == 5
    assert all(digest(ROOT / rel) == expected for rel, expected in e1.items())
    scratch = ROOT / "tmp/test_scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    cold = (scratch / ("E2_clean_" + uuid.uuid4().hex[:8])).resolve()
    assert cold.is_relative_to(scratch.resolve())
    # Excluding tmp also excludes the destination from recursive source traversal.
    shutil.copytree(ROOT, cold, ignore=shutil.ignore_patterns("tmp", "results", "__pycache__", ".git"))
    execute("clean_static_validation.log", ["tests/validate_inputs.py", "--root", "."], cold)
    tests = execute("clean_full_tests.log", ["-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"], cold)
    execute("clean_e1_run.log", ["-m", "tsn_sim.research_step03", "--root", "."], cold)
    execute("clean_e2_run.log", ["-m", "tsn_sim.research_e2", "--root", "."], cold)
    assert result_hashes(cold) == first
    assert all(digest(cold / rel) == expected for rel, expected in e1.items())
    after = {rel: digest(ROOT / rel) for rel in protected}
    assert after == protected
    report = {
        "research_status": "EXPLORATORY_NOT_FINAL", "verification_status": "PASS",
        "backup_sha256": digest(backup), "backup_crc_and_content_verified": True,
        "preexisting_file_count": len(protected), "preexisting_file_mismatches": [],
        "preexisting_files_sha256_after": after,
        "input_builds_identical": True, "frozen_E2_inputs_match_generator": True,
        "E2_input_hashes": inputs.hashes, "E2_output_files": len(first),
        "E2_run_1_sha256": first, "E2_run_2_sha256": second,
        "E2_clean_copy_sha256": result_hashes(cold), "E1_output_files_identical": len(e1),
        "E1_output_sha256": e1, "clean_copy_path": str(cold),
        "clean_test_summary": tests.splitlines()[-4:],
        "validator_summary": validator.splitlines()[-3:],
        "scope": "Only current TSN_SIM and its own internal clean test copy; no S06 access",
    }
    check_output_file(OUT / "reproducibility_audit.json").write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verification_status": "PASS", "protected": len(protected),
                      "E1_outputs": len(e1), "E2_outputs": len(first),
                      "clean_test_summary": report["clean_test_summary"]}, ensure_ascii=True))


if __name__ == "__main__":
    main()
