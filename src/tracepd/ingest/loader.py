"""Layer 1 Ingestion: loads payslip PDF/PNG + bank feed JSON and enforces PII scrubbing."""

from __future__ import annotations

import io
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfStreamError, PyPdfError

from tracepd.pii.scrubber import redact_payslip_image_bytes, scrub_json_obj, scrub_text
from tracepd.schemas import ApplicationFeatures, BankTransaction


@dataclass
class ScrubbedEvidenceBundle:
    application: ApplicationFeatures
    transactions: list[BankTransaction]
    statement_months: float
    masked_payslip_text: str
    redacted_payslip_png_bytes: bytes | None
    payslip_filename: str


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract embedded text from PDF bytes if present (image-only PDFs return empty string)."""
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    except (PyPdfError, PdfStreamError, ValueError, OSError):
        return ""


def load_borrower_bundle_from_dir(bundle_dir: Path) -> ScrubbedEvidenceBundle:
    """Load one of the canonical borrower folders and immediately scrub all PII."""
    app_raw = json.loads((bundle_dir / "application.json").read_text(encoding="utf-8"))
    feed_raw = json.loads((bundle_dir / "bank_feed.json").read_text(encoding="utf-8"))

    ocr_hint_path = bundle_dir / "payslip_ocr_text.txt"
    ocr_text = ocr_hint_path.read_text(encoding="utf-8") if ocr_hint_path.exists() else ""

    png_path = bundle_dir / "payslip.png"
    png_bytes = png_path.read_bytes() if png_path.exists() else None

    return build_scrubbed_bundle(
        application_payload=app_raw.get("features", app_raw),
        bank_feed_payload=feed_raw,
        payslip_bytes=png_bytes,
        payslip_filename="payslip.png",
        payslip_text_hint=ocr_text,
    )


def build_scrubbed_bundle(
    *,
    application_payload: dict[str, Any],
    bank_feed_payload: dict[str, Any],
    payslip_bytes: bytes | None = None,
    payslip_filename: str = "payslip.png",
    payslip_text_hint: str = "",
) -> ScrubbedEvidenceBundle:
    """Construct a PII-scrubbed evidence bundle from uploaded payloads."""
    app = ApplicationFeatures.model_validate(application_payload)
    scrubbed_feed = scrub_json_obj(bank_feed_payload)

    txns: list[BankTransaction] = []
    for raw_txn in scrubbed_feed.get("transactions", []):
        narration = raw_txn.get("masked_narration") or raw_txn.get("narration", "")
        txns.append(
            BankTransaction(
                txn_id=str(raw_txn["txn_id"]),
                date=str(raw_txn["date"]),
                masked_narration=scrub_text(str(narration)),
                amount_inr=float(raw_txn["amount_inr"]),
                direction=raw_txn["direction"],
                balance_after_inr=(
                    float(raw_txn["balance_after_inr"])
                    if raw_txn.get("balance_after_inr") is not None
                    else None
                ),
            )
        )

    # Infer observed months if not explicitly tagged
    explicit_months = bank_feed_payload.get("statement_months")
    if explicit_months is not None:
        statement_months = float(explicit_months)
    else:
        distinct_ym = {t.date[:7] for t in txns if len(t.date) >= 7}
        statement_months = float(len(distinct_ym))

    raw_text = payslip_text_hint
    redacted_png: bytes | None = None
    if payslip_bytes is not None:
        if payslip_filename.lower().endswith(".pdf"):
            extracted = extract_pdf_text(payslip_bytes)
            if extracted and not raw_text:
                raw_text = extracted
        else:
            redacted_png = redact_payslip_image_bytes(payslip_bytes)

    return ScrubbedEvidenceBundle(
        application=app,
        transactions=txns,
        statement_months=statement_months,
        masked_payslip_text=scrub_text(raw_text),
        redacted_payslip_png_bytes=redacted_png,
        payslip_filename=payslip_filename,
    )
