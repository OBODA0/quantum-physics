# Project II: a simulation tool (fabrication half)

EE4005 Fall 2026-2027, **Project II**, 20/20 of the course weight split into three graded parts.
Canvas course 741. Brief: `Fab/EE 4005 Project II.pdf` on Alfred.

| Part | What | Weight | Due |
|---|---|---|---|
| 1 | Topic and plan, Canvas text entry (assignment 2844) | 2/20 | **2026-12-13 23:59 +03** |
| 2 | Intermediate report, page limit 10, no template (2845) | 8/20 | **2026-12-20 23:59 +03** |
| 3 | Presentation, 15 min, all members (2846) | 10/20 | week of **2027-01-04** |

The report is scanned by an AI-detection tool: **over 30 % AI use costs 50 % of its grade.**

## State on 2026-12-07

- **No topic is chosen yet.** That is the first ticket on the map, and everything downstream waits on
  it: the package name, the physics kernel, the parameter set and the figures.
- Nothing is built. This folder holds this file, `VERIFICATION.md` and `plan.md`; there is no package,
  no data and no report yet.
- The repository's ledger for this effort is the wayfinder map on GitHub issues, labelled
  `wayfinder:map` and `effort:p2-fabrication`. The board is a mirror of it.

## What exists elsewhere that this effort may use

| Asset | Path | Use |
|---|---|---|
| Oxidation digest: Deal-Grove, Arrhenius tables, the 1.68 (111)/(100) factor | `~/MAIN/.../Study/Fab/Digest 04 Oxidation.md` | constants and hand checks |
| Dopant digest: D0/E_A, erfc table, predep and drive-in cases | `Study/Fab/Digest 05 Dopant introduction.md` | constants and hand checks |
| Lithography digest: Rayleigh, DOF, MTF, PSM, resist numbers | `Study/Fab/Digest 03 Lithography.md` | constants and hand checks |
| ICW #4, scored 100/100: a ten-part predep + drive-in process design | `Fab/ICW/ICW4.docx` | the team already owns this hand calculation |
| Deck 06, thin film deposition | Canvas file 63929, no vault digest | deposition topic only |
| Reference book the instructor follows | Plummer, Deal & Griffin, *Silicon VLSI Technology*, Prentice Hall 2000; free from the authors at `plummergriffinbook.stanford.edu/previous_book` | citations and model provenance |
| Harness pattern: uv package, CLI, Tkinter GUI, pytest, reportlab | `assignments/01`-`04` | structure to copy, not content |

`assignments/` is finished, separately graded work. Nothing here is copied into it, and nothing in it
is extended for this project.

## Folder map

```
project-fabrication-sim/
  README.md         this file: the brief, the state, what exists elsewhere
  VERIFICATION.md   what was run, what it proves, what is not verified
  plan.md           plan of record: topic, kernel, parameter set, dates
```

Folders for the tool, the data, the figures and the report are created by the ticket that first
needs them, so the tree never carries an empty placeholder.
