"""Layer 2a: Gemini Intelligence Engine for multimodal cash-flow evidence extraction.

Guardrails enforced:
1. Receives ONLY `ScrubbedEvidenceBundle` (all PII already redacted).
2. Outputs `GeminiEvidenceReport` (`extra="forbid"`) — NEVER computes or emits PD.
3. Supports live Gemini API (`gemini-2.5-flash`) when `GEMINI_API_KEY` is configured,
   with deterministic offline extraction so tests and local runs work without keys.
"""

from __future__ import annotations

import json
import os
import re
from collections import defaultdict

from tracepd.ingest.loader import ScrubbedEvidenceBundle
from tracepd.pii.scrubber import scrub_text
from tracepd.schemas import (
    BankTransaction,
    DetectedObligation,
    EvidenceCitation,
    GeminiEvidenceReport,
)

_NET_SALARY_RE = re.compile(
    r"NET\s+SALARY(?:\s+PAYABLE)?(?:\s*\(INR\))?\s*[:\-]?\s*([0-9][0-9,]*)",
    re.IGNORECASE,
)
_OBLIGATION_KEYWORDS = ("EMI", "LOAN", "NACH", "ACH-DR", "AUTOPAY", "BNPL", "NBFC", "INSTALLMENT")


def _has_live_api_key(explicit_key: str | None = None) -> bool:
    key = (explicit_key or os.getenv("GEMINI_API_KEY", "")).strip()
    return bool(key) and key != "your_gemini_api_key_here"


def _normalize_obligation_label(narration: str) -> str:
    cleaned = re.sub(r"\[MASKED_[A-Z_]+\]", "", narration)
    cleaned = re.sub(r"[-/0-9]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or "Recurring Repayment Debit"


def _analyze_deterministically(bundle: ScrubbedEvidenceBundle) -> GeminiEvidenceReport:
    """Deterministic evidence & citation extractor (offline & fallback baseline)."""
    observations: list[str] = []
    warnings: list[str] = []
    citations: list[EvidenceCitation] = []

    # 1. Payslip readability & net salary extraction
    text = bundle.masked_payslip_text
    illegible_markers = ("ILLEGIBLE", "UNREADABLE", "BLURRED")
    match = _NET_SALARY_RE.search(text)

    if not text or any(m in text.upper() for m in illegible_markers) or match is None:
        payslip_readable = False
        extraction_confidence = 0.28
        extracted_net_salary: float | None = None
        warnings.append("Payslip scan is blurry, truncated, or missing readable Net Salary line.")
    else:
        payslip_readable = True
        extraction_confidence = 0.94
        extracted_net_salary = float(match.group(1).replace(",", ""))
        citations.append(
            EvidenceCitation(
                source="payslip",
                reference_id="PAYSLIP-NET-PAY",
                snippet=scrub_text(match.group(0)),
            )
        )
        observations.append(
            f"Payslip verified with monthly net salary of INR {extracted_net_salary:,.0f}."
        )

    # 2. Bank salary credit verification
    salary_txns = [
        t
        for t in bundle.transactions
        if t.direction == "CREDIT" and "SALARY" in t.masked_narration.upper()
    ]
    verified_bank_salary: float | None = None
    if salary_txns:
        verified_bank_salary = round(
            sum(t.amount_inr for t in salary_txns) / len(salary_txns), 2
        )
        for st in salary_txns:
            citations.append(
                EvidenceCitation(
                    source="bank_feed",
                    reference_id=st.txn_id,
                    snippet=f"{st.date} | INR {st.amount_inr:,.0f} | {st.masked_narration}",
                )
            )
        observations.append(
            f"Found {len(salary_txns)} salary credit(s) averaging INR {verified_bank_salary:,.0f}/month."
        )
    else:
        warnings.append("No salary credit narration identified in bank feed.")

    if bundle.statement_months < 3.0:
        warnings.append(
            f"Thin bank statement history ({bundle.statement_months:.1f} months observed; 3.0 months required)."
        )

    # 3. Recurring EMI / Loan / BNPL obligation detection
    grouped_debits: dict[tuple[str, float], list[BankTransaction]] = defaultdict(list)
    for t in bundle.transactions:
        upper_narr = t.masked_narration.upper()
        if t.direction == "DEBIT" and any(kw in upper_narr for kw in _OBLIGATION_KEYWORDS):
            key = (_normalize_obligation_label(upper_narr), round(t.amount_inr, 0))
            grouped_debits[key].append(t)

    detected_obligations: list[DetectedObligation] = []
    for (label, amt), grp in grouped_debits.items():
        if len(grp) >= 2 or (bundle.statement_months <= 1.5 and len(grp) >= 1):
            ob_citations = [
                EvidenceCitation(
                    source="bank_feed",
                    reference_id=tx.txn_id,
                    snippet=f"{tx.date} | INR {tx.amount_inr:,.0f} | {tx.masked_narration}",
                )
                for tx in grp
            ]
            detected_obligations.append(
                DetectedObligation(
                    label=label,
                    estimated_monthly_amount_inr=float(amt),
                    occurrences_count=len(grp),
                    confidence=0.92 if len(grp) >= 2 else 0.75,
                    citations=ob_citations,
                )
            )

    total_detected_emi = sum(o.estimated_monthly_amount_inr for o in detected_obligations)
    if total_detected_emi > bundle.application.declared_existing_emi_inr + 500.0:
        excess = total_detected_emi - bundle.application.declared_existing_emi_inr
        warnings.append(
            f"Recurring EMI-like debits (INR {total_detected_emi:,.0f}/mo) exceed declared EMIs "
            f"(INR {bundle.application.declared_existing_emi_inr:,.0f}/mo) by INR {excess:,.0f}/mo."
        )

    return GeminiEvidenceReport(
        payslip_readable=payslip_readable,
        extraction_confidence=extraction_confidence,
        extracted_monthly_net_salary_inr=extracted_net_salary,
        verified_bank_salary_monthly_inr=verified_bank_salary,
        bank_history_months_observed=bundle.statement_months,
        detected_recurring_obligations=detected_obligations,
        observations=observations,
        warnings=warnings,
        citations=citations,
    )


def extract_evidence_report(
    bundle: ScrubbedEvidenceBundle,
    *,
    prefer_live_gemini: bool = True,
    api_key: str | None = None,
) -> GeminiEvidenceReport:
    """Extract structured evidence using Gemini (`gemini-2.5-flash`) or offline analyzer."""
    if not prefer_live_gemini or not _has_live_api_key(api_key):
        return _analyze_deterministically(bundle)

    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types

    resolved_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    configured_model = os.getenv("GEMINI_EXTRACTION_MODEL", "gemini-helium")
    candidate_models = list(dict.fromkeys([configured_model, "gemini-helium", "gemini-2.5-flash"]))

    txns_payload = [t.model_dump() for t in bundle.transactions]
    prompt = (
        "You are TracePD's financial document evidence extractor.\n"
        "STRICT GUARDRAILS:\n"
        "1. Extract factual income, bank salary credits, and ALL recurring EMI/loan/BNPL/NACH "
        "monthly debit obligations with exact `txn_id` citations.\n"
        "2. If the payslip image/text is blurry, occluded, or net salary cannot be read with "
        "certainty, set `payslip_readable=false`, `extraction_confidence <= 0.40`, and "
        "`extracted_monthly_net_salary_inr=null`. Never guess numbers.\n"
        "3. NEVER compute Probability of Default (PD), risk scores, or lending decisions.\n\n"
        f"Declared existing monthly EMI (INR): {bundle.application.declared_existing_emi_inr}\n"
        f"Observed statement months: {bundle.statement_months}\n"
        f"PII-scrubbed OCR hint (if any):\n{bundle.masked_payslip_text}\n\n"
        f"PII-scrubbed Bank Feed Transactions JSON:\n{json.dumps(txns_payload, indent=2)}"
    )

    contents: list[object] = [prompt]
    if bundle.redacted_payslip_png_bytes is not None:
        contents.append(
            types.Part.from_bytes(
                data=bundle.redacted_payslip_png_bytes,
                mime_type="image/png",
            )
        )

    client = genai.Client(api_key=resolved_key)
    for model_id in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=contents,  # type: ignore[arg-type]
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=GeminiEvidenceReport,
                    temperature=0.0,
                ),
            )
            parsed = GeminiEvidenceReport.model_validate_json(response.text or "{}")
            cleaned_dict = json.loads(scrub_text(parsed.model_dump_json()))
            return GeminiEvidenceReport.model_validate(cleaned_dict)
        except (genai_errors.APIError, ValueError, OSError):
            continue

    return _analyze_deterministically(bundle)
