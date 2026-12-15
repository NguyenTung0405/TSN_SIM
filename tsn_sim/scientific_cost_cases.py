"""EXPLORATORY_NOT_FINAL: six predeclared, pure E1 V2/E2 cost diagnostics.

Only economic attributes vary. Callers retain the original flights, requests,
capacity, optimizer, scheduler and frozen control cohort. These cases do not
define a new traffic scenario, physical fleet or wake classification. Rates
are the existing Huang Table 3 economic proxies used by the V2/E2 model.
This module does not load, generate, optimize, schedule or write any inputs.
"""
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from numbers import Real

from .io import InputBundle
from .objectives import FlightCost


LABEL = "EXPLORATORY_NOT_FINAL"
CASE_IDS = (
    "REFERENCE_V2_OR_E2",
    "AIRCRAFT_ONLY_COMPONENT_DIAGNOSTIC",
    "UNIFORM_A320_ECONOMIC_PROXY_DIAGNOSTIC",
    "UNIFORM_ATR72_ECONOMIC_PROXY_DIAGNOSTIC",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS1",
    "ATR_WITHIN_GROUP_PERIOD_ROTATION_PLUS2",
)

# Explicit existing full economic assumptions; never a fallback for missing data.
_KNOWN_ATTRIBUTES = {
    "A320": FlightCost(2916, ((150, 50),)),
    "ATR72": FlightCost(208, ((30, 50),)),
}


@dataclass(frozen=True)
class CostCase:
    """EXPLORATORY_NOT_FINAL economic assignment and its explicit interpretation.

    ``economic_type_by_id`` describes the selected economic proxy. For the
    aircraft-only component case it retains the original V2/E2 type assignment.
    It never infers an operational aircraft or physical wake category.
    """
    case_id: str
    attributes: dict[str, FlightCost]
    description: str
    interpretation: str
    economic_type_by_id: dict[str, str]
    aircraft_component_included: bool
    passenger_component_included: bool
    preserves_128_16_type_counts: bool


def _exact_request(value):
    if isinstance(value, bool) or not isinstance(value, (Real, Decimal)):
        raise ValueError("requested_min must be a finite number, excluding bool")
    try:
        request = Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError("requested_min must be a finite number") from exc
    if not 0 <= request < 480:
        raise ValueError("all requests must remain in the eight active periods")
    return request


def _validated_base(bundle, base_costs):
    """Require the unchanged current 144-flight, eight-active/12-period model."""
    try:
        config, scenario, flights = bundle.config, bundle.scenario, tuple(bundle.flights)
    except (AttributeError, TypeError) as exc:
        raise ValueError("an explicit current-model input bundle is required") from exc
    if not isinstance(scenario, Mapping):
        raise ValueError("explicit current-model scenario metadata is required")
    for key, value in (("active_demand_periods", 8), ("total_evaluation_periods", 12),
                       ("period_length_min", 60)):
        if type(scenario.get(key)) is not int or scenario[key] != value:
            raise ValueError("cost cases require the unchanged eight-active/12-period geometry")
    if (config.period_length_min != 60
            or tuple(config.sector_capacities) != (23, 23, 12, 12) + (23,) * 8
            or dict(config.group_caps) != {"G1": 5, "G2": 5, "G3": 5, "G4": 4, "G5": 4}
            or tuple(config.shared_groups) != ("G4", "G5") or config.shared_budget != 8):
        raise ValueError("cost cases require the unchanged current capacity model")
    if len(flights) != 144:
        raise ValueError("cost cases require exactly 144 flights")
    ids, buckets = set(), defaultdict(list)
    for flight in flights:
        fid = flight.flight_id
        if not isinstance(fid, str) or not fid.strip() or fid in ids:
            raise ValueError("144 unique nonempty flight IDs are required")
        if flight.group_id not in config.group_caps:
            raise ValueError("unknown flight group")
        ids.add(fid)
        request = _exact_request(flight.requested_min)
        buckets[flight.group_id, int(request // 60)].append((request, fid))
    if {period for _, period in buckets} != set(range(8)):
        raise ValueError("all eight active periods must be represented")
    if not isinstance(base_costs, Mapping) or set(base_costs) != ids:
        raise ValueError("complete exact per-flight cost coverage is required")
    types = {}
    for fid in sorted(ids):
        attr = base_costs[fid]
        if not isinstance(attr, FlightCost):
            raise ValueError("each base cost must be an explicit full FlightCost: " + fid)
        matches = [typ for typ, known in _KNOWN_ATTRIBUTES.items() if attr == known]
        if len(matches) != 1:
            raise ValueError("unknown or incomplete V2/E2 economic attributes: " + fid)
        types[fid] = matches[0]
    if Counter(types.values()) != {"A320": 128, "ATR72": 16}:
        raise ValueError("frozen base economic attributes must retain 128 A320 and 16 ATR72")
    return types, buckets


def build_cost_cases(bundle: InputBundle, base_costs: Mapping[str, FlightCost]) -> dict[str, CostCase]:
    """Build exactly six EXPLORATORY_NOT_FINAL cases without changing inputs.

    The aircraft-only diagnostic deliberately omits the known passenger cost
    component using empty cohorts; an absent or unknown base component is an
    error. Uniform cases apply hypothetical economic proxies to every identity
    and make no claim that all 144 physical aircraft share a type. Rotations
    cyclically move existing ATR positions forward by one or two positions in
    each original (group, request-period) bucket sorted by (request, flight ID).
    Their counts and aggregate full hourly rates remain exact in every bucket.
    A bucket of size one wraps to its original assignment.
    """
    base_types, buckets = _validated_base(bundle, base_costs)
    cases = {}

    def add(case_id, types, *, passenger=True, preserve=True, description, interpretation):
        attributes = {}
        for fid, typ in types.items():
            full = _KNOWN_ATTRIBUTES[typ]
            attributes[fid] = full if passenger else FlightCost(full.aircraft_per_hour, ())
        cases[case_id] = CostCase(
            case_id=case_id, attributes=attributes,
            description=LABEL + ": " + description,
            interpretation=LABEL + ": " + interpretation,
            economic_type_by_id=dict(types), aircraft_component_included=True,
            passenger_component_included=passenger,
            preserves_128_16_type_counts=preserve,
        )

    add(CASE_IDS[0], base_types,
        description="Unchanged frozen V2/E2 full economic reference.",
        interpretation="Original 128/16 economic assignment, aircraft and known passenger components; no wake inference.")
    add(CASE_IDS[1], base_types, passenger=False,
        description="Aircraft-only component ablation at the original type assignment.",
        interpretation="Known passenger component intentionally omitted using empty passenger cohorts; this is component ablation, never missing-cost substitution. Original types and aircraft rates remain fixed.")
    add(CASE_IDS[2], {fid: "A320" for fid in base_types}, preserve=False,
        description="Uniform A320 economic proxy diagnostic.",
        interpretation="Every identity receives the hypothetical A320 economic proxy: 2916 aircraft plus 150 passengers at 50 each per hour (10416 total). This does not claim a real 144-A320 fleet or infer physical wake.")
    add(CASE_IDS[3], {fid: "ATR72" for fid in base_types}, preserve=False,
        description="Uniform ATR72 economic proxy diagnostic.",
        interpretation="Every identity receives the hypothetical ATR72 economic proxy: 208 aircraft plus 30 passengers at 50 each per hour (1708 total). This does not claim a real 144-ATR72 fleet or infer physical wake.")
    for shift, case_id in ((1, CASE_IDS[4]), (2, CASE_IDS[5])):
        rotated = dict(base_types)
        for bucket in buckets.values():
            ids = [fid for _, fid in sorted(bucket)]
            atr_positions = [i for i, fid in enumerate(ids) if base_types[fid] == "ATR72"]
            if not atr_positions:
                continue
            for fid in ids:
                rotated[fid] = "A320"
            for index in atr_positions:
                rotated[ids[(index + shift) % len(ids)]] = "ATR72"
        add(case_id, rotated,
            description=f"ATR economic positions rotated forward by {shift} within each original group and request period.",
            interpretation="Cyclic positions use request then flight-ID order; each group-period retains its exact ATR/A320 counts and full hourly economic total. The original 128/16 total, flight requests, capacity and frozen cohort remain fixed; size-one buckets wrap unchanged. No physical wake inference.")
    return cases
