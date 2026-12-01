---
name: literature-survey
description: Find, read and audit the sources that decide the synthesis and carry the paper.
---

# Literature survey

Carbon dots have a large, uneven literature. This skill is how a source gets from a search result
into `paper/references.bib`, and how the experiment is chosen from it. The rule in AGENTS.md applies
throughout: a reference ships only when it resolves, was read at least to its abstract, and has a row
in `literature/AUDIT.md`.

## When to use

- Choosing the precursor, the synthesis route, the varied parameter, or the characterisation.
- Putting a value, a mechanism or a claim into the introduction, methods or discussion.
- Reviewing a teammate's paragraph that carries citations.

## What the survey has to answer

Answer these as questions in `literature/notes.md`, one section per source, before the plan is
written. Do not answer them from memory.

1. Which household precursors are documented, and with what yields or emission colours?
2. Which routes work without a lab: microwave, hot plate or oven, hydrothermal, reflux? What does
   each need (vessel, temperature, time, pressure)?
3. Which parameters are known to move the emission: precursor ratio, time, temperature, pH, dilution,
   solvent, surface passivation?
4. What does each characterisation actually show, and what does it not show? Absorption edge, PL
   peak and excitation dependence, DLS diameter, XRD phase and crystallite size.
5. Which of those claims does our available instrument set support, given at most two TA sessions?

## How a source is recorded

Three artefacts per source, in this order:

1. `literature/notes.md` — full citation, DOI, the exact query that found it, one paragraph on what
   it reports, one line on what it does not.
2. `literature/AUDIT.md` — the row: bib key, resolving service, what was read, the sentence it
   supports, date.
3. `paper/references.bib` — the entry, with DOI.

Order matters. A bib entry with no audit row makes the gate fail, and that is the point.

## Verification

- Resolve the DOI: `curl -sI https://doi.org/<doi>` should redirect to the publisher, or
  `curl -s https://api.crossref.org/works/<doi>` returns the record. A DOI that resolves to a
  different title than the one you recorded is a broken citation, not a typo to leave in.
- Read the abstract at minimum. If the sentence you attach needs a number, read the section that
  reports it, not the abstract.
- A review is fine for mapping the field. A number comes from the paper that measured it.
- Check the material: a graphene quantum dot paper is not a carbon dot paper unless the text says so.

## Pitfalls

- A review cited for a number it does not report, because the number was in a paper the review cites.
- A dead or hijacked DOI that still renders a page.
- An author list or a year copied from a reference manager entry that was already wrong.
- "Several studies show" with one study, or none.
- A mechanism taken from a commercial blog and dressed as a citation.

## Verify

`python3 project-carbon-dots/tools/check_paper.py` checks 3 and 4: every cited key exists, every
entry has a DOI or URL and an audit row. The gate cannot check that the source says what you claim;
that is the reading, and only you can do it.
