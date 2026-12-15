"""Reproducible *candidate* Step 03 baseline quota formulas.

Paper source: Huang et al. (2019), Section 6.2, page 9.
Because the printed Need-based formula differs from an allocation of sector
capacity by demand proportion, expose both versions under distinct names.
Do not silently repair or label the TSN version as an exact paper baseline.

All three variants keep group caps, sector caps, no borrowing, and the
normal-period quota fixed at nominal caps. They use identical scheduling.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import floor


def largest_remainder(capacity: int, weights: dict[str, int], group_caps: dict[str, int]) -> dict[str, int]:
    """Integerize sector-capacity shares, deterministic lexicographic ties.

    For TSN the targets are below the group caps, so this is exactly the
    Hamilton largest-remainder rule. If a cap binds, seats are redistributed
    among groups with positive demand. A group with zero weight gets none.
    """
    if type(capacity) is not int or capacity < 0:
        raise ValueError("capacity must be nonnegative integer")
    if set(weights) != set(group_caps) or not group_caps:
        raise ValueError("weights and caps must cover identical group IDs")
    if any(type(v) is not int or v < 0 for v in list(weights.values()) + list(group_caps.values())):
        raise ValueError("weights and caps must be nonnegative integers")
    groups = sorted(group_caps)
    positive = {g: weights[g] for g in groups if weights[g] > 0 and group_caps[g] > 0}
    result = {g: 0 for g in groups}
    if not positive or capacity == 0:
        return result
    total = min(capacity, sum(group_caps[g] for g in positive))
    denominator = sum(weights[g] for g in positive)
    targets = {g: Fraction(total * weights[g], denominator) for g in positive}
    for g in positive:
        result[g] = min(group_caps[g], floor(targets[g]))
    remaining = total - sum(result.values())
    while remaining:
        eligible = [g for g in positive if result[g] < group_caps[g]]
        if not eligible:
            raise AssertionError("integerization left unused capacity despite available active groups")
        group = sorted(eligible, key=lambda g: (-(targets[g] - result[g]), g))[0]
        result[group] += 1
        remaining -= 1
    if sum(result.values()) > capacity or any(result[g] > group_caps[g] for g in groups):
        raise AssertionError("illegal integer quota")
    return result


def rate_based(period_capacity: int, normal_capacity: int, group_caps: dict[str, int]) -> dict[str, int]:
    """Huang Sec 6.2(i): real quotas lambda * normal corridor quota.

    Require C_normal == sum K_i for the fixed TSN study so rounding by
    Hamilton exhausts C_degraded without silently redefining the rates.
    """
    if type(normal_capacity) is not int or normal_capacity <= 0:
        raise ValueError("normal capacity must be a positive integer")
    if normal_capacity != sum(group_caps.values()):
        raise ValueError("TSN Rate-based integerization expects normal C=sum group caps")
    if period_capacity > normal_capacity:
        raise ValueError("Rate baseline only supports reduction or equality")
    return largest_remainder(period_capacity, dict(group_caps), group_caps)


def need_based_tsn_star(period_capacity: int, group_demand: dict[str, int], group_caps: dict[str, int]) -> dict[str, int]:
    """Explicit TSN adaptation: beta_i * C_reduced, NOT the printed beta_i * K_i.

    Demand is NEW requests in that period, not backlog. No operational ATFM
    'need' inference; if no new requests, this heuristic allocates zero.
    """
    return largest_remainder(period_capacity, group_demand, group_caps)


def need_paper_literal_diagnostic(period_capacity: int, group_demand: dict[str, int], group_caps: dict[str, int]) -> dict[str, int]:
    """Literal printed Huang Sec 6.2(ii): beta_i * K_normal_i.

    Paper does NOT specify integer rounding. We choose half-up per group,
    allow unused capacity and FAIL rather than inventing a capacity repair.
    This is a diagnostic, *not* an accepted equitable comparator.
    """
    if type(period_capacity) is not int or period_capacity < 0:
        raise ValueError("capacity invalid")
    if set(group_demand) != set(group_caps) or any(
            type(x) is not int or x < 0
            for x in list(group_demand.values()) + list(group_caps.values())):
        raise ValueError("demand/cap mappings must contain nonnegative integers")
    total = sum(group_demand.values())
    result = {}
    for g in sorted(group_caps):
        if total == 0:
            result[g] = 0
        else:
            raw = Fraction(group_demand[g] * group_caps[g], total)
            result[g] = min(group_caps[g], floor(raw + Fraction(1, 2)))
    if sum(result.values()) > period_capacity:
        raise ValueError("literal Need-based plus half-up rounding violates sector capacity; explicit method decision required")
    return result


def period_demand(flights, period_id: int, period_minutes: int, group_caps: dict[str,int]) -> dict[str,int]:
    """Only requests in the CURRENT time period; no future or processed flights."""
    if type(period_id) is not int or period_id < 0 or period_minutes <= 0:
        raise ValueError("invalid period")
    counts = Counter(f.group_id for f in flights if period_id * period_minutes <= f.requested_min < (period_id + 1) * period_minutes)
    if any(g not in group_caps for g in counts):
        raise ValueError("unknown group")
    return {g: counts[g] for g in sorted(group_caps)}


def make_baseline_plan(bundle, method: str) -> tuple[dict[str,int], ...]:
    """Fixed demand-aware formula only in reduced periods; full quotas otherwise."""
    sc=bundle.scenario
    reduced = set(sc["reduced_periods_zero_based"])
    normal=sc["normal_sector_capacity_per_period"]
    caps=dict(bundle.config.group_caps)
    choices={
        "RATE_HUANG_INTEGERIZED", "NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC", "NEED_SECTOR_SHARE_TSN_STAR",
    }
    if method not in choices:
        raise ValueError("unknown baseline version: " + method)
    plan=[]
    for j, capacity in enumerate(bundle.config.sector_capacities):
        if j not in reduced:
            q=dict(caps)
        else:
            d=period_demand(bundle.flights,j,bundle.config.period_length_min,caps)
            if method=="RATE_HUANG_INTEGERIZED":
                q=rate_based(capacity,normal,caps)
            elif method=="NEED_PAPER_LITERAL_ROUNDING_DIAGNOSTIC":
                q=need_paper_literal_diagnostic(capacity,d,caps)
            else:
                q=need_based_tsn_star(capacity,d,caps)
        plan.append(q)
    from .scheduler import validate_quota_plan
    return validate_quota_plan(bundle.config,tuple(plan))
