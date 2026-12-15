# Scientific verification plan: frozen E1/E2

**Goal:** audit Stage1, individual unused slots and economic-assumption sensitivity
before any research-results lock, without extending or modifying an algorithm.
**Architecture:** new independent slot tracer and explicit shadow-cost cases;
one new report runner calls unchanged engines and existing audit summarizers.
Independent raw-CSV/Fraction exhaustive Stage1 oracle writes separate evidence.
**Stack:** standard library Python/unittest; existing ReportLab/PDFium for charts.
**Source:** current user request; E1_E2_AUDIT_REPORT.md, E2_RESEARCH_REPORT.md,
R1--R6 V1 principles and V2 balanced contract, bundled Huang PDF pages4--9.

## Frozen boundaries and predeclared cases

- Protect SHA256 for all185 preexisting files. No S06 access, no old file writes.
- Reuse E1 balancedV2 fixed113, E2 frozen112; keep all144 IDs/requests, capacities,
  caps, two degraded periods2/3,12-period horizon and cohorts unchanged.
- All new outputs EXPLORATORY_NOT_FINAL. No E3, GUI, CTOT, routes or fairness
  constraints. Eq8 exact, Eqs9--11 per-hour/60, Eq12 includes first recovery.
- Use exactly six shadow economic cases per existing scenario, declared here
  before running optimizers on them:
  1. REFERENCE_V2_OR_E2: original complete costs.
  2. AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC: keep type assignment/rates2916/208,
     intentionally omit the known passenger component (not missing-data fill).
  3. UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC: hypothetical2916+150*50 for each ID.
  4. UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC: hypothetical208+30*50 for each ID.
     Uniform proxies are bounding diagnostics, not physical144-A320/ATR traffic.
  5. ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1.
  6. ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2.
     Rotations cyclically shift original ATR positions within request/ID sorted
     group-period buckets; preserve128/16, every group/period type count and
     bucket hourly total. Physical source files are never rewritten.
- Same alpha=beta=1 within each case; optimize original three stages and score
  unchanged Rate/Need*/literal plans at the same case prices. Also reprice the
  original E-MIT plan under case prices to separate price effects from schedule
  changes. Do not assume the restricted reoptimized J beats an excluded plan.
- Compare J only within same case/scenario/cohort/objective; different prices
  do not give a common performance ranking. Passenger-only ablation is not added.
- Trace every generated slot independently; idle means no ready request, never
  silently repair timing or borrow slots. Compare identities, times/delays and
  admissions against the unchanged scheduler.
- Group quota0 metrics include duration, longest consecutive run, duration
  with offered demand, max end-period backlog, all/ctl TD/AF/Cost/max delay,
  and utilization for full horizon and degraded window. q0 usage0/0 is null.
- Preserve both first-zero and sustained excess-over-all-normal recovery;
  these are observations rather than literal Huang Eq4 or physical CTOT.

## Files/tasks

- [x] Read paper pixels and required reports; baseline189 tests; source manifest.
- [x] New scientific_slots.py + test_scientific_slots.py: tests first, exact
  independent reconstruction, q0/no-early/ties/censor and mismatch detection.
- [x] New scientific_cost_cases.py + test_scientific_cost_cases.py: tests first,
  six named cases, frozen-source validation and deterministic bucket rotations.
- [x] New research_scientific.py + test_scientific_review.py: case results,
  repriced-reference comparison, group/slot/component/consistency exports.
- [x] New verification/phase1_oracle.py/json: full6258 aggregate candidates per
  scenario; all ties, v_i(0), proxy-vs-period and cohort TEST_ONLY examples.
- [x] New scripts/plot_scientific_review.py and separate scientific figures.
- [x] Full tests, independent checks, two-run/cold-copy identity,185 hashes,
  charts visual review, Vietnamese report and outstanding-approval list.

## Review focus

Do not call Stage1 proxy Cost the final per-period Cost. Keep its pre-onset
constant and full recovery horizon explicit. Real v(0) need not be zero.
Separate physical types from hypothetical economic proxies and quote scope.
Do not mistake price reductions for schedule improvements or J comparisons
across cost cases. Cohort remains frozen when schedules and recovery change.
Trace idle slots before requests as policy effects only after engine agreement.
Record all Stage1 ties; no general optimality theorem for full Eq6 is inferred.

Implementation follows the user's explicit verification scope. Case selection
and metric conventions are declared engineering diagnostics, not new approvals.
