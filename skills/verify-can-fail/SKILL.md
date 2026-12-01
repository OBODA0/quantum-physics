---
name: verify-can-fail
description: A check you have never seen fail proves nothing
altered: true
based-on: lauren-tan create-formal-verification-skill (pstack, commit 7a58391)
altered-on: 2026-11-23
changes: dropped the TLA+/Lean default, the project-local skill packaging and every tool reference; folded in the replay rule from statechart
---

> **This repo.** Skills are plain markdown in `skills/<name>/SKILL.md`; "read and follow skill X"
> means open that file. The plan is `project-carbon-dots/experiment-plan.md`, the write lock is a
> file in `claims/`, and evidence is a raw file in `data/` or the gate output.

# A check you have never seen fail proves nothing

- Choose what to check by harm per unit of coverage, not by what is easiest to check.
- Before trusting a check, watch it **fail** on a deliberately broken copy of the thing it guards. Pass, then fail, then pass again.
- A rule or config that never fails on a violation is worthless. It is decoration.
- Never weaken the check, the bound or the property to make it pass. Never change product code to satisfy a check the user did not ask you to change: report the finding.
- A model's verdict is not a finding. Replay each bug path it reports against the real artifact before you act on it.
- State, in one plain sentence each: what the check covers, under which assumptions, and what it does not cover.
- Give one command that reruns it, and run that command once exactly as the next agent would.
- Before handing over an artifact you produced (a document, a report, a chart, a build), read or render it yourself. Never report as done anything that still waits on a human.
- Never state a number, a state or a result you did not observe.
- Never trust your own memory for a fact you can read: cite the file, the command output or the source you actually saw.
- Every count, tree or measurement you publish must be true at the change that lands it, and must carry the command that regenerates it.
