# Verification: four truth-slip fixes (#245)

Date: 2026-12-29. Branch: `work/p2-truth-fixes`, worktree
`/home/oboda/.hermes/cache/scratch/w245`, based on `origin/main` at `9c39e90`.
Deliverables: `report/manuscript.md`, `presentation/defence-sheet.md`,
`presentation/build_deck.py`, rebuilt `presentation/deck.pptx`, evidence rows in
`verification/p2-deck.md` and `verification/p2-defence-sheet.md`.

## Fixes, before and after

### 1. (110) orientation factor marked background theory

`report/manuscript.md` section c, line 31:

- Before: "For (100) the model divides C₂ by 1.68, giving 3.708 × 10⁶ μm/h dry and 9.702 × 10⁷ μm/h wet, leaves B and τ unchanged, and for (110) it multiplies (B/A)₁₀₀ by 1.45 [2], [3]."
- After: "For (100) the model divides C₂ by 1.68, giving 3.708 × 10⁶ μm/h dry and 9.702 × 10⁷ μm/h wet, and leaves B and τ unchanged [2], [3]. The tabulated (110) factor (B/A)₁₁₀ = 1.45 (B/A)₁₀₀ is background theory only and is not implemented. The tool accepts (100) and (111) and rejects (110)."

`presentation/defence-sheet.md`, line 9 and table row 36:

- Before: "Orientation changes only B/A: (B/A)₁₁₁ = 1.68 (B/A)₁₀₀ and (B/A)₁₁₀ = 1.45 (B/A)₁₀₀. Multi-leg recipes chain each leg's thickness into the next."
- After: "Orientation changes only B/A: (B/A)₁₁₁ = 1.68 (B/A)₁₀₀ and (B/A)₁₁₀ = 1.45 (B/A)₁₀₀. The tool implements (100) and (111) and rejects (110), so the 1.45 factor is tabulated background only. Multi-leg recipes chain each leg's thickness into the next."
- Table row before: "§1.2 and §2.1; D04 s16 to s17"
- Table row after: "§1.2 and §2.1; D04 s16 to s17. Implemented for (100) and (111); (110) is background only"

Deck slide 3 bullet (`presentation/build_deck.py` line 420, rebuilt in
`presentation/deck.pptx`):

- Before: "Orientation: (B/A)_111 = 1.68 (B/A)_100 and (B/A)_110 = 1.45 (B/A)_100. B and τ do not change with orientation."
- After: "Orientation: (B/A)_111 = 1.68 (B/A)_100 and (B/A)_110 = 1.45 (B/A)_100. B and τ do not change with orientation. The tool implements (100) and (111) only."

`fabsim/oxidation.py` line 210 rejects any orientation other than `"100"` and
`"111"`, and the suite includes the rejection test. No fabsim code changed.

### 2. 1.7 % corrected to 1.8 %

Arithmetic: (2.85 - 2.80) / 2.85 = 0.0175438, which is 1.754 % and rounds to
1.8 %.

`report/manuscript.md` section e, line 85:

- Before: "With the tabulated τ = 0.37 h the fit returns 2.80 h to 100 nm, 1.7 % below the 2.85 h hand value from the same table row"
- After: "With the tabulated τ = 0.37 h the fit returns 2.80 h to 100 nm, 1.8 % below the 2.85 h hand value from the same table row"

`presentation/defence-sheet.md`, F1, line 63:

- Before: "The report's 1.7 % is a rounding error; 1.75 % rounds to 1.8 % (F1)."
- After: "The report states 1.8 % below the 2.85 h hand value; (2.85 - 2.80)/2.85 = 1.754 % (F1)."

`verification/p2-defence-sheet.md`, row 60:

- Before: "Report says 1.7 %; exact 1.75 % rounds to 1.8 %, audit F1"
- After: "Sheet and report state 1.8 %; exact 1.75 % rounds to 1.8 %, audit F1"

### 3. 5 to 15 % spread labelled inferred

`report/manuscript.md`:

- Line 33 before: "The two sources differ by about 5 to 15% at some temperatures."
- Line 33 after: "The two sources differ by an inferred 5 to 15% at some temperatures; no script computes the range."
- Line 47 before: "the slide 13 table against the slide 16 Arrhenius fits at about 5 to 15%"
- Line 47 after: "the slide 13 table against the slide 16 Arrhenius fits at an inferred 5 to 15%"
- Line 85 before: "This 5 to 15 % spread between the D04 s13 tables and the s16 fits is recorded in §c [3]."
- Line 85 after: "This inferred 5 to 15 % spread between the D04 s13 tables and the s16 fits is recorded in §c [3]."
- Line 128 before: "The D04 s13 table and the s16 Arrhenius fit disagree by about 5 to 15 % at some temperatures"
- Line 128 after: "The D04 s13 table and the s16 Arrhenius fit disagree by an inferred 5 to 15 % at some temperatures"

Deck notes and bullets (`presentation/build_deck.py`, rebuilt in
`presentation/deck.pptx`):

- Slide 3 notes before: "records the 5 to 15 % spread between them."
- Slide 3 notes after: "records the inferred 5 to 15 % spread between them."
- Slide 7 bullet before: "the 5 to 15 % spread between the two sources stays recorded."
- Slide 7 bullet after: "the inferred 5 to 15 % spread between the two sources stays recorded."
- Slide 7 notes after: "the inferred 5 to 15 % spread between them is recorded."
- Slide 12 bullet before: "D04 slide 13 table against slide 16 fit by 5 to 15 %"
- Slide 12 bullet after: "D04 slide 13 table against slide 16 fit by an inferred 5 to 15 %"
- Slide 12 notes after: "the inferred D04 table against fit spread"

`presentation/defence-sheet.md` already labelled the spread inferred at F2; it
is unchanged for this slip. No script computes the range, so the label stays
inferred rather than claiming a calculation.

### 4. Slide 6 GUI dopant-panel caveat

`presentation/build_deck.py`, slide 6 bullet list and notes, rebuilt in
`presentation/deck.pptx`:

- Before: no caveat line; notes ended "python -m fabsim --gui opens a Tkinter window with six input groups and four outputs. The suite has 220 passing tests."
- After bullet: "GUI dopant panel: fixed C_s = 1.3e20 cm^-3 erfc predeposition profile at the last leg temperature, not a two-step Gaussian drive-in."
- After notes: "The dopant panel shows a fixed C_s = 1.3e20 cm^-3 erfc predeposition profile at the last leg temperature, not a two-step Gaussian drive-in. The suite has 220 passing tests."
- Footer after: "Source: report section d; README Tkinter GUI; pytest run in this branch"

The caveat matches `README.md` lines 90-92 and `verification/p2-gui.md`
lines 15-19, which record that the panel uses the fixed C_s = 1.3e20 cm^-3
constant-source erfc predeposition branch and does not plot drive-in Gaussian
profiles.

## Grep sweep

Searched `report/`, `presentation/`, `verification/` and `README.md` (`.md` and
`.py`) for `1.7 %`, `5 to 15`, `(110)` and `1.45 (B/A)`:

- No remaining `1.7 %` claim; the only `1.7` hits in Python are layout widths.
- Every `5 to 15` statement in report, deck and sheet now carries `inferred`.
- No remaining text presents `(110)` as an implemented orientation. The
  remaining (110) mentions in the report section a and constants tables are
  background theory, and the implementation statement points at the tool.
- `verification/p2-defence-sheet.md` row 60 still quoted "Report says 1.7 %";
  updated to the sheet and report wording above. Row 22 gained the
  implementation scope note.

## Checks run

- Rebuild: `uv run python presentation/build_deck.py` from
  `project-fabrication-sim/` printed
  `Wrote .../presentation/deck.pptx with 13 slides`.
- Deck inspection with python-pptx: `slides 13`, `notes 13`, `images 3`.
- Deck text inspection: slide 3 bullet contains "The tool implements (100) and
  (111) only."; slide 6 bullet and notes contain the fixed-C_s erfc caveat;
  slides 3, 7 and 12 label the 5 to 15 % spread inferred.
- Tests: `uv run pytest -q` in `project-fabrication-sim/` gave
  `220 passed in 1.28s`.
- Scope: `git diff --name-only` lists only `claims/mo-truth-fixes.md` (deleted),
  `presentation/build_deck.py`, `presentation/deck.pptx`,
  `presentation/defence-sheet.md`, `report/manuscript.md`,
  `verification/p2-deck.md`, `verification/p2-defence-sheet.md` and this file.
  No fabsim source changed, no PDF changed, and `report/report-submitted.docx`
  is untouched.

## Not verified

- The 5 to 15 % range itself is still inferred from the D04 slides; no script
  computes it and the fix only labels it inferred.
- The deck was checked by reading its shapes and notes with python-pptx, not by
  rendering slides to images.
