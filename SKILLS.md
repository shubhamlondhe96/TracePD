# SKILLS.md — TracePD Workspace Skills Index

Antigravity automatically discovers modular workflow skills stored under `.agents/skills/*/SKILL.md` using progressive disclosure (loading full instructions only when relevant to the active task).

| Skill Name | Path | Model Tier | Purpose |
| :--- | :--- | :--- | :--- |
| **`pd-model-development`** | [SKILL.md](./.agents/skills/pd-model-development/SKILL.md) | **Best (`pro`)** | Synthetic retail cohort generation, monotonic WOE/IV binning, Logistic Regression scorecard, Platt/Isotonic calibration, and AUC/Gini/KS/Brier validation. |
| **`gemini-evidence-extraction`** | [SKILL.md](./.agents/skills/gemini-evidence-extraction/SKILL.md) | **Best (`pro`)** | Pre-AI PII masking (`PAN`, `Aadhaar`, account IDs) and multimodal payslip + bank feed structured extraction (`GeminiEvidenceReport`) with citations and offline test fallback. |
| **`credit-decision-guardrails`** | [SKILL.md](./.agents/skills/credit-decision-guardrails/SKILL.md) | **Best (`pro`)** | Deterministic eligibility gates, conservative FOIR calculation, closed-form counterfactual "path forward" solver, and strict `CreditOfficerView` vs `CustomerView` isolation. |
| **`docs-and-git-ops`** | [SKILL.md](./.agents/skills/docs-and-git-ops/SKILL.md) | **Simple (`flash` / `flash_lite`)** | Cost-efficient delegation workflow for `PLAN.md` updates, `README.md` maintenance, and clean conventional git commits. |

---

## How Skills Work Together

1. **Before writing PD math or scorecards** -> Read `pd-model-development`.
2. **Before touching PII scrubbing or Gemini API prompts** -> Read `gemini-evidence-extraction`.
3. **Before editing credit policy gates, what-if math, or UI/API payloads** -> Read `credit-decision-guardrails`.
4. **When updating plans, READMEs, or committing checkpoints** -> Follow `docs-and-git-ops` and delegate to `Model: "flash"` / `"flash_lite"`.
