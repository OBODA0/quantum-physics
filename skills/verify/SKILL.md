---
name: verify
description: The gate that decides whether this repository's work is done, and what it cannot prove.
---

# Verify

Run the gate, then look at the artefact yourself. The gate is one command; the reading is the part it
cannot do.

```bash
python3 project-carbon-dots/tools/check_paper.py
```

It prints one line per check with `ok` or `FAIL`, and exits non-zero if anything failed.

| Check | What it proves | What it does not |
|---|---|---|
| placeholders | no `⟨FILL⟩`, `⟨MEASURE⟩` or `TODO` is left in `paper/` or `literature/` | that a filled value is correct |
| abstract | at most 50 words | that it says anything |
| citations | every `\cite` key exists in the bib | that the citation supports the sentence |
| bib entries | DOI or URL present, audit row exists | that the DOI resolves: you checked that |
| sections | the six required headings exist | that a section has content |
| tables | every generated table names an existing source file | that the number came from that file |

## Order

1. `git pull`, `git status` clean.
2. Run the gate.
3. Compile on Overleaf after the last edit. Record page count and URL in `VERIFICATION.md`.
4. Open the downloaded PDF and read the three pages at 100 %: figures legible, references complete,
   no stray placeholder, no line running off the page.
5. Write the `VERIFICATION.md` entry: date, commit, commands, their output, what is not verified.

## Never

- Report "verified" from a read-through of the source.
- Report a page count from an old compile.
- Weaken a check to make it pass. Report the finding instead.
- Say a figure is correct without opening the image.

A check you have never seen fail proves nothing: break one on purpose once, in a scratch branch, and
watch the gate catch it. `skills/verify-can-fail/SKILL.md` is the longer version.
