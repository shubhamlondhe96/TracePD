"""Guardrail tests verifying strict architectural separation at the schema level."""

import pytest
from pydantic import ValidationError

from tracepd.schemas import CustomerView, GeminiEvidenceReport


def test_gemini_report_rejects_pd_field() -> None:
    """Gemini Intelligence Engine must never emit or set a PD score."""
    with pytest.raises(ValidationError):
        GeminiEvidenceReport(
            payslip_readable=True,
            extraction_confidence=0.95,
            pd_score=0.04,  # type: ignore[call-arg]
        )


def test_customer_view_rejects_pd_and_internal_rules() -> None:
    """CustomerView must strictly forbid leaking raw PD or internal policy cutoffs."""
    with pytest.raises(ValidationError):
        CustomerView(
            application_id="APP-001",
            status_headline="Needs Review",
            plain_language_summary="Please upload a clearer payslip.",
            customer_reasons=["Payslip text was blurry."],
            calibrated_pd=0.08,  # type: ignore[call-arg]
        )
