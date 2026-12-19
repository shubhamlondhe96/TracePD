"""Closed-form counterfactual ('Path Forward') solver for declined applications."""

from __future__ import annotations

import math

from tracepd.pd_model.scorecard import compute_monthly_emi
from tracepd.schemas import DetectedObligation, WhatIfPath


def max_principal_for_emi(max_emi_inr: float, annual_rate: float, tenure_months: int) -> float:
    """Invert the reducing-balance EMI formula to find exact maximum loan principal."""
    if max_emi_inr <= 0 or tenure_months <= 0:
        return 0.0
    r = annual_rate / 12.0
    if r <= 0:
        return max_emi_inr * tenure_months
    factor = (1.0 + r) ** tenure_months
    return float(max_emi_inr * (factor - 1.0) / (r * factor))


def solve_what_if_paths(
    *,
    verified_monthly_income_inr: float,
    total_existing_obligations_inr: float,
    requested_loan_amount_inr: float,
    requested_tenure_months: int,
    detected_obligations: list[DetectedObligation],
    declared_existing_emi_inr: float,
    max_foir: float = 0.50,
    annual_interest_rate: float = 0.135,
    min_viable_loan_amount_inr: float = 25000.0,
    allowed_tenures: list[int] | None = None,
) -> list[WhatIfPath]:
    """Compute exact, actionable paths that bring post-loan FOIR <= max_foir."""
    paths: list[WhatIfPath] = []
    if verified_monthly_income_inr <= 0:
        return paths

    max_total_emi = max_foir * verified_monthly_income_inr
    available_emi_room = max_total_emi - total_existing_obligations_inr

    # Lever 1: Lower requested loan amount at the same tenure
    if available_emi_room > 0:
        raw_max_p = max_principal_for_emi(
            available_emi_room, annual_interest_rate, requested_tenure_months
        )
        rounded_p = math.floor(raw_max_p / 1000.0) * 1000.0
        if min_viable_loan_amount_inr <= rounded_p < requested_loan_amount_inr:
            new_emi = compute_monthly_emi(rounded_p, annual_interest_rate, requested_tenure_months)
            new_foir = (total_existing_obligations_inr + new_emi) / verified_monthly_income_inr
            paths.append(
                WhatIfPath(
                    action_summary=(
                        f"Reduce requested loan amount to INR {rounded_p:,.0f} "
                        f"over {requested_tenure_months} months to fit monthly cash-flow affordability."
                    ),
                    recommended_loan_amount_inr=float(rounded_p),
                    recommended_tenure_months=requested_tenure_months,
                    resulting_foir=round(new_foir, 4),
                )
            )

    # Lever 2: Extend repayment tenure (if allowed longer tenure satisfies max_foir)
    candidate_tenures = sorted(allowed_tenures or [12, 24, 36, 48])
    for tenure in candidate_tenures:
        if tenure <= requested_tenure_months:
            continue
        ext_emi = compute_monthly_emi(requested_loan_amount_inr, annual_interest_rate, tenure)
        ext_foir = (total_existing_obligations_inr + ext_emi) / verified_monthly_income_inr
        if ext_foir <= max_foir:
            paths.append(
                WhatIfPath(
                    action_summary=(
                        f"Extend repayment tenure from {requested_tenure_months} to {tenure} months "
                        f"for the full INR {requested_loan_amount_inr:,.0f} request."
                    ),
                    recommended_loan_amount_inr=requested_loan_amount_inr,
                    recommended_tenure_months=tenure,
                    resulting_foir=round(ext_foir, 4),
                )
            )
            break

    # Lever 3: Close one recurring monthly obligation (smallest sufficient obligation first)
    proposed_emi = compute_monthly_emi(
        requested_loan_amount_inr, annual_interest_rate, requested_tenure_months
    )
    sorted_obs = sorted(detected_obligations, key=lambda o: o.estimated_monthly_amount_inr)
    for ob in sorted_obs:
        # Avoid suggesting closure of tiny debits or items if reduction doesn't lower total
        reduced_existing = max(0.0, total_existing_obligations_inr - ob.estimated_monthly_amount_inr)
        if reduced_existing >= total_existing_obligations_inr:
            continue
        cleared_foir = (reduced_existing + proposed_emi) / verified_monthly_income_inr
        if cleared_foir <= max_foir:
            paths.append(
                WhatIfPath(
                    action_summary=(
                        f"Close one existing INR {ob.estimated_monthly_amount_inr:,.0f}/month "
                        f"repayment and share closure proof to qualify for INR {requested_loan_amount_inr:,.0f}."
                    ),
                    recommended_loan_amount_inr=requested_loan_amount_inr,
                    recommended_tenure_months=requested_tenure_months,
                    obligation_to_clear_inr=ob.estimated_monthly_amount_inr,
                    resulting_foir=round(cleared_foir, 4),
                )
            )
            break

    return paths
