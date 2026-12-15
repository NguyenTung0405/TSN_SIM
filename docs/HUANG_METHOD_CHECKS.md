# Source-grounding memo: Huang et al., 2019

Source: `references/Huang_et_al_2019.pdf`, *Generalized Method of Modeling Minute-in-Trail Strategy for Air Traffic Flow Management*, DOI 10.1155/2019/6059608. Read the actual PDF; do not derive the mathematics from this memo alone.

## Source map (printed page numbers)
- Section 2.1, p3: E-MIT is the joint restriction on maximum flights/corridor/period AND minimum inter-flight time.
- Section 2.2, pp3-4: T_fc = T_imb + T_rec; recovery is part of flow control.
- Eq. (5), p4: MIT interval is max{ period_duration / (2 * quota), aircraft-pair t_sep }; for quota zero there is no admissible slot and MIT should be NA, NOT infinity or division by zero. Table 2, p5 gives pair-dependent separation seconds.
- Eqs. (6)-(7), p4: optimize alpha * Cost + beta * L; paper sector constraint is EQUALITY (sum_i q_i,j = C_j) during imbalance, with individual caps. The TSN general feasibility validator currently uses <=; implement equality for candidate optimal allocations when feasible and document any difference.
- Section 3.1, Eq. (8), p5: the SCHEDULER SLOT SPAN is period_duration / quota; NOT the same value as MIT from Eq. (5). Assign sorted flights to next slot start >= requested time (first scheduled first served); slot starts belong to the given period; unused quota does not carry to next period.
- Eqs. (9)-(11), p5: Cost = flight delay cost + passenger delay cost; aircraft coefficients per hour and passenger coefficients per hour; convert minutes of delay to hours. Table 3 lists H/M/L costs, but these labels have NOT been mapped to physical aircraft types in TSN_SIM.
- Eq. (12), p6: L is sum of squared differences of corridor quota across consecutive time periods; inspect indexing and recovery-boundary convention carefully, and record exact adopted interpretation before reporting.
- Section 4.1 / Algorithm 1, pp6-7: DP allocates aggregated capacity across corridors during imbalance (resource total SC), using a cost function that depends on each corridor's total allocation.
- Section 4.2 / Algorithm 2, pp7-8: enumerate integer distributions of a corridor's aggregate capacity across imbalance periods.
- Section 4.3, pp8-9: select the combination of corridor strategies using constrained search / modified shortest path, using Cost and L, satisfying per-period capacities.
- Section 6.2, p9: Rate-based and Need-based baselines, for later Step 03 only.

## Important TSN adaptation
The first 2 periods are normal (before the 2-period imbalance); Huang's core examples start at onset of imbalance. Adapt the index without changing the equations; optimize periods 2,3 only and schedule periods 0..11 with normal group caps elsewhere. Censor instead of silently extending horizon beyond 720 minutes.

Group caps <=5 mean 60/q >=12 minutes for nonzero q. In the paper's Table 2, max t_sep is 109 seconds (~1.817 minutes), while 60/(2q) >=6 minutes at q<=5. Thus the count-based component dominates Eq. (5) for this synthetic parameter range. This is a conditional observation for THIS model only; it does not prove pairwise operational sector separation or eliminate the need to verify the paper equations.

## Technical caution on the E1 input time rule
The current 144-flight E1 times are deterministic but PROVISIONAL. At normal quota q=K, slotting can cause delay even before capacity reduction because first admissible slot start may be later than a_f. Therefore don't interpret all early delay as being caused by reduction. Build a separate E0 toy fixture with slot-aligned times to verify zero unnecessary delay.

## Research validity barrier
The Step 01 package contains no approved aircraft cost categories, passenger counts or cost weight normalization for 144 flights. A mathematical implementation of the cost-optimal three-stage E-MIT can be built and tested on explicit TEST_ONLY fixtures. It must not be called a validated cost-optimal TSN research result until necessary flight attributes and cost conventions are approved. Do not silently switch to TD-only optimality, which would change the objective.
