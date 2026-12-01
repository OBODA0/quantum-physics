# Project I: carbon dots (EE4005, Fall 2026)

Synthesise carbon dots from household materials, vary one or more synthesis parameters, characterise
the product, and write it up as a three-page RSC paper plus supporting information.

The rules, the deadlines and the gate are in [`../AGENTS.md`](../AGENTS.md). This file is only the
folder map.

```
experiment-plan.md        the plan of record: precursor, method, varied parameter, technique
VERIFICATION.md           what was run, what it proves, what is not verified
literature/
  notes.md                one section per source
  AUDIT.md                every reference and how it was verified
  research/               findings for a single external question
data/<date>-<instrument>/ raw files, photos, log.md for one session
figures/make_*.py         figure scripts; the PNGs are generated, never hand-edited
paper/main.tex            the article (RSC template) and references.bib
paper/tables/*.tex        generated tables, each with a "% source:" line
tools/check_paper.py      the gate
```

Nothing has been decided or measured yet. The next step is the literature survey that chooses the
precursor, the route and the parameter to vary, followed by the TA session in the week of Dec 7.

Gate:

```bash
python3 project-carbon-dots/tools/check_paper.py
```
