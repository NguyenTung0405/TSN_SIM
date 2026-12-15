# E2 skew-demand implementation plan

**Goal:** implement an independent, precommitted exploratory E2 without changing
any existing E1 data/code/tests or the Huang optimizer/scheduler.
**Architecture:** add e2_data.py (deterministic frozen inputs), e2_rounding.py
(explicit rounding sensitivity), research_e2.py (shared-engine evaluation/export).
**Stack:** Python standard library, unittest, existing exact scheduler/optimizer.
**Spec:** current user E2 request, STEP03_LOCAL_INTEGRATION_REPORT.md,
R1--R6 contracts, STEP03_METHOD_DECISIONS.md and bundled Huang PDF.

## Constraints and predeclared choices

- Label every E2 artifact EXPLORATORY_NOT_FINAL. No S06, GUI, CTOT or routes.
- D=(5,5,5,2,1), 18 per active period, 8 active periods, 144 distinct E2 IDs.
- Copy E1 capacities/caps/horizon exactly: 60 minutes, 12 periods, reduced2/3.
- Timing: 60*j+(rank+0.5)*60/D_g+offset_g, same E1 offsets (-2,-1,0,1,2).
- IDs E2F001..E2F144 assigned after sorting by request time, group, local rank.
- Keep 128 A320/16 ATR72 and existing economic hourly/passenger coefficients.
- ATR totals proportional to demand, Hamilton with lex ties: (5,4,4,2,1).
- Predeclared period pairs: (G1,G2),(G3,G1),(G2,G3),(G1,G4),
  (G2,G3),(G1,G5),(G2,G4),(G3,G1). Two ATR per period.
- Within selected group-period, use (prior selected occurrences+group index)
  modulo its demand, after sorting requests/IDs, as in the E1 rotation family.
- Derive/freeze cohort before optimization from SAME-E2 all-normal schedule:
  requests>=120 plus pre-onset flights not admitted before120. Never reuse113.
- Same Cost_ctl scope, Cost_all reporting, alpha=beta=1 and recovery-inclusive
  L for every valid E2 plan. J is a mixed-unit score, not money.
- Primary Rate and Need* reuse existing Hamilton/lex implementation.
- Sensitivity: reverse Hamilton ties, independent floor and half-up.
  Invalid over-cap rounding is reported without schedule/Cost/J or repair.
- Literal Need remains beta*K diagnostic, half-up primary/floor sensitivity;
  never fill its missing capacity to turn it into beta*Cw.
- Recovery measures are named scheduler observations; no literal Eq4 claim.
- No E2 result-driven tuning of generation, cohort, rounding or costs.

## Tasks

- [x] Data: test first; generate, validate and hash separate E2 inputs/config.
- [x] Rounding: test first; exact raw quotas, variants, rejection and roles.
- [x] Runner: test first; E-MIT/original baselines, common scheduler/metrics,
  sensitivity, recovery observations, violations and classified CSV/JSON.
- [x] Verification: original121 + new tests, two input/output reproductions,
  independent small/full restricted oracles, E1 output and byte/hash preservation.
- [x] Independent review and Vietnamese research report with approval limits.

## Review focus

Check boundary/ID ordering; drift after freezing; no cohort selection by
optimizer result; capacity-filling versus underuse diagnostics; invalid
half-up Rate; unchanged E-MIT core; same J signature within E2 but different
E1/E2 cohorts; censored costs/TD withheld; distinguish recovery from L.

## Initial evidence

Validator25/25 and original121/121 tests pass before edits.
Verified backup: TSN_SIM_BACKUPS/TSN_SIM_before_E2_20261026_c97b615e.zip.
Its adjacent manifest preserves SHA256 for all96 pre-existing files.
The user authorized scenario implementation in this turn; proceed under the
declared exploratory choices without treating them as research approval.
