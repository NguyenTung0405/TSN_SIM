# R1--R6 review status (2026-10-26)

This directory now includes the R1--R6 exploratory integration. Read
[the current review contract](TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md) and
[the verification report](TSN_R1_R6_VERIFICATION_REPORT.md) before using the
historical Step 02 blocker list below.

- R1 approves using the SAME 144 E1 request times as an additional decision
  layer; the locked source file retains its original PROVISIONAL label.
- R2-B approves the mixed economic-cost approach in principle. The concrete
  128 A320 / 16 ATR72 split and every-ninth-ID allocation remain under review.
- R3 approves dual cost scopes in principle. Fixed 113 IDs are a proposed
  TSN proxy, not literal dynamic Huang F_ctl, and still need separate approval.
- R4 approves L including first recovery and excluding onset; R5 approves
  primary alpha=beta=1; R6 requires all TSN adaptations to remain explicit.
- Exploratory execution is available via tsn_sim.research_trial and
  research_sensitivity. The original Step 02 optimize command remains a
  deliberately separate NOT_READY interface; it does not load this extension.

**Current research decisions still pending:** (1) approve or replace the
aircraft-ID distribution (ATR72 currently only G3=8/G4=8); (2) approve the
fixed onset/carry-in cohort of 113, or specify a separately named dynamic
F_ctl/T_fc alternative. Do not change the original files to resolve them.
No formal method ranking or Step 03 baseline comparison is approved yet.
Cost units are the paper's assumed units, not VND/USD or observed expenses.

## Historical Step 02 blockers (retained for provenance)

The statements below describe the pre-R1--R6 release. In particular, its
claims that timing/L have no approval and that only FULL_HORIZON_TEST_ONLY
exists are superseded by the review-level decisions and implemented fixed
scope above. They are not the current status of the exploratory modules.

# Step 02 research approval blockers

Status: **ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT**. E1 optimizer status:
**NOT_READY**. Missing values are absent/null, never substituted with zero.

The implementation may be exercised on explicitly named TEST_ONLY fixtures.
No E1 Cost, L, J, performance ranking, global-optimality statement or baseline
comparison is authorized by this implementation.

## Decisions required before E1 optimizer results

1. **Per-flight aircraft delay cost.** Provide a complete, versioned mapping
   for all 144 flight IDs to an approved hourly aircraft cost, with category
   definition, provenance, currency and price basis. The paper's Table 3
   H/M/L coefficients do not establish a mapping to these synthetic flights.
   Do not infer aircraft types or costs from research group, STAR or airport.
2. **Passengers.** Approve passenger counts, passenger categories and hourly
   delay rates/cohort treatment for each flight. Empty fields do not mean
   zero passengers. An explicitly approved no-passenger-cost model would be
   a documented change to the objective, not an implicit default.
3. **Cost scope and time event.** Huang Eqs. (9)--(11) use the affected set
   F_ctl during flow control and takeoff delay. TSN schedules an abstract
   research-gate admission. Approve whether admission delay is the intended
   proxy, which flights enter F_ctl, how recovery ends, how pre-imbalance
   slot delay/carry-in is handled, and what to do if the finite horizon
   censors a flight. The provided adapter implements only explicitly named
   FULL_HORIZON_TEST_ONLY scope; it is not an approved F_ctl resolution.
4. **Weights and units.** Approve alpha, beta, normalization/scaling between
   monetary Cost and squared-quota L, and definition/name of any reported J.
   Eq. (6) includes weights, Eq. (14) writes Cost+L without them. There are
   no production defaults. Delay minutes are divided by 60 for hourly costs.
5. **L endpoint.** Approve the Eq. (12) boundary convention. Its printed
   j=1..T_imb sum requires q at T_imb+1. The paper-oriented implementation
   option includes 2→3 and 3→4 for TSN, with q_i,4=K_i, and excludes 1→2.
   IMBALANCE_ONLY is separately named; neither is an approved E1 metric yet.
6. **E1 request timing.** Approve or replace, through a new versioned input
   release, PROVISIONAL a_f and MIDPOINT_STRATIFIED_STAGGER_V02. Do not edit
   this locked 144-flight file in place. Normal-slot quantization can create
   delay before degradation, so total early delay is not a weather effect.
7. **Paper discrepancies and claim scope.** Approve equation-first exact
   Eq. (8) slots despite Figure 4's truncated example; the Eq. (5) floor;
   q<=K versus printed q<K; Algorithm 1's complete initialization; candidate
   mode for any future T>2; deterministic tie handling. Accept that phase 3
   optimizes only within the aggregate totals selected by phase 1. A full
   joint optimum requires a separately named method/oracle and must not be
   substituted silently for Huang's three stages. See
   [source audit](HUANG_STEP02_DISCREPANCIES.md).

## Fixed constraints, not open assumptions

- Five groups; normal caps (5,5,5,4,4); G4/G5 fixed 4+4 from budget 8;
  no cross-borrowing. Normal sector capacity 23; degraded periods 2 and 3
  each have capacity 12. Recovery begins at period 4.
- Optimizer candidates obey per-period sector equality; the scheduler may
  accept a feasible underused explicit quota plan (<=). Admissions are n,
  not q. Quotas cannot be transferred to another period.
- Twelve periods only; unfinished identities remain CENSORED at t=720.
  Full TD and complete-flight costs are unavailable when unfinished.
- No S06 imports/modifications, operational separation certification,
  CTOT/ETOT/flight paths, GUI, or new baseline methods.

## Step 03 readiness

**Engineering interfaces are available** for explicit quota schedules,
normal recovery, candidate search, injected objectives and audited exports.
**Comparative research is blocked** until decisions 1--7 are approved and
recorded in a new research contract/data version. Rate-based and Need-based*
are not implemented or fabricated in Step 02; their rounding, allocation
feasibility, common scheduler and metrics must be specified in Step 03.
