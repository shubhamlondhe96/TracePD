"""Guardrail tests verifying pre-AI PII scrubbing across text, JSON, and borrower bundles."""

from __future__ import annotations

from pathlib import Path

from tracepd.ingest.loader import load_borrower_bundle_from_dir
from tracepd.intelligence.extractor import extract_evidence_report
from tracepd.pii.scrubber import contains_unmasked_pii, scrub_text


def test_pii_scrubber_masks_indian_identifiers_and_preserves_amounts() -> None:
    raw = (
        "Applicant PAN ABCDE1234F, Aadhaar 4829 1938 7742, IFSC HDFC0001234, "
        "Account No: 004201558921, Phone +91-9876543210, Email aarav.k@example.com, "
        "UPI 9876543210@okaxis, Emp ID EMP-40821, Net Salary Payable (INR): 85,000"
    )
    scrubbed = scrub_text(raw)
    assert not contains_unmasked_pii(scrubbed)
    assert "ABCDE1234F" not in scrubbed
    assert "4829 1938 7742" not in scrubbed
    assert "004201558921" not in scrubbed
    assert "9876543210" not in scrubbed
    assert "aarav.k@example.com" not in scrubbed
    assert "EMP-40821" not in scrubbed
    # Monetary amount must remain intact for financial analysis
    assert "85,000" in scrubbed

    # Lowercase / mixed-case PAN & IFSC must also be scrubbed
    mixed = "lowercase pan abcde1234f and ifsc hdfc0001234"
    scrubbed_mixed = scrub_text(mixed)
    assert not contains_unmasked_pii(scrubbed_mixed)
    assert "abcde1234f" not in scrubbed_mixed
    assert "hdfc0001234" not in scrubbed_mixed


def test_all_canonical_bundles_and_evidence_reports_contain_zero_raw_pii() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    borrowers_root = repo_root / "data" / "synthetic" / "borrowers"

    for name in ("prime_borrower", "hidden_obligations", "insufficient_evidence"):
        bundle = load_borrower_bundle_from_dir(borrowers_root / name)
        assert not contains_unmasked_pii(bundle.masked_payslip_text)
        for txn in bundle.transactions:
            assert not contains_unmasked_pii(txn.masked_narration)

        report = extract_evidence_report(bundle, prefer_live_gemini=False)
        serialized = report.model_dump_json()
        assert not contains_unmasked_pii(serialized)
        assert "pd" not in report.model_dump()
