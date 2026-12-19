# TracePD

**Transparent Risk Assessment & Cash-flow Evidence for PD**

TracePD is an evidence-first AI credit risk co-pilot that combines multimodal document understanding (**Gemini**), a calibrated statistical Probability of Default (**PD**) scorecard (`scikit-learn`), and a deterministic policy & counterfactual engine.

---

## Problem It Solves

Retail credit underwriting faces two persistent gaps:
1. **Unverified & Hidden Cash-Flow Risk**: Self-declared income and obligations miss recurring EMI/BNPL debits visible in bank feeds, while manual payslip-to-bank reconciliation is slow and error-prone.
2. **Opaque, Unsafe AI Decisions**: Letting an LLM directly assign credit risk scores or explain decisions to applicants leaks sensitive risk internals, hallucinates numbers, and undermines auditability.

TracePD separates **evidence extraction**, **statistical risk scoring**, **deterministic policy decisions**, and **audience-scoped views** so every decision is auditable, calibrated, and explainable.

---

## 4-Layer Architecture

```text
1. Evidence Inputs & Pre-AI PII Masking   (src/tracepd/ingest/, src/tracepd/pii/)
   Payslip PDF/PNG + Bank feed JSON + Application features
   → PAN, Aadhaar, account numbers, IFSC, phone, email, employee IDs scrubbed before AI

2. Parallel Engines
   ├── Gemini Intelligence Engine         (src/tracepd/intelligence/)
   │   Extracts salary, bank credits, recurring EMI-like debits, citations & confidence.
   │   NEVER sets PD or approves loans.
   └── Statistical PD Engine              (src/tracepd/pd_model/)
       WOE/IV monotonic binning + Logistic Regression scorecard + Platt/Isotonic calibration.
       Produces calibrated_pd and validation metrics (ROC-AUC, Gini, KS, Brier).

3. Deterministic Decision Engine          (src/tracepd/decision/)
   Checks extraction confidence, bank history depth & salary match; routes doubtful
   cases to MANUAL_REVIEW; computes conservative FOIR; applies configs/credit_policy.yaml;
   assigns reason codes; solves closed-form What-If paths forward.

4. Two Strict Views                       (src/tracepd/views/, chat/, api/, ui/)
   ├── CreditOfficerView: masked evidence, citations, calibrated PD, WOE drivers, policy gates.
   └── CustomerView + Chat: plain-language summary, customer-safe reasons, actionable ways
       forward — zero raw PD, WOE, internal cutoffs, or approval guarantees.
```

---

## Non-Negotiable Guardrails

1. **PII Masked Before AI & Officer Display**: Raw PAN, Aadhaar, bank account numbers, IFSC, phone numbers, email addresses, and employee IDs pass through `src/tracepd/pii/` before any prompt reaches Gemini or renders in `CreditOfficerView`.
2. **Customers See Only Theirs — No PD or Guarantees**: `CustomerView` and the grounded customer chat strictly omit `calibrated_pd`, `uncalibrated_score`, WOE values, internal policy cutoffs, and approval guarantees.
3. **Gemini Never Sets PD or Approves Loans**: Only `src/tracepd/pd_model/` computes `calibrated_pd`, and only `src/tracepd/decision/` applies `configs/credit_policy.yaml` to produce `DecisionOutcome` and `WhatIfPath` options.
4. *(Operational invariant)* **No Guessed Decisions on Doubtful Evidence**: Low payslip confidence, unreadable documents, thin bank history, or excessive salary mismatches automatically route to `MANUAL_REVIEW`.

---

## Canonical Demo Borrowers

All pipeline changes are verified end-to-end against three synthetic archetypes:
- **Prime Borrower**: Clean payslip matches bank salary credits, low FOIR, low calibrated PD → `PASS_TO_POLICY_APPROVAL`.
- **Hidden Obligations**: Recurring undisclosed EMI/BNPL debits detected in bank feed with transaction citations → `DECLINE_WITH_PATH` with concrete options (reduce loan amount, extend tenure, or clear one EMI).
- **Insufficient Evidence**: Blurry/unreadable payslip and thin (< 3 months) bank feed → `MANUAL_REVIEW` with clear document re-upload guidance.

---

## Project Structure

```text
TrancePD/
├── AGENTS.md                        # Engineering rules, guardrails & model-tier routing
├── SKILLS.md                        # Index of workspace skills in .agents/skills/
├── PLAN.md                          # Living implementation roadmap
├── configs/
│   └── credit_policy.yaml           # Auditable eligibility, FOIR, PD cutoffs & reason codes
├── data/synthetic/
│   ├── training/                    # Synthetic historical loan book for PD training/calibration
│   └── borrowers/                   # 3 canonical demo borrower cases
├── models/                          # Serialized scorecard artifacts & validation metric cards
├── src/tracepd/
│   ├── schemas.py                   # Pydantic contracts enforcing layer boundaries
│   ├── pii/                         # Regex + structural PII scrubber (pre-LLM)
│   ├── ingest/                      # Payslip PDF/PNG loader & bank feed JSON parser
│   ├── intelligence/                # Gemini multimodal evidence extractor & citations
│   ├── pd_model/                    # WOE/IV binner, Logistic Regression, calibration & metrics
│   ├── decision/                    # Deterministic eligibility, FOIR, gates & what-if solver
│   ├── views/                       # CreditOfficerView & CustomerView projections
│   ├── chat/                        # Grounded Customer Q&A assistant (CustomerView-scoped)
│   ├── api/                         # FastAPI service endpoints (Cloud Run ready)
│   └── ui/                          # Multi-Persona Fintech Web Application (src/tracepd/ui/web/)
└── tests/
    ├── guardrails/                  # PII leakage, CustomerView isolation & no-LLM-PD tests
    └── unit/                        # PD calibration, FOIR math & decision routing tests
```

---

## Model-Tier Development Workflow

Development follows the routing policy in [AGENTS.md](./AGENTS.md) and modular skills indexed in [SKILLS.md](./SKILLS.md):
- **High-Reasoning (`pro`)**: Statistical PD engine, core pipeline modules, PII redaction, Gemini extraction schemas/prompts, FOIR/what-if math, and guardrail/unit tests.
- **Fast (`flash` / `flash_lite`)**: Updating `PLAN.md` and `README.md`, documentation cleanups, and routine git staging/commit checkpoints.

At application runtime, the same tiering applies:
- `GEMINI_EXTRACTION_MODEL` (`gemini-2.5-flash`) for multimodal payslip + bank feed extraction.
- `GEMINI_CHAT_MODEL` (`gemini-2.5-flash-lite`) for bounded customer Q&A.

---

## Multi-Persona Fintech Web Application

The unified FastAPI service serves four explicit role views from `src/tracepd/ui/web/`:

1. **Loan Application**: Submit new applications with payslip and bank feed inputs or run any canonical synthetic borrower archetype.
2. **Customer View**: Plain-language decision summary, 5-language UI, Gemini `v1beta` Neural TTS & Multimodal STT voice chat, inline document re-upload, and Plan-A offer acceptance — strictly isolated from raw PD, WOE, internal cutoffs, or approval guarantees.
3. **Bank Officer View**: Masked evidence with payslip/transaction citations, calibrated PD, WOE risk drivers, FOIR breakdown, policy gates, isolated What-If Sandbox, and Plan-A dispatch.
4. **Model Validator View**: `D1–D10` Deciles (Gains/KS/Lift), WOE Monotonicity diagnostics, and Champion vs. Challenger MRM benchmarks.

---

## Quickstart: Run Locally

```bash
# Generate synthetic data & train PD scorecard
.venv/bin/python scripts/generate_synthetic_data.py && .venv/bin/python scripts/train_pd_model.py

# Launch Unified FastAPI + Multi-Persona Web Application (served at http://127.0.0.1:8080/ or 8501)
.venv/bin/uvicorn tracepd.api.app:app --host 0.0.0.0 --port 8080

# Run full unit + guardrail test suite (works deterministically offline without live API keys)
.venv/bin/pytest -v
```

---

## Deploy to Google Cloud Run (1 Command)

```bash
gcloud run deploy tracepd \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY="YOUR_GOOGLE_AI_STUDIO_KEY"
```

See [PLAN.md](./PLAN.md) for current implementation progress.
