# PLAN.md — TracePD Implementation Roadmap

> **Living Plan**: This is a problem-first, adaptive execution plan. Checkboxes, thresholds, and design notes should be updated directly as empirical findings emerge (e.g., calibration drift, extraction edge cases, or policy false positives). Prioritize accurate evidence extraction, sound statistical PD calibration, deterministic policy gates, and zero guardrail leakage over UI polish.

---

## Specific Model Routing Legend
- **Gemini 4 Carbon (`inherit` / `pro`)**: Phases 1–4 — Synthetic cohort & fixtures, Statistical PD Engine (`WOE/IV` + Logistic Regression + Calibration + `AUC`/`Gini`/`KS`/`Brier`), PII scrubber & Gemini extraction schemas, Deterministic Decision Engine (FOIR + closed-form What-If solver), and Guardrail/Math tests.
- **Gemini 4 Neon (switch selector in Phase 5, or `pro`)**: Phase 5 — Multi-file FastAPI endpoints (`src/tracepd/api/`), Multi-Persona Fintech Web Application (`src/tracepd/ui/web/`), and Customer Chat plumbing (`src/tracepd/chat/`).
- **Gemini 4 Hydrogen (`flash`)**: Living `PLAN.md`, `README.md`, and docs updates.
- **Flash-Lite (`flash_lite`)**: `git status`, staging, and conventional `git commit` checkpoints.

---

## Phase 0: Repository, Guardrail Contracts, `AGENTS.md` & Skills
**Model Tier**: `pro` (architecture, schemas, guardrails) + `flash` (plan, README, initial commit)

- [x] Scaffold 4-layer package structure under `src/tracepd/` (`pii`, `ingest`, `intelligence`, `pd_model`, `decision`, `views`, `chat`, `api`, `ui`)
- [x] Define Pydantic layer boundary contracts in `src/tracepd/schemas.py`
- [x] Configure auditable policy parameters & reason codes in `configs/credit_policy.yaml`
- [x] Add `AGENTS.md` (engineering philosophy, non-negotiable guardrails, model-tier routing rules)
- [x] Add `SKILLS.md` and workspace skills under `.agents/skills/` (`pd-model-development`, `gemini-evidence-extraction`, `credit-decision-guardrails`, `docs-and-git-ops`)
- [x] Add initial schema boundary guardrail test (`tests/guardrails/test_schema_boundaries.py`)
- [x] Add `.gitignore`, `.env.example`, `pyproject.toml`, `Dockerfile`
- [x] Create living `PLAN.md`, `README.md`, and initialize git repository commit (`flash`)

---

## Phase 1: Synthetic Credit Dataset & 3 Canonical Borrower Fixtures
**Model Tier**: **Gemini 4 Carbon** (`inherit` / `pro`) · Docs: `flash` · Git checkpoint: `flash_lite`

- [x] Build synthetic historical retail loan book generator under `data/synthetic/training/` (5,000 rows, `6.92%` default rate across train/calibration/test splits)
- [x] Generate 3 canonical end-to-end borrower fixtures under `data/synthetic/borrowers/` (`.png`, `.pdf`, `bank_feed.json`, `application.json`):
  - [x] **Prime Borrower** (`prime_borrower`): Clean payslip matching bank salary credits, low FOIR, low calibrated PD → `PASS_TO_POLICY_APPROVAL`
  - [x] **Hidden Obligations** (`hidden_obligations`): Recurring undisclosed EMI/BNPL debits in bank feed with citations → elevated post-loan FOIR/risk → `DECLINE_WITH_PATH`
  - [x] **Insufficient Evidence** (`insufficient_evidence`): Blurry/unreadable payslip and thin (< 3 months) bank feed → `MANUAL_REVIEW` (no guessed decision)
- [x] Add fixture sanity tests verifying clean offline availability without live API keys

---

## Phase 2: Statistical PD Engine (`src/tracepd/pd_model/`)
**Model Tier**: **Gemini 4 Carbon** (`inherit` / `pro`) · Docs: `flash` · Git checkpoint: `flash_lite`

- [x] Implement Weight of Evidence (WOE) & Information Value (IV) monotonic binning (`IV >= 0.02` selected 6 features; screened out weak `income_stability_cv` at `IV = 0.015`)
- [x] Fit interpretable `LogisticRegression` scorecard producing `StatisticalPDResult`
- [x] Apply probability calibration via Platt/sigmoid calibration on held-out calibration split (`models/model_card.json`)
- [x] Compute and persist holdout validation metrics under `models/`: `ROC-AUC = 0.7215`, `Gini = 0.4431`, `KS = 0.3350`, `Brier = 0.0595`, mean predicted PD `6.85%` vs observed `6.62%`
- [x] Write unit tests in `tests/unit/` covering monotonic trends, calibration bounds, and reproducible scoring

---

## Phase 3: Pre-AI PII Masking & Gemini Multimodal Evidence Extractor
**Model Tier**: **Gemini 4 Carbon** (`inherit` / `pro`) · Docs: `flash` · Git checkpoint: `flash_lite`

- [x] Implement regex + structural PII scrubber in `src/tracepd/pii/scrubber.py` (masking PAN, Aadhaar, bank account numbers, IFSC, phone, email, employee IDs *before* any LLM call or officer display)
- [x] Build payslip PDF/PNG loader & bank feed JSON parser in `src/tracepd/ingest/loader.py`
- [x] Implement Gemini multimodal evidence extractor in `src/tracepd/intelligence/extractor.py` (`GEMINI_EXTRACTION_MODEL`, default `gemini-2.5-flash`) returning `GeminiEvidenceReport` with salary, bank credits, recurring EMI-like debits, citations, and confidence scores
- [x] Provide deterministic offline fixture mode so tests run without `GEMINI_API_KEY`
- [x] Enforce guardrail: Gemini **never** sets `calibrated_pd` or approves/declines loans
- [x] Add guardrail & unit tests for PII redaction and citation extraction

---

## Phase 4: Deterministic Decision Engine, Reason Codes & What-If Solver
**Model Tier**: **Gemini 4 Carbon** (`inherit` / `pro`) · Docs: `flash` · Git checkpoint: `flash_lite`

- [x] Load and validate `configs/credit_policy.yaml` thresholds (`min_payslip_confidence`, `min_bank_statement_months`, `max_salary_mismatch_pct`, FOIR & PD cutoffs)
- [x] Implement doubtful-evidence gate routing unreadable/thin/mismatched cases directly to `MANUAL_REVIEW` with clear re-upload guidance (`src/tracepd/decision/engine.py`)
- [x] Implement conservative FOIR affordability math combining declared and evidence-detected recurring obligations
- [x] Assign standardized internal & customer-safe reason codes and `DecisionOutcome`
- [x] Build closed-form counterfactual "path forward" solver (`src/tracepd/decision/what_if.py`, `WhatIfPath` options: reduce loan amount, extend tenure, or clear one EMI)
- [x] Verify end-to-end across all 3 canonical borrowers (`11 passed` in `pytest`, `0` ruff errors)

---

## Phase 5: Strict Two-View Projector, Customer Chat, API, UI & Guardrail Suite *(Completed)*
**Model Tier**: **Gemini 4 Neon** (switch selector in Phase 5, or `pro`) for API, UI & Chat plumbing · **Gemini 4 Carbon** for guardrail suite · Docs: `flash` · Git checkpoint: `flash_lite`

- [x] Implement `src/tracepd/views/projector.py` (`CreditOfficerView` vs `CustomerView` with `resulting_foir` stripped on customer side)
  - [x] `CreditOfficerView`: full masked evidence, citations, `calibrated_pd`, WOE drivers, FOIR breakdown, policy gates
  - [x] `CustomerView`: plain-language summary, customer-safe reasons, actionable `WhatIfPath` options only (zero raw PD, WOE, internal cutoffs, or approval guarantees)
- [x] Implement `src/tracepd/chat/assistant.py` (`gemini-2.5-flash-lite` + offline fallback strictly over `CustomerView`)
- [x] Build `src/tracepd/pipeline.py` & `src/tracepd/api/app.py` (`/health`, `/model-card`, `/demo/borrowers`, `/assess/demo/{archetype}`, `/assess/upload`, `/customer/chat`)
- [x] Build Multi-Persona Fintech Web Application (`src/tracepd/ui/web/`): Loan Application | Customer View + 5-Language Voice Chat | Bank Officer View + What-If Sandbox | Model Validator View (`D1–D10` Deciles, WOE Monotonicity & Champion vs. Challenger MRM)
- [x] Update `models/model_card.json` with descending Risk Decile Gains/KS/Lift (`D1`–`D10`) and Champion (`WOE + LogisticRegression`) vs Challenger (`Monotonic HistGradientBoosting`, `RandomForest`) benchmarks
- [x] Full 16-test `pytest` suite (`tests/guardrails/test_view_isolation.py`, `tests/unit/test_api.py`, etc.) passing with 0 ruff errors
