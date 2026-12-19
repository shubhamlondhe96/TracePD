---
name: credit-decision-guardrails
description: >-
  Use this skill when implementing or modifying deterministic credit policy gates,
  FOIR affordability calculations, counterfactual "path forward" recommendations,
  CreditOfficerView vs CustomerView projections, or Customer Chat guardrails.
---

# Deterministic Decision Engine & Two-View Guardrails Skill

Implement `src/tracepd/decision/`, `src/tracepd/views/`, and `src/tracepd/chat/` with strict regulatory explainability and role isolation.

## Workflow Steps

1. **Deterministic Policy Evaluation (`src/tracepd/decision/`)**
   - Load thresholds exclusively from `configs/credit_policy.yaml`.
   - **Gate 1 — Evidence Quality (`MANUAL_REVIEW`)**: Check `payslip_readable`, `extraction_confidence >= min_payslip_confidence`, `bank_history_months_observed >= min_bank_statement_months`, and salary match within `max_salary_mismatch_pct`. If any fail, halt auto-decisioning and return `DecisionOutcome.MANUAL_REVIEW` with matching reason codes.
   - **Gate 2 — Eligibility & Effective FOIR**:
     - Compute `verified_monthly_income_inr = min(extracted_monthly_net_salary_inr, verified_bank_salary_monthly_inr)` (conservative credit risk convention).
     - Sum `declared_existing_emi_inr` + non-duplicate `detected_recurring_obligations` (`confidence >= 0.70`).
     - Calculate `proposed_emi_inr` using standard reducing-balance amortization and `post_loan_foir = (existing_obligations + proposed_emi) / verified_monthly_income`.
   - **Gate 3 — Combined PD & Affordability Routing**:
     - Route based on `post_loan_foir <= max_foir` and `calibrated_pd` against `auto_pass_max_pd` and `review_max_pd`.

2. **Counterfactual "Path Forward" Solver**
   - When `outcome == DECLINE_WITH_PATH` (e.g., FOIR exceeded or hidden obligations), solve closed-form counterfactuals:
     - **Option A — Lower Loan Amount**: Solve maximum principal $P^*$ such that $\text{FOIR}(P^*) \le \text{max\_foir}$ (if $P^* \ge \text{min\_viable\_loan\_amount\_inr}$).
     - **Option B — Extend Tenure**: Check allowed tenures in `credit_policy.yaml` that bring `post_loan_foir <= max_foir`.
     - **Option C — Clear Specific Obligation**: Identify whether closing one flagged recurring EMI brings `post_loan_foir <= max_foir`.

3. **Strict Two-View Projection & Chat Grounding (`src/tracepd/views/`, `src/tracepd/chat/`)**
   - `CreditOfficerView` receives full masked evidence, citations, `StatisticalPDResult`, and internal reason codes.
   - `CustomerView` maps reason codes ONLY to `customer_message` strings and `paths_forward`.
   - Customer Chat (`GEMINI_CHAT_MODEL`) receives **only** serialized `CustomerView.model_dump_json()` in its context — it physically cannot leak PD or policy thresholds because it never sees them.

4. **Verification**
   - Assert via guardrail tests that serialized `CustomerView` JSON and Customer Chat prompts contain zero occurrences of `calibrated_pd`, `woe`, `auto_pass_max_pd`, or unmasked PII.
