---
name: change-scope
description: Keep each change to one purpose
altered: true
based-on: lauren-tan poteto-help + teach + principle-migrate-callers-then-delete-legacy-apis + principle-exhaust-the-design-space + mattpocock writing-shape
altered-on: 2026-11-23
changes: dropped vendor and PR wording
---

> **This repo.** Skills are plain markdown in `skills/<name>/SKILL.md`; "read and follow skill X"
> means open that file. The plan is `project-carbon-dots/experiment-plan.md`, the write lock is a
> file in `claims/`, and evidence is a raw file in `data/` or the gate output.

# Keep each change to one purpose

- When work exposes a bad check, a bad skill or a bad rule, fix it in its own change. Never inside the feature that exposed it.
- If nothing external depends on the old API, delete it in one wave. No compatibility layer for callers you control.
- Reuse before you duplicate. Read the existing components; never inline a copy.
- Every item in a spec must be justified by the problem. Cut what does not earn its place, including options and increments.
- When a design choice is genuinely open, build two or three competing versions and compare, instead of arguing in the abstract.
- Scaffold first: whatever helps every later phase (checks, types, fixtures) goes before the feature.
