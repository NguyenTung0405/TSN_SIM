"""EXPLORATORY_NOT_FINAL: independent, read-only Eq. (8) slot explanations.

The only scheduler function used here validates quota inputs. Slot starts,
request eligibility, FSFS ordering, and admissions are reconstructed locally
with Fraction arithmetic. An unused slot expires in its own period; its row
explains whether the next request was later or the group had no requests left.
Comparing a supplied ScheduleResult reports discrepancies without repairing it.
"""
from decimal import Decimal
from fractions import Fraction
from math import isfinite
from numbers import Real

from .scheduler import validate_quota_plan


LABEL = "EXPLORATORY_NOT_FINAL"
EXPORT_TOLERANCE_MIN = 1e-9


def _exact_number(value, name):
    """Interpret a float's decimal spelling without binary comparison noise."""
    if isinstance(value, bool) or not isinstance(value, (Real, Decimal)):
        raise ValueError(f"{name} must be a finite number, excluding bool")
    try:
        exact = Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    _export_number(exact)
    return exact


def _export_number(value):
    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("trace time must have a finite float export") from exc
    if not isfinite(number):
        raise ValueError("trace time must have a finite float export")
    return number


def _same_export(actual, expected):
    if actual is None or expected is None:
        return actual is expected
    if isinstance(expected, bool) or not isinstance(expected, (Real, Decimal)):
        return False
    try:
        exported = float(expected)
    except (ValueError, TypeError, OverflowError):
        return False
    return isfinite(exported) and abs(actual - exported) <= EXPORT_TOLERANCE_MIN


def _report_value(value):
    """Keep discrepancy details serializable even for corrupted outcomes."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float) and isfinite(value):
        return value
    return repr(value)


def _compare_outcome(expected, source, assigned, period_admissions, plan):
    try:
        flight_rows, period_rows = tuple(expected.flights), tuple(expected.periods)
    except (AttributeError, TypeError) as exc:
        raise ValueError("expected_outcome must provide flight and period records") from exc
    mismatches = []

    def mismatch(entity, key, field, actual, supplied):
        mismatches.append({
            "entity": entity, "key": key, "field": field,
            "trace": _report_value(actual), "expected": _report_value(supplied),
        })

    seen_flights = set()
    for row in flight_rows:
        fid = getattr(row, "flight_id", None)
        if not isinstance(fid, str) or fid not in source:
            mismatch("flight", str(fid), "identity", "known input flight ID", fid)
            continue
        if fid in seen_flights:
            mismatch("flight", fid, "duplicate", "one outcome", "duplicate outcome")
            continue
        seen_flights.add(fid)
        flight, requested = source[fid]
        slot = assigned[fid]
        actual_times = {
            "requested_min": _export_number(requested),
            "scheduled_min": None if slot is None else _export_number(slot),
            "delay_min": None if slot is None else _export_number(slot - requested),
        }
        if getattr(row, "group_id", None) != flight.group_id:
            mismatch("flight", fid, "group_id", flight.group_id, getattr(row, "group_id", None))
        for field, actual in actual_times.items():
            supplied = getattr(row, field, None)
            if not _same_export(actual, supplied):
                mismatch("flight", fid, field, actual, supplied)
        actual_status = "UNFINISHED" if slot is None else "SCHEDULED"
        if getattr(row, "status", None) != actual_status:
            mismatch("flight", fid, "status", actual_status, getattr(row, "status", None))
    for fid in sorted(set(source) - seen_flights):
        mismatch("flight", fid, "missing", "one outcome", None)

    seen_periods = set()
    for row in period_rows:
        j, group = getattr(row, "period_id", None), getattr(row, "group_id", None)
        if type(j) is not int or not isinstance(group, str) or (j, group) not in period_admissions:
            mismatch("period", f"{j}:{group}", "identity", "known group-period", f"{j}:{group}")
            continue
        key = (j, group)
        display_key = f"{j}:{group}"
        if key in seen_periods:
            mismatch("period", display_key, "duplicate", "one outcome", "duplicate outcome")
            continue
        seen_periods.add(key)
        for field, actual in (("admitted", period_admissions[key]), ("quota", plan[j][group])):
            supplied = getattr(row, field, None)
            if type(supplied) is not int or supplied != actual:
                mismatch("period", display_key, field, actual, supplied)
    for j, group in sorted(set(period_admissions) - seen_periods):
        mismatch("period", f"{j}:{group}", "missing", "one outcome", None)
    return mismatches


def trace_slots(bundle, plan, expected_outcome=None):
    """Explain every quota slot and retain a schedule entry for every input ID.

    Slots are returned in (period_id, group_id, slot_index) order. A zero quota
    contributes no rows. Requests at an interior period endpoint can use the
    next period's first slot; requests beyond the horizon remain unassigned.
    Float exports use a 1e-9 absolute-minute tolerance only when comparing an
    optional outcome. Eligibility and delays always use exact Fractions.
    """
    plan = validate_quota_plan(bundle.config, plan)
    tau = _exact_number(bundle.config.period_length_min, "period_length_min")
    groups = tuple(sorted(bundle.config.group_caps))
    source = {}
    queues = {group: [] for group in groups}
    try:
        flights = tuple(bundle.flights)
    except TypeError as exc:
        raise ValueError("bundle.flights must contain flight records") from exc
    for flight in flights:
        fid, group = getattr(flight, "flight_id", None), getattr(flight, "group_id", None)
        if not isinstance(fid, str) or not fid.strip():
            raise ValueError("flight IDs must be nonempty strings")
        if fid in source:
            raise ValueError(f"duplicate flight ID: {fid}")
        if not isinstance(group, str) or group not in queues:
            raise ValueError(f"unknown flight group: {group}")
        requested = _exact_number(getattr(flight, "requested_min", None), f"request for {fid}")
        if requested < 0:
            raise ValueError(f"request for {fid} must be nonnegative")
        source[fid] = (flight, requested)
        queues[group].append((requested, fid))
    for queue in queues.values():
        queue.sort()

    assigned = dict.fromkeys(sorted(source))
    slots = []
    period_admissions = {(j, group): 0 for j in range(len(plan)) for group in groups}
    for j, quotas in enumerate(plan):
        for group in groups:
            quota = quotas[group]
            for k in range(quota):
                slot = j * tau + Fraction(k, quota) * tau
                queue = queues[group]
                next_request, next_id = queue[0] if queue else (None, None)
                ready = sum(requested <= slot for requested, _ in queue)
                used = ready > 0
                if used:
                    requested, fid = queue.pop(0)
                    assigned[fid] = slot
                    period_admissions[j, group] += 1
                    reason = "USED"
                else:
                    requested, fid = None, None
                    reason = "NO_REMAINING_REQUESTS" if not queue else "NEXT_REQUEST_AFTER_SLOT"
                slots.append({
                    "group_id": group, "period_id": j, "quota": quota,
                    "slot_index": k, "slot_min_exact": str(slot), "slot_min": _export_number(slot),
                    "ready_before": ready, "used": used, "assigned_flight_id": fid,
                    "assigned_request_min": None if requested is None else _export_number(requested),
                    "assigned_delay_min": None if requested is None else _export_number(slot - requested),
                    "next_flight_id_before": next_id,
                    "next_request_min_before": None if next_request is None else _export_number(next_request),
                    "idle_reason": reason,
                })

    mismatches = [] if expected_outcome is None else _compare_outcome(
        expected_outcome, source, assigned, period_admissions, plan)
    used_count = sum(row["used"] for row in slots)
    return {
        "research_status": LABEL,
        "slots": slots,
        "assignments": {fid: None if slot is None else _export_number(slot)
                        for fid, slot in assigned.items()},
        "comparisons": {
            "matches_expected": None if expected_outcome is None else not mismatches,
            "mismatch_count": len(mismatches), "mismatches": mismatches,
            "zero_ready_unused_count": sum(not row["used"] and row["ready_before"] == 0 for row in slots),
            "total_slots": len(slots), "used_slots": used_count, "unused_slots": len(slots) - used_count,
        },
    }
