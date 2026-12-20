---
name: grill-with-docs
description: A relentless interview to sharpen a plan or design, which also writes the docs (ADRs and glossary) as it goes. Use when a topic, scope or design decision is still open.
---

> **This repo.** Tool-agnostic port of Matt Pocock's `grill-with-docs` skill. Skills are plain
> markdown in `skills/<name>/SKILL.md`; "read and follow skill X" means open that file and act on it.
> Nothing here requires a specific agent product. The terms and decisions it settles live in
> `GLOSSARY.md` and `docs/adr/` at the repository root.

Read and follow `skills/domain-modeling/SKILL.md` first: it is the discipline this interview runs on.



## The interview

- Fix the destination and scope first: what does done look like, and is this the whole effort or one phase? Every question carries your recommended default so a one-word answer settles it.
- Then fan out breadth-first over the whole space: surface the open decisions and the first steps takeable now. Ask one round per message — numbered, independently answerable.
- HITL: the user speaks for themselves. Never answer your own questions or resolve a human decision on their behalf.
- Plain wording: when the owner says a question is unclear, restate it as a concrete miniature exchange (who says what to whom) instead of re-explaining the abstraction, then re-ask. Never use issue numbers as shorthand with the owner — identify prior work by what it is ("the page that shipped tonight"), not by its tracker number.
- Respect the last-round signal: when the owner says this should be the final questions, collapse the remaining uncertainty into at most one genuinely blocking question with a recommended default; settle reversible details yourself and note what stays open.
- The interview ends at a proposed direction, not at implementation. Do not turn answers into a build or dispatch tickets until the owner explicitly approves the direction; only then hand the settled outcome to the tracker as `wayfinder:`-labelled issues and sub-issues. A direct request to break the steps into sub-issues and hand them out is that approval; in the same move file the map and its children and start the unblocked lanes — filing and ending the turn with them merely queued is not handing them out. Sequence lanes that edit shared files instead of running them in parallel.
- Write the domain docs as terms resolve: update `GLOSSARY.md` inline when a term settles; offer an ADR only when the decision is hard to reverse, surprising without context, and a real trade-off. Keep `GLOSSARY.md` free of implementation details.
- If the work is larger than one agent session, hand the settled destination to `skills/wayfinder/SKILL.md`: chart the map, then re-interview breadth-first for the frontier.
