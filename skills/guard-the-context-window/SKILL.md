---
name: guard-the-context-window
description: Keep a session's context lean: size phases, cap scope, route bulk into workers, and keep summaries in the main thread instead of raw payloads. Use when context is filling up or before fanning out work to subagents.
---

> **This repo.** Tool-agnostic port of the owner's `pstack/principle-guard-the-context-window`. Skills
> are plain markdown in `skills/<name>/SKILL.md`; "read and follow skill X" means open that file. An
> orchestrator here is the main session or any worker that fans out sub-work — both read this before
> dispatching.


# Guard the Context Window

**Why:** Context overflow degrades reasoning quality, creates compression artifacts, and halts progress.

**Pattern:**
- **Size phases and cap scope.** Limit files per phase, set turn budgets, account for mechanism costs.
- **Never grep a home or profile tree whole.** `grep -rIl <token> ~/.hermes` pulls `state.db` dumps, `*_cache.json`
  and provider catalogs into the transcript — one such grep put a ~300 KB state file in front of the model and the
  tokens cannot be reclaimed. Grep named files (`config.yaml`, `plugins/*/__init__.py`, `cron/jobs.json`) or add
  `--exclude-dir=cache --exclude-dir=state --exclude-dir=sessions`, and when you already know which file holds the
  answer, take it with a bounded `read_file` offset/limit instead of a search.
