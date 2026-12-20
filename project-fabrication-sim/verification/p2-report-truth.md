# Verification: report truth pass (#203)

State on 2026-12-20. Commands ran from `project-fabrication-sim/` in the
worktree `/home/oboda/.hermes/cache/scratch/w203` on branch
`work/report-truth`, based on `origin/main` at `d93d946`, with `uv` and
Python 3.14.9. This file records only #203; the shared
`project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The four stale tool-surface passages and the stale §f CLI sentence are replaced; the §a, §b, §d and §f prose matches the shipped tree | `git diff HEAD -- report/manuscript.md` | 4 lines changed, one in each of §a ¶4, §b ¶4, §d ¶1 and §f ¶1; before/after quotes below |
| The CLI exposes all six parameter groups, including `--step`, `--species`, `--background-cm3`, `--surface-cm3`, predep/drive-in flags and `--budget-step` | `uv run python -m fabsim --help` | `--gui`, `--step AMBIENT:TEMP_C:TIME_H`, `--species {B,P,As}`, `--background-cm3`, `--surface-cm3`, `--predep-temp-c`, `--predep-time-s`, `--drivein-temp-c`, `--drivein-time-s`, `--dose-cm2`, `--budget-step TEMP_C:TIME_S` all present |
| The thermal budget is wired into the CLI, not a separate call | `uv run python -m fabsim --species B --budget-step 900:600 --budget-step 1100:3600` | `Thermal budget: 2 steps`; `(Dt)_eff: 5.187e-10 cm^2`; `Diffusion length sqrt((Dt)_eff): 227.8 nm` |
| The GUI is built, with six input groups and four output panels | `uv run python -c "from fabsim.gui import compute, format_sections; print(list(format_sections(compute())))"` and `grep -n "six input groups\|four output panels" fabsim/gui.py` | `['Oxide thickness', 'Dopant profile', 'Junction depth', 'Thermal budget']`; gui.py lines 3, 283, 339, 486 and 504 name six input groups and four output panels |
| The sensitivity study and the two sweep drivers exist | `ls figures/make_*.py`, `grep -n "six parameter families" figures/make_sensitivity.py` | `make_diffusion.py`, `make_oxidation.py`, `make_sensitivity.py`; line 16 names the six parameter families |
| The remaining "planned, not built" items are truly absent: a two-step combined-prefactor function, a solid-solubility lookup and a `fabsim.plots` module | `grep -rn -i "combined" fabsim/`; `grep -rn -i "solid-solubility lookup\|def .*solub" fabsim/`; `test -e fabsim/plots.py`; `ls fabsim/` | `combined: 0 matches`; `solid-solubility lookup: 0 matches`; `fabsim/plots.py absent`; package files `__init__.py __main__.py cli.py diffusion.py drivein.py gui.py oxidation.py` |
| The report rebuilds to 8 pages, inside the 6 to 10 page range | `uv run python report/build.py report/manuscript.md --out report/report.docx` | `Wrote DOCX: report/report.docx`; `Wrote PDF: report/report.pdf`; `Page count: 8` |
| The layout fixture stays at one page | `uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w203-fixture.docx` | `Page count: 1` |
| The .docx keeps sections A to F, citations [1] to [6], three images and two tables | python-docx check below | `sections 3 columns 1,2,1`; `headings A. Theoretical background / B. Application / C. Physical and mathematical model / D. Simulation methods and tools / E. Results / F. Conclusion`; `citations [1]=10 [2]=26 [3]=40 [4]=36 [5]=6 [6]=2`; `images 3 tables 2`; `sub/superscript runs 103 0` |
| The package test suite passes | `uv run pytest -q` | `217 passed in 0.71s` |
| No result value changed; only flag spellings and the Deck 05 label add digit tokens | python numeric-token comparison below | `added Counter({'3': 4, '2': 2, '05': 1})`; `removed Counter()`; `_{ } count before/after 114 113` |

## Before and after quotes

### §a, thermal-budget sentence

Before:

> The drive-in kernel computes this sum over (temperature, time) steps for one species [4], as a separate call not wired into the CLI or a graphical interface.

After:

> The drive-in kernel computes this sum over (temperature, time) steps for one species [4]. The CLI exposes it through the repeatable `--budget-step TEMP_C:TIME_S` flag for `--species`, and the GUI reports it in its thermal-budget panel.

Backing: the CLI `--help` lists `--budget-step TEMP_C:TIME_S`; the budget
command prints `Thermal budget: 2 steps` and `(Dt)_eff: 5.187e-10 cm^2`;
`fabsim/gui.py` lists `Thermal budget` as one of the four outputs.

### §b, package exposure sentence

Before:

> The package exposes them in parts: the CLI takes ambient, temperature, orientation, rate model, initial oxide and one oxidation step, and the diffusion and drive-in kernels take species, temperature, time, dose or C_{s}, and C_{B} as Python arguments. A six-input command line, step sequence and graphical interface are planned, not built.

After:

> The CLI `python -m fabsim` exposes all six parameter groups. Oxidation takes `--ambient`, `--temperature-c`, `--orientation`, `--rate-model {table,arrhenius}`, `--initial-oxide-nm` and one of `--thickness-nm` or `--time-h`; `--step AMBIENT:TEMP_C:TIME_H` is repeatable for a multi-leg sequence. Dopant diffusion takes `--species`, `--background-cm3`, `--surface-cm3`, `--predep-temp-c`, `--predep-time-s`, `--drivein-temp-c`, `--drivein-time-s` and `--dose-cm2`; `--budget-step TEMP_C:TIME_S` is repeatable for the thermal budget. `python -m fabsim --gui` opens the Tkinter window with six input groups and four outputs: oxide thickness, a dopant profile table, junction depth and thermal budget. The GUI takes the fixed Deck 05 surface concentration. A solid-solubility lookup that selects C_{s} from species and temperature is planned, not built.

Backing: `fabsim/cli.py` defines all the named flags in `build_parser()`;
`fabsim/gui.py` defines `GuiInputs` for the six input groups and
`format_sections` for the four outputs; `grep` finds no solid-solubility
lookup in `fabsim/`.

### §d, kernel-only CLI sentences

Before:

> These functions are kernel calls from code and tests; no CLI option or graphical interface is built. The CLI covers single-step oxidation only and takes `--ambient`, `--temperature-c`, `--orientation`, `--rate-model {table,arrhenius}`, `--initial-oxide-nm`, and one of `--thickness-nm` or `--time-h`.

After:

> The CLI exposes the kernels through six parameter groups: oxidation flags `--ambient`, `--temperature-c`, `--orientation`, `--rate-model {table,arrhenius}`, `--initial-oxide-nm` and one of `--thickness-nm` or `--time-h`, repeatable `--step AMBIENT:TEMP_C:TIME_H` legs, dopant flags `--species`, `--background-cm3`, `--surface-cm3`, `--predep-temp-c`, `--predep-time-s`, `--drivein-temp-c`, `--drivein-time-s` and `--dose-cm2`, and repeatable `--budget-step TEMP_C:TIME_S` legs. `python -m fabsim --gui` opens a Tkinter window with six input groups and four output panels: oxide thickness, a dopant profile table, junction depth and thermal budget.

Backing: the `--help` output lists every flag; the GUI compute check returns
the four output panel names; `tests/test_cli.py` and `tests/test_gui.py` are
part of the 217-pass test suite.

### §d, planned-items sentence

Before:

> A two-step combined-prefactor function, a solid-solubility lookup, a `fabsim.plots` module and the Tkinter GUI are planned, not built.

After:

> The sensitivity study `project-fabrication-sim/figures/make_sensitivity.py` sweeps each of the six parameter families around a frozen baseline recipe and writes `sensitivity_sweep.csv`, `sensitivity_effect_table.csv`, `sensitivity_effect.png`, `sensitivity_effect.pdf`, `sensitivity_results.md` and `sensitivity_captions.md`. A two-step combined-prefactor function, a solid-solubility lookup and a `fabsim.plots` module are planned, not built.

Backing: `figures/make_sensitivity.py` names the six parameter families and
the output files; the tree has no `combined` match in `fabsim/`, no
solid-solubility lookup and no `fabsim/plots.py`. The GUI is built and drops
out of the planned list.

### §f, conclusion tool sentence

Before:

> Every rate constant, diffusivity and solid solubility in those kernels traces to the course decks and to Plummer, Deal and Griffin [2], [3], [4]. The command line covers single-step oxidation, and the two sweep drivers call the diffusion and thermal-budget kernels directly.

After:

> Every rate constant and diffusivity in those kernels, and every solid solubility the study uses, traces to the course decks and to Plummer, Deal and Griffin [2], [3], [4]. The CLI and the Tkinter GUI expose the kernels, and the sweep drivers call them directly.

Backing: same CLI, GUI and driver evidence above; the kernels take C_{s} and
Q as arguments.

## Build and page count

Exact `uv run python report/build.py report/manuscript.md --out report/report.docx` output:

```text
Wrote DOCX: report/report.docx
Wrote PDF: report/report.pdf
Page count: 8
```

Exact fixture output:

```text
Wrote DOCX: /home/oboda/.hermes/cache/scratch/w203-fixture.docx
Wrote PDF: /home/oboda/.hermes/cache/scratch/w203-fixture.pdf
Page count: 1
```

## .docx check

```python
import re
from docx import Document
from docx.oxml.ns import qn

d = Document("report/report.docx")
cols = [c.get(qn("w:num")) for s in d.sections if (c := s._sectPr.find(qn("w:cols"))) is not None]
print("sections", len(d.sections), "columns", ",".join(cols))
print("headings", " / ".join(p.text.strip() for p in d.paragraphs if re.match(r"^[A-F][.]", p.text.strip())))
text = "\n".join(p.text for p in d.paragraphs)
print("citations", " ".join("[{}]={}".format(i, text.count("[{}]".format(i))) for i in range(1, 7)))
print("images", len(d.inline_shapes), "tables", len(d.tables))
print("sub/superscript runs", sum(1 for p in d.paragraphs for r in p.runs if r.font.subscript), sum(1 for p in d.paragraphs for r in p.runs if r.font.superscript))
```

```text
sections 3 columns 1,2,1
headings A. Theoretical background / B. Application / C. Physical and mathematical model / D. Simulation methods and tools / E. Results / F. Conclusion
citations [1]=10 [2]=26 [3]=40 [4]=36 [5]=6 [6]=2
images 3 tables 2
sub/superscript runs 103 0
```

## Numeric and markup comparison

```python
import re, subprocess
from collections import Counter
before = subprocess.check_output(["git", "show", "HEAD:project-fabrication-sim/report/manuscript.md"], text=True)
after = open("project-fabrication-sim/report/manuscript.md", encoding="utf-8").read()
num = re.compile(r"\d+(?:\.\d+)?(?:e[+-]?\d+)?", re.I)
b, a = Counter(num.findall(before)), Counter(num.findall(after))
print("added", a - b)
print("removed", b - a)
print("_{ } count before/after", before.count("_{"), after.count("_{"))
print("^{ } count before/after", before.count("^{"), after.count("^{"))
```

```text
added Counter({'3': 4, '2': 2, '05': 1})
removed Counter()
_{ } count before/after 114 113
^{ } count before/after 0 0
```

The added digit tokens are flag names (`cm3`, `cm2`) and the Deck 05 label;
no result number is added or removed. The one lost `_{` is in the deleted
stale sentence; new prose keeps the `C_{s}` markup.

## Test suite

Exact `uv run pytest -q` output:

```text
........................................................................ [ 33%]
........................................................................ [ 66%]
........................................................................ [ 99%]
.                                                                        [100%]
217 passed in 0.71s
```

## Not verified

- The interactive Tkinter window was not opened in this worktree; the GUI
  claim rests on `fabsim/gui.py`, the headless `format_sections(compute())`
  output and the existing `tests/test_gui.py`.
- The page count is from LibreOffice PDF export; Word may wrap the two-column
  body differently.
- `project-fabrication-sim/VERIFICATION.md`, `fabsim/`, `tests/` and the
  figures were not edited.
