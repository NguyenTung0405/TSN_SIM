"""Callback-driven, engineering-only implementation of Huang (2019), Sections 4.1-4.3.

Stage 1 implements Eq. (13)/Algorithm 1 on aggregate resources SC=sum(C).
The supplied v_i(A) MUST represent Section 4.1's aggregate-slot calculation
(span T*tau/A during imbalance, followed by normal recovery). This module
does not approximate it by minimizing over real period splits.

Stage 2 requires an explicit interpretation of Algorithm 2. The paper's
distinct separators and the complete bounded integer enumeration coincide for
two periods, but differ for three or more (see ``candidate_allocations``).
Stage 3 exhaustively explores Figure 7's layered graph while enforcing Eq. (7)
sector EQUALITY. TSN deliberately uses individual q<=K, rather than the
paper's printed q<K. Shared-group budgets are a separate TSN constraint.

All callbacks are pure per-group functions; their names identify the exact
Cost/L convention in exported metadata. Weights have no defaults. A named
callback can raise ObjectiveNotReady or return None for unavailable data.
Unknown/nonfinite objectives yield NOT_READY, never invented numeric zeros.
Every numeric objective here is an engineering diagnostic, not a validated
research result. No global optimum of the original joint problem is claimed:
Stage 3 retains the single deterministic optimum of Stage 1, even if another
aggregate allocation would make Stage 3 feasible or improve its objective.
"""

from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import combinations
import math
from numbers import Real
from typing import Callable, Mapping, Sequence


PAPER_DISTINCT_SEPARATORS = "PAPER_DISTINCT_SEPARATORS"
ALL_BOUNDED_INTEGER = "ALL_BOUNDED_INTEGER"
ENGINEERING_STATUS = "ENGINEERING_SMOKE_TEST_NOT_RESEARCH_RESULT"

Allocation = tuple[int, ...]


class ObjectiveNotReady(ValueError):
    """A caller's named objective cannot yet be evaluated honestly."""


@dataclass(frozen=True)
class NamedObjective:
    """Name and callback: (group_id, aggregate_int OR quota_tuple) -> finite number.

    Stage 1 passes an integer; Stage 3 passes a tuple in period order. Names
    must be nonblank and describe a known convention; UNKNOWN is reserved.
    A missing callback is permitted as input to represent NOT_READY explicitly.
    """

    name: str
    callback: Callable[[str, int | Allocation], Real | None] | None


@dataclass(frozen=True)
class DPResult:
    status: str
    allocations: dict[str, int] | None
    total_cost: float | None
    objective_name: str | None
    reason: str | None = None
    research_status: str = ENGINEERING_STATUS


@dataclass(frozen=True)
class SearchResult:
    status: str
    allocation: dict[str, Allocation] | None
    cost: float | None
    load: float | None
    objective: float | None
    cost_name: str | None
    load_name: str | None
    alpha: float | None
    beta: float | None
    reason: str | None = None
    research_status: str = ENGINEERING_STATUS


@dataclass(frozen=True)
class EmitResult:
    status: str
    stage1: DPResult
    stage2_candidates: dict[str, tuple[Allocation, ...]]
    stage3: SearchResult | None
    candidate_mode: str
    reason: str | None = None
    research_status: str = ENGINEERING_STATUS


def _integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _caps(group_caps):
    if not isinstance(group_caps, Mapping) or not group_caps:
        raise ValueError("group_caps must be a nonempty mapping")
    if any(not isinstance(g, str) or not g.strip() for g in group_caps):
        raise ValueError("group IDs must be nonblank strings")
    return {g: _integer(group_caps[g], f"cap for {g}") for g in sorted(group_caps)}


def _period_caps(capacities):
    values = tuple(capacities)
    if not values:
        raise ValueError("at least one period is required")
    return tuple(_integer(c, "period capacity") for c in values)


def _objective_name(objective):
    return objective.name if isinstance(objective, NamedObjective) else None


def _check_objective(objective):
    if not isinstance(objective, NamedObjective):
        raise ObjectiveNotReady("A named objective is required")
    if not isinstance(objective.name, str) or not objective.name.strip():
        raise ObjectiveNotReady("Objective name is missing")
    if objective.name.strip().upper() == "UNKNOWN" or not callable(objective.callback):
        raise ObjectiveNotReady(f"Objective {objective.name!r} is unknown or unavailable")


def _finite(value, label):
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ObjectiveNotReady(f"{label} must be a known finite real number")
    try:
        converted = float(value)
    except (ValueError, OverflowError) as exc:
        raise ObjectiveNotReady(f"{label} cannot be represented as a finite number") from exc
    if not math.isfinite(converted):
        raise ObjectiveNotReady(f"{label} is nonfinite")
    # Preserve exact int/Fraction inputs and the exact binary value of floats.
    # Casting to float BEFORE minimization can invent ties above 2**53.
    try:
        return Fraction(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ObjectiveNotReady(f"{label} does not support exact finite comparison") from exc


def _evaluate(objective, group, allocation):
    try:
        return _finite(objective.callback(group, allocation), f"{objective.name}({group}, {allocation})")
    except ObjectiveNotReady:
        raise
    except Exception as exc:
        # User adapters may signal unavailable data using their own exception.
        raise ObjectiveNotReady(f"{objective.name}({group}, {allocation}) failed: {type(exc).__name__}: {exc}") from exc


def _mode(mode):
    if mode not in (PAPER_DISTINCT_SEPARATORS, ALL_BOUNDED_INTEGER):
        raise ValueError("candidate mode must explicitly select PAPER_DISTINCT_SEPARATORS or ALL_BOUNDED_INTEGER")


def _shared(group_caps, shared_groups, shared_budget):
    groups = tuple(shared_groups)
    if len(set(groups)) != len(groups) or any(g not in group_caps for g in groups):
        raise ValueError("shared_groups must be distinct known group IDs")
    if groups and shared_budget is None:
        raise ValueError("shared_budget is required for shared_groups")
    if shared_budget is not None:
        _integer(shared_budget, "shared_budget")
        if not groups:
            raise ValueError("shared_groups are required when shared_budget is supplied")
    return frozenset(groups)


def stage1_dp(
    group_caps: Mapping[str, int],
    periods: int,
    total_capacity: int,
    aggregate_cost: NamedObjective | None,
) -> DPResult:
    """Minimize sum_i v_i(A_i), sum_i A_i=SC, 0<=A_i<=T*K_i.

    Eq. (13)/Algorithm 1 is evaluated with infinity for unreachable states and
    the actual v_i(0) for a zero-resource corridor. This makes the paper's
    unspecified V_i^0 initialization explicit. No v_i is synthesized here.
    Equal-cost optima use the lexicographically smallest total vector in
    sorted group-ID order, a documented deterministic implementation choice.
    Comparisons/sums use exact rational values of supplied ints, Fractions,
    and finite floats. Returned diagnostic floats may round; callback-internal
    float rounding is already part of the supplied value and cannot be undone.
    """
    caps = _caps(group_caps)
    _integer(periods, "periods", 1)
    _integer(total_capacity, "total_capacity")
    name = _objective_name(aggregate_cost)
    try:
        _check_objective(aggregate_cost)
        aggregate_cap = periods * sum(caps.values())
        if total_capacity > aggregate_cap:
            return DPResult("INFEASIBLE", None, None, name, "SC exceeds aggregate group caps")
        # dp[resource] is V_i^resource; None path denotes unreachable.
        costs = [math.inf] * (total_capacity + 1)
        paths = [None] * (total_capacity + 1)
        costs[0], paths[0] = Fraction(0), ()
        for group, cap in caps.items():
            limit = min(total_capacity, periods * cap)
            # Totals below this bound cannot be completed to SC even if every
            # other group receives its full aggregate cap. Their v_i is unused.
            lower = max(0, total_capacity - (aggregate_cap - periods * cap))
            values = {a: _evaluate(aggregate_cost, group, a) for a in range(lower, limit + 1)}
            next_costs = [math.inf] * (total_capacity + 1)
            next_paths = [None] * (total_capacity + 1)
            for resource in range(total_capacity + 1):
                for allocation in range(lower, min(resource, limit) + 1):
                    previous = resource - allocation
                    if paths[previous] is None:
                        continue
                    candidate_cost = _finite(costs[previous] + values[allocation], "DP objective sum")
                    candidate_path = paths[previous] + (allocation,)
                    if (candidate_cost < next_costs[resource]
                            or (candidate_cost == next_costs[resource]
                                and (next_paths[resource] is None or candidate_path < next_paths[resource]))):
                        next_costs[resource], next_paths[resource] = candidate_cost, candidate_path
            costs, paths = next_costs, next_paths
        if paths[total_capacity] is None:
            return DPResult("INFEASIBLE", None, None, name, "No allocation reaches SC")
        return DPResult("FEASIBLE", dict(zip(caps, paths[total_capacity])), float(costs[total_capacity]), name)
    except ObjectiveNotReady as exc:
        return DPResult("NOT_READY", None, None, name, str(exc))


def candidate_allocations(total: int, period_caps: Sequence[int], mode: str) -> tuple[Allocation, ...]:
    """Enumerate bounded integer quota tuples with an explicitly selected mode.

    PAPER_DISTINCT_SEPARATORS implements Section 4.2/Algorithm 2's stated
    choice of T-1 DISTINCT positions in 0..N (the N+1 gaps). Consecutive
    separator differences are positive, so interior periods cannot be zero.
    The first and last period can be zero. For T=2 this gives every split
    (a,N-a), including N=0. For N=0,T>2 there are no paper candidates.

    ALL_BOUNDED_INTEGER is an explicit TSN adaptation: enumerate every
    nonnegative integer tuple with the given total and per-period bounds.
    It allows zero interior periods and is not claimed equivalent to the
    paper for T>2. Both modes filter q<=K (TSN's nonstrict cap convention)
    and return lexicographically sorted tuples without duplicates.
    """
    _integer(total, "total")
    caps = _period_caps(period_caps)
    _mode(mode)
    periods = len(caps)
    if total > sum(caps):
        return ()
    if mode == PAPER_DISTINCT_SEPARATORS:
        rows = []
        for separators in combinations(range(total + 1), periods - 1):
            boundaries = (0,) + separators + (total,)
            row = tuple(boundaries[j + 1] - boundaries[j] for j in range(periods))
            if all(q <= cap for q, cap in zip(row, caps)):
                rows.append(row)
        return tuple(sorted(rows))
    rows = []

    def enumerate_rows(prefix, remaining):
        index = len(prefix)
        if index == periods:
            if remaining == 0:
                rows.append(prefix)
            return
        lower = max(0, remaining - sum(caps[index + 1:]))
        for q in range(lower, min(caps[index], remaining) + 1):
            enumerate_rows(prefix + (q,), remaining - q)

    enumerate_rows((), total)
    return tuple(rows)


def search_candidates(
    candidates: Mapping[str, Sequence[Allocation]],
    capacities: Sequence[int],
    group_caps: Mapping[str, int],
    cost: NamedObjective | None,
    load: NamedObjective | None,
    alpha: Real,
    beta: Real,
    shared_groups: Sequence[str] = (),
    shared_budget: int | None = None,
) -> SearchResult:
    """Exact constrained layered/backtracking search over GIVEN candidates only.

    Minimize Eq. (6)'s alpha*sum(Cost_i)+beta*sum(L_i); Eq. (14)'s edge
    cost notation is generalized to these explicit Eq. (6) weights. Require
    sum_i q_i,j=C_j in EVERY period. Individual q<=K and a per-period shared
    budget are documented TSN adaptations. Invalid numeric candidate types
    raise ValueError; candidates exceeding K are infeasible and excluded.
    Ties use lexicographically smallest rows in sorted group-ID order.
    No objective-bound pruning assumes nonnegative callback values.
    Exact rational sums/comparisons preserve supplied int/Fraction costs and
    weights. Finite floats are compared as their exact binary values; any
    rounding already done inside a callback is part of that input objective.
    Diagnostic output floats may round near ties but never choose the winner.
    """
    caps = _caps(group_caps)
    sector = _period_caps(capacities)
    shared = _shared(caps, shared_groups, shared_budget)
    if not isinstance(candidates, Mapping) or set(candidates) != set(caps):
        raise ValueError("candidate groups must exactly match group_caps")
    rows_by_group = {}
    for group in caps:
        rows = set()
        for raw in candidates[group]:
            row = tuple(raw)
            if len(row) != len(sector):
                raise ValueError("candidate length must equal the period count")
            for q in row:
                _integer(q, "candidate quota")
            if all(q <= caps[group] for q in row):
                rows.add(row)
        rows_by_group[group] = tuple(sorted(rows))
    cost_name, load_name = _objective_name(cost), _objective_name(load)
    weights = (None, None)

    def result(status, reason=None, allocation=None, c=None, l=None, j=None):
        diagnostics = tuple(None if v is None else float(v) for v in (c, l, j))
        weight_metadata = tuple(None if v is None else float(v) for v in weights)
        return SearchResult(status, allocation, *diagnostics, cost_name, load_name, *weight_metadata, reason)

    try:
        _check_objective(cost)
        _check_objective(load)
        weights = (_finite(alpha, "alpha"), _finite(beta, "beta"))
        if any(not rows for rows in rows_by_group.values()):
            return result("INFEASIBLE", "A group has no bounded candidate strategy")
        groups = tuple(caps)
        evaluated = {
            group: tuple((row, _evaluate(cost, group, row), _evaluate(load, group, row))
                         for row in rows_by_group[group])
            for group in groups
        }
        best = None

        def visit(index, used, shared_used, selected, total_cost, total_load):
            nonlocal best
            if index == len(groups):
                if used == sector:
                    j = _finite(weights[0] * total_cost + weights[1] * total_load, "weighted objective")
                    key = (j, selected)
                    if best is None or key < best[0]:
                        best = (key, total_cost, total_load)
                return
            group = groups[index]
            for row, group_cost, group_load in evaluated[group]:
                next_used = tuple(a + b for a, b in zip(used, row))
                if any(a > b for a, b in zip(next_used, sector)):
                    continue
                next_shared = tuple(a + b for a, b in zip(shared_used, row)) if group in shared else shared_used
                if shared_budget is not None and any(q > shared_budget for q in next_shared):
                    continue
                visit(index + 1, next_used, next_shared, selected + (row,),
                      _finite(total_cost + group_cost, "Cost sum"), _finite(total_load + group_load, "L sum"))

        zeros = (0,) * len(sector)
        visit(0, zeros, zeros, (), Fraction(0), Fraction(0))
        if best is None:
            return result("INFEASIBLE", "No candidate combination meets every sector equality and shared budget")
        (j, selected), c, l = best
        return result("FEASIBLE", allocation=dict(zip(groups, selected)), c=c, l=l, j=j)
    except ObjectiveNotReady as exc:
        return result("NOT_READY", str(exc))


def three_stage_emit(
    group_caps: Mapping[str, int],
    capacities: Sequence[int],
    aggregate_cost: NamedObjective | None,
    cost: NamedObjective | None,
    load: NamedObjective | None,
    alpha: Real,
    beta: Real,
    candidate_mode: str,
    shared_groups: Sequence[str] = (),
    shared_budget: int | None = None,
) -> EmitResult:
    """Run three stages once, preserving Stage 1's selected aggregate totals.

    capacities contains degraded-period capacities only; normal periods and
    recovery scheduling belong to caller-supplied objective adapters. Stage 1
    allocates sum(capacities). Stage 2 distributes each chosen total with cap
    K_i in every period. Stage 3 never retries other Stage 1 optima or totals.
    A later NOT_READY withholds all objective diagnostics, including Stage 1's
    otherwise valid cost; quota/candidate metadata remain available for audit.
    """
    caps = _caps(group_caps)
    sector = _period_caps(capacities)
    _mode(candidate_mode)
    _shared(caps, shared_groups, shared_budget)
    stage1 = stage1_dp(caps, len(sector), sum(sector), aggregate_cost)
    if stage1.status != "FEASIBLE":
        return EmitResult(stage1.status, stage1, {}, None, candidate_mode, stage1.reason)
    candidates = {group: candidate_allocations(stage1.allocations[group], (cap,) * len(sector), candidate_mode)
                  for group, cap in caps.items()}
    stage3 = search_candidates(candidates, sector, caps, cost, load, alpha, beta, shared_groups, shared_budget)
    if stage3.status == "NOT_READY":
        stage1 = replace(stage1, total_cost=None)
    return EmitResult(stage3.status, stage1, candidates, stage3, candidate_mode, stage3.reason)
