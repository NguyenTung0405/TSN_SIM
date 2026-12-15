# Step 02: independent TSN_SIM implementation brief

## Scope and status
Implement TSN_SIM (a synthetic traffic-flow resource allocation experiment for TSN ARR). No connection to S06 code or results. This project models ONE abstract sector and FIVE research groups G1-G5; it does NOT certify real VVTS capacity, ATC handoffs, procedural separation, trajectory safety or operational CTOT. Time is minutes relative to research origin t=0.

## Locked and provisional inputs
Approved synthetic counts:
- 60-minute periods indexed 0..11; new demand in 0..7, no new arrivals in 8..11.
- C=(23,23,12,12,23,23,23,23,23,23,23,23).
- K=(5,5,5,4,4), new demand per active period D=(4,4,4,3,3), total 144 flights.
- Budget B45=8; rho=0.5; K4=4 and K5=4 fixed; no transfer between G4 and G5.
- Reduced periods 2 and 3 (third and fourth periods); full recovery capacity from period 4.
- Each flight has a requested research-gate admission time a_f in [0,480); the input timetable and rule MIDPOINT_STRATIFIED_STAGGER_V02 remain PROVISIONAL, for engineering tests only.
- No aircraft type, passenger count, actual travel time, ETOT or CTOT in the Step 01 core input. No final Cost or J data available.

## Boundaries
- Only edit inside TSN_SIM, prefer adding `src/` or `tsn_sim/`, `tests/`, `docs/` and `results/` as needed. Do not overwrite data from Step 01. Do not alter existing numeric parameter values to force favorable outputs. Preserve originals, store hashes.
- No S06 imports, modifications, symlinks or references to S06 working tree. Huang PDF is bundled in references and is the source of algorithm mathematics, not S06 implementation.
- Separate (1) exact claims about paper, (2) TSN simplifications, (3) implementation choices and (4) open research assumptions.

## Build order
A. Input/engine: run original 25 static checks and 7 unit tests. Implement deterministic FSFS slot scheduler with q_{i,j} passed explicitly, left-closed right-open periods, a_f<=s_f, n<=q<=K, sum_i q<=C, B45<=8, no dropped/duplicate flights, and backlog carryover to period 11. Output q, admitted n, schedule s_f, delay and backlog, with explicit CENSORED status if unfinished. No denominator divide by zero for q=0.
B. Paper-grounded optimizer: capacity allocation over degraded periods (Algorithm 1 DP), per-group integer candidate strategies over those periods (Algorithm 2 or equivalent enumeration with proof), then constrained combination search (Section 4.3). Define a clean injected objective interface. The cost function of Huang requires aircraft/passenger inputs missing in Step 01; test-only fixtures are okay, but mark any result as an engineering smoke test, not research output. Explain exact differences if model adapts paper equality constraint into <=.
C. Tests and audit: hand-check small cases, brute-force comparison on tiny candidate spaces; E0 with times aligned to normal slots; candidate constraints and recovery; deterministic runs; JSON/CSV exports with source/assumption manifest and clear status.

## Stop points
- No published E-MIT performance ranking until true cost mapping, passenger rules and L convention are researcher-approved.
- Do not compute Cost or J as zero when missing data.
- No Rate-based/Need-based* implementation until Step 03, or if added for a test interface mark it separately and do not claim comparability.
- No operational CTOT, trajectory, wake-class or aircraft type mapping from H/M/L in Step 02.

## First commands in workspace (PowerShell)
`python tests/validate_inputs.py --root .`
`python -m unittest discover -s tests -p 'test_*.py' -v`

Expected existing checks: PASS_STATIC_CORE_TIMING_REVIEW_PENDING, 25/25; 7 unit tests.
