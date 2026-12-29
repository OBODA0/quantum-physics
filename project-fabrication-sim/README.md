# Project II: a simulation tool (fabrication half)

EE4005 Fall 2026-2027, **Project II**, 20/20 of the course weight split into three graded parts.
Canvas course 741. Brief: `Fab/EE 4005 Project II.pdf` on Alfred.

| Part | What | Weight | Due |
|---|---|---|---|
| 1 | Topic and plan, Canvas text entry (assignment 2844) | 2/20 | **2026-12-13 23:59 +03** |
| 2 | Intermediate report, page limit 10, no template, **.docx only**, group upload (2845) | 8/20 | **2026-12-20 23:59 +03** |
| 3 | Presentation, 15 min, all members, pdf or pptx (2846) | 10/20 | **2027-01-05 23:59 +03** (week of 4 Jan) |

The report is scanned by an AI-detection tool: **over 30 % AI use costs 50 % of its grade.**

**Working rule (#67, 2026-12-20):** the agent drafts the whole report in IEEE format; the two
students review it, change sentences and humanize; every accessible detector runs before upload —
all under 30 %, working target ≤ 15 %.

**Report plan (#74, 2026-12-20):** IEEE numbered citations and section order; the graded file is
`.docx`, with a clean two-column Word file if the IEEE template converts cleanly. Length is flexible
at 6–10 pages (6, 7, 8, 9 all fine), and the page budget shifts freely. No per-section owners —
everyone works on everything; the agent writes the complete report (full text, no gaps or
placeholders, not a skeleton draft), and the two students review, edit and humanize it. Build chain:
markdown or LaTeX source → `.docx` built by script → page count from a PDF export. Two figures
(oxidation curves; diffusion profiles) and two tables (analytic vs tool; parameters) are inline in
§ e; no code appendix — the code lives in the repo.

## Live state

Status is not snapshotted here — it goes stale. Read it where it lives:

- the wayfinder map on GitHub issues, `work:map` + `effort:p2-fabrication` (major issue #61), and its
  board (GitHub Project 6);
- `plan.md` for the decided topic and the open questions, `VERIFICATION.md` for what was run;
- Canvas course 741, assignments 2844 (Topic), 2845 (Intermediate report), 2846 (Presentation).

## Folder map

```
project-fabrication-sim/
  README.md          this file: the brief, the folder map, what exists elsewhere
  VERIFICATION.md    what was run, what it proves, what is not verified
  plan.md            plan of record: decided topic, open questions, dates
  topic-plan.docx    the plan submitted on Canvas 2844 (graded 2/2, 14 Dec 2026)
  topics.md          the 61-candidate long list the topic was chosen from (PR #146)
  pyproject.toml     uv project, package metadata, scripts, pytest settings and dependency groups
  uv.lock            frozen dependency lock for clean-environment runs
  constants.md       constants table and closed-form checks copied from research/p2-constants
  references.md      report references table copied from research/p2-references
  fabsim/            package: oxidation and dopant kernels, formatters, CLI and Tkinter GUI
  tests/             pytest suite for the kernels, formatters, CLI, GUI compute path and parity
  figures/           generated figures, sweep tables and the GUI screenshot
  verification/      per-ticket evidence rows waiting for consolidation
```

The package `fabsim` exists from #70. Directories for the data, the figures and the report are
created by the ticket that first needs them, so the tree never carries an empty placeholder. The
plan's package layout (Python 3, NumPy/Matplotlib, CLI, Tkinter GUI, pytest) is fixed by
`topic-plan.docx`.

## Install and run

Run from `project-fabrication-sim/`:

```bash
uv sync
uv run fabsim --help
uv run fabsim --version
uv run fabsim-gui
uv sync --extra report
```

`uv sync` installs the package and the `fabsim` and `fabsim-gui` scripts. `uv run python -m fabsim`
still works. `uv sync --extra report` adds `python-docx`, `pypdf` and `python-pptx` for the report
build scripts; the simulator and its tests do not need them. `uv run fabsim --json` prints a machine
readable result with inputs, outputs, the rate model, the tool version and a UTC timestamp;
`--out PATH` writes the same JSON to a file and creates parent directories.

Recipe workflow, sweep, compare, GUI step table, exports and the Python API are documented in
[`docs/user-guide.md`](../docs/user-guide.md). Quick start:

```bash
uv run fabsim presets
uv run fabsim presets dry_100nm_1000c --out /tmp/dry.json
uv run fabsim run /tmp/dry.json --json
uv run fabsim sweep /tmp/dry.json --sweep oxidation_time_h:0.5:1.5:5 --out /tmp/dry-sweep
```

## Package quick start

Run from `project-fabrication-sim/`:

```bash
uv run fabsim --help
uv run fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100
uv run pytest -q
```

The dry oxidation command prints `Time: 2.85 h`. That is the hand check in section 4.1 of
`constants.md` (`project-fabrication-sim/constants.md`, copied from `research/p2-constants`). The wet
500 nm case at 1100 C prints `Time: 0.67 h` (section 4.2). Code comments beside each tabulated
constant name the slide and table it comes from. The reference table is `references.md`, copied from
`research/p2-references`.

## Tkinter GUI

`uv run python -m fabsim --gui` opens the simulator window. The six input groups cover temperature,
duration or a multi-step oxidation sequence, ambient, orientation, dopant species and background
concentration C<sub>B</sub>, and the initial oxide x<sub>i</sub> or time shift τ. The four output
panels show oxide thickness, a dopant profile table, junction depth and thermal budget.

![Fabrication simulator window with six input groups and four output panels](figures/gui_screenshot.png)

The screenshot shows the default dry oxidation at 1000 °C for 1 h on (100) silicon with boron and
C<sub>B</sub> = 1e16 cm⁻³. Labels and the result panels use Unicode sub/superscripts where the
font has them and Tk Text tags with a smaller font and a baseline offset for the rest. The compute
and format functions do not import Tkinter, so the tests run without a display; the Tkinter import is
guarded, so `--help` and the other command line paths work when Tkinter is missing. Typography and
report formatting live in `fabsim/format.py`; `fabsim/cli.py` does not import `fabsim.gui`.

Use the sequence field for a multi-step recipe, for example `wet 920 1; dry 1000 1`. Each leg lists
ambient, temperature in °C and duration in hours. The sequence field and the oxidation step table
stay in sync: a valid sequence edit replaces the table rows and a row edit rewrites the sequence
text. The dopant profile uses the constant-source erfc
predeposition branch at C<sub>s</sub> = 1.3e20 cm⁻³, evaluated at the accumulated thermal budget and
the last leg's temperature.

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

## Launchers

Double-click `fabsim.bat` on Windows; it runs `uv run python -m fabsim --gui` and falls back to
`python` when `uv` is not on PATH. On Linux, copy `fabsim.desktop` to `~/.local/share/applications/`
and edit the `Exec` path if the repo is elsewhere; the entry then appears in the applications menu.
