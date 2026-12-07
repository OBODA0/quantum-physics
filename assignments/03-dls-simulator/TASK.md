# Assignment 3 - DLS simulator (working spec)

Course: EE4005 Nano/Micro-Scale System Design.
Brief sources: Canvas assignment 3125, "Assignment 3: DLS", created 2026-12-06T20:33:48Z,
due 2026-12-09T20:59:00Z (2026-12-09 23:59 Europe/Istanbul), 10 points,
https://canvas.agu.edu.tr/courses/741/assignments/3125; and the in-class debrief 2026-11-12
(notebook page `W7 L2 12/10`). Both are transcribed and reconciled in
`docs/brief_intake.md`, which is the requirement of record.

## Scope

A dynamic light scattering simulator that takes the inputs named in class (solvent,
aggregation, particle refractive index, size, temperature) and produces the outputs named
in class (autocorrelation on a log axis with the photon trace, number and intensity size
distributions, PDI), plus the submission report that presents and measures it.

The Canvas brief grades two clauses, 5 points each: present the simulator with its whole
code and demonstrate the interface designed in class; and discuss what a rightward shift of
the autocorrelation function to longer durations means. The simulator exists to satisfy the
first clause; the discussion is the second clause's only subject.

## Status

| item | state |
| --- | --- |
| package, CLI, GUI | done |
| physics tests (18) | done |
| inversion of the correlation curve | done |
| provenance and model docs | done |
| reference audit (10 entries) | done |
| report pipeline: figures, tables, numbers, PDF | done |
| gates: `check_pdf`, `check_numbers`, `tools/check_all` | done |
| `VERIFICATION.md`, `report/README.md` | done |
| reconcile with the Canvas brief | done 2026-12-07, `docs/brief_intake.md` |
| clause 1: whole code, interface demonstrated | done: Appendix A, Figures 1-3 |
| clause 2: the rightward shift discussed | open: issues #43 and #44 |

## Inferences (not the brief's words)

- The code appendix and the screenshots were an inference from assignments 1 and 2 until
  2026-12-07; the Canvas brief now asks for them in its own words ("contains the whole
  code", "demonstrate the used interface"), C1a and C1b in `docs/brief_intake.md`. The
  report's general explanations of what each output means stay inference: the brief grades
  one scenario (C2), not a general account.
- Log axis on the autocorrelation means log delay time.
- PDI uses the ISO 22412:2025 definition, `PDI = 2 mu2 / Gamma^2`.
- The detector angle is a choice: the report uses 173 deg everywhere and quantifies the
  178 deg reading of the page (0.17 % on every diameter, Table 9 of the report).
- **The width and shape of the size distribution are treated as a sixth input.** The page
  names five inputs; without a width there is no intensity distribution and no non-zero PDI,
  so the width is a derived requirement, listed here rather than attributed to the page.

## Report

`report/Assignment_3_DLS_Simulator_Report.pdf`, 50 pages as committed (`pdfinfo`,
2026-12-07). Its §3 and Figures 1-3 present the simulator and demonstrate the CLI, the GUI
and the dashboard; Appendix A embeds the whole source: all 12 `dlssim/` modules plus
`tables.py` and `generate_pdf_report.py`. `VERIFICATION.md` records a 66-page build on
2026-11-15, so the 50-page committed file is not the artifact that record describes.

`report/README.md` describes a different, 66-page build (10 figures, 13 tables, §1 "What was
asked"); the committed file has 5 figures and its §1 is "Executive Summary & Classroom
Debrief Alignment". Which build is the submission is open question 4.

## Open questions

1. "Contains the whole code": Appendix A embeds the source inside the PDF, and Canvas takes
   one `online_upload`. Does the PDF with Appendix A satisfy the clause, or does the grader
   expect a source archive as the uploaded file? Not guessed; the two are different uploads.
2. "Demonstrate the used interface": Figures 1-3 are captures of a CLI session, the GUI and
   the dashboard. Is a capture a demonstration, or is a recorded or live demonstration
   expected?
3. The Canvas description ends with one `<img>` that points, through a Google redirect, at
   Malvern Panalytical's "DLS in 30 Minutes - Q&A". No sentence refers to it. Is that page
   an expected source? It is not cited until this is answered: PS1 scores the assignment 0
   for a reference that does not resolve or is irrelevant.
4. Report build: the committed PDF is 50 pages (`pdfinfo`) but `VERIFICATION.md` records a
   passing `check_pdf` on a 66-page build, and `report/README.md` still describes that build
   (10 figures, 13 tables, §1 "What was asked"). The committed file has 5 figures and its §1
   is "Executive Summary & Classroom Debrief Alignment", attributing "6 Whiteboard Inputs"
   and "4 Whiteboard Outputs" to the whiteboard, while the notebook page has five input
   bullets and three output bullets and this file derives the distribution width as a sixth
   input. Which build is the submission, and does the PDF's §1 count ship as written?
5. Zeta potential: listed on the page but not as an output; Canvas does not mention it. It
   needs a different technique (electrophoretic light scattering), so it is out of scope
   unless asked.
6. Angle: 173 deg is used in every figure and table; 178 deg is quantified in Table 9, and
   the Canvas brief states no angle. If a marker's answer key states one, change
   `ANGLE_DEG` in `report/cases.py` and rebuild.
