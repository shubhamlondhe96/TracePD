"""Layer 4: Strict Two-View Projector (`CreditOfficerView` vs `CustomerView`).

Enforces Guardrail 3:
- Credit Officer sees full PII-masked evidence, citations, calibrated PD, WOE drivers,
  FOIR math, and internal policy reason codes.
- Customer sees plain-language status, customer-safe reason descriptions, and actionable
  ways forward ONLY — zero PD scores, zero WOE values, zero internal cutoffs/ratios,
  and zero approval guarantees.
"""

from __future__ import annotations

from tracepd.decision.engine import FullDecisionArtifacts
from tracepd.pii.scrubber import scrub_text
from tracepd.schemas import (
    CreditOfficerView,
    CustomerView,
    DecisionOutcome,
    GeminiEvidenceReport,
    WhatIfPath,
)


def project_two_views(
    *,
    application_id: str,
    evidence_report: GeminiEvidenceReport,
    artifacts: FullDecisionArtifacts,
) -> tuple[CreditOfficerView, CustomerView]:
    """Project decision & evidence outputs into strictly isolated Officer and Customer views."""
    decision = artifacts.decision
    reason_catalog: dict[str, dict[str, str]] = artifacts.policy_config.get("reason_codes", {})

    officer_descriptions: list[str] = []
    customer_reasons: list[str] = []
    for code in decision.reason_codes:
        entry = reason_catalog.get(code, {})
        officer_descriptions.append(
            scrub_text(entry.get("officer_label", f"Policy rule triggered: {code}"))
        )
        cust_msg = scrub_text(
            entry.get(
                "customer_message",
                "Additional review is needed on your submitted financial documents.",
            )
        )
        if cust_msg not in customer_reasons:
            customer_reasons.append(cust_msg)

    officer_view = CreditOfficerView(
        application_id=application_id,
        pii_masked=True,
        outcome=decision.outcome,
        statistical_pd=artifacts.statistical_pd,
        evidence_report=evidence_report,
        decision_details=decision,
        officer_reason_descriptions=officer_descriptions,
    )

    # Strip internal `resulting_foir` ratio from customer-facing What-If items
    customer_safe_paths = [
        WhatIfPath(
            action_summary=scrub_text(p.action_summary),
            recommended_loan_amount_inr=p.recommended_loan_amount_inr,
            recommended_tenure_months=p.recommended_tenure_months,
            obligation_to_clear_inr=p.obligation_to_clear_inr,
            resulting_foir=None,
        )
        for p in decision.paths_forward
    ]

    doc_issue_codes = {"RC_DOC_UNREADABLE", "RC_THIN_BANK_HISTORY", "RC_INCOME_MISMATCH"}
    has_doc_issue = any(c in doc_issue_codes for c in decision.reason_codes)

    if decision.outcome == DecisionOutcome.PASS_TO_POLICY_APPROVAL:
        headline = "Ready for Final Credit Verification"
        summary = (
            "Your payslip and bank statement cash flows are consistent with your application. "
            "Your request has moved forward to final verification — please keep standard KYC "
            "and employment confirmation handy."
        )
    elif decision.outcome == DecisionOutcome.MANUAL_REVIEW and not has_doc_issue:
        headline = "Application Under Final Specialist Review"
        summary = (
            "Your documents and monthly affordability were verified cleanly. A credit specialist "
            "is completing a routine final review of your application."
        )
    elif decision.outcome == DecisionOutcome.MANUAL_REVIEW:
        headline = "Action Needed: Clearer Documents or Specialist Review"
        summary = (
            "We did not make an automatic rejection or guessed decision. A credit specialist "
            "needs clearer or complete document evidence before assessing your application."
        )
    else:
        headline = "Not Eligible on Current Terms — Here Are Ways Forward"
        summary = (
            "We cannot offer the exact loan terms requested right now based on your monthly "
            "cash-flow commitments, but you have clear options below to strengthen eligibility."
        )

    customer_view = CustomerView(
        application_id=application_id,
        status_headline=headline,
        plain_language_summary=summary,
        customer_reasons=customer_reasons,
        ways_forward=customer_safe_paths,
    )

    return officer_view, customer_view
