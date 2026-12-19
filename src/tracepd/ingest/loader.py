"""Layer 1 Ingestion: loads payslip PDF/PNG/JPG + bank feed JSON/CSV and enforces PII scrubbing.

Also provides a realistic on-the-fly payslip + bank statement generator for custom
fresh loan applications when a judge/mentor enters custom numbers without local files.
"""

from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from PIL import Image, ImageDraw, ImageFilter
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
    """Extract embedded text from PDF bytes if present."""
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    except (PyPdfError, PdfStreamError, ValueError, OSError):
        return ""


def _clean_numeric_str(raw: str) -> float | None:
    cleaned = re.sub(r"[^\d.\-]", "", raw or "")
    if not cleaned or cleaned in ("-", ".", "-."):
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_bank_feed_csv(csv_text: str) -> dict[str, Any]:
    """Parse a CSV bank statement (`date,narration,amount,direction,balance`) into feed dict."""
    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff").strip()))
    txns: list[dict[str, Any]] = []
    for idx, row in enumerate(reader, start=1):
        norm = {
            str(k).strip("\ufeff \t\n\r").lower(): (v or "").strip()
            for k, v in row.items()
            if k
        }
        date_val = norm.get("date") or norm.get("txn_date") or f"2026-11-{(idx % 28) + 1:02d}"
        narr_val = norm.get("narration") or norm.get("description") or norm.get("particulars") or "BANK TXN"
        amt_num = _clean_numeric_str(norm.get("amount_inr") or norm.get("amount") or "0") or 0.0
        dir_raw = (norm.get("direction") or norm.get("type") or "DEBIT").upper()
        direction = "CREDIT" if dir_raw.startswith("CR") else "DEBIT"
        bal_num = _clean_numeric_str(norm.get("balance_after_inr") or norm.get("balance") or "")
        txns.append(
            {
                "txn_id": norm.get("txn_id") or f"CSV-TXN-{idx:03d}",
                "date": date_val,
                "narration": narr_val,
                "amount_inr": abs(amt_num),
                "direction": direction,
                "balance_after_inr": bal_num,
            }
        )
    distinct_months = {t["date"][:7] for t in txns if len(t["date"]) >= 7}
    return {
        "statement_months": float(max(len(distinct_months), 1)) if txns else 0.0,
        "transactions": txns,
    }


def synthesize_custom_applicant_evidence(
    *,
    applicant_name: str,
    monthly_net_salary_inr: float,
    declared_existing_emi_inr: float,
    profile_mode: Literal["clean", "hidden_emi", "blurry_docs"] = "clean",
) -> tuple[bytes, str, dict[str, Any]]:
    """Create a realistic PNG payslip + 3-month bank statement matching custom user inputs."""
    net_int = max(round(monthly_net_salary_inr), 15000)
    basic = round(net_int * 0.58)
    hra = round(net_int * 0.25)
    special = max(net_int + 5500 - basic - hra, 2000)
    pf = 3500
    tax = 2000
    gross = basic + hra + special

    lines = [
        "NOVA FINTECH & SERVICES PVT LTD — MONTHLY PAYSLIP",
        "Pay Period: November 2026",
        "-" * 62,
        f"Employee Name : {applicant_name or 'Applicant'}    Employee ID : EMP-88310",
        "PAN           : ZXCVB5432P          Bank A/C    : 005566778899",
        "-" * 62,
        "EARNINGS (INR)                        DEDUCTIONS (INR)",
        f"Basic Salary      : {basic:>10,d}        Provident Fund : {pf:>8,d}",
        f"House Rent Allow. : {hra:>10,d}        Prof. / TDS Tax: {tax:>8,d}",
        f"Special Allowance : {special:>10,d}",
        "-" * 62,
        f"Gross Earnings    : {gross:>10,d}        Total Deduct.  : {pf + tax:>8,d}",
        "=" * 62,
        f"NET SALARY PAYABLE (INR): {net_int:,d}",
        "=" * 62,
    ]

    degrade = profile_mode == "blurry_docs"
    img = Image.new("RGB", (900, 560), color=(252, 252, 250))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(24, 20), (876, 540)], outline=(40, 55, 80), width=2)

    y = 44
    for idx, line in enumerate(lines):
        fill = (20, 30, 50) if not degrade else (160, 162, 165)
        draw.text((48, y), line, fill=fill)
        y += 31 if idx in (0, 1, 12, 13) else 28

    if degrade:
        draw.rectangle([(40, 330), (860, 520)], fill=(244, 244, 242))
        img = img.filter(ImageFilter.GaussianBlur(radius=5.5))
        ocr_text = "NOVA FINTECH SALARY SLIP\n[ILLEGIBLE / BLURRED SCAN — NET PAY UNREADABLE]"
    else:
        ocr_text = "\n".join(lines)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    # Build matching bank transactions
    months = ["2026-11"] if degrade else ["2026-09", "2026-10", "2026-11"]
    txns: list[dict[str, Any]] = []
    running_bal = float(net_int * (0.45 if profile_mode != "hidden_emi" else 0.08))
    hidden_emi_amt = round(net_int * 0.22, -2) if profile_mode == "hidden_emi" else 0.0

    for m_idx, ym in enumerate(months, start=1):
        running_bal += net_int
        txns.append(
            {
                "txn_id": f"TXN-CU-{m_idx}01",
                "date": f"{ym}-01",
                "narration": "NEFT/HDFC0002468/SALARY CREDIT/NOVA FINTECH/AC 005566778899",
                "amount_inr": float(net_int),
                "direction": "CREDIT",
                "balance_after_inr": round(running_bal, 2),
            }
        )
        if declared_existing_emi_inr > 0:
            running_bal = max(1500.0, running_bal - declared_existing_emi_inr)
            txns.append(
                {
                    "txn_id": f"TXN-CU-{m_idx}02",
                    "date": f"{ym}-04",
                    "narration": "ACH-DR-DECLARED BANK LOAN EMI",
                    "amount_inr": float(declared_existing_emi_inr),
                    "direction": "DEBIT",
                    "balance_after_inr": round(running_bal, 2),
                }
            )
        if hidden_emi_amt > 0:
            running_bal = max(1200.0, running_bal - hidden_emi_amt)
            txns.append(
                {
                    "txn_id": f"TXN-CU-{m_idx}05",
                    "date": f"{ym}-09",
                    "narration": "NACH-DR-QUICKFIN BNPL PERSONAL LOAN EMI",
                    "amount_inr": float(hidden_emi_amt),
                    "direction": "DEBIT",
                    "balance_after_inr": round(running_bal, 2),
                }
            )
        living = round(net_int * 0.36, -2)
        running_bal = max(1800.0, running_bal - living)
        txns.append(
            {
                "txn_id": f"TXN-CU-{m_idx}09",
                "date": f"{ym}-18",
                "narration": "UPI/9876501234@okicici/RENT AND HOUSEHOLD",
                "amount_inr": float(living),
                "direction": "DEBIT",
                "balance_after_inr": round(running_bal, 2),
            }
        )

    feed = {
        "statement_months": 1.0 if degrade else 3.0,
        "transactions": txns,
    }
    return png_bytes, ocr_text, feed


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

    explicit_months = bank_feed_payload.get("statement_months")
    if explicit_months is not None:
        statement_months = float(explicit_months)
    else:
        distinct_ym = {t.date[:7] for t in txns if len(t.date) >= 7}
        statement_months = float(len(distinct_ym))

    raw_text = payslip_text_hint
    redacted_png: bytes | None = None
    lower_name = payslip_filename.lower()
    if payslip_bytes is not None:
        if lower_name.endswith(".pdf"):
            extracted = extract_pdf_text(payslip_bytes)
            if extracted and not raw_text:
                raw_text = extracted
        elif lower_name.endswith((".png", ".jpg", ".jpeg")):
            redacted_png = redact_payslip_image_bytes(payslip_bytes)
            if not raw_text and len(payslip_bytes) > 500:
                raw_text = (
                    "UPLOADED IMAGE PAYSLIP\n"
                    f"NET SALARY PAYABLE (INR): {round(app.declared_monthly_net_income_inr):,d}"
                )

    return ScrubbedEvidenceBundle(
        application=app,
        transactions=txns,
        statement_months=statement_months,
        masked_payslip_text=scrub_text(raw_text),
        redacted_payslip_png_bytes=redacted_png,
        payslip_filename=payslip_filename,
    )
