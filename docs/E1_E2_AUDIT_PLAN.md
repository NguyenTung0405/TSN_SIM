# E1–E2 analysis audit plan

**Goal:** explain group outcomes and utilization without changing frozen inputs,
engines, baseline rules or cohort policies. All new results EXPLORATORY_NOT_FINAL.
**Architecture:** a new analysis runner reads/reproduces current E1 V2 and E2,
uses the original scheduler/optimizer, and exports separate audit CSV/JSON.
**Stack:** standard-library Python/unittest; existing scientific plotting tools
for standalone PNG/SVG. No GUI, operational CTOT, S06, or new allocation model.
**Spec:** current user audit request; E2_RESEARCH_REPORT.md,
STEP03_METHOD_DECISIONS.md, R1–R6 contracts and bundled Huang source audit.

## Decisions fixed before analysis

- Preserve SHA256 of all133 pre-audit files, including existing E1/E2 outputs.
- E1 uses balanced V2 costs and fixed113; E2 uses its frozen112. Legacy V1
  research_sensitivity is not the E1 V2 beta experiment.
- Per-group ctl/all: TD, AF(delay>0), mean TD/N including zero-delay flights,
  mean among affected TD/AF as a separate field, max, Cost. Empty means NA.
  Group censoring withholds its full cost/delay metrics; global censoring
  withholds global totals. Never discard unfinished flights from denominators.
- Report first zero-backlog end boundary and sustained excess-over-all-normal
  clear boundary separately, measured from restoration240. Neither is literal
  Huang Eq4. Also report final admission time; continued future demand matters.
- Count quota as generated slots, admission as used slots. Unused allocated
  slots=q-n; unallocated=C-q. Report per-group/period, sector/period and windows
  full horizon, degraded2/3 and recovery4..11. No cross-period slot banking.
- E-MIT sensitivity alpha1,beta0/1/100/1000 calls unchanged three stages.
  Stage1 remains cost-only. Baseline plans remain fixed, J is rescored at each
  beta; rescoring is not baseline optimization. L includes first recovery.
- Show aggregate proxy marginal costs and one-unit exchanges to explain zero
  totals, without changing those totals or searching global Eq6.
- Check Rate and Need* raw formulas/independent integer reconstruction versus
  frozen plans; label Need*=beta_share*Cw as TSN adaptation, literal=share*K
  as underallocation diagnostic. Distinguish objective beta from demand share.

## Files and tasks

- [x] tests first: new audit_beta.py + test_audit_beta.py for fixed totals,
  exact Cost+betaL and proxy arithmetic, no legacy V1 substitution.
- [x] tests first: new research_audit.py + test_e1_e2_analysis.py for group
  aggregation/conservation/recovery/utilization, empty/censored cases and exports.
- [x] new scripts/plot_e1_e2_audit.py: four labeled scientific figure pairs.
- [x] new results/e1_e2_audit/: primary and beta CSV/JSON, diagnostic tables,
  verification logs/hash manifests; never write an existing result directory.
- [x] full tests, two-run byte/hash reproduction, independent group and beta
  checks, all133 protected files unchanged, visual figure inspection.
- [x] Vietnamese report with mechanisms, limits and researcher decisions.

## Review focus

Avoid averaging group means to get sector means; use matching flight counts.
Do not call low-demand groups unaffected merely because their quota is0.
Separate natural all-normal slotting backlog from degradation excess.
Do not infer equality of allocated quota and actual admissions.
Do not compare E1/E2 raw J as a controlled single-factor causal experiment.
Do not infer fairness or optimality outside the fixed Stage1 domain.

Initial validator/test baseline: 168/168 PASS before new code.
Pre-audit SHA256 manifest: results/e1_e2_audit/verification/PRE_AUDIT_MANIFEST.json.
Implementation follows the user's explicit audit scope; routine metric/report
choices above are declared analytical conventions, not researcher approval.
