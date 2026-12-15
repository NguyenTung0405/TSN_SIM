"""Explicit objective adapters, Huang (2019) Eqs. (8)--(12), Section 4.1.

No aircraft classification, passenger count, currency, weight, or research
approval is inferred here. Full-horizon fixtures remain TEST_ONLY; the named
TSN fixed-cohort extension is exploratory under the R1--R6 review contract.
Neither scope is claimed to reproduce Huang's dynamic F_ctl literally.
"""
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from numbers import Real

from .scheduler import FlightOutcome


class ObjectiveNotReady(ValueError):
    """A complete, explicitly defined objective cannot be evaluated."""


def _number(value, name):
    if isinstance(value, bool) or not isinstance(value, (Real, Decimal)):
        raise ValueError(f"{name} must be a finite nonnegative number")
    try:
        exact = Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be a finite nonnegative number") from exc
    if exact < 0:
        raise ValueError(f"{name} must be a finite nonnegative number")
    return exact


@dataclass(frozen=True)
class FlightCost:
    """Explicit per-hour aircraft rate and (passenger count, per-hour rate) cohorts."""
    aircraft_per_hour: float
    passenger_cohorts: tuple[tuple[int, float], ...]

    def __post_init__(self):
        _number(self.aircraft_per_hour, "aircraft_per_hour")
        try:
            cohorts = tuple(tuple(cohort) for cohort in self.passenger_cohorts)
        except TypeError as exc:
            raise ValueError("passenger_cohorts must contain (count, rate) pairs") from exc
        for count, rate in cohorts:
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError("passenger count must be a nonnegative integer")
            _number(rate, "passenger rate")
        object.__setattr__(self, "passenger_cohorts", cohorts)


def delay_cost(records, attributes):
    """Eqs. (9)--(11), exact Fraction: sum hourly rates*delay_minutes/60."""
    total = Fraction(0)
    for record in records:
        if record.flight_id not in attributes:
            raise ObjectiveNotReady(f"missing per-flight costs: {record.flight_id}")
        attr = attributes[record.flight_id]
        if not isinstance(attr, FlightCost):
            raise ObjectiveNotReady(f"invalid cost specification: {record.flight_id}")
        if record.delay_min is None or record.scheduled_min is None:
            raise ObjectiveNotReady(f"censored flight cost: {record.flight_id}")
        delay = _number(record.delay_min, "delay_min")
        rate = _number(attr.aircraft_per_hour, "aircraft_per_hour")
        rate += sum((count * _number(r, "passenger rate")
                     for count, r in attr.passenger_cohorts), Fraction(0))
        total += rate * delay / 60
    return total


def quota_load(strategy, *, recovery_cap, convention):
    """Eq. (12) requires an explicit interpretation of its j=T_imb endpoint.

    IMBALANCE_PLUS_FIRST_RECOVERY includes the first restored quota; no onset.
    IMBALANCE_ONLY excludes recovery and is an explicitly named alternative.
    """
    values = tuple(strategy)
    if not values:
        raise ValueError("empty strategy")
    for value in values + (recovery_cap,):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("quota/load cap must be a nonnegative integer")
    if convention == "IMBALANCE_PLUS_FIRST_RECOVERY":
        values += (recovery_cap,)
    elif convention != "IMBALANCE_ONLY":
        raise ValueError("unknown L boundary convention")
    return sum((right - left) ** 2 for left, right in zip(values, values[1:]))


def schedule_windows(flights, windows):
    """Exact one-group FSFS grid for Section 4.1's aggregate proxy.

    A window is (start_min, end_min, slot_count). In Stage 1, the entire
    imbalance is ONE window: span=T_imb*tau/A, not a period-by-period split.
    Zero resource supplies no slots. Returned Fraction times are exact.
    """
    flights = tuple(flights)
    if len({f.flight_id for f in flights}) != len(flights):
        raise ValueError("duplicate flight ID")
    if len({f.group_id for f in flights}) > 1:
        raise ValueError("schedule_windows is a one-group objective helper")
    ordered = sorted(flights, key=lambda f: (_number(f.requested_min, "requested_min"), f.flight_id))
    result = {f.flight_id: None for f in ordered}
    index, previous_end = 0, None
    for start, end, quota in windows:
        start, end = _number(start, "window start"), _number(end, "window end")
        if end <= start or (previous_end is not None and start < previous_end):
            raise ValueError("windows must be ordered, positive and nonoverlapping")
        if isinstance(quota, bool) or not isinstance(quota, int) or quota < 0:
            raise ValueError("window quota must be a nonnegative integer")
        previous_end = end
        for k in range(quota):
            slot = start + (end - start) * k / quota
            if index < len(ordered) and _number(ordered[index].requested_min, "requested_min") <= slot:
                result[ordered[index].flight_id] = slot
                index += 1
    return result


class PaperObjectiveAdapter:
    """Explicit paper-style schedule objective adapter with named Cost scope.

    TEST_ONLY full-horizon is unchanged. TSN_FIXED_ONSET_CARRY_IN_V1 selects
    a PRECOMMITTED input flight cohort (paper F_ctl-inspired TSN proxy).
    Crucially, all group flights remain in the scheduler: only the charged
    records are filtered. Recovery slots stay at normal caps through horizon.
    Eq. (9)--(11) cost, Eq. (12) quota volatility. No CTOT claim.
    """
    def __init__(self, config, flights, degraded_periods, attributes, *,
                 cost_scope, load_convention, control_flight_ids=None):
        from .scheduler import validate_quota_plan
        self.config, self.flights = config, tuple(flights)
        self.degraded = tuple(degraded_periods)
        if any(type(j) is not int for j in self.degraded):
            raise ValueError("degraded period IDs must be integers, excluding bool")
        if not self.degraded or self.degraded != tuple(range(self.degraded[0], self.degraded[-1] + 1)):
            raise ValueError("aggregate proxy requires contiguous degraded periods")
        if self.degraded[0] < 0 or self.degraded[-1] + 1 >= len(config.sector_capacities):
            raise ValueError("degraded periods require an in-horizon recovery boundary")
        if cost_scope == "FULL_HORIZON_TEST_ONLY":
            if control_flight_ids is not None:
                raise ObjectiveNotReady("TEST_ONLY full horizon cannot take a control cohort")
            self.control_flight_ids = None
        elif cost_scope == "TSN_FIXED_ONSET_CARRY_IN_V1":
            if control_flight_ids is None:
                raise ObjectiveNotReady("TSN fixed control scope requires an explicitly frozen cohort")
            ids = tuple(control_flight_ids)
            known = {f.flight_id for f in self.flights}
            if len(set(ids)) != len(ids) or not ids or not set(ids).issubset(known):
                raise ObjectiveNotReady("TSN fixed control scope has duplicates, empty or unknown IDs")
            self.control_flight_ids = frozenset(ids)
        else:
            raise ObjectiveNotReady("unknown Cost scope: " + str(cost_scope))
        self.cost_scope = cost_scope
        self.attributes = dict(attributes)
        if set(self.attributes) != {f.flight_id for f in self.flights}:
            raise ObjectiveNotReady("complete exact per-flight cost coverage required")
        self.load_convention = load_convention
        quota_load((0,), recovery_cap=0, convention=load_convention)
        # Validate restored normal quotas, including shared caps, independently.
        normal = [dict(config.group_caps) for _ in config.sector_capacities]
        for j in self.degraded:
            normal[j] = {g: 0 for g in config.group_caps}
        validate_quota_plan(config, normal)
        if any(f.group_id not in config.group_caps for f in self.flights):
            raise ValueError("unknown flight group")
        if len({f.flight_id for f in self.flights}) != len(self.flights):
            raise ValueError("duplicate flight ID")

    def _cost(self, group, windows):
        if group not in self.config.group_caps:
            raise ValueError("unknown group")
        flights = tuple(f for f in self.flights if f.group_id == group)
        assignments = schedule_windows(flights, windows)
        # Fixed-scope filtering must not hide incomplete service of other flights.
        # R3 withholds complete costs when ANY flight is censored at the horizon.
        if any(s is None for s in assignments.values()):
            raise ObjectiveNotReady("censored group schedule; complete Cost unavailable")
        records = []
        for f in flights:
            if self.control_flight_ids is not None and f.flight_id not in self.control_flight_ids:
                continue
            s = assignments[f.flight_id]
            records.append(FlightOutcome(f.flight_id, f.group_id, f.requested_min,
                s, None if s is None else s - Fraction(str(f.requested_min)),
                "UNFINISHED" if s is None else "SCHEDULED"))
        return delay_cost(records, self.attributes)

    def _windows(self, group, *, aggregate_total=None, strategy=None):
        tau = Fraction(str(self.config.period_length_min))
        cap = self.config.group_caps[group]
        begin, end = self.degraded[0], self.degraded[-1] + 1
        windows = [(j * tau, (j + 1) * tau, cap) for j in range(begin)]
        if aggregate_total is not None:
            if isinstance(aggregate_total, bool) or not isinstance(aggregate_total, int) or not 0 <= aggregate_total <= len(self.degraded) * cap:
                raise ValueError("aggregate total outside bounds")
            windows.append((begin * tau, end * tau, aggregate_total))
        else:
            strategy = tuple(strategy)
            if len(strategy) != len(self.degraded) or any(isinstance(q, bool) or not isinstance(q, int) or not 0 <= q <= cap for q in strategy):
                raise ValueError("strategy outside group bounds")
            windows.extend((j * tau, (j + 1) * tau, q) for j, q in zip(self.degraded, strategy))
        windows.extend((j * tau, (j + 1) * tau, cap)
                       for j in range(end, len(self.config.sector_capacities)))
        return windows

    def aggregate_cost(self, group, total):
        # Section 4.1(i), Eq. (8): ONE T_imb*tau/total grid, then normal recovery.
        return self._cost(group, self._windows(group, aggregate_total=total))

    def strategy_cost(self, group, strategy):
        return self._cost(group, self._windows(group, strategy=strategy))

    def strategy_load(self, group, strategy):
        if len(strategy) != len(self.degraded):
            raise ValueError("wrong L strategy length")
        return quota_load(strategy, recovery_cap=self.config.group_caps[group],
                          convention=self.load_convention)
