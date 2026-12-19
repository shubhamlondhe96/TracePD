"""Unit tests for Phase 3 Evidence Extractor & Phase 4 Deterministic Decision Engine."""

from __future__ import annotations

from pathlib import Path

from tracepd.decision.engine import evaluate_application, load_credit_policy
from tracepd.ingest.loader import load_borrower_bundle_from_dir
from tracepd.intelligence.extractor import extract_evidence_report
from tracepd.pd_model.scorecard import TracePDScorecard
from tracepd.schemas import DecisionOutcome


def _run_archetype(archetype: str):
    repo_root = Path(__file__).resolve().parents[2]
    policy = load_credit_policy(repo_root / "configs" / "credit_policy.yaml")
    scorecard = TracePDScorecard.load_or_train(repo_root)
    bundle = load_borrower_bundle_from_dir(
        repo_root / "data" / "synthetic" / "borrowers" / archetype
    )
    report = extract_evidence_report(bundle, prefer_live_gemini=False)
    return evaluate_application(
        application=bundle.application,
        evidence_report=report,
        transactions=bundle.transactions,
        scorecard=scorecard,
        policy=policy,
    ), report


def test_prime_borrower_passes_to_policy_approval() -> None:
    artifacts, report = _run_archetype("prime_borrower")
    assert report.payslip_readable is True
    assert report.extracted_monthly_net_salary_inr == 85000.0
    assert report.verified_bank_salary_monthly_inr == 85000.0

    dec = artifacts.decision
    assert dec.outcome == DecisionOutcome.PASS_TO_POLICY_APPROVAL
    assert dec.total_monthly_obligations_inr == 8000.0  # Declared EMI not double-counted
    assert dec.post_loan_foir is not None and dec.post_loan_foir < 0.25
    assert artifacts.statistical_pd is not None and artifacts.statistical_pd.calibrated_pd <= 0.06
    assert dec.reason_codes == []


def test_hidden_obligations_borrower_declined_with_exact_what_if_paths() -> None:
    artifacts, report = _run_archetype("hidden_obligations")
    # Three recurring EMI streams detected (5k declared + 9.5k NBFC + 6.5k BNPL = 21k)
    assert sum(o.estimated_monthly_amount_inr for o in report.detected_recurring_obligations) == 21000.0

    dec = artifacts.decision
    assert dec.outcome == DecisionOutcome.DECLINE_WITH_PATH
    assert "RC_HIDDEN_OBLIGATIONS" in dec.reason_codes
    assert "RC_FOIR_EXCEEDED" in dec.reason_codes
    assert dec.post_loan_foir is not None and dec.post_loan_foir > 0.50

    # Verify concrete counterfactual paths forward satisfy max_foir <= 0.50
    assert len(dec.paths_forward) >= 2
    for path in dec.paths_forward:
        assert path.resulting_foir is not None and path.resulting_foir <= 0.50

    has_lower_amount = any(
        p.recommended_loan_amount_inr is not None and p.recommended_loan_amount_inr < 450000.0
        for p in dec.paths_forward
    )
    has_clear_emi = any(p.obligation_to_clear_inr == 6500.0 for p in dec.paths_forward)
    assert has_lower_amount
    assert has_clear_emi


def test_insufficient_evidence_routes_to_manual_review_without_guessed_pd() -> None:
    artifacts, report = _run_archetype("insufficient_evidence")
    assert report.payslip_readable is False

    dec = artifacts.decision
    assert dec.outcome == DecisionOutcome.MANUAL_REVIEW
    assert "RC_DOC_UNREADABLE" in dec.reason_codes
    assert "RC_THIN_BANK_HISTORY" in dec.reason_codes
    # Crucial guardrail: never guess PD or FOIR when primary salary document is unreadable
    assert artifacts.statistical_pd is None
    assert dec.post_loan_foir is None
