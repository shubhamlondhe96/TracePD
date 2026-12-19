# PLAN.md — TracePD Implementation Roadmap

> **Living Plan**: This is a problem-first, adaptive execution plan. Checkboxes, thresholds, and design notes should be updated directly as empirical findings emerge (e.g., calibration drift, extraction edge cases, or policy false positives). Prioritize accurate evidence extraction, sound statistical PD calibration, deterministic policy gates, and zero guardrail leakage over UI polish.

---

## Specific Model Routing Legend
- **Gemini 4 Carbon (`inherit` / `pro` — Best Coding & Reasoning Model)**: All Python code, Statistical PD modeling (`WOE/IV`, Logistic Regression, calibration), PII masking, Gemini extraction logic, FOIR/What-If math, API/UI, and tests.
- **Gemini 4 Hydrogen (`flash` — Fast Docs Model)**: Living `PLAN.md`, `README.md`, and documentation updates.
- **Flash-Lite (`flash_lite` — Lightest Utility Model)**: `git status`, `git add`, conventional `git commit` checkpoints, and trivial formatting cleanups.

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
**Model Tier**: `pro` (data generation logic & fixtures) · Checkpoint docs/git: `flash`

- [ ] Build synthetic historical retail loan book generator under `data/synthetic/training/` for PD training, calibration, and holdout validation
- [ ] Generate 3 canonical end-to-end borrower fixtures under `data/synthetic/borrowers/` (payslip PDF/PNG + bank feed JSON + application features):
  - [ ] **Prime Borrower**: Clean payslip matching bank salary credits, low FOIR, low calibrated PD → `PASS_TO_POLICY_APPROVAL`
  - [ ] **Hidden Obligations**: Recurring undisclosed EMI/BNPL debits in bank feed with citations → elevated post-loan FOIR/risk → `DECLINE_WITH_PATH`
  - [ ] **Insufficient Evidence**: Blurry/unreadable payslip and thin (< 3 months) bank feed → `MANUAL_REVIEW` (no guessed decision)
- [ ] Add fixture sanity tests verifying clean offline availability without live API keys

---

## Phase 2: Statistical PD Engine (`src/tracepd/pd_model/`)
**Model Tier**: `pro` · Checkpoint docs/git: `flash`

- [ ] Implement Weight of Evidence (WOE) & Information Value (IV) monotonic binning (`0.02 <= IV <= 0.50` target; flag `IV > 0.50` leakage)
- [ ] Fit interpretable `LogisticRegression` scorecard producing `StatisticalPDResult`
- [ ] Apply probability calibration via `CalibratedClassifierCV` (Platt/sigmoid or isotonic on held-out calibration split)
- [ ] Compute and persist validation metrics under `models/`: **ROC-AUC**, **Gini**, **KS Statistic**, **Brier Score**, and **Calibration by Risk Band**
- [ ] Write unit tests in `tests/unit/` covering monotonic trends, calibration bounds, and reproducible scoring

---

## Phase 3: Pre-AI PII Masking & Gemini Multimodal Evidence Extractor
**Model Tier**: `pro` · Checkpoint docs/git: `flash`

- [ ] Implement regex + structural PII scrubber in `src/tracepd/pii/` (masking PAN, Aadhaar, bank account numbers, IFSC, phone, email, employee IDs *before* any LLM call or officer display)
- [ ] Build payslip PDF/PNG loader & bank feed JSON parser in `src/tracepd/ingest/`
- [ ] Implement Gemini multimodal evidence extractor in `src/tracepd/intelligence/` (`GEMINI_EXTRACTION_MODEL`, default `gemini-2.5-flash`) returning `GeminiEvidenceReport` with salary, bank credits, recurring EMI-like debits, citations, and confidence scores
- [ ] Provide deterministic offline fixture mode so tests run without `GEMINI_API_KEY`
- [ ] Enforce guardrail: Gemini **never** sets `calibrated_pd` or approves/declines loans
- [ ] Add guardrail & unit tests for PII redaction and citation extraction

---

## Phase 4: Deterministic Decision Engine, Reason Codes & What-If Solver
**Model Tier**: `pro` · Checkpoint docs/git: `flash`

- [ ] Load and validate `configs/credit_policy.yaml` thresholds (`min_payslip_confidence`, `min_bank_statement_months`, `max_salary_mismatch_pct`, FOIR & PD cutoffs)
- [ ] Implement doubtful-evidence gate routing unreadable/thin/mismatched cases directly to `MANUAL_REVIEW` with clear re-upload guidance
- [ ] Implement conservative FOIR affordability math combining declared and evidence-detected recurring obligations
- [ ] Assign standardized internal & customer-safe reason codes and `DecisionOutcome`
- [ ] Build closed-form counterfactual "path forward" solver (`WhatIfPath` options: reduce loan amount, extend tenure, or clear one EMI)
- [ ] Write unit tests covering Prime, Hidden Obligations, Insufficient Evidence, and boundary conditions

---

## Phase 5: Strict Two-View Projector, Customer Chat, API, UI & Guardrail Suite
**Model Tier**: `pro` · Checkpoint docs/git: `flash`

- [ ] Implement `src/tracepd/views/` projections enforcing strict isolation:
  - [ ] `CreditOfficerView`: full masked evidence, citations, `calibrated_pd`, WOE drivers, FOIR breakdown, policy gates
  - [ ] `CustomerView`: plain-language summary, customer-safe reasons, actionable `WhatIfPath` options only (zero raw PD, WOE, internal cutoffs, or approval guarantees)
- [ ] Implement bounded Customer Q&A assistant in `src/tracepd/chat/` (`GEMINI_CHAT_MODEL`, default `gemini-2.5-flash-lite`) strictly scoped to `CustomerView`
- [ ] Build FastAPI service endpoints in `src/tracepd/api/` (Cloud Run ready)
- [ ] Build clean dual-view demo workbench in `src/tracepd/ui/` (Credit Officer | Customer)
- [ ] Complete guardrail test suite in `tests/guardrails/` (PII leakage, `CustomerView` & chat isolation, no-LLM-PD enforcement)
- [ ] Final end-to-end verification across all 3 canonical borrowers and update `PLAN.md` / `README.md` (`flash`)
