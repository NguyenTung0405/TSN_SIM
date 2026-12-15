"""Explicit EXPLORATORY_NOT_FINAL rounding choices for the E2 study.

Huang Section 6.2, printed page 9, supplies real-valued Rate and literal
Need targets but does not specify integerization. Need* is the separately
named TSN sector-share adaptation. This module does not schedule flights.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from math import floor

from .baselines import make_baseline_plan, need_based_tsn_star, period_demand, rate_based
from .scheduler import validate_quota_plan


LABEL = "EXPLORATORY_NOT_FINAL"
RATE = "RATE_HUANG_INTEGERIZED"
NEED_STAR = "NEED_SECTOR_SHARE_TSN_STAR"
NEED_LITERAL = "NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC"
METHODS = (RATE, NEED_STAR, NEED_LITERAL)
HAMILTON_LEX = "HAMILTON_LEX"
HAMILTON_REVERSE_TIES = "HAMILTON_REVERSE_TIES"
FLOOR_DIAGNOSTIC = "FLOOR_DIAGNOSTIC"
HALF_UP_DIAGNOSTIC = "HALF_UP_DIAGNOSTIC"
MODES = (HAMILTON_LEX, HAMILTON_REVERSE_TIES, FLOOR_DIAGNOSTIC, HALF_UP_DIAGNOSTIC)


@dataclass(frozen=True)
class RoundingPlanResult:
    """Quota analysis only; an INVALID result has no schedulable ``plan``.

    ``attempted_plan`` preserves an independently rounded candidate even
    when a sector, group or shared cap rejects it. It is None when reverse
    Hamilton would require the unsupported binding-cap redistribution.
    ``capacity_filling`` means the VALID plan fills every period's sector
    quota. A diagnostic's comparison role stays diagnostic even if it fills.
    """
    method: str
    mode: str
    status: str
    plan: tuple[dict[str, int], ...] | None
    attempted_plan: tuple[dict[str, int], ...] | None
    reason: str | None
    raw_by_period: dict[int, dict[str, Fraction]]
    capacity_filling: bool
    comparison_role: str
    research_status: str = LABEL


def raw_targets(capacity, normal_capacity, group_caps, group_demand, method):
    """Return exact lambda*K, beta*Cw, or literal beta*K, respectively.

    Inputs describe a TSN reduction with nominal sector capacity equal to
    the sum of group caps. Demand is NEW requests in the current period.
    A zero-demand period has zero targets for both Need interpretations.
    """
    if method not in METHODS:
        raise ValueError("unknown baseline version: " + str(method))
    if type(capacity) is not int or capacity < 0:
        raise ValueError("capacity must be a nonnegative integer")
    if type(normal_capacity) is not int or normal_capacity <= 0:
        raise ValueError("normal capacity must be a positive integer")
    if not isinstance(group_caps, Mapping) or not group_caps:
        raise ValueError("group caps must be a nonempty mapping")
    if not isinstance(group_demand, Mapping) or set(group_demand) != set(group_caps):
        raise ValueError("demand and caps must cover identical group IDs")
    if any(not isinstance(g, str) or not g.strip() for g in group_caps):
        raise ValueError("group IDs must be nonempty strings")
    if any(type(v) is not int or v < 0
           for v in (*group_caps.values(), *group_demand.values())):
        raise ValueError("demand and caps must contain nonnegative integers")
    if normal_capacity != sum(group_caps.values()):
        raise ValueError("TSN rounding expects normal C=sum group caps")
    if capacity > normal_capacity:
        raise ValueError("TSN rounding only supports reduction or equality")
    if method == RATE:
        return {g: Fraction(capacity * group_caps[g], normal_capacity)
                for g in sorted(group_caps)}
    total = sum(group_demand.values())
    if total == 0:
        return {g: Fraction(0) for g in sorted(group_caps)}
    return {g: Fraction(group_demand[g] * (capacity if method == NEED_STAR else group_caps[g]), total)
            for g in sorted(group_caps)}


def rounding_plan(bundle, method, mode):
    """Analyze one predeclared method/mode, preserving the original primary.

    HAMILTON_LEX delegates to the existing baseline implementation, including
    its existing cap handling. Reverse ties changes only the tie ordering in
    an unbound Hamilton allocation; raw targets above a group cap are
    explicitly unsupported. Floor and half-up round each group independently
    and never clip, redistribute or repair a candidate. Literal beta*K allows
    only those diagnostics, so it cannot become the beta*Cw adaptation.

    Malformed arguments raise ValueError. Quota constraint failures return
    INVALID, the reason, and the unmodified attempted quotas; no scheduler,
    objective, delay or cost calculation occurs here. Normal periods always
    retain full nominal group caps.
    """
    if method not in METHODS:
        raise ValueError("unknown baseline version: " + str(method))
    if mode not in MODES:
        raise ValueError("unknown rounding mode: " + str(mode))
    if method == NEED_LITERAL and mode in (HAMILTON_LEX, HAMILTON_REVERSE_TIES):
        raise ValueError("literal Need permits only independent floor or half-up diagnostics")
    caps = dict(bundle.config.group_caps)
    normal = bundle.scenario["normal_sector_capacity_per_period"]
    reduced_list = bundle.scenario["reduced_periods_zero_based"]
    if not isinstance(reduced_list, (tuple, list)) or any(
        type(j) is not int or not 0 <= j < len(bundle.config.sector_capacities)
        for j in reduced_list
    ) or len(set(reduced_list)) != len(reduced_list):
        raise ValueError("reduced periods must be distinct configured integer period IDs")
    reduced = set(reduced_list)
    # Validate nominal inputs even when no period is marked reduced.
    raw_targets(0, normal, caps, dict.fromkeys(caps, 0), method)
    raw_by_period = {}
    demand_by_period = {}
    for j, capacity in enumerate(bundle.config.sector_capacities):
        if j in reduced:
            demand = period_demand(bundle.flights, j, bundle.config.period_length_min, caps)
            demand_by_period[j] = demand
            raw_by_period[j] = raw_targets(capacity, normal, caps, demand, method)
        else:
            raw_by_period[j] = {g: Fraction(caps[g]) for g in sorted(caps)}
    if method == NEED_LITERAL:
        role = "PAPER_LITERAL_DIAGNOSTIC"
    elif mode == HAMILTON_LEX:
        role = "PRIMARY_COMPARATOR"
    elif mode == HAMILTON_REVERSE_TIES:
        role = "ROUNDING_SENSITIVITY_COMPARATOR"
    else:
        role = "ROUNDING_DIAGNOSTIC"

    def result(candidate, reason=None):
        plan = None
        if candidate is not None and reason is None:
            try:
                plan = validate_quota_plan(bundle.config, candidate)
            except ValueError as exc:
                reason = str(exc)
        filling = plan is not None and all(
            sum(row.values()) == capacity
            for row, capacity in zip(plan, bundle.config.sector_capacities)
        )
        return RoundingPlanResult(
            method, mode, "VALID" if plan is not None else "INVALID",
            plan, candidate, reason, raw_by_period, filling, role,
        )

    if mode == HAMILTON_LEX:
        try:
            return result(make_baseline_plan(bundle, method))
        except ValueError:
            # The existing builder validates before returning. Reconstruct
            # the SAME helper quotas solely to expose a rejected candidate.
            candidate = tuple(
                dict(caps) if j not in reduced else
                rate_based(capacity, normal, caps) if method == RATE else
                need_based_tsn_star(capacity, demand_by_period[j], caps)
                for j, capacity in enumerate(bundle.config.sector_capacities)
            )
            return result(candidate)

    candidate = []
    for j, capacity in enumerate(bundle.config.sector_capacities):
        if j not in reduced:
            candidate.append(dict(caps))
            continue
        raw = raw_by_period[j]
        if mode == HALF_UP_DIAGNOSTIC:
            row = {g: floor(value + Fraction(1, 2)) for g, value in raw.items()}
        else:
            row = {g: floor(value) for g, value in raw.items()}
            if mode == HAMILTON_REVERSE_TIES:
                if any(raw[g] > caps[g] for g in caps):
                    return result(None, f"period {j}: reverse Hamilton with a binding group cap is unsupported")
                if any(raw.values()):
                    remaining = capacity - sum(row.values())
                    # Stable remainder sort preserves descending group ID
                    # exactly when the fractional parts are equal.
                    priority = sorted(sorted(raw, reverse=True),
                                      key=lambda g: -(raw[g] - row[g]))
                    for g in priority[:remaining]:
                        row[g] += 1
        candidate.append(row)
    return result(tuple(candidate))
