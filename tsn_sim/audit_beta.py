"""Read-only E1 V2/E2 beta and Stage 1 aggregate-proxy diagnostics.

Every beta reruns the unchanged Huang three-stage engine with alpha=1 and
the caller's existing costs and frozen cohort. Stage 1 remains cost-only;
Stage 3 is conditional on that single selected aggregate allocation. This
module does not score baselines, search global J, or create alternative
operational plans. Its one-unit exchanges concern the aggregate proxy only.
"""
from __future__ import annotations

from fractions import Fraction

from .emit import EmitResult, NamedObjective, PAPER_DISTINCT_SEPARATORS, three_stage_emit
from .objectives import PaperObjectiveAdapter


def _adapter(bundle, costs, cohort):
    reduced = tuple(bundle.scenario.get("reduced_periods_zero_based", ()))
    if reduced != (2, 3) or any(type(j) is not int for j in reduced):
        raise ValueError("E1/E2 beta audit requires reduced periods (2, 3)")
    return PaperObjectiveAdapter(
        bundle.config, bundle.flights, reduced, costs,
        cost_scope="TSN_FIXED_ONSET_CARRY_IN_V1",
        control_flight_ids=cohort,
        load_convention="IMBALANCE_PLUS_FIRST_RECOVERY",
    )


def optimize_weights(bundle, costs, cohort, betas=(0, 1, 100, 1000)) -> dict[int, EmitResult]:
    """Return complete FEASIBLE restricted E-MIT results for distinct betas.

    Beta choices must be a nonempty iterable of nonnegative integers;
    booleans, duplicates and float lookalikes are rejected before any run.
    Caller order is retained. The existing adapter keeps all flights in
    scheduling while charging only the explicitly supplied frozen cohort.
    """
    try:
        choices = tuple(betas)
    except TypeError as exc:
        raise ValueError("betas must be a nonempty iterable of nonnegative integers") from exc
    if not choices:
        raise ValueError("betas must contain at least one beta")
    if any(isinstance(beta, bool) or not isinstance(beta, int) or beta < 0 for beta in choices):
        raise ValueError("each beta must be a nonnegative integer, excluding bool")
    if len(set(choices)) != len(choices):
        raise ValueError("duplicate beta choices are not permitted")

    adapter = _adapter(bundle, costs, cohort)
    config = bundle.config
    capacities = tuple(config.sector_capacities[j] for j in (2, 3))
    results = {}
    for beta in choices:
        result = three_stage_emit(
            config.group_caps, capacities,
            NamedObjective("AUDIT_FIXED_COHORT_STAGE1_AGGREGATE_COST", adapter.aggregate_cost),
            NamedObjective("AUDIT_FIXED_COHORT_STAGE3_COST", adapter.strategy_cost),
            NamedObjective("AUDIT_EQ12_IMBALANCE_PLUS_FIRST_RECOVERY", adapter.strategy_load),
            1, beta, PAPER_DISTINCT_SEPARATORS,
            shared_groups=config.shared_groups, shared_budget=config.shared_budget,
        )
        stage3 = result.stage3
        if (result.status != "FEASIBLE" or result.stage1.status != "FEASIBLE"
                or result.stage1.allocations is None or result.stage1.total_cost is None
                or stage3 is None or stage3.status != "FEASIBLE"
                or stage3.allocation is None
                or any(value is None for value in (stage3.cost, stage3.load, stage3.objective))):
            raise ValueError(
                f"beta={beta} requires a complete FEASIBLE three-stage result: "
                f"status={result.status}; reason={result.reason}"
            )
        results[beta] = result
    return results


def stage1_diagnostics(bundle, costs, cohort, reference_result) -> tuple[list[dict], list[dict]]:
    """List exact v_i(A), marginal savings, and selected one-unit exchanges.

    Enumerates every A=0..2*K_i, including real recovery-only v_i(0).
    A positive exchange delta means the selected aggregate proxy is cheaper
    than moving one unit from donor to receiver. These rows do not assert
    feasible period splits or evaluate Stage 3/global J for the exchanged
    totals. No inputs, cohorts, schedules or frozen files are modified.
    """
    adapter = _adapter(bundle, costs, cohort)
    caps = bundle.config.group_caps
    stage1 = reference_result.stage1
    selected = stage1.allocations
    if (stage1.status != "FEASIBLE" or selected is None or set(selected) != set(caps)
            or any(isinstance(selected[g], bool) or not isinstance(selected[g], int)
                   or not 0 <= selected[g] <= 2 * caps[g] for g in caps)
            or sum(selected.values()) != sum(bundle.config.sector_capacities[j] for j in (2, 3))):
        raise ValueError("Stage 1 diagnostics require complete FEASIBLE aggregate totals")

    values = {}
    cost_rows = []
    for group in sorted(caps):
        for total in range(2 * caps[group] + 1):
            exact = Fraction(adapter.aggregate_cost(group, total))
            values[group, total] = exact
            cost_rows.append({
                "group_id": group,
                "aggregate_quota": total,
                "cost_exact": str(exact),
                "Cost_ctl_proxy": float(exact),
                "selected": total == selected[group],
                "marginal_saving_from_previous": (
                    None if total == 0 else float(values[group, total - 1] - exact)
                ),
            })

    exchange_rows = []
    for donor in sorted(caps):
        donor_total = selected[donor]
        if donor_total == 0:
            continue
        for receiver in sorted(caps):
            receiver_total = selected[receiver]
            if donor == receiver or receiver_total == 2 * caps[receiver]:
                continue
            delta = (values[donor, donor_total - 1] + values[receiver, receiver_total + 1]
                     - values[donor, donor_total] - values[receiver, receiver_total])
            exchange_rows.append({
                "donor_group": donor,
                "receiver_group": receiver,
                "selected_donor_total": donor_total,
                "selected_receiver_total": receiver_total,
                "delta_proxy_cost_exact": str(delta),
                "delta_proxy_cost": float(delta),
            })
    return cost_rows, exchange_rows
