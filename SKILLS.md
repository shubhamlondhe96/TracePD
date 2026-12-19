# SKILLS.md — TracePD Workspace Skills Index

Antigravity automatically discovers modular workflow skills stored under `.agents/skills/*/SKILL.md` using progressive disclosure (loading full instructions only when relevant to the active task).

| Skill Name | Path | Specific Model | Purpose |
| :--- | :--- | :--- | :--- |
| **`pd-model-development`** | [SKILL.md](./.agents/skills/pd-model-development/SKILL.md) | **Gemini 4 Carbon** (`inherit` / `pro`) | Synthetic retail cohort generation, monotonic WOE/IV binning, Logistic Regression scorecard, Platt/Isotonic calibration, and AUC/Gini/KS/Brier validation. |
| **`gemini-evidence-extraction`** | [SKILL.md](./.agents/skills/gemini-evidence-extraction/SKILL.md) | **Gemini 4 Carbon** (`inherit` / `pro`) | Pre-AI PII masking (`PAN`, `Aadhaar`, account IDs) and multimodal payslip + bank feed structured extraction (`GeminiEvidenceReport`) with citations and offline test fallback. |
| **`credit-decision-guardrails`** | [SKILL.md](./.agents/skills/credit-decision-guardrails/SKILL.md) | **Gemini 4 Carbon** (`inherit` / `pro`) | Deterministic eligibility gates, conservative FOIR calculation, closed-form counterfactual "path forward" solver, and strict `CreditOfficerView` vs `CustomerView` isolation. |
| **`docs-and-git-ops`** | [SKILL.md](./.agents/skills/docs-and-git-ops/SKILL.md) | **Gemini 4 Hydrogen** (`flash`) for docs/plans · **Flash-Lite** (`flash_lite`) for git | Cost-efficient delegation workflow separating `PLAN.md`/`README.md` updates (`flash`) from git staging & commits (`flash_lite`). |

---

## How Skills Work Together

1. **Before writing PD math or scorecards** -> Run on **Gemini 4 Carbon** using `pd-model-development`.
2. **Before touching PII scrubbing or Gemini API prompts** -> Run on **Gemini 4 Carbon** using `gemini-evidence-extraction`.
3. **Before editing credit policy gates, what-if math, or UI/API payloads** -> Run on **Gemini 4 Carbon** using `credit-decision-guardrails`.
4. **When updating plans/READMEs (`flash` / Hydrogen) or committing to git (`flash_lite`)** -> Follow `docs-and-git-ops`.
