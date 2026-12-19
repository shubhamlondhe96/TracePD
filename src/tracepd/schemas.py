"""Core typed data contracts enforcing TracePD's 4-layer architecture and guardrails."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BorrowerArchetype(StrEnum):
    PRIME = "prime_borrower"
    HIDDEN_OBLIGATIONS = "hidden_obligations"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class DecisionOutcome(StrEnum):
    PASS_TO_POLICY_APPROVAL = "PASS_TO_POLICY_APPROVAL"
    DECLINE_WITH_PATH = "DECLINE_WITH_PATH"
    MANUAL_REVIEW = "MANUAL_REVIEW"


# ---------------------------------------------------------------------------
# Layer 1: Evidence Inputs (PII-masked before reaching AI or views)
# ---------------------------------------------------------------------------
class ApplicationFeatures(BaseModel):
    application_id: str
    age_years: int = Field(..., ge=18, le=100)
    employment_tenure_months: int = Field(..., ge=0)
    declared_monthly_net_income_inr: float = Field(..., ge=0)
    declared_existing_emi_inr: float = Field(default=0.0, ge=0)
    requested_loan_amount_inr: float = Field(..., gt=0)
    requested_tenure_months: int = Field(..., gt=0)
    prior_delinquencies_12m: int = Field(default=0, ge=0)


class BankTransaction(BaseModel):
    txn_id: str
    date: str
    masked_narration: str
    amount_inr: float
    direction: Literal["CREDIT", "DEBIT"]
    balance_after_inr: float | None = None


# ---------------------------------------------------------------------------
# Layer 2a: Gemini Intelligence Engine Output (NEVER contains PD or decision)
# ---------------------------------------------------------------------------
class EvidenceCitation(BaseModel):
    source: Literal["payslip", "bank_feed"]
    reference_id: str = Field(..., description="Transaction ID or payslip field/line ref")
    snippet: str = Field(..., description="PII-masked supporting text")


class DetectedObligation(BaseModel):
    label: str
    estimated_monthly_amount_inr: float = Field(..., ge=0)
    occurrences_count: int = Field(..., ge=1)
    confidence: float = Field(..., ge=0.0, le=1.0)
    citations: list[EvidenceCitation] = Field(default_factory=list)


class GeminiEvidenceReport(BaseModel):
    """Structured output from Gemini. Strictly forbids PD or lending decisions."""

    model_config = ConfigDict(extra="forbid")

    payslip_readable: bool
    extraction_confidence: float = Field(..., ge=0.0, le=1.0)
    extracted_monthly_net_salary_inr: float | None = None
    verified_bank_salary_monthly_inr: float | None = None
    bank_history_months_observed: float = Field(default=0.0, ge=0.0)
    detected_recurring_obligations: list[DetectedObligation] = Field(default_factory=list)
    observations: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    citations: list[EvidenceCitation] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Layer 2b: Statistical PD Engine Output (WOE/IV + Calibrated Logistic Reg)
# ---------------------------------------------------------------------------
class FeatureContribution(BaseModel):
    feature_name: str
    raw_value: float
    woe_value: float
    log_odds_impact: float


class StatisticalPDResult(BaseModel):
    model_version: str
    calibrated_pd: float = Field(..., ge=0.0, le=1.0)
    uncalibrated_score: float
    risk_band: Literal["LOW", "MEDIUM", "HIGH"]
    top_risk_drivers: list[FeatureContribution] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Layer 3: Deterministic Decision Engine Output
# ---------------------------------------------------------------------------
class WhatIfPath(BaseModel):
    action_summary: str
    recommended_loan_amount_inr: float | None = None
    recommended_tenure_months: int | None = None
    obligation_to_clear_inr: float | None = None
    resulting_foir: float | None = None


class DecisionResult(BaseModel):
    policy_version: str
    outcome: DecisionOutcome
    verified_monthly_income_inr: float | None = None
    total_monthly_obligations_inr: float | None = None
    proposed_emi_inr: float
    post_loan_foir: float | None = None
    reason_codes: list[str] = Field(default_factory=list)
    paths_forward: list[WhatIfPath] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Layer 4: Strict Two-View Payloads
# ---------------------------------------------------------------------------
class CreditOfficerView(BaseModel):
    """Full masked evidence, calibrated PD, and deterministic policy breakdown."""

    application_id: str
    pii_masked: Literal[True] = True
    outcome: DecisionOutcome
    statistical_pd: StatisticalPDResult | None = None
    evidence_report: GeminiEvidenceReport
    decision_details: DecisionResult
    officer_reason_descriptions: list[str]


class CustomerView(BaseModel):
    """Customer-safe payload: NO PD score, NO internal cutoffs, NO guarantees."""

    model_config = ConfigDict(extra="forbid")

    application_id: str
    status_headline: str
    plain_language_summary: str
    customer_reasons: list[str]
    ways_forward: list[WhatIfPath] = Field(default_factory=list)
    disclaimer: str = (
        "Illustrative assessment based on submitted documents. "
        "Options shown are guidance to strengthen eligibility, not a guarantee of approval."
    )
