---
name: pr
description: Write a PR body a teammate can review without opening the branch.
---

# PR body

Short and factual. Under 300 words. Four parts, in this order.

```markdown
## What
One paragraph: what this branch does, and the claim file it closes.

## Evidence
The gate output, pasted. If a measurement is involved, the session log path and the raw file
path. If the paper changed, the page count and the Overleaf URL from the last compile.

## Numbers
Every number this PR adds, and its source: `data/2026-12-09-pl/S1.csv`, or
`figures/make_pl.py`, or the reference the value came from.

## Not verified
What you could not check, in one line each. "Page count from the Dec 9 compile, not re-run after
the caption edit." "Reference 7 resolved but read only to the abstract."
```

No screenshots as evidence where a command output exists. No "minor fixes". If the body needs two
reasons, it is two PRs.

## Verify

A reader can decide approve or block from the body, the diff and the gate output alone.
