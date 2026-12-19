---
name: docs-and-git-ops
description: >-
  Use this skill whenever updating PLAN.md, README.md, documentation, changelogs,
  or performing routine git status, staging, and commit workflows so they are
  delegated to simple/fast models instead of heavy reasoning models.
---

# Lightweight Docs, Planning & Git Operations Skill

Follow the user's compute-efficiency mandate: **never burn heavy reasoning model quota on routine markdown updates or git commit plumbing when a fast model suffices.**

## Specific Model Delegation Table

| Routine Task | Specific Model | `invoke_subagent` Setting |
| :--- | :--- | :--- |
| **Plans & Docs** (`PLAN.md`, `README.md`, `SKILLS.md`, changelogs, runbooks) | **Gemini 4 Hydrogen** | `TypeName: "self"`, `Model: "flash"`, `Role: "Docs and Plan Writer"` |
| **Git & Repo Hygiene** (`git status`, `git diff`, staging files, conventional `git commit`, trivial formatting) | **Flash-Lite** | `TypeName: "self"`, `Model: "flash_lite"`, `Role: "Git Commit Runner"` |

## Delegation Procedure

1. **Never use Hydrogen/`flash` or `flash_lite` to write core Python logic, PD math, or guardrail tests** — keep all coding and modeling strictly on **Gemini 4 Carbon**.
2. **For Plan / README updates**: Invoke a `Model: "flash"` subagent with the exact facts/checkboxes to update.
3. **For Git commits**: Invoke a `Model: "flash_lite"` subagent with the exact files to stage and commit scope.

3. **Commit Hygiene Rules**
   - Verify `.env`, raw PII samples, and large binary artifacts (`*.joblib`, `*.pkl`) are excluded before staging.
   - Keep commits atomic and descriptive of *why* the change solves the credit risk problem.
