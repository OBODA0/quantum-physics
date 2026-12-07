# Brief intake - Assignment 3 (DLS)

Two sources, in the order they arrived.

1. **In-class debrief.** Notebook page `W7 L2 12/10`, transcribed 2026-11-12. It
   defines the interface (five input bullets, three output bullets) and states
   no rubric. Verbatim transcription below.
2. **Canvas item, assignment 3125, "Assignment 3: DLS".** Created
   2026-12-06T20:33:48Z, due 2026-12-09T20:59:00Z, 10 points, `online_upload`.
   https://canvas.agu.edu.tr/courses/741/assignments/3125. Read through the
   Canvas API on 2026-12-07; the record's `posted_at` is `null`, so the posting
   time quoted for it is its `created_at`.

The Canvas item is the graded brief: its two clauses are what the marker scores.
The notebook page is where the interface those clauses refer to is written down,
and it carries no grading of its own.

## Canvas brief, verbatim

> In this assignment you are asked
>
> -(5p)  to present your DLS simulator. Make sure that it contains the whole code and demonstrate the used interface of your simulator you designed in the class,
>
> -(5p) to discuss the following scenario: You are taking DLS measurements of a sample which indicates that the autocorrelation function shifts towards right (to longer durations). What does this mean?

| field | value |
| --- | --- |
| course / assignment | 741 / 3125, "Assignment 3: DLS" |
| URL | https://canvas.agu.edu.tr/courses/741/assignments/3125 |
| created (`posted_at` is null) | 2026-12-06T20:33:48Z = 2026-12-06 23:33 Europe/Istanbul |
| due | 2026-12-09T20:59:00Z = 2026-12-09 23:59 Europe/Istanbul |
| points | 10.0, as 5 + 5 in the text |
| submission | `online_upload`, one uploaded file |
| published | true |

The description ends with one `<img>` element. Its `src` is a Google search
redirect to
`https://www.malvernpanalytical.com/en/learn/knowledge-center/insights/dls-in-30-minutes-qa`
(checked 2026-12-07: resolves 200, title "DLS in 30 Minutes - Q&A | Malvern
Panalytical"). It is not an image file, and the item's API record carries no
attachments field: the description is its only content, and no sentence in it
refers to the link.

### What the Canvas text does not state

Read as the whole description, it names no inputs, no outputs, no report length,
no report structure, no file name, no PS1/PS2 clause, no detector angle, no zeta
potential, and no rubric (the record's `rubric` is null and
`use_rubric_for_grading` is unset; the only grading is the 10 points split 5 + 5).
Anything in this assignment that is not one of the two clauses above therefore
comes from the notebook page, from the course rules, or from assignments 1 and 2,
and is labelled by that source wherever it appears.

## What the brief adds

| addition | consequence |
| --- | --- |
| a hard deadline, 2026-12-09 23:59 local, on a 10-point item | just over three days after the item was created; it is not open-ended |
| clause 1 grades the code appendix and the interface demonstration | R4 was inferred from assignments 1-2; it is now quoted from the brief |
| clause 2 grades one discussion question | new: no artifact in the report answers it (see the map below) |
| "the interface of your simulator you designed in the class" | the notebook page's five inputs and three outputs are the interface a grader will look for, although the brief does not enumerate them |

## What it contradicts

| older statement | now |
| --- | --- |
| `docs/brief_intake.md`: "No Canvas item exists yet" | closed: assignment 3125 was created 2026-12-06T20:33:48Z |
| `docs/brief_intake.md`: R4 and R5 "expected, from assignments 1 and 2" | both are in the brief's words; R5 is narrower (one scenario, not a general account of the outputs) |
| the old `TASK.md` open question, "does it add graded items beyond the five inputs and three outputs?" | it adds two graded clauses and names neither the five inputs nor the three outputs |
| the notebook page: five inputs, three outputs | not contradicted, not repeated: the brief refers to "the interface ... you designed in the class" without a count |

The counts matter downstream: the committed report's §1 attributes "6 Whiteboard
Inputs" and "4 Whiteboard Outputs" to the whiteboard, while the page transcribes
five input bullets and three output bullets. That is a question for `TASK.md`
§ Open questions, not something this file resolves.

## Verbatim transcription of the page

> 1) DLS : Dynamic Light Scattering
> - to detect the size of nano particles
>
> **Zeta potential**
> - measures the surface charge of nano particles
> - those particles experience "thermal motion" -> Brownian motion
>
> [diagram] Laser source -> cuvette (sample containing particles in a solvent) -> detector
> at 178 deg
>
> [plot] photon counts vs t -> auto-correlation: if particle larger -> slower; if particle
> smaller -> faster
>
> [plot] Number/Intensity vs size -> size distribution -> PDI; if PDI < 0.2
>
> **Simulation task(s): design a DLS simulator**
>
> Inputs:
> - select solvent (water, ethanol)
> - aggregation parameters
> - refractive index of the particle
> - size of the particle
> - temperature
>
> Outputs:
> - auto correlation function (x axis log), include photon count/t
> - size distribution [Number, Intensity]
> - PDI

## Readings that are not certain from the photo

| item | transcription | status |
| --- | --- | --- |
| detector angle | `178 deg` | uncertain: could be 173 or 179. Commercial backscatter instruments use 173 deg. The simulator defaults to 173 deg and the angle is a CLI input; the report must state which was used. The Canvas brief states no angle. |
| autocorrelation x axis | `(x axis log)` | uncertain: could read `size axis log`. In DLS the correlation x axis is delay time, normally log-spaced; that is the physical reading. |
| waveform annotation | `include photon count/t` | uncertain print; photon counts vs t is the trace drawn on the page, so that is the reading. |
| PDI threshold | `if PDI < 0.2` | transcribed as written. ISO 22412 treats < 0.05 as monodisperse and < 0.2 as the usual acceptance limit. |
| zeta potential | separate bullet | listed as a concept (surface charge), not as a simulator output. The Canvas brief does not ask for it (read 2026-12-07), so it is not built. |

## Requirement map, restated against the two graded clauses

The brief grades two things: 5 points for presenting the simulator with its whole
code and demonstrating the interface designed in class, and 5 points for
discussing the rightward shift of the autocorrelation function. The map is
restated against those two clauses; nothing is claimed as graded that the brief
does not word.

| # | ask as the graded text words it | artifact in this repo | status |
| --- | --- | --- | --- |
| C1a | "present your DLS simulator. Make sure that it contains the whole code" | committed PDF §3 and Appendix A: all 12 `dlssim/` modules plus `tables.py` and `generate_pdf_report.py` | done |
| C1b | "demonstrate the used interface of your simulator you designed in the class" | committed PDF Figure 1 (CLI session capture), Figure 2 (GUI capture), Figure 3 (four-panel dashboard) | done |
| C2 | "discuss ... the autocorrelation function shifts towards right (to longer durations). What does this mean?" | committed PDF Figures 4-5 show faster decay at 20 nm than at 120 nm and the aggregation slow shoulder; no passage answers the scenario | open, issues #43 and #44 |

The five provisional requirements, and where each now lands:

| # | provisional ask | basis | lands as |
| --- | --- | --- | --- |
| R1 | design a DLS simulator | notebook page; also the premise of clause 1 | graded through C1a and C1b |
| R2 | solvent, aggregation, particle RI, size, temperature inputs | notebook page only | supporting evidence: this is the interface C1b asks to be demonstrated; the brief does not enumerate it |
| R3 | autocorrelation + photon trace, number/intensity distributions, PDI | notebook page only | supporting evidence for C1a; the autocorrelation is also the object of C2 |
| R4 | screenshots for varying parameters + code appendix | was inference from assignments 1-2 | graded: C1a ("whole code") and C1b ("demonstrate") |
| R5 | explanation of what the outputs mean | was inference | graded, but only as C2: one scenario, not a general explanation of every output |

R2 and R3 are not dropped from the work because the brief does not name them;
they are what the simulator presents, and C1b points at exactly that interface.
They are not graded asks in their own right, and the report should not claim
they are the brief's words.

## Constraints carried from the course

- PS1: a hallucinated or irrelevant reference scores 0 for the whole assignment.
  Every citation resolves before it ships; see `docs/research/reference_audit.md`.
- PS2: one PDF, with figures, tables, references and the code appendix inside it.

Neither clause is in the description of assignment 3125. Both are in the Canvas
descriptions of the earlier assignments, 960 and 1384, where the first is
numbered only "PS:" and the second "PS2: Upload a single pdf file"; this file
keeps the repo's PS1/PS2 labels. The Canvas item's submission type
(`online_upload`, one file) is consistent with PS2 but is not the same statement,
and assignment 3125 carries no PS text of its own.
