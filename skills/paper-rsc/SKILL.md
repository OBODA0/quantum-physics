---
name: paper-rsc
description: Write and build the three-page RSC paper without breaking the template or the page limit.
---

# The paper

RSC (Royal Society of Chemistry) template, built on Overleaf, three pages maximum for the main
article, plus a supporting-information document with no page limit. There is no TeX on Alfred, so the
PDF is built on Overleaf and downloaded into `paper/`.

## The shape the brief asks for

Title, abstract (max 50 words), introduction, experimental methods, results and discussion,
conclusions, references. Every section is required; the gate checks the headings.

- **Introduction**: why carbon dots, what is known about the parameter you vary, what this paper
  reports. One paragraph of context, one of gap, one sentence of aim.
- **Experimental methods**: precursor and supplier, synthesis route with every setting, purification,
  sample labels, each instrument and the settings used, analysis method. Enough that someone could
  repeat it in a kitchen.
- **Results and discussion**: one subsection per measurement, each with the figure or table, the
  number, and what it means. Then the parameter effect, then the mechanism. Put the mechanism
  statement here, not in the conclusion.
- **Conclusions**: what was made, what changed with the parameter, what is not established.

## Workflow

1. Keep `paper/main.tex` and `paper/references.bib` in this repository. Overleaf is the build host,
   not the source of truth; paste from git, never edit only in the browser for a day's work.
2. Create the Overleaf project from the RSC template the course points at. Do not edit the class
   file, the margins or the font size to make room.
3. Generate tables and figures from committed scripts into `paper/tables/` and `figures/`, then
   `\input` and `\includegraphics` them.
4. Compile. Download `main.pdf` into `paper/`. Record the page count and the Overleaf URL in
   `VERIFICATION.md`.
5. Run the gate before you ask anyone to read it.

## Three pages is a discipline, not a typesetting problem

The main article carries only what supports the claim: the synthesis, the one parameter study, the
mechanism, the conclusion. Full spectra, calibration, repeats, extra samples and failed runs go to
the supporting information, where they are still cited and still required.

Cut a sentence, a figure or a table. Never shrink the font, the margins or the caption size, and never
move a required section to the SI.

## Figures and tables

- 300 dpi, width set in the document, no title inside the image; the caption carries it.
- Axis labels with units, ticks that can be read at print size, no gridlines that compete with the
  data, colour that survives greyscale.
- Script generated, committed script, no hand-edited PNG.
- Table captions above, figure captions below. Numbers with their uncertainty and their unit.
- Every figure and table is cited in the text as Figure N or Table N, in order.

## Language

Past tense for what was done, present tense for what is true. No "we believe", no "it can be seen
that", no "very". `skills/unslop/SKILL.md` applies to every paragraph. Do not describe the paper's
own structure ("in this section we will...").

## Pitfalls

- Abstract over 50 words. It is counted by the gate.
- New results first appearing in the conclusion.
- A reference in the text that is not in the bibliography, or a bibliography entry never cited.
- An axis with no unit, or a wavelength in nm in the text and in m in the figure.
- A page count from an old compile. Recompile after the last edit.
- Editing the RSC class file and then wondering why the submission looks different.

## Verify

`python3 project-carbon-dots/tools/check_paper.py` for placeholders, abstract length, citations,
audit rows, sections and table provenance. Then open the built PDF yourself: three pages, every
figure legible, the references page complete. Record both in `VERIFICATION.md`.
