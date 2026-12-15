# Report package V1 preparation plan

**Goal:** prepare approval DRAFT and supervisor reporting artifacts from existing
verified E1/E2 results, without any new simulation or research approval.
**Architecture:** read-only report-data builder reads frozen scientific/audit
JSON and verification evidence; writes provenance-rich CSV/JSON in a new folder.
Separate deterministic chart script and Vietnamese documents use those sources.
**Stack:** Python standard library/unittest; existing ReportLab/PDFium for figures.
**Spec:** user Parts A/B/C, current scientific/audit/E2 reports, R1--R6/V2 and
Huang PDF. Initial evidence223 tests PASS;243 old files protected by SHA256.

## Boundaries

- No source/data/engine/baseline edits, S06, E3, GUI, CTOT or algorithm execution
  in the new builder. Only existing sourced outcomes and descriptive arithmetic.
- Contract root RESEARCH_CONTRACT_V1_APPROVAL_DRAFT.md is version1.0 DRAFT;
  decisions C01--C12 remain pending, blank researcher/date/signature fields.
- Main tables show E-MIT restricted, Rate integerized, Need* TSN on E1/E2;
  literal Need remains a separate source diagnostic, not a primary comparison.
- Primary Cost_ctl uses113(E1)/112(E2); Cost_all144. Same-price alpha=beta1.
  Beta0/1/100/1000 points copied from verified audit, no reoptimization here.
- Fairness is descriptive: group means/maxima/end-period backlog/quota-zero
  exposure and range/ratio. No new scalar fairness score, fairness constraint,
  or assertion that a method is fairer. Recovery definitions remain separate.
- Every CSV row and figure carries EXPLORATORY_NOT_FINAL, source and SHA256,
  units and calculation/method notes. No J ranking across scenario/prices/beta.
- Historical scientific223 checks remain historical evidence; reporting tests
  get a separate final manifest, not silently relabeling old test counts.

## Tables and files

- B01 COMPARISON:6 primary scenario/method rows.
- B02 GROUP_PERIODS:360 group/period rows with q,n,backlog and time boundaries.
- B03 FAIRNESS_GROUPS:30 rows, all/ctl metrics and group exposure.
- B04 FAIRNESS_SUMMARY:6 rows, descriptive dispersion; no approved fairness score.
- B05 RECOVERY_SECTOR:6 rows, both end-period definitions and final admission.
- B06 RECOVERY_GROUP:30 group rows, same definitions.
- B07 BETA_COST_L:24 existing scenario/method/beta points.
- B08 UTILIZATION:18 existing full/degraded/recovery window summaries.
- B09 VERIFICATION_SUMMARY: sourced historical tests/hash/reproduction/oracle evidence.
- B10 SOURCE_CATALOG: file hashes, roles and methodological source citations.
- REPORT_DATA_EXPLORATORY.json and DATA_DICTIONARY_EXPLORATORY.json:
  complete primary/beta sources, table metadata and units, source schema.
- Nine PNG/SVG figure pairs F01--F09: Cost/TD; six group-dynamics figures;
  Cost--L sampled points; beta Cost/L/J response. No Pareto/global-frontier claim.
- Root contract draft; docs/SUPERVISOR_REPORT_V1_DRAFT.md (Parts C/Q&A);
  docs/REPORT_PACKAGE_V1_INDEX.md (captions, release checklist and file links).

## Tasks

- [x] Read/cross-check current dossier and source-version precedence; snapshot243.
- [x] Contract draft and evidence-based Vietnamese supervisor narrative.
- [x] Tests-first report_package_v1.py and test_report_package_v1.py; source
  links/signatures, weighted denominators, descriptive fairness, label/unit checks.
- [x] Nine standard plotting-tool figures; inspect labels/captions and data.
- [x] Full tests, two-run data/figure identity,243 hash preservation and review.
- [x] Index with approval conditions and documents suitable after approval.

## Review focus

Avoid superseded E1 V1 costs, duplicate E1 Rate/Need* evidence, mixing ctl/all
or beta signatures, calling proxy Cost final Cost, or calling descriptive
disparity an approved fairness criterion. Cite Huang p4 no-early constraint(1),
not Eq.(1) (which defines T_fc on p3). Do not count tests as researcher approval.
