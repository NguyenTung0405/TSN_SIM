# TSN_SIM Step 02 implementation report — finalized 2026-10-26

Status: **ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT**.
E1 optimization: **NOT_READY**. E1 a_f remains **PROVISIONAL**.

## What is implemented

- Independent standard-library Python package tsn_sim; no S06 imports,
  application integration, GUI, flight paths, ETOT/CTOT or baseline methods.
- Explicit quota API/CLI, strict validation, exact Eq. (8) slot construction,
  deterministic request/ID FSFS ordering, zero quota, actual admissions n,
  cross-period backlog conservation and fixed-horizon censoring.
- Independent invariant audit for identity conservation, slot legality,
  no early service, earliest-slot ordering, quotas, admissions, demand and
  backlog. Full TD is withheld if any flight remains unfinished.
- Huang Section 4.1 aggregate-capacity DP / Eq. (13) / Algorithm 1;
  Section 4.2 integer candidates with explicit Algorithm 2 interpretation;
  Section 4.3 / Figure 7 constrained layered search. Phase 3 obeys sector
  equality in every degraded period and preserves phase-1 aggregate totals.
- Pluggable, explicitly named Cost and L callbacks with mandatory weights;
  Eq. (9)--(11) per-hour cost adapter with minute conversion; Eq. (12)
  explicitly selected boundary convention. All supplied cost examples are
  TEST_ONLY. No approved E1 per-flight cost data are available.
- Immutable input hashes, deterministic JSON/CSV exports, research labels,
  separate E0 slot-aligned fixture, and independent brute-force toy oracles.

## Source verification and limits

Read all four required contract documents and the bundled Huang PDF,
especially printed pp3--9. Inspected rendered Eq. (5), Figures 4/7 and
Algorithms 1/2. An independent audit is recorded in
[HUANG_STEP02_DISCREPANCIES.md](HUANG_STEP02_DISCREPANCIES.md).

Eq. (5) has **floor(tau/(2q))**, which the input memo omits. Eq. (8) has
unrounded tau/q, despite the example's 60/8=7 labels. The implementation
follows the equations and keeps the two quantities separate. With absent
aircraft-pair inputs, only the count component is exported for E1.

The printed Eq. (12) endpoint includes the first recovery quota; the
implemented named convention is not an approved E1 reporting choice.
TSN uses q<=K as contracted, rather than Eq. (7)'s strict printed inequality,
while maintaining sector equality for optimizer candidates. Scheduler
feasibility alone is <=, since unused explicit quota is valid.

For two degraded periods, bounded pair enumeration matches Algorithm 2's
stated distinct-separator construction. For more periods, complete weak
compositions differ; both modes are explicit. Algorithm 1 initialization
and deterministic tie handling are documented, not assumed from pseudocode.

The three-stage method is **not a global Eq. (6) optimum guarantee**.
Tests show a concrete actual-slot/cost counterexample where its fixed-total
solution differs from a full joint oracle. INFEASIBLE at phase 3 is reported
without secretly changing the aggregate allocation or introducing a solver.

## Verification record

Before implementation:

```text
python -B tests/validate_inputs.py --root .
PASS_STATIC_CORE_TIMING_REVIEW_PENDING 25/25
python -B -m unittest discover -s tests -p 'test_*.py' -v
Ran 7 tests — OK
```

Final verification on 2026-10-26 (Asia/Saigon):

| Check | Command / evidence | Result |
| --- | --- | --- |
| Original static validator | python -B tests/validate_inputs.py --root . | PASS_STATIC_CORE_TIMING_REVIEW_PENDING, 25/25 |
| Full unit/invariant/oracle suite | python -B -m unittest discover -s tests -p 'test_*.py' -v | 76 tests, 0 failures, 0 errors |
| Clean source copy, excluding tmp/results | Same full test command, then smoke runner | 76 tests pass; smoke exit 0 |
| Reproducible smoke | python -B tests/run_engineering_smoke.py, twice | 13 artifacts byte-identical |
| E1 research readiness | python -B -m tsn_sim optimize --root . | NOT_READY, exit 2, Cost/L/J null |
| Immutable inputs | Four SHA256 comparisons to Step 01 lock | All four match |

The 76 tests comprise 24 scheduler, 26 optimizer, 9 objective adapter,
10 integration and the original 7 validator tests. Scheduler verification
includes an independent exhaustive slot-subset oracle across 756 toy cases.
Optimizer oracles enumerate aggregate totals, integer candidates and
constrained combinations; an actual-slot counterexample also distinguishes
the three-stage restriction from a global joint optimum.

TDD exercised missing APIs before implementation. Review findings were
reproduced before correction: passenger cohort iterator/mutation handling,
Decimal inputs, numeric precision above 2**53, linked export targets and
standalone status labels, strict numeric audit metadata, and clean-source
scratch setup. Exact Fraction arithmetic persists through the supplied cost
adapter and optimizer comparisons; public diagnostic values convert to float.
Callback-side rounding cannot be undone.

Two independent reviews checked source mathematics and implementation.
The final reviewer identified the clean-source scratch dependency; it was
reproduced, fixed, and verified with the full clean-copy suite. No known
important code finding remains; research approvals below remain unresolved.

Machine-readable evidence is in
[verification.json](../results/engineering_smoke/verification.json);
full logs are unittest.log, static_validation.log and
clean_source_verification.log in the same engineering_smoke directory.

The inherited tests' seven assertions are retained. Their temporary-copy
harness alone now uses TSN_SIM/tmp/test_scratch and excludes tmp/results,
so it neither writes test copies elsewhere nor recursively copies itself.
The original validator is unchanged.

Workspace exception in the initial inherited baseline run: the unmodified
seven-test harness used the operating system's default temporary directory,
then cleaned up its copies. This was corrected by the harness change above;
subsequent verification, clean copies, render scratch and all delivered files
stay within TSN_SIM. No external application or S06 was imported or modified.

## Generated engineering artifacts

All artifacts have the classification
ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT:

| Directory / file under results/engineering_smoke | Observed engineering behavior |
| --- | --- |
| E0_slot_aligned/ | Separate TEST_ONLY all-normal five-group fixture: 144 scheduled, zero delay |
| E1_explicit_quota/ | Explicit TEST_ONLY quota fixture: 144 scheduled, none unfinished; not E-MIT output |
| TEST_ONLY_zero_quota_censored/ | Edge-case plan: 144 unfinished at 720, CENSORED, full TD null |
| E1_optimizer_status.json | NOT_READY, E1 timing PROVISIONAL, Cost/L/J null |
| verification.json and smoke_summary.json | Hashes, commands/statuses, reproducibility checks |

Each schedule directory contains schedule.json, flights.csv, group_period.csv
and manifest.json. Its manifest includes input/fixture SHA256, paper hash,
source hashes, quota-plan hash, status, units and assumptions. This is the
13-file set compared byte-for-byte across repeated runs; logs are excluded
from that deterministic-artifact count.

The E1 fixed-quota fixture uses (3,3,2,2,2) in periods 2 and 3 and the normal
caps elsewhere. This is a named TEST_ONLY scheduler input, not an optimized
allocation or invented baseline. The zero-quota case deliberately tests
scheduler feasibility/censoring under <=; it is not an optimizer candidate
satisfying sector equality. No numeric capacity input was changed.

## Changed files

- New: tsn_sim/__init__.py, __main__.py, scheduler.py, emit.py, objectives.py,
  io.py.
- New tests: test_scheduler.py, test_emit.py, test_objectives.py,
  test_integration.py; named TEST_ONLY quota/E0 JSON fixtures.
- New reproduction runner: tests/run_engineering_smoke.py.
- Modified test_validator.py: scratch/copy harness only, seven assertions
  unchanged.
- New docs: implementation plan, this report, STEP02_USAGE.md,
  HUANG_STEP02_DISCREPANCIES.md and IMPLEMENTATION_BLOCKERS.md.
- Modified README.md: Step 02 entry points above preserved Step 01 history.
- New engineering output under results/engineering_smoke; PDF review scratch
  under tmp. No original capacity/demand/timing values were changed.

## Research decisions / Step 03

[IMPLEMENTATION_BLOCKERS.md](IMPLEMENTATION_BLOCKERS.md) specifies the required
aircraft/passenger cost mapping, currency/rates, F_ctl and gate-delay scope,
weights, L endpoint, E1 timing approval and paper-discrepancy decisions.

Step 03 can use the engineering interfaces. Research comparison/ranking is
not ready until that contract is approved. Rate-based and Need-based* remain
Step 03 work; no baseline numbers or claims have been fabricated.
