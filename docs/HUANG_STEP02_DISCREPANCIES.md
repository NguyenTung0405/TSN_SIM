# Huang Step 02: verified discrepancies and implementation boundaries

## R1--R6 status layer — 2026-10-26

The mathematical source audit below is retained. Its original Step 02
approval statements are historical: the current
[R1--R6 review contract](TSN_RESEARCH_CONTRACT_R1_R6_v1_REVIEW.md) now approves
same E1 requests (R1), mixed costs in principle (R2-B), dual scopes in
principle (R3), recovery-inclusive L (R4), primary unit weights (R5) and
explicit adaptations (R6). Aircraft-ID allocation and the particular fixed
113-flight proxy are still under review. Exploratory runs do not establish
official results, dynamic F_ctl equivalence, or global Eq. (6) optimality.
See [the current verification](TSN_R1_R6_VERIFICATION_REPORT.md).

Additional verified source ambiguity: p4 constraint (1) prints strict
t_c>t_e, while p5 slot allocation says at or later than t_e and Figure 4
admits its first flight without delay. TSN follows the p5 no-early >= rule;
it does not add a positive delay merely to satisfy that strict printed sign.

Status: `ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT`.

This is a scientific source audit, not a performance result or an operational safety assessment. The source is the bundled `references/Huang_et_al_2019.pdf`, *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management*, DOI 10.1155/2019/6059608. Page numbers below are the printed PDF page numbers. Equations and figures were checked against the PDF; extracted text alone loses mathematical glyphs.

The audit separates source facts, TSN engineering choices, and research approvals. A source-supported equation correction does not approve the provisional timetable, aircraft/passenger mapping, weights, or research use of an output. It does not change any Step 01 numeric input.

## 1. Eq. (5) includes a floor; MIT and slot span are different

**Source fact — p4, Eq. (5); p5, Fig. 2 and Table 2.** The count-based part is rounded down:

`MIT(i,j) = max(floor(tau / (2*q(i,j))), separation_time)`.

With `tau=60` minutes, Fig. 2 gives 3 minutes for quota 8, 2 minutes for quota 12, and 10 minutes for quota 3. These agree with the floor. Without it, the first two values would be 3.75 and 2.5 minutes. The earlier `docs/HUANG_METHOD_CHECKS.md` summary omits the floor and must not override the PDF.

**TSN engineering choice.** Evaluate the floor in the declared minute unit; convert Table 2 separation seconds to minutes before taking the maximum. For the agreed quota range 1 through 5, the count component is respectively 30, 15, 10, 7, and 6 minutes. Its minimum, 6 minutes, exceeds the largest Table 2 value, 109 seconds. Thus the count term dominates within this synthetic parameter range even though an approved flight-to-aircraft-type mapping is absent. This conditional comparison is not an operational separation finding.

For `q=0`, produce no slots or admissions and report MIT as unavailable/NA. Do not divide by zero or represent an unavailable interval as a meaningful infinite operational restriction. The same zero-resource handling is needed when the aggregate allocation in Algorithm 1 is zero.

**Research approval boundary.** The actual aircraft/pair mapping remains unapproved. Do not infer real aircraft types or certify physical safety from this calculation.

## 2. Eq. (8) is exact, but the example truncates 7.5 to 7

**Source fact — p5, Section 3.1, Eq. (8); p6, Fig. 4.** The equation states:

`slot_span = tau / n_slot`, with `n_slot = quota`.

There are no floor brackets in Eq. (8). However, the prose gives `60/8 = 7 minutes`, and Fig. 4 shows 23:07 after 23:00 under normal quota 8. Exact division gives 7.5 minutes and 23:07:30. This is an internal equation/example inconsistency; the example cannot establish an exact unrounded implementation by itself.

**TSN engineering choice.** Follow Eq. (8) exactly, using rational or equivalently precise deterministic slot times. For a period `[b,b+tau)` and positive integer quota `q`, use starts `b+k*tau/q`, for `k=0,...,q-1`. Assign flights in stable requested-time order to the first unused start at or after the request. Slots at the right endpoint belong to the next period. Unused slots do not become an additional future quota. These boundary and tie rules make the scheduler concrete; they are documented engineering conventions, not extra claims that the paper specifies every implementation detail.

Report the Eq. (5) MIT separately from the Eq. (8) slot span. For example, at TSN quota 4, they are 7 and 15 minutes respectively. Reproducing the paper's illustrated truncated 7-minute normal slots would be a separate explicit variant, not an invisible alteration of Eq. (8).

**Research approval boundary.** Document the equation-first choice before any research comparison. It does not resolve approval of the requested-time generator.

## 3. Eq. (12) includes the first recovery transition

**Source fact — p6, Eq. (12).** The printed sum is:

`L_i = sum(j=1,...,T_imb) (q(i,j+1)-q(i,j))^2`.

The upper limit is `T_imb`, not `T_imb-1`. Consequently the final term refers to period `T_imb+1`, the first recovery period. The sum does not include a preceding normal-to-first-imbalance transition.

**TSN engineering choice.** For the imbalance at TSN periods 2 and 3, the paper-oriented boundary convention is:

`L_i = (q(i,3)-q(i,2))^2 + (K_i-q(i,3))^2`.

Normal quota returns at period 4. A within-imbalance-only sum omits the second term. A full-horizon sum additionally includes the normal-to-imbalance transition `(q(i,2)-K_i)^2`; it is a different convention. Record the selected convention in every objective manifest rather than using the same `L` label for all three.

**Research approval boundary.** The paper-oriented interpretation is suitable for an explicit test fixture. The final research `L` convention and its weight still require researcher approval.

## 4. Eq. (7): equality of sector quota and a strict-cap inconsistency

**Source fact — p4, Eq. (7); p7, Algorithm 1, lines 13–15.** Eq. (7) sets the sum of corridor quotas equal to the degraded sector capacity in each imbalance period. Its printed individual bound uses strict `< K_i`. The accompanying prose says a quota cannot exceed the normal level, while Algorithm 1 rejects an aggregate allocation only when it is greater than `T_imb*K_i`. That algorithm therefore allows equality at the aggregate cap. These presentations are not completely consistent.

**TSN engineering choice.** The agreed TSN contract governs: integer `0 <= n(i,j) <= q(i,j) <= K_i`, sector `sum_i q(i,j) <= C_j`, and the G4/G5 shared budget. The paper-oriented optimizer uses `sum_i q(i,j) = C_j` during the two degraded periods when feasible. The general quota validator continues to accept feasible underallocation. Actual admissions may be below allocated quota and must not be forced to equal sector capacity.

The use of `<= K_i` is an explicit TSN choice consistent with its approved contract and Algorithm 1's guard; it is not a claim that the strict inequality is absent from the printed Eq. (7). A strict-cap reproduction would have a different feasible set and must be named separately.

**Research approval boundary.** Any relaxation of the optimizer's sector equality, or change to the agreed group caps/budget, requires an explicit model change. Never change capacities to obtain a preferred outcome.

## 5. Algorithm 1 needs complete states and is an aggregate proxy

**Source fact — pp6–7, Section 4.1, Eqs. (9), (13), Algorithm 1.** Phase 1 calculates a corridor cost `v_i(A)` using uniform slot spacing `T_imb*tau/A` across the entire imbalance interval and normal spacing during recovery. It minimizes the sum of these delay-cost proxies and returns one aggregate allocation `A_i`. It does not include `L` in that phase. Later phases distribute each fixed `A_i` across periods and select a combination.

The pseudocode does not give numerical values for every initial state. In particular, it says to initialize `V_i(0)` without specifying the cost, line 3 references a group index that is not yet established, and first-corridor predecessor values needed by backtracking are not stated.

**TSN engineering choice.** Complete the resource DP explicitly:

- `V_0(0)=0`; `V_0(j)=infinity` for positive resource totals.
- `v_i(0)` is the defined recovery-only schedule cost, with no imbalance slots. It is not automatically zero.
- `V_i(0)=sum(k=1,...,i) v_k(0)` when these costs are available; assigning zero would discard the costs of zero-resource groups.
- Initialize valid first-corridor allocations through `min(SC,T_imb*K_1)` and all other states as unreachable. Its predecessor is zero.
- Reject missing, non-finite, unavailable, or censored objective values explicitly. They are not zero-cost alternatives.

The aggregate proxy is not the eventual per-period schedule cost. Freezing its selected totals limits the subsequent search. Even an exact constrained search over all candidates with those totals establishes an optimum only within that restricted candidate space, not necessarily the global minimum of Eq. (6).

### Concrete weighted counterexample (TEST_ONLY)

This example is mathematical engineering evidence, not TSN flight or cost data. Use two groups, two imbalance periods of length 1, sector capacities `(1,1)`, and normal group caps `(2,2)`. Recovery begins at time 2 with normal slots. G1 has one request at time 0 with delay cost 10 per time unit; G2 has one request at time 1 with delay cost 30 per time unit. Set the outer objective weights `alpha=beta=1` and use the Eq. (12) recovery convention above.

The aggregate proxy's single slot for `A=1` is at time 0. G2 therefore misses it and waits until recovery at time 2. Its two-slot proxy for `A=2` has starts 0 and 1. Thus phase 1 has:

| Aggregate totals `(A1,A2)` | Proxy G1 cost | Proxy G2 cost | Proxy total |
| --- | ---: | ---: | ---: |
| `(0,2)` | 20 | 0 | 20 |
| `(1,1)` | 0 | 30 | 30 |
| `(2,0)` | 0 | 30 | 30 |

Phase 1 uniquely selects `(0,2)`. Per-period sector equality then forces G1 quotas `(0,0)` and G2 quotas `(1,1)`. G1 waits until time 2, so `Cost=20`. Their recovery-inclusive loads are 4 and 1, giving `J=20+5=25`.

The feasible allocation G1 `(1,0)` and G2 `(0,1)` admits both flights at their requests. It has `Cost=0`; loads are 5 and 2, giving `J=7`. Therefore a feasible allocation excluded by the selected aggregate totals has a strictly smaller weighted objective. This disproves a general global-optimality guarantee for the three-stage restriction, even with unit outer weights and a unique aggregate winner.

### Ties and no feasible combination

**Source fact.** Algorithm 1 updates on a strict cost improvement. Depending on traversal, it retains a representative of tied proxy optima. Equal proxy costs do not imply equal final `Cost+L` or equal feasible per-period combinations.

**TSN engineering choice.** Record the tie rule and whether all tied aggregate vectors are retained. If one representative is used, label the final optimum as conditional on that representative. Retaining all proxy ties improves coverage but does not establish global optimality, because the counterexample already has a unique proxy winner.

If the selected aggregate totals have no feasible per-period combination, return an explicit no-feasible-combination status with diagnostics. Do not silently substitute another aggregate vector, relax sector equality, change caps, or present an infeasible proxy solution as a finished strategy. A deliberate fallback or broader enumeration must be a named mode with its own coverage claim. Generalized inputs can encounter this issue; it is not asserted to occur for the agreed TSN instance.

For the agreed two equal degraded capacities, there are 578 feasible equality quota vectors per period and 334,084 ordered period pairs. A complete TEST_ONLY oracle can therefore examine all pairs with cached per-group objective values. Agreement on tiny examples verifies implementation of a chosen search space; it does not turn the restricted paper procedure into a global theorem.

## 6. Algorithm 2: distinct separators versus weak compositions

**Source fact — pp7–8, Section 4.2, Algorithm 2, Fig. 6.** The paper selects `T_imb-1` distinct separator positions from `N+1` positions, giving `binomial(N+1,T_imb-1)` candidates. Distinct separators can permit empty first and last parts, but internal parts must be positive.

Fig. 6 explicitly uses `N=3,T=3` and shows six distributions: `(0,1,2)`, `(0,2,1)`, `(1,1,1)`, `(0,3,0)`, `(1,2,0)`, `(2,1,0)`. Full nonnegative weak compositions number `binomial(N+T-1,T-1)=10`; the figure omits `(0,0,3)`, `(1,0,2)`, `(2,0,1)`, `(3,0,0)`, all of which have a zero middle period.

**TSN engineering choice and proof for T=2.** With one separator at position `k`, each `k` in `0,...,N` corresponds uniquely to `(k,N-k)`. Conversely every nonnegative two-part composition has exactly that form and separator. Therefore direct bounded enumeration

`max(0,N-K_i) <= k <= min(K_i,N)`

is equivalent to the paper's separator candidates after applying the same group caps. This equivalence is specific to two periods; there is no internal part to force positive. A general-purpose implementation should expose the distinction between paper-distinct-separator and full-weak-composition modes rather than silently treating them as identical for `T>2`.

The printed Algorithm 2 also contains defects under literal indexing: its initialization can set `T` rather than `T-1` bits, the stated search bounds exceed the array, a condition tests the same index for both 1 and 0, and the swap writes that same index twice. The solution-storage order and unconditional break are also inconsistent with the described combination procedure and Fig. 6. Implement the demonstrated combinatorial set with a clear proof/test, not a literal transcription of those lines.

**Research approval boundary.** Future `T>2` use must choose whether to reproduce the paper's restricted set or broaden it to all weak compositions. The latter is a model/search-space adaptation and should be reported as such.

## 7. Eq. (14) omits the weights in Eq. (6)

**Source fact — p4, Eq. (6); pp8–9, Eq. (14).** The declared objective is `sum_i (alpha*Cost_i + beta*L_i)`, but the search-graph edge cost is written as `Cost_g+L_g`. These agree with unit weights or an explicitly defined prior scaling, not for arbitrary weights.

**TSN engineering choice.** Inject a documented objective interface and use its same weighted score for every candidate and search edge. Keep raw Cost and L available separately, with their units, scope, and boundary convention. Synthetic weights and flight attributes may be supplied only as declared TEST_ONLY fixtures.

**Research approval boundary.** Aircraft cost categories, passenger counts/types, coefficient units, outer weights, and any normalization remain unapproved. Missing Cost or J is unavailable/NOT_READY, never a numeric zero. Table 3 hourly flight rates and Eq. (11) hourly passenger rates require conversion from minute delay; the H/M/L labels do not approve a physical aircraft mapping for TSN.

## 8. Cross-period MIT is not resolved by the paper's slot equation

**Source fact — p4, the restrictions preceding Eq. (5).** The interval is described for adjacent flights of the same corridor in one time period. Section 2.1, pp2–3, discusses adjacent-flow spacing more generally. The paper does not provide an explicit rule for which interval applies to a pair straddling a period boundary when quotas change.

**TSN engineering choice.** Report period-local Eq. (5) intervals and Eq. (8) slotting, while identifying the boundary ambiguity. Do not add an undocumented continuous-time cross-period separation constraint and still call it an exact reproduction of the published scheduler. Such a variant can alter admissions, backlog, costs, and even feasibility; it needs an explicit rule and separate validation.

**Research approval boundary.** The abstract admission schedule makes no operational separation, handoff, wake, trajectory, or real-sector-capacity claim. Dominance of the count term in the synthetic quota range does not remove this limitation.

## 9. F_ctl, recovery, and the event being scheduled

**Source fact — p3, Section 2.2, Eqs. (1)–(4); pp4–5, Section 3.1 and Eqs. (9)–(11); p9, Section 6.2.** Flow-control time includes imbalance and recovery, `T_fc=T_imb+T_rec`. The paper's traffic model considers flights from imbalance onset onward. Its delay-cost sum uses `F_ctl`, a set of affected flights determined according to flow-control time. The paper also defines estimated and calculated takeoff times and describes CTOT regeneration. The later AF count of flights with unequal estimated/calculated times is a metric and must not silently replace the cost-scope definition.

**TSN engineering choice.** TSN uses requested research-gate admission `a_f` and scheduled abstract admission `s_f>=a_f`, measured in minutes from research origin. This is an event adaptation, not CTOT reconstruction: travel times, departure airport logic, and operational notice rules are unavailable. Schedule all 144 input flights across periods 0–11, including the fixed normal prefix, and carry backlog through recovery without dropping flights. Recovery can extend beyond the end of new demand. Pending flights at time 720 remain explicitly censored; do not claim a complete delay/cost total.

The objective interface must declare its evaluated flight set. An all-input TEST_ONLY objective, an onset-to-recovery subset, and the positive-delay AF subset are not automatically the same scope. Fixed-prefix costs may be constant across candidate plans, but that does not make their reported totals identical to a paper-scoped total. Provisional requests may also generate slotting delay before the reduction; those delays must not all be attributed to reduced capacity. A separate slot-aligned E0 fixture checks the scheduler without approving the E1 timetable.

**Research approval boundary.** Approve the final timetable, affected-flight scope, recovery/balance convention, and cost scope before publishing research Cost, L, J, or a method ranking. No operational CTOT/ETOT metric can be inferred from `a_f` and `s_f` alone.

## 10. Research decisions still open

| Decision | Permitted Step 02 engineering treatment | Research barrier |
| --- | --- | --- |
| Requested-time generator | Preserve the provisional input; use separate E0 fixtures | Researcher approval of the 144 requests |
| Cost and passenger inputs | Explicit TEST_ONLY fixtures; missing values return NOT_READY | Approved mappings, counts, units and scope |
| Objective weights/normalization | Declared fixture weights applied consistently | Approved alpha, beta and scaling |
| Stability boundary | Named Eq. (12) recovery interpretation in fixtures | Approved final L convention |
| Aggregate search coverage | Report fixed totals, tie handling and infeasibility; compare with an oracle | No unsupported global-optimality claim |
| Future T greater than 2 | Keep separator and weak-composition modes distinct | Explicit choice of candidate space |
| Cross-period spacing/event semantics | Period-local synthetic slotting with disclosed boundary ambiguity | Separate approval for a broader physical model |

All generated evidence under these interim choices remains `ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT`. Passing mathematical and software checks establishes engineering behavior for the declared fixture and search space; it does not approve TSN performance conclusions.
