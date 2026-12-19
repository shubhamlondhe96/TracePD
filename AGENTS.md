---
description: TracePD workspace rules — credit risk modeling standards, non-negotiable AI guardrails, 4-layer architecture boundaries, and model-tier routing policy.
---

# AGENTS.md — TracePD Engineering & Credit Risk Rules

**TracePD** (*Transparent Risk Assessment & Cash-flow Evidence for PD*) is an evidence-first credit risk co-pilot combining multimodal document understanding (Gemini), a calibrated statistical Probability of Default (PD) scorecard (`scikit-learn`), and a deterministic policy & counterfactual engine.

---

## 1. Engineering Philosophy: Solve the Problem First

1. **Substance over flash**: Prioritize accurate feature extraction, sound statistical PD calibration, deterministic policy logic, and zero guardrail leakage over complex UI polish or unnecessary abstractions.
2. **Adaptive planning**: Treat `PLAN.md` as a living operational checklist. If empirical results (e.g., calibration drift, extraction edge cases, policy false positives) warrant changing the plan, update `PLAN.md` directly and keep moving.
3. **Small, testable vertical slices**: Every module must work deterministically offline with fixtures/synthetic data so tests run without live API keys, while supporting live Gemini API execution when `GEMINI_API_KEY` is configured.

---

## 2. Specific Task-to-Model Routing Policy

Every task in this repository uses a dedicated model matched to its difficulty:

| Task Type | Exact Model to Use | How to Execute in Antigravity |
| :--- | :--- | :--- |
| **1. Core Phases 1–4** (Synthetic cohort & fixtures, Statistical PD Engine `WOE/IV` + Logistic Regression + Calibration + `AUC`/`Gini`/`KS`/`Brier`, PII scrubber & Gemini extraction schemas, Deterministic Decision Engine FOIR + closed-form What-If solver, Guardrail/Math tests) | **Gemini 4 Carbon** *(Best reasoning & coding model)* | Execute directly in primary **Gemini 4 Carbon** session (or `invoke_subagent` with `Model: "inherit"` / `"pro"`). |
| **2. Phase 5: API, UI & Chat Plumbing** (Multi-file FastAPI endpoints `src/tracepd/api/`, Multi-Persona Fintech Web Application `src/tracepd/ui/web/`, Customer Chat plumbing `src/tracepd/chat/`) | **Gemini 4 Neon** *(Strong multi-file app & UI tier)* | Switch model selector to **Gemini 4 Neon** in Phase 5 (or `invoke_subagent` with `Model: "pro"`). |
| **3. Plans & Documentation** (Living `PLAN.md`, `README.md`, `SKILLS.md`, docs updates) | **Gemini 4 Hydrogen** *(Fast execution tier)* | Delegate via `invoke_subagent` with `Model: "flash"`. |
| **4. Git Operations & Trivial Cleanups** (`git status`, staging, conventional `git commit` checkpoints, comment/formatting tweaks) | **Flash-Lite** *(Lightest, fastest utility tier)* | Delegate via `invoke_subagent` with `Model: "flash_lite"`. |

*(Inside the TracePD Python application runtime itself when calling the Gemini API via `google-genai`: use `GEMINI_EXTRACTION_MODEL=gemini-2.5-flash` for multimodal payslip + bank feed extraction, and `GEMINI_CHAT_MODEL=gemini-2.5-flash-lite` for bounded customer Q&A.)*

---

## 3. Non-Negotiable Credit Risk & AI Guardrails

Every change in this repository MUST preserve four invariants:

1. **Gemini Never Sets PD or Approves Loans**
   - `src/tracepd/intelligence/` extracts observations, recurring obligation candidates, citations, and confidence scores (`GeminiEvidenceReport`).
   - Only `src/tracepd/pd_model/` computes `calibrated_pd` (`StatisticalPDResult`).
   - Only `src/tracepd/decision/` applies `configs/credit_policy.yaml` to determine `DecisionOutcome` and `WhatIfPath` options.
2. **PII Masked Before AI & Officer Display**
   - Raw PAN, Aadhaar, bank account numbers, IFSC, phone numbers, email addresses, and employee IDs MUST pass through `src/tracepd/pii/` before any prompt reaches Gemini or renders in `CreditOfficerView`.
3. **Strict Two-View Separation (`CreditOfficerView` vs `CustomerView`)**
   - **Officer View**: Full masked evidence, transaction/payslip citations, calibrated PD, WOE risk drivers, FOIR breakdown, and internal policy reason codes.
   - **Customer View & Chat**: Plain-language summary, customer-safe reason descriptions, and actionable what-if options ONLY. **Never** pass `calibrated_pd`, `uncalibrated_score`, WOE values, internal policy cutoffs, or approval guarantees into `CustomerView` or the customer chat system prompt.
4. **No Guessed Decisions on Doubtful Evidence**
   - If payslip extraction confidence is `< min_payslip_confidence`, payslip is unreadable, bank history is `< min_bank_statement_months`, or payslip vs. bank salary credits diverge beyond `max_salary_mismatch_pct`, the Decision Engine MUST route to `MANUAL_REVIEW` and ask for clearer documents.

---

## 4. 4-Layer Architecture & Repository Structure

```text
TrancePD/
├── AGENTS.md                        # Always-on engineering, guardrail & model-routing rules
├── SKILLS.md                        # Index of workspace skills in .agents/skills/
├── PLAN.md                          # Living implementation roadmap (updated via flash model)
├── configs/
│   └── credit_policy.yaml           # Auditable eligibility, FOIR, PD cutoffs & reason codes
├── data/synthetic/
│   ├── training/                    # Synthetic historical loan book for PD training/calibration
│   └── borrowers/                   # 3 canonical demo cases (Prime, Hidden Obligations, Insufficient Evidence)
├── models/                          # Serialized scorecard artifacts & validation metric cards
├── src/tracepd/
│   ├── schemas.py                   # Pydantic contracts enforcing layer boundaries
│   ├── pii/                         # Regex + structural PII scrubber (runs before LLM)
│   ├── ingest/                      # Payslip PDF/PNG loader & bank feed JSON parser
│   ├── intelligence/                # Gemini multimodal evidence extractor & citation builder
│   ├── pd_model/                    # WOE/IV binner, Logistic Regression scorecard, calibration & metrics
│   ├── decision/                    # Deterministic eligibility, FOIR, policy gates & what-if solver
│   ├── views/                       # Projections into CreditOfficerView and CustomerView
│   ├── chat/                        # Grounded Customer Q&A assistant (strictly CustomerView-scoped)
│   ├── api/                         # FastAPI service endpoints (Cloud Run ready)
│   └── ui/                          # Multi-Persona Fintech Web Application (src/tracepd/ui/web/)
└── tests/
    ├── guardrails/                  # PII leakage, CustomerView isolation & no-LLM-PD tests
    └── unit/                        # PD calibration, FOIR math & decision routing tests
```

---

## 5. Credit Risk Modeling & Canonical Test Scenarios

### Statistical PD Standards
- Use **Weight of Evidence (WOE)** binning with **Information Value (IV)** screening (`0.02 <= IV <= 0.50` target range; flag suspiciously leaky features `IV > 0.50`) and monotonic bad-rate trends across bins.
- Fit an interpretable `LogisticRegression` scorecard and calibrate probabilities via `CalibratedClassifierCV` (sigmoid/isotonic on held-out calibration split).
- Log and persist standard credit risk validation metrics: **ROC-AUC**, **Gini**, **KS Statistic**, **Brier Score**, and **Calibration by Risk Band**.

### Canonical End-to-End Borrower Archetypes
All pipeline changes must keep these three synthetic borrowers working end-to-end:
1. **Prime Borrower**: Clean payslip matches bank salary credits, low FOIR, low calibrated PD -> `PASS_TO_POLICY_APPROVAL` with plain-language next steps.
2. **Hidden Obligations**: Recurring undisclosed EMI/BNPL debits flagged in bank feed with transaction citations -> elevated post-loan FOIR / risk -> `DECLINE_WITH_PATH` with concrete options (reduce loan amount / extend tenure / clear one EMI).
3. **Insufficient Evidence**: Blurry/unreadable payslip and thin (< 3 months) bank feed -> `MANUAL_REVIEW` with zero guessed decision and clear document re-upload guidance.
