---
name: docs-and-git-ops
description: >-
  Use this skill whenever updating PLAN.md, README.md, documentation, changelogs,
  or performing routine git status, staging, and commit workflows so they are
  delegated to simple/fast models instead of heavy reasoning models.
---

# Lightweight Docs, Planning & Git Operations Skill

Follow the user's compute-efficiency mandate: **never burn heavy reasoning model quota on routine markdown updates or git commit plumbing when a fast model suffices.**

## Delegation Procedure

1. **When to Delegate**
   - Updating checkboxes, milestones, or scope revisions in `PLAN.md`.
   - Writing or refreshing `README.md`, `SKILLS.md`, setup guides, or API usage examples.
   - Inspecting `git status` / `git diff --stat`, staging clean file sets, and creating conventional git commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`).

2. **How to Invoke**
   - Call `invoke_subagent` with:
     - `TypeName: "self"`
     - `Model: "flash"` (or `"flash_lite"` for trivial single-file edits or git commits)
     - `Role`: e.g. `"Docs and Git Maintainer"`
     - `Prompt`: Provide exact facts/changes completed, files to update, and commit scope so the subagent does not need broad codebase exploration.

3. **Commit Hygiene Rules**
   - Verify `.env`, raw PII samples, and large binary artifacts (`*.joblib`, `*.pkl`) are excluded before staging.
   - Keep commits atomic and descriptive of *why* the change solves the credit risk problem.
