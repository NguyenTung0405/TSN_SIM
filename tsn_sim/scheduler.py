"""Deterministic, fixed-horizon FSFS scheduling for an abstract sector.

Huang et al. (2019), Section 3.1 / Eq. (8): period j supplies slots
``j*tau + k*tau/q`` for k=0,...,q-1. Periods are left closed and right
open. Flights use the earliest available slot at or after their request,
ordered by (requested_min, flight_id) independently within each group.
Unused quota expires; flights carry over. Zero quota supplies no slots.

All comparisons, slot times, and delays use Fraction. Float input is read
using its decimal spelling; Fraction and Decimal retain exact values.
Outcome times are finite JSON-compatible floats, rounded only at export.
The mathematical Eq. (8) is kept unrounded, including 60/8 == 7.5 despite
the paper's displayed example saying 7. Eq. (5) is a separate MIT function
with FLOOR(tau/(2*q)); no aircraft pair or safety assurance is inferred.

API: schedule(config, flights, quota_plan) -> ScheduleResult. Quota rows
are mappings in period order with exactly all configured group keys.
validate_quota_plan returns a canonical tuple of copied quota mappings.
Invalid input raises ValueError. Results contain every original identity,
including UNFINISHED flights with null schedule/delay. Result status is
COMPLETE or CENSORED. audit_schedule(config, flights, quota_plan, result),
also result.audit(config, flights, quota_plan), returns a tuple of
violation descriptions; an empty tuple is a successful invariant audit.
"""
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from math import isfinite
from numbers import Real
from types import MappingProxyType


Numeric = int | float | Fraction | Decimal


@dataclass(frozen=True)
class Flight:
    flight_id: str
    group_id: str
    requested_min: Numeric


@dataclass(frozen=True)
class FlowConfig:
    period_length_min: Numeric
    sector_capacities: tuple[int, ...]
    group_caps: Mapping[str, int]
    shared_groups: tuple[str, ...] = ()
    shared_budget: int | None = None

    def __post_init__(self):
        _validate_config(self)
        # Detach mutable inputs so later edits cannot change a configured run.
        object.__setattr__(self, "sector_capacities", tuple(self.sector_capacities))
        object.__setattr__(self, "group_caps", MappingProxyType(dict(self.group_caps)))
        object.__setattr__(self, "shared_groups", tuple(self.shared_groups))


@dataclass(frozen=True)
class FlightOutcome:
    flight_id: str
    group_id: str
    requested_min: float
    scheduled_min: float | None
    delay_min: float | None
    status: str


@dataclass(frozen=True)
class PeriodOutcome:
    period_id: int
    group_id: str
    quota: int
    admitted: int
    backlog_begin: int
    new_demand: int
    backlog_end: int
    slot_span_min: float | None


@dataclass(frozen=True)
class ScheduleResult:
    flights: tuple[FlightOutcome, ...]
    periods: tuple[PeriodOutcome, ...]
    status: str
    unfinished_count: int

    def audit(self, config, flights, quota_plan) -> tuple[str, ...]:
        return audit_schedule(config, flights, quota_plan, self)


def _fraction(value: Numeric, name: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (Real, Decimal)):
        raise ValueError(f"{name} must be a finite number, excluding bool")
    try:
        # Fraction(float) would retain binary representation noise.
        return Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc


def _public(value: Fraction) -> float:
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError("time is too large for a finite JSON number") from exc
    if not isfinite(result):
        raise ValueError("time is too large for a finite JSON number")
    return result


def _integer(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer, excluding bool")
    return value


def _sequence(value) -> bool:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes))


def _finite_number(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, Real):
        return False
    try:
        return isfinite(value)
    except (ValueError, TypeError, OverflowError):
        return False


def _validate_config(config: FlowConfig) -> tuple[Fraction, tuple[str, ...]]:
    if not isinstance(config, FlowConfig):
        raise ValueError("config must be a FlowConfig")
    tau = _fraction(config.period_length_min, "period_length_min")
    if tau <= 0:
        raise ValueError("period_length_min must be positive")
    if not _sequence(config.sector_capacities) or not config.sector_capacities:
        raise ValueError("sector_capacities must contain at least one period")
    for j, capacity in enumerate(config.sector_capacities):
        _integer(capacity, f"sector_capacities[{j}]")
    if not isinstance(config.group_caps, Mapping) or not config.group_caps:
        raise ValueError("group_caps must be a nonempty group mapping")
    for group, cap in config.group_caps.items():
        if not isinstance(group, str) or not group.strip():
            raise ValueError("group IDs must be nonempty strings")
        _integer(cap, f"group_caps[{group}]")
    if not _sequence(config.shared_groups):
        raise ValueError("shared_groups must be a sequence")
    if any(not isinstance(g, str) or g not in config.group_caps
           for g in config.shared_groups):
        raise ValueError("shared_groups contains an unknown group")
    if len(set(config.shared_groups)) != len(config.shared_groups):
        raise ValueError("shared_groups must not contain duplicates")
    if bool(config.shared_groups) != (config.shared_budget is not None):
        raise ValueError("shared_groups and shared_budget must be supplied together")
    if config.shared_budget is not None:
        _integer(config.shared_budget, "shared_budget")
    _public(tau * len(config.sector_capacities))
    return tau, tuple(sorted(config.group_caps))


def validate_quota_plan(
    config: FlowConfig, quota_plan: Sequence[Mapping[str, int]],
) -> tuple[dict[str, int], ...]:
    """Validate all periods and caps; return copied, group-sorted quota rows."""
    _, groups = _validate_config(config)
    if not _sequence(quota_plan) or len(quota_plan) != len(config.sector_capacities):
        raise ValueError("quota_plan must have exactly one row per configured period")
    rows = []
    for j, row in enumerate(quota_plan):
        if not isinstance(row, Mapping) or set(row) != set(groups):
            raise ValueError(f"quota row {j} must contain exactly all configured groups")
        copied = {g: _integer(row[g], f"quota[{j}][{g}]") for g in groups}
        if any(copied[g] > config.group_caps[g] for g in groups):
            raise ValueError(f"quota row {j} exceeds a group cap")
        if sum(copied.values()) > config.sector_capacities[j]:
            raise ValueError(f"quota row {j} exceeds sector capacity")
        if config.shared_budget is not None:
            if sum(copied[g] for g in config.shared_groups) > config.shared_budget:
                raise ValueError(f"quota row {j} exceeds the shared group budget")
        rows.append(copied)
    return tuple(rows)


def _validated_flights(
    config: FlowConfig, flights: Iterable[Flight], tau: Fraction,
) -> tuple[tuple[Flight, Fraction], ...]:
    try:
        records = tuple(flights)
    except TypeError as exc:
        raise ValueError("flights must be an iterable of Flight records") from exc
    seen = set()
    exact = []
    horizon = tau * len(config.sector_capacities)
    for flight in records:
        if not isinstance(flight, Flight):
            raise ValueError("flights must contain Flight records")
        if not isinstance(flight.flight_id, str) or not flight.flight_id.strip():
            raise ValueError("flight IDs must be nonempty strings")
        if flight.flight_id in seen:
            raise ValueError(f"duplicate flight ID: {flight.flight_id}")
        seen.add(flight.flight_id)
        if not isinstance(flight.group_id, str) or flight.group_id not in config.group_caps:
            raise ValueError(f"unknown flight group: {flight.group_id}")
        requested = _fraction(flight.requested_min, f"request for {flight.flight_id}")
        if not 0 <= requested < horizon:
            raise ValueError(f"request for {flight.flight_id} is outside [0, horizon)")
        exact.append((flight, requested))
    return tuple(sorted(exact, key=lambda item: (item[1], item[0].flight_id)))


def schedule(
    config: FlowConfig, flights: Iterable[Flight],
    quota_plan: Sequence[Mapping[str, int]],
) -> ScheduleResult:
    """Schedule all supplied flights, preserving unfinished identities at the horizon."""
    plan = validate_quota_plan(config, quota_plan)
    tau, groups = _validate_config(config)
    exact = _validated_flights(config, flights, tau)
    by_group = {g: [item for item in exact if item[0].group_id == g] for g in groups}
    next_index = dict.fromkeys(groups, 0)
    backlog = dict.fromkeys(groups, 0)
    assigned: dict[str, Fraction] = {}
    period_records = []
    for j, row in enumerate(plan):
        start, end = tau * j, tau * (j + 1)
        for g in groups:
            q = row[g]
            demand = sum(start <= a < end for _, a in by_group[g])
            admitted = 0
            span = tau / q if q else None
            for k in range(q):
                slot = start + k * span
                index = next_index[g]
                if index < len(by_group[g]) and by_group[g][index][1] <= slot:
                    assigned[by_group[g][index][0].flight_id] = slot
                    next_index[g] += 1
                    admitted += 1
            begin = backlog[g]
            backlog[g] = begin + demand - admitted
            period_records.append(PeriodOutcome(
                j, g, q, admitted, begin, demand, backlog[g],
                _public(span) if span is not None else None,
            ))
    outcomes = []
    for flight, requested in exact:
        slot = assigned.get(flight.flight_id)
        outcomes.append(FlightOutcome(
            flight.flight_id, flight.group_id, _public(requested),
            _public(slot) if slot is not None else None,
            _public(slot - requested) if slot is not None else None,
            "SCHEDULED" if slot is not None else "UNFINISHED",
        ))
    unfinished = len(exact) - len(assigned)
    return ScheduleResult(tuple(outcomes), tuple(period_records),
                          "CENSORED" if unfinished else "COMPLETE", unfinished)


def mit_interval(period_length_min: Numeric, quota: int, separation_min: Numeric) -> float | None:
    """Eq. (5) in minutes: max(FLOOR(tau/(2*q)), supplied pair separation).

    A zero quota has no interval. Pair separation must be supplied explicitly,
    including when q=0; this function never invents aircraft or pair inputs.
    """
    tau = _fraction(period_length_min, "period_length_min")
    q = _integer(quota, "quota")
    sep = _fraction(separation_min, "separation_min")
    if tau <= 0 or sep < 0:
        raise ValueError("period length must be positive and separation nonnegative")
    if q == 0:
        return None
    return _public(max(Fraction(tau // (2 * q)), sep))


def audit_schedule(
    config: FlowConfig, flights: Iterable[Flight],
    quota_plan: Sequence[Mapping[str, int]], result: ScheduleResult,
) -> tuple[str, ...]:
    """Independently audit identities, slot legality, FSFS, admissions, and queues.

    Input errors raise ValueError. Result violations are returned rather than
    repaired. Exported float times are matched to exact expected slot times;
    float round trips are never used to decide boundary or grid membership.
    """
    plan = validate_quota_plan(config, quota_plan)
    tau, groups = _validate_config(config)
    exact = _validated_flights(config, flights, tau)
    if not isinstance(result, ScheduleResult):
        return ("result is not a ScheduleResult",)
    issues = []
    source = {f.flight_id: (f, a) for f, a in exact}
    outcomes = {}
    admissions = {(j, g): [] for j in range(len(plan)) for g in groups}
    # The exact grid is rebuilt from quota, independently of scheduled values.
    grids = {}
    for j, row in enumerate(plan):
        for g in groups:
            q = row[g]
            for k in range(q):
                slot = tau * j + tau * k / q
                grids[g, _public(slot)] = (j, slot)
    slots_used = {}
    unfinished = 0
    for record in result.flights:
        if not isinstance(record, FlightOutcome):
            issues.append("invalid flight outcome record")
            continue
        fid = record.flight_id
        if not isinstance(fid, str) or fid not in source:
            issues.append("unknown flight identity in outcomes")
            continue
        if fid in outcomes:
            issues.append(f"duplicate flight outcome: {fid}")
        outcomes[fid] = record
        flight, requested = source[fid]
        if (record.group_id != flight.group_id or not _finite_number(record.requested_min)
                or record.requested_min != _public(requested)):
            issues.append(f"source identity or request changed: {fid}")
        if record.scheduled_min is None:
            unfinished += 1
            if record.delay_min is not None or record.status != "UNFINISHED":
                issues.append(f"unfinished metadata invalid: {fid}")
            continue
        if not _finite_number(record.scheduled_min):
            issues.append(f"scheduled time is not a finite number: {fid}")
            continue
        key = (flight.group_id, record.scheduled_min)
        if key not in grids:
            issues.append(f"admission is not an available in-horizon slot: {fid}")
            continue
        j, slot = grids[key]
        if key in slots_used:
            issues.append(f"slot used twice: {slots_used[key]}, {fid}")
        slots_used[key] = fid
        admissions[j, flight.group_id].append((slot, fid))
        if slot < requested:
            issues.append(f"early admission: {fid}")
        if (not _finite_number(record.delay_min)
                or record.delay_min != _public(slot - requested) or record.status != "SCHEDULED"):
            issues.append(f"scheduled metadata invalid: {fid}")
    if set(outcomes) != set(source) or len(result.flights) != len(source):
        issues.append("flight identities are not conserved")
    if tuple(r.flight_id for r in result.flights if isinstance(r, FlightOutcome)) != tuple(source):
        issues.append("flight outcomes are not in stable request/ID order")

    period_map = {}
    for record in result.periods:
        if not isinstance(record, PeriodOutcome):
            issues.append("invalid period outcome record")
            continue
        if (isinstance(record.period_id, bool) or not isinstance(record.period_id, int)
                or not 0 <= record.period_id < len(plan)
                or not isinstance(record.group_id, str) or record.group_id not in groups):
            issues.append("invalid period/group identity")
            continue
        key = (record.period_id, record.group_id)
        if key in period_map:
            issues.append("duplicate period/group record")
        period_map[key] = record
    if set(period_map) != set(admissions) or len(result.periods) != len(admissions):
        issues.append("period/group coverage is incomplete or duplicated")
    expected_order = tuple(admissions)
    actual_order = tuple((p.period_id, p.group_id) for p in result.periods
                         if isinstance(p, PeriodOutcome))
    if actual_order != expected_order:
        issues.append("period outcomes are not in stable period/group order")
    for g in groups:
        group_flights = [(f, a) for f, a in exact if f.group_id == g]
        previous_end = 0
        served = set()
        for j, row in enumerate(plan):
            start, end = tau * j, tau * (j + 1)
            new = sum(start <= a < end for _, a in group_flights)
            actual = admissions[j, g]
            admitted = len(actual)
            begin = sum(a < start and f.flight_id not in served for f, a in group_flights)
            end_backlog = begin + new - admitted
            if begin != previous_end:
                issues.append(f"backlog carryover invalid: {j}/{g}")
            q = row[g]
            record = period_map.get((j, g))
            if admitted > q:
                issues.append(f"admissions exceed quota: {j}/{g}")
            if record is not None:
                counts = (record.quota, record.admitted, record.backlog_begin,
                          record.new_demand, record.backlog_end)
                if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in counts):
                    issues.append(f"period counters must be nonnegative integers: {j}/{g}")
                if counts != (q, admitted, begin, new, end_backlog):
                    issues.append(f"quota/admissions/backlog identity invalid: {j}/{g}")
                span = _public(tau / q) if q else None
                if (record.slot_span_min != span
                        or (span is not None and not _finite_number(record.slot_span_min))):
                    issues.append(f"slot span invalid: {j}/{g}")
            for _, fid in actual:
                served.add(fid)
            previous_end = end_backlog

        # Independently replay FSFS by finding each flight's next admissible
        # exact slot, rather than iterating through slots as schedule() does.
        ordered_slots = sorted((slot for (group, _), (_, slot) in grids.items() if group == g))
        next_slot = 0
        for flight, requested in group_flights:
            while next_slot < len(ordered_slots) and ordered_slots[next_slot] < requested:
                next_slot += 1
            expected = _public(ordered_slots[next_slot]) if next_slot < len(ordered_slots) else None
            if flight.flight_id in outcomes and outcomes[flight.flight_id].scheduled_min != expected:
                issues.append(f"FSFS earliest-slot assignment invalid: {flight.flight_id}")
            if next_slot < len(ordered_slots):
                next_slot += 1
    expected_status = "CENSORED" if unfinished else "COMPLETE"
    if result.status != expected_status or result.unfinished_count != unfinished:
        issues.append("completion status or unfinished count invalid")
    if isinstance(result.unfinished_count, bool) or not isinstance(result.unfinished_count, int):
        issues.append("unfinished_count must be an integer")
    return tuple(issues)
