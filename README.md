# TracePD

**Transparent Risk Assessment & Cash-Flow Evidence for PD** · **[Live Demo (Cloud Run)](https://tracepd-766767163697.asia-south1.run.app/)** · [Pitch Deck](./TRACEPD_Pitch_Deck.pdf) · [Implementation Roadmap](./PLAN.md)

![Gemini 4 Sprints Pune](https://img.shields.io/badge/Gemini%204%20Sprints-Pune%20Edition-0d9488?style=flat-square)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-2563eb?style=flat-square)
![Holdout ROC-AUC](https://img.shields.io/badge/Holdout%20ROC--AUC-0.7215-059669?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-20%2F20%20Passing-059669?style=flat-square)
![Live on Cloud Run](https://img.shields.io/badge/Deploy-Google%20Cloud%20Run-4285f4?style=flat-square)

> **Try Live Now (no signup):** **[https://tracepd-766767163697.asia-south1.run.app/](https://tracepd-766767163697.asia-south1.run.app/)** — Submit a fresh custom loan profile or test the 3 canonical borrower cases across all 4 role tabs in under 2 minutes.

TracePD is an evidence-first AI credit risk co-pilot built for retail lending (**Gemini 4 Sprints — Pune Edition**). It separates **pre-AI PII redaction**, **Gemini multimodal cash-flow evidence extraction**, **interpretable statistical Probability of Default (PD) modeling**, **deterministic policy & counterfactual math**, and **strictly audience-scoped role views** — so every credit decision is accurate, calibrated, auditable, and explainable without leaking risk internals to borrowers.

---

## What Is TracePD & Problem Solved

Retail credit underwriting faces two persistent, high-cost gaps:

1. **Hidden Cash-Flow Obligations & Slow Manual Verification**: Self-declared loan application forms routinely miss recurring BNPL/NBFC auto-debits visible in bank statements, as well as salary mismatches between uploaded payslips and actual bank credits. Manual reconciliation across documents is slow and error-prone.
2. **Black-Box & Unsafe AI Credit Scoring**: Letting an LLM directly assign credit risk scores, decide approvals, or chat freely with applicants introduces hallucinated numbers, regulatory audit failures, and leakage of sensitive internal risk cutoffs (such as PD scores, WOE weights, or policy thresholds).

TracePD solves both by enforcing a strict 4-layer separation of concerns:
- **Gemini reads evidence** (salaries, recurring EMI/BNPL debits, exact transaction citations, and document confidence) — it **never** computes PD or approves loans.
- **Statistics computes risk** (monotonic WOE binning + positive-slope Logistic Regression + probability calibration benchmarked on an unseen holdout set).
- **Deterministic policy decides & solves counterfactuals** (`configs/credit_policy.yaml` gates, conservative `min(payslip, bank)` income, True Cash-Flow FOIR, and exact closed-form **Ways Forward**).
- **Role-scoped projections enforce privacy** across four explicit web application tabs so borrowers, underwriters, and model validators each see only what they are meant to see.

---

## What We Built End-to-End (Key Capabilities)

### Layer 1 — Pre-AI PII Scrubber & Flexible Ingestion (`src/tracepd/pii/`, `src/tracepd/ingest/`)
- Masks raw **PAN**, **Aadhaar**, **bank account numbers**, **IFSC codes**, **UPI IDs**, **phone numbers**, **email addresses**, and **employee IDs** (across both structured text and payslip image headers) *before* any prompt reaches Gemini or renders in the UI.
- Accepts real **`.pdf` / `.png` / `.jpg` payslips** and **`.json` / `.csv` bank statements** (including Excel UTF-8 BOM CSVs containing `₹` currency symbols).

### Layer 2a — Gemini Multimodal Cash-Flow Extractor (`src/tracepd/intelligence/`)
- Powered by `gemini-2.5-flash` (with a **deterministic offline fallback** so every demo and test works without a live API key).
- Extracts net monthly salary, verified bank salary credits, recurring EMI/BNPL obligations with exact transaction ID citations, and extraction confidence scores.
- Strictly bounded by Pydantic schema (`extra="forbid"`): Gemini **cannot** emit `calibrated_pd`, risk bands, or approval/decline decisions.

### Layer 2b — Interpretable Statistical PD Scorecard (`src/tracepd/pd_model/`)
- Trained on a `5,000`-loan synthetic retail credit cohort (`6.92%` default rate across train, calibration, and unseen holdout splits).
- Applies monotonic **Weight of Evidence (WOE)** binning and **Information Value (IV)** screening (`6` features selected), fitted with positive-slope `LogisticRegression` and probability calibration.
- **Unseen Holdout Validation (`N = 1,027`)** persisted in [`models/model_card.json`](./models/model_card.json):
  - **ROC-AUC**: `0.7215`
  - **Gini Coefficient**: `44.31%`
  - **KS Statistic**: `33.50%`
  - **Brier Score**: `0.0595`
  - **Calibration**: Mean Predicted PD **`6.85%`** vs. Observed Bad Rate **`6.62%`**
  - Benchmarked against **`Monotonic HistGBDT`** and **`RandomForest`** challengers.

### Layer 3 — Deterministic Policy & Closed-Form What-If Solver (`src/tracepd/decision/`, `configs/credit_policy.yaml`)
- **Gate 1 (No Guessed Decisions)**: Unreadable payslips, `< 3` months of bank statement history, or `> 15%` salary mismatches route directly to `MANUAL_REVIEW` with zero guessed PD and clear document re-upload guidance.
- **True Cash-Flow FOIR**: Uses conservative `min(payslip, bank)` verified income and non-double-counted recurring obligations against a `50%` FOIR cap.
- **Closed-Form Counterfactuals**: Solves exact **Ways Forward** — maximum eligible loan amount, tenure extension, or clearing one recurring EMI — to bring post-loan affordability back within policy.

### Layer 4 — Multi-Persona Web App & 5-Language Voice/Chat Co-Pilot (`src/tracepd/views/`, `src/tracepd/chat/`, `src/tracepd/ui/web/`, `src/tracepd/api/`)
- Instant `<5ms` UI localization across **5 languages**: **English**, **Hindi (`हिन्दी`)**, **Marathi (`मराठी`)**, **Tamil (`தமிழ்`)**, and **Telugu (`తెలుగు`)**.
- **Gemini `v1beta` Neural Text-to-Speech** (`POST /api/tts`) for `🔊 Read Aloud` responses and **Gemini Multimodal Speech-to-Text** (`POST /api/stt`) for `🎤 Speak` voice queries.
- Strictly grounded in `CustomerView` (`gemini-2.5-flash-lite` + deterministic offline fallback) — raw PD, WOE weights, internal cutoffs, and approval guarantees are never injected into the customer chat prompt.

---

## Role-by-Role Tab Guide: Which Tab Is for Whom

| Tab | Target Persona / Audience | Primary Purpose | Data Visibility & Guardrail Scope |
| :--- | :--- | :--- | :--- |
| **`1 Loan Application`** | Loan Applicant / Judge Testing Custom Profiles | Submit fresh custom applications, upload payslips & bank feeds, or pick 1-click canonical presets | Collects inputs & previews monthly EMI; routes raw files straight through Pre-AI PII scrubbing |
| **`2 Customer View`** | Retail Borrower / Applicant | Understand decision status, explore actionable **Ways Forward**, accept **Plan A** offers, re-upload docs, and chat/speak in 5 languages | **Strictly isolated `CustomerView`**: plain-language reasons & options only. Zero `calibrated_pd`, WOE, `RC_*` codes, or approval guarantees |
| **`3 Bank Officer View`** | Credit Underwriter / Bank Risk Officer | Audit masked evidence, calibrated PD, WOE drivers, policy gates, run isolated What-If scenarios, and dispatch Plan A / doc requests | **Full `CreditOfficerView`**: masked PII, transaction citations, PD, FOIR breakdown, internal policy gates (guardrail blocks PD/WOE leaks in notes sent to Tab 2) |
| **`4 Model Validator View`** | Model Risk Officer / Validator / Judges | Verify holdout discrimination, decile calibration, WOE monotonicity, and Champion vs. Challenger governance | **Model Governance (`models/model_card.json`)**: aggregate unseen holdout metrics, `D01–D10` deciles, and MRM benchmarks (zero individual PII) |

---

### Tab 1 — `1 Loan Application`
**For:** Loan Applicant / Judge Testing Custom Profiles

![Tab 1 — Loan Application](docs/screenshots/01_loan_application.png)

- Enter a fresh custom applicant profile with live estimated monthly EMI preview.
- Upload **real payslip & bank statement files** (`.pdf`/`.png`/`.jpg` + `.json`/`.csv`), or select on-the-fly **synthetic test document modes** (`Clean`, `Hidden EMIs`, `Blurry Scan`) to test policy gates immediately.
- Launch **1-click canonical presets**:
  - **Aarav** (`prime_borrower`): Clean payslip matches bank salary credits, low FOIR, low PD → `PASS_TO_POLICY_APPROVAL`.
  - **Rohan** (`hidden_obligations`): Undisclosed recurring EMI/BNPL debits caught in bank feed with citations → `DECLINE_WITH_PATH`.
  - **Meera** (`insufficient_evidence`): Blurry/unreadable payslip and thin `< 3` month bank feed → `MANUAL_REVIEW` (no guessed PD).

---

### Tab 2 — `2 Customer View`
**For:** Retail Borrower / Applicant

![Tab 2 — Customer View](docs/screenshots/02_customer_view.png)

- Displays a clear, plain-language **decision status**, customer-safe reasons, and **1-click actionable Ways Forward** (lower loan amount, longer tenure, or clearing an existing obligation).
- Renders the **Official Plan A Offer** card dispatched by the Bank Officer for instant borrower review and acceptance.
- Provides an inline **Upload Clearer Documents** flow on `MANUAL_REVIEW` document-check cases so borrowers can immediately resubmit payslips or bank statements.
- Includes a **`{ } Privacy Proof`** JSON inspector proving that `calibrated_pd`, `uncalibrated_score`, WOE values, internal `RC_*` reason codes, and approval guarantees never enter `CustomerView`.
- Features the **5-language Voice & Chat Assistant** (English, `हिन्दी`, `मराठी`, `தமிழ்`, `తెలుగు`) with `🔊 Read Aloud` (Neural TTS), `🎤 Speak` (Multimodal STT), and non-repeating dynamic suggestion chips.

---

### Tab 3 — `3 Bank Officer View`
**For:** Credit Underwriter / Bank Risk Officer

![Tab 3 — Bank Officer View](docs/screenshots/03_bank_officer_view.png)

- Highlights three underwriting KPIs: **`Calibrated 12-Month PD`**, stacked **`True Cash-Flow FOIR`** vs. paper-declared FOIR, and **`Verified Income & Hidden Debt`**.
- Provides an **isolated What-If Sandbox** where underwriters can test alternative loan amounts, tenures, or EMI clearances without altering the customer's original request — with a 1-click reset.
- Supports **Two-Way Plan A Offer / Document Request Dispatch** back to Tab 2 (`Customer View`), protected by a guardrail validator that blocks accidental PD or WOE leaks inside officer-written notes.
- Organizes audit details into three focused sub-tabs:
  1. **Policy Checks**: Deterministic gate results and internal reason codes.
  2. **PD Risk Drivers (WOE)**: Feature-level Weight of Evidence contributions behind the calibrated PD.
  3. **Redacted Payslip & Bank Ledger**: Pre-AI masked document preview and bank transaction citations flagging recurring debits.

---

### Tab 4 — `4 Model Validator View`
**For:** Model Risk Officer / Validator / Judges

![Tab 4 — Model Validator View](docs/screenshots/04_model_validator_view.png)

- Displays **out-of-sample holdout KPIs** (`ROC-AUC 0.7215`, `Gini 44.31%`, `KS 33.50%`, `Brier 0.0595`, `Mean Predicted PD 6.85% vs. Observed 6.62%`).
- Visualizes the **`D01–D10` Decile Calibration Chart** and full **Gains / KS / Lift table**.
- Includes an interactive **WOE Feature Monotonicity Inspector** verifying monotonic bad-rate ordering across bins for every scorecard feature.
- Presents the **Champion vs. Tree-Based Challenger** governance table comparing the interpretable `WOE + LogisticRegression` champion against `Monotonic HistGBDT` and `RandomForest`.

---

## 4-Layer Architecture & Non-Negotiable Guardrails

```text
1. Evidence Inputs & Pre-AI PII Masking      (src/tracepd/ingest/, src/tracepd/pii/)
   Payslip (.pdf/.png/.jpg) + Bank feed (.json/.csv) + Application form
   → PAN, Aadhaar, account no., IFSC, UPI, phone, email & emp IDs masked BEFORE AI

2. Parallel Intelligence & Risk Engines
   ├── Gemini Multimodal Extractor           (src/tracepd/intelligence/)
   │   gemini-2.5-flash + deterministic offline fallback
   │   Extracts salary, bank credits, recurring EMI/BNPL debits, citations & confidence.
   │   extra="forbid" — NEVER sets PD or approves loans.
   └── Statistical PD Scorecard              (src/tracepd/pd_model/)
       WOE/IV monotonic binning + positive-slope LogisticRegression + calibration
       Outputs calibrated_pd & holdout metrics (AUC, Gini, KS, Brier, D01–D10 deciles).

3. Deterministic Decision Engine             (src/tracepd/decision/)
   Gate 1: Unreadable / <3 mo history / >15% mismatch → MANUAL_REVIEW (no guessed PD)
   True Cash-Flow FOIR (50% cap) + configs/credit_policy.yaml + closed-form What-If solver.

4. Strictly Scoped Multi-Persona Views       (src/tracepd/views/, chat/, api/, ui/web/)
   ├── 1 Loan Application      → Fresh intake, file upload, synthetic modes & presets
   ├── 2 Customer View         → Plain language, Ways Forward, Plan A, 5-lang Voice/Chat
   ├── 3 Bank Officer View     → Masked citations, PD, WOE, What-If Sandbox, Plan A dispatch
   └── 4 Model Validator View  → D01–D10 deciles, WOE monotonicity, Champion vs. Challenger
```

### Four Non-Negotiable Guardrails
1. **Gemini Never Sets PD or Approves Loans**: Only `src/tracepd/pd_model/` computes `calibrated_pd`, and only `src/tracepd/decision/` applies `configs/credit_policy.yaml`.
2. **PII Masked Before AI & Officer Display**: Every identifier passes through `src/tracepd/pii/` before any prompt reaches Gemini or renders in `CreditOfficerView`.
3. **Strict Two-View Separation**: `calibrated_pd`, `uncalibrated_score`, WOE values, internal `RC_*` cutoffs, and approval guarantees never enter `CustomerView` or the customer chat prompt.
4. **No Guessed Decisions on Doubtful Evidence**: Low confidence, unreadable scans, thin bank history (`< 3` months), or `> 15%` salary mismatches automatically route to `MANUAL_REVIEW`.

---

## How to Utilize TracePD

### 1. Local Installation & Startup

Requires **Python `>=3.11`**.

```bash
# Clone & enter repository
git clone https://github.com/shubhamlondhe96/TracePD.git
cd TracePD

# Create virtual environment & install package with dev dependencies
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Optional: configure live Gemini API key (offline deterministic mode works out of the box)
cp .env.example .env
# Edit .env and set GEMINI_API_KEY="YOUR_GOOGLE_AI_STUDIO_KEY"
# (You can also paste a session key inside the UI via the "🔑 API Key" button.)

# Launch the Unified FastAPI + Multi-Persona Web Application
.venv/bin/uvicorn tracepd.api.app:app --host 0.0.0.0 --port 8080
```

Open **`http://127.0.0.1:8080/`** in your browser.

*(Optional: regenerate the synthetic training cohort and retrain the PD scorecard anytime with `.venv/bin/python scripts/generate_synthetic_data.py && .venv/bin/python scripts/train_pd_model.py`.)*

---

### 2. Recommended 2-Minute Judge / User Walkthrough

1. **Tab 1 (`1 Loan Application`)**: Click the **Rohan (`hidden_obligations`)** preset (or enter a custom profile with **Hidden EMIs** mode) and run the assessment.
2. **Tab 2 (`2 Customer View`)**: Inspect the plain-language explanation and actionable **Ways Forward**. Toggle between languages (`हिन्दी`, `मराठी`, `தமிழ்`, `తెలుగు`), test **`{ } Privacy Proof`**, and ask a question via text or **`🎤 Speak`** + **`🔊 Read Aloud`**.
3. **Tab 3 (`3 Bank Officer View`)**: Review the detected hidden EMI citations, stacked **True Cash-Flow FOIR**, and **PD Risk Drivers (WOE)**. Use the isolated **What-If Sandbox** to find an affordable **Plan A** loan/tenure structure, then click **Send Plan A Offer** back to the customer.
4. **Tab 2 (`2 Customer View`)**: Return to Tab 2 to see the **Official Plan A Offer** card delivered live from the Bank Officer and click to accept it.
5. **Tab 4 (`4 Model Validator View`)**: Inspect the unseen holdout metrics, `D01–D10` decile calibration, WOE monotonicity plots, and Champion vs. Challenger MRM table.

---

### 3. Key FastAPI Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the Multi-Persona Fintech Web Application (`src/tracepd/ui/web/`) |
| `POST` | `/api/apply/fresh` | Submits a fresh loan application (real files or synthetic test document mode) |
| `POST` | `/api/customer/reupload` | Inline document resubmission from Tab 2 on `MANUAL_REVIEW` cases |
| `POST` | `/api/simulate` | Isolated Officer What-If Sandbox recalculation (preserves customer ask) |
| `POST` | `/assess/upload` | Direct multipart upload endpoint for payslip + bank statement assessment |
| `POST` | `/customer/chat` | Grounded customer Q&A strictly scoped to `CustomerView` |
| `POST` | `/api/localize-customer` | Instant UI & response localization across English, HI, MR, TA, TE |
| `POST` | `/api/tts` | Gemini `v1beta` Neural Text-to-Speech audio synthesis |
| `POST` | `/api/stt` | Gemini Multimodal Speech-to-Text transcription from mic audio |
| `GET` | `/model-card` | Returns `models/model_card.json` (holdout KPIs, `D01–D10` deciles, challengers) |
| `GET` | `/health` | Service health check endpoint |

---

### 4. Automated Guardrail & Unit Tests

Run the full offline test suite (`20` tests across `tests/guardrails/` and `tests/unit/`) and linter:

```bash
.venv/bin/pytest -v
.venv/bin/ruff check src tests scripts
```

---

### 5. Deploy to Google Cloud Run (1 Command)

Deploy directly from source using the included [`Dockerfile`](./Dockerfile):

```bash
gcloud run deploy tracepd \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY="YOUR_GOOGLE_AI_STUDIO_KEY"
```

---

## Repository Structure

```text
TrancePD/
├── AGENTS.md                        # Engineering rules, guardrails & model-tier routing
├── SKILLS.md                        # Index of workspace skills in .agents/skills/
├── PLAN.md                          # Living implementation roadmap
├── TRACEPD_Pitch_Deck.pdf           # Project pitch deck
├── Dockerfile                       # Cloud Run container image
├── configs/
│   └── credit_policy.yaml           # Auditable eligibility, FOIR, PD cutoffs & reason codes
├── docs/
│   └── screenshots/                 # Role-by-role UI screenshots (01–04)
├── data/synthetic/
│   ├── training/                    # 5,000-loan synthetic cohort for PD training/calibration
│   └── borrowers/                   # Canonical presets (Aarav, Rohan, Meera)
├── models/
│   └── model_card.json              # Holdout metrics, D01–D10 deciles & MRM challengers
├── src/tracepd/
│   ├── schemas.py                   # Pydantic contracts enforcing layer boundaries
│   ├── pii/                         # Pre-AI regex & structural PII scrubber
│   ├── ingest/                      # Payslip (.pdf/.png/.jpg) & bank feed (.json/.csv) loader
│   ├── intelligence/                # Gemini multimodal extractor & transaction citations
│   ├── pd_model/                    # WOE/IV binner, LogisticRegression, calibration & metrics
│   ├── decision/                    # Deterministic policy gates, FOIR & closed-form solver
│   ├── views/                       # CreditOfficerView & CustomerView projections
│   ├── chat/                        # 5-language Customer Q&A assistant (CustomerView-scoped)
│   ├── api/                         # FastAPI service endpoints (Cloud Run ready)
│   └── ui/web/                      # Multi-Persona Fintech Web Application (4 role tabs)
└── tests/
    ├── guardrails/                  # PII leakage, CustomerView isolation & no-LLM-PD tests
    └── unit/                        # PD calibration, FOIR math, API & decision tests
```
