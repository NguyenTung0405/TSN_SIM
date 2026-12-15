# Acceptance checklist for Codex Step 02

## Mandatory checks (all must pass)
1. Existing `python tests/validate_inputs.py --root .` reports 25/25; existing `python -m unittest discover -s tests -p 'test_*.py' -v` still passes 7 tests.
2. No edits to `config/scenario.json`, `data/groups.csv`, `data/capacity_by_period.csv`, `data/flights_E1_timing_provisional_144.csv`; compare SHA256 before/after.
3. CLI or API accepts a documented period/group quota plan; rejects negative/noninteger q, over-cap q, sector over-cap, shared-budget violations and invalid period ids.
4. For q=0, no slots or admissions, and no divide-by-zero.
5. Slot duration and first slot start follow Eq. (8) and period boundary semantics; source Eq. (5) MIT is reported independently and is not equated with the slot span.
6. All admissions satisfy s_f>=a_f and the right period; `n_(i,j)` is counted from actual scheduled admissions and can differ from `q_(i,j)`.
7. Backlog by group: B_end=B_begin+D_new-n; no dropped or duplicated flights; if pending after period 11, mark CENSORED (and count unfinished), no fake complete TD.
8. No G4/G5 double budget, no automatic borrowing; normal 23, reduced 12, restored 23.
9. Determinism: same inputs and tie break generate byte-identical (or numeric-identical with stable sorting) results.
10. Small toy optimization test matches brute-force minimum with verified cost/L fixtures; failed/unknown objective input leads to explicit NOT_READY status, never a made-up zero cost.
11. E0 fixed scenario has requested times aligned to available slots, and scheduler adds no avoidable delay.
12. Outputs include flight-level schedule, group x period quota, group x period admissions, backlog, violations, and explicit research-status labels; without approved costs mark only ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT.

## Out of scope in Step 02
Do not modify S06; do not create GUI, route/geometry, ETOT/CTOT, real aircraft speed or wake classification, physical sector safety checks, baselines or research-quality Cost/L/J comparison until separate approval.

## Delivery format
- `src/` or `tsn_sim/` independently runnable Python module.
- `tests/` with explained unit and invariant tests.
- `docs/STEP02_IMPLEMENTATION_REPORT.md` with exact command, passed test count, created outputs, papers equations, unresolved assumptions and source/TSN adaptations.
- Output CSV/JSON from test execution clearly under `results/engineering_smoke/` if generated; no published result claims.
- `docs/IMPLEMENTATION_BLOCKERS.md` before Step 03.
