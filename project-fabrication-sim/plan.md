# Plan of record — Project II

The brief is `EE 4005 Project II.pdf` (Canvas file 63893). This file states what is fixed, what is
open, and where each open question is worked. It is updated by the ticket that changes a decision,
never ahead of it. The ledger of tickets is the wayfinder map labelled `effort:p2-fabrication`.

## Fixed by the brief

- The deliverable is **a simulation tool of our own making** plus a study run with it, on a topic
  related to the capsule. The topic is ours to choose; no approval step is stated, only the Canvas
  plan submission.
- **Group of two or three.** Ours is two: Mohamed Oboda (2111011090), Mert Solmaz (2311011039).
- The **report** is at most 10 pages, has no template, and must carry: theoretical background;
  application area; the physical/mathematical model(s); simulation methods in detail; preliminary
  results for **at least two** parameters/conditions/materials; references cited in the text.
- The **presentation** is 15 minutes, all members speak, and must include results for **at least
  five** parameters/conditions/materials, interpreted against the theory, with a comparison to a
  hand calculation where one applies.
- The report is scanned by an AI-detection tool; **over 30 % costs 50 % of the grade**.

## Decided

- **Topic and the tool's scope** — closed 2026-12-19. *Silicon Thermal Oxidation and Two-Step Dopant
  Diffusion (Thermal-Budget) Simulator*: Deal–Grove oxidation (single and dry–wet–dry sequences,
  Arrhenius B and B/A, 1.68 orientation factor, 0.44/0.56 consumption), two-step dopant diffusion
  (erfc predeposition → Gaussian drive-in, junction depth against C_B), and thermal-budget tracking
  √(Dt) across steps. One integrated tool, two kernels, one wafer stack. Python 3 (NumPy,
  Matplotlib), CLI for sweeps and export, Tkinter GUI, pytest. Submitted plan:
  `topic-plan.docx`; Canvas 2844 graded **2/2** on 2026-12-14.
- **The parameter set** — fixed by the submitted plan, six: T; t and the step sequence; ambient
  (dry O₂ / wet H₂O); orientation (100)/(111); species (B, P, As) and C_B; initial oxide x_i (τ).
  The report's two preliminary results are the oxidation temperature/ambient curves and the two-step
  diffusion profiles; the presentation carries all six.

## Open questions

Each is a ticket on the map. Nothing downstream of a question is built before it closes.

1. **AI clause working rule — closed 2026-12-20 (#67).** The report draft is written by the agent in
   IEEE format; the two students review it, change sentences and humanize; every accessible detector
   is run before upload — under 30 %, working target ≤ 15 %.
2. **Report structure and build chain — closed 2026-12-20 (#74).** IEEE numbered citations and
   section order; a clean two-column Word file if the IEEE template converts cleanly, and the `.docx`
   is graded. Length stays flexible at 6–10 pages (6, 7, 8, 9 all fine), and the page budget shifts
   freely. No per-section owners — everyone works on everything. The agent writes the complete report
   (full text, no gaps or placeholders, not a skeleton draft); the two students review, edit and
   humanize it. Build chain: markdown or LaTeX source → `.docx` built by script → page count from a
   PDF export. Two figures (oxidation curves; diffusion profiles) and two tables (analytic vs tool;
   parameters) sit inline in § e; no code appendix, the code lives in the repo.

## What a number in this project must be able to say

Four kinds of number appear and they are never mixed in one sentence:

| Kind | Example | How it is produced |
|---|---|---|
| model output | an oxide thickness from Deal-Grove at 1000 C for 30 min | the tool, with the constants and their source named |
| closed-form check | the same thickness from the analytic expression, by hand | a test in the suite, or a table column |
| literature constant | `B/A` for (100) dry at 1000 C | a cited source, spot-checked against the deck's table |
| measured | nothing, unless something is measured | not applicable here |

## Dates

| Date | What |
|---|---|
| 2026-12-09 23:59 | Assignments 3 and 4 are due — separate efforts, and they own this week |
| 2026-12-13 23:59 | Topic plan submitted on Canvas (2844) |
| 2026-12-19 to 12-20 | agent drafts the report in IEEE format (#67); the two students review, edit and humanize; detectors run before upload |
| 2026-12-20 23:59 | Intermediate report submitted (2845) |
| week of 2026-12-21 | Project I paper is due — a different effort, and it owns that week |
| week 13 of term | Project II interview |
| week of 2027-01-04 | Project II presentation (2846) |
