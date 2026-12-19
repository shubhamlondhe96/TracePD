"""Layer 3: Deterministic Credit Decision Engine.

Enforces `configs/credit_policy.yaml` strictly without LLM judgment:
1. Routes unreadable, low-confidence, thin-history, or mismatched income to `MANUAL_REVIEW`.
2. Computes conservative verified income and non-duplicated effective FOIR.
3. Combines affordability gates and calibrated Statistical PD to decide outcome & What-If paths.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from tracepd.decision.what_if import solve_what_if_paths
from tracepd.pd_model.scorecard import (
    TracePDScorecard,
    build_pd_feature_row,
    compute_monthly_emi,
)
from tracepd.schemas import (
    ApplicationFeatures,
    BankTransaction,
    DecisionOutcome,
    DecisionResult,
    GeminiEvidenceReport,
    StatisticalPDResult,
)


@dataclass
class FullDecisionArtifacts:
    decision: DecisionResult
    statistical_pd: StatisticalPDResult | None
    policy_config: dict[str, Any]


def load_credit_policy(policy_path: Path) -> dict[str, Any]:
    with policy_path.open("r", encoding="utf-8") as fh:
        data: dict[str, Any] = yaml.safe_load(fh)
    return data


def evaluate_application(
    *,
    application: ApplicationFeatures,
    evidence_report: GeminiEvidenceReport,
    transactions: list[BankTransaction],
    scorecard: TracePDScorecard,
    policy: dict[str, Any],
) -> FullDecisionArtifacts:
    """Run deterministic policy gates, PD scoring (when evidence is valid), and What-If solver."""
    policy_version = str(policy.get("policy_version", "1.0.0"))
    ev_cfg = policy["evidence_validation"]
    el_cfg = policy["eligibility_gates"]
    af_cfg = policy["affordability"]
    pd_cfg = policy["pd_thresholds"]
    wi_cfg = policy.get("what_if_levers", {})

    annual_rate = float(af_cfg["benchmark_annual_interest_rate"])
    max_foir = float(af_cfg["max_foir"])
    proposed_emi = round(
        compute_monthly_emi(
            application.requested_loan_amount_inr,
            annual_rate,
            application.requested_tenure_months,
        ),
        2,
    )

    reason_codes: list[str] = []

    # ------------------------------------------------------------------
    # Gate 1: Evidence Quality & Consistency -> MANUAL_REVIEW (No Guessing)
    # ------------------------------------------------------------------
    if (
        not evidence_report.payslip_readable
        or evidence_report.extraction_confidence < float(ev_cfg["min_payslip_confidence"])
        or evidence_report.extracted_monthly_net_salary_inr is None
    ):
        reason_codes.append("RC_DOC_UNREADABLE")

    if evidence_report.bank_history_months_observed < float(ev_cfg["min_bank_statement_months"]):
        reason_codes.append("RC_THIN_BANK_HISTORY")

    if (
        evidence_report.extracted_monthly_net_salary_inr is not None
        and evidence_report.payslip_readable
    ):
        bank_sal = evidence_report.verified_bank_salary_monthly_inr
        pay_sal = evidence_report.extracted_monthly_net_salary_inr
        if bank_sal is None:
            reason_codes.append("RC_INCOME_MISMATCH")
        else:
            mismatch_pct = abs(pay_sal - bank_sal) / max(pay_sal, bank_sal, 1.0)
            if mismatch_pct > float(ev_cfg["max_salary_mismatch_pct"]):
                reason_codes.append("RC_INCOME_MISMATCH")

    if reason_codes:
        return FullDecisionArtifacts(
            decision=DecisionResult(
                policy_version=policy_version,
                outcome=DecisionOutcome.MANUAL_REVIEW,
                verified_monthly_income_inr=None,
                total_monthly_obligations_inr=None,
                proposed_emi_inr=proposed_emi,
                post_loan_foir=None,
                reason_codes=reason_codes,
                paths_forward=[],
            ),
            statistical_pd=None,
            policy_config=policy,
        )

    # ------------------------------------------------------------------
    # Gate 2: Conservative Verified Income, Obligations & FOIR
    # ------------------------------------------------------------------
    assert evidence_report.extracted_monthly_net_salary_inr is not None
    assert evidence_report.verified_bank_salary_monthly_inr is not None

    verified_income = float(
        min(
            evidence_report.extracted_monthly_net_salary_inr,
            evidence_report.verified_bank_salary_monthly_inr,
        )
    )

    high_conf_obs = [
        o for o in evidence_report.detected_recurring_obligations if o.confidence >= 0.70
    ]
    detected_bank_emi_total = float(sum(o.estimated_monthly_amount_inr for o in high_conf_obs))
    undisclosed_emi = max(0.0, detected_bank_emi_total - application.declared_existing_emi_inr)
    total_existing_obligations = max(
        application.declared_existing_emi_inr, detected_bank_emi_total
    )

    if undisclosed_emi > 500.0:
        reason_codes.append("RC_HIDDEN_OBLIGATIONS")

    post_loan_foir = round((total_existing_obligations + proposed_emi) / verified_income, 4)
    foir_exceeded = post_loan_foir > max_foir
    if foir_exceeded:
        reason_codes.append("RC_FOIR_EXCEEDED")

    # Basic hard eligibility gates
    ineligible = (
        application.age_years < int(el_cfg["min_age_years"])
        or application.age_years > int(el_cfg["max_age_years"])
        or application.employment_tenure_months < int(el_cfg["min_employment_tenure_months"])
        or verified_income < float(el_cfg["min_monthly_net_income_inr"])
    )

    # ------------------------------------------------------------------
    # Gate 3: Statistical PD Scoring & Combined Policy Routing
    # ------------------------------------------------------------------
    pd_features = build_pd_feature_row(
        application,
        verified_monthly_income_inr=verified_income,
        undisclosed_monthly_emi_inr=undisclosed_emi,
        proposed_emi_inr=proposed_emi,
        transactions=transactions,
    )
    pd_result = scorecard.score_applicant(pd_features)

    auto_pass_max_pd = float(pd_cfg["auto_pass_max_pd"])
    review_max_pd = float(pd_cfg["review_max_pd"])

    if pd_result.calibrated_pd > review_max_pd:
        reason_codes.append("RC_HIGH_STATISTICAL_PD")
    elif pd_result.calibrated_pd > auto_pass_max_pd and not foir_exceeded:
        reason_codes.append("RC_BORDERLINE_PD_REVIEW")

    paths_forward = []
    if ineligible or foir_exceeded or pd_result.calibrated_pd > review_max_pd:
        outcome = DecisionOutcome.DECLINE_WITH_PATH
        paths_forward = solve_what_if_paths(
            verified_monthly_income_inr=verified_income,
            total_existing_obligations_inr=total_existing_obligations,
            requested_loan_amount_inr=application.requested_loan_amount_inr,
            requested_tenure_months=application.requested_tenure_months,
            detected_obligations=high_conf_obs,
            declared_existing_emi_inr=application.declared_existing_emi_inr,
            max_foir=max_foir,
            annual_interest_rate=annual_rate,
            min_viable_loan_amount_inr=float(wi_cfg.get("min_viable_loan_amount_inr", 25000.0)),
            allowed_tenures=list(wi_cfg.get("allow_tenure_extension_months", [12, 24, 36, 48])),
        )
    elif pd_result.calibrated_pd > auto_pass_max_pd:
        outcome = DecisionOutcome.MANUAL_REVIEW
    else:
        outcome = DecisionOutcome.PASS_TO_POLICY_APPROVAL

    return FullDecisionArtifacts(
        decision=DecisionResult(
            policy_version=policy_version,
            outcome=outcome,
            verified_monthly_income_inr=round(verified_income, 2),
            total_monthly_obligations_inr=round(total_existing_obligations, 2),
            proposed_emi_inr=proposed_emi,
            post_loan_foir=post_loan_foir,
            reason_codes=reason_codes,
            paths_forward=paths_forward,
        ),
        statistical_pd=pd_result,
        policy_config=policy,
    )
