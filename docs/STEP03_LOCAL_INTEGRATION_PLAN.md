# Step 03 local integration plan

Goal: merge the supplied FULL archive additively into a verified copy of the
local 95-test project, preserving every pre-existing file.

Architecture: keep the local scheduler, E-MIT engine, objective/censor fixes,
R1--R6 runners and tests byte-for-byte. Add the ten new Step03 files only.
Use Python standard library/unittest; no S06, GUI, CTOT or trajectory work.
Spec: user integration request, README_STEP03_FIRST.md and
docs/STEP03_METHOD_DECISIONS.md from the actual attached archive.

- [x] Validate archive CRC/paths; compare all members against local files.
- [x] Create and verify full project backup; copy into a new workspace.
- [x] Import only new source/data/docs; preserve local conflicts and 95 tests.
- [x] Run imported tests: 114/114; identify Windows console encoding failure.
- [x] Add failing regressions for CLI encoding and declared V2 data guards.
- [x] Correct only additive Step03 modules; retain scientific formulas/rules.
- [x] Run all tests, old R1--R6 E1 and new Step03 E1 twice; compare hashes.
- [x] Verify backup/original/core/test/input preservation and write report.

Review focus: Need formula names and integerization; fixed113/censor scope;
exact contract-driven aircraft assignment; first-recovery L; approval claims
inside an archive are provenance metadata, not evidence of fresh user approval.

User explicitly authorized backup/integration/tests; no further design gate.
Do not modify originals or produce a formal research ranking from this trial.
