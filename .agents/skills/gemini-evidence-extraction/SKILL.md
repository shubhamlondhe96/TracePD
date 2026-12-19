---
name: gemini-evidence-extraction
description: >-
  Use this skill when building or updating PII redaction, payslip PDF/PNG and bank
  feed ingestion, or Gemini multimodal structured extraction and citation mapping in
  src/tracepd/pii/, src/tracepd/ingest/, and src/tracepd/intelligence/.
---

# Gemini Evidence Extraction & PII Masking Skill

Extract verifiable financial observations from payslips and bank feeds without ever leaking PII to the LLM or allowing the LLM to compute PD.

## Workflow Steps

1. **Pre-AI PII Scrubbing (`src/tracepd/pii/`)**
   - Before constructing any Gemini prompt or image/text payload, scrub:
     - Indian PAN (`[A-Z]{5}[0-9]{4}[A-Z]`) -> `[MASKED_PAN]`
     - Aadhaar / 12-digit IDs -> `[MASKED_AADHAAR]`
     - Bank Account Numbers / IFSC / UPI handles -> `[MASKED_ACCT]` / `[MASKED_UPI]`
     - Phone numbers & emails -> `[MASKED_PHONE]` / `[MASKED_EMAIL]`
   - For image/PDF payslips containing visible ID boxes, redact text layers or bounding regions before upload when applicable, and strip raw IDs from extracted snippets.

2. **Structured Gemini Extraction (`src/tracepd/intelligence/`)**
   - Use the `google-genai` SDK (`client.models.generate_content`) with `GEMINI_EXTRACTION_MODEL` (`gemini-2.5-flash` by default) and `response_schema=GeminiEvidenceReport`.
   - Prompt instructions must explicitly instruct Gemini:
     - Extract `extracted_monthly_net_salary_inr`, `verified_bank_salary_monthly_inr`, `bank_history_months_observed`, and `detected_recurring_obligations` (recurring debits matching EMI, loan, NBFC, BNPL, or fixed-date repayment patterns).
     - Attach exact `txn_id` or payslip line references in `EvidenceCitation`.
     - Lower `extraction_confidence` and set `payslip_readable=False` if text is blurry, truncated, or missing net pay — **never guess missing numbers**.
     - Never output PD, risk scores, or lending recommendations.

3. **Deterministic Offline Fallback**
   - Support a deterministic fixture/rule fallback mode when `GEMINI_API_KEY` is absent in CI/unit tests so the three synthetic borrowers (`Prime`, `Hidden Obligations`, `Insufficient Evidence`) remain 100% testable offline.

4. **Verification**
   - Run `pytest tests/guardrails/` to ensure zero unmasked PII leaves `src/tracepd/pii/` and `GeminiEvidenceReport` validates cleanly.
