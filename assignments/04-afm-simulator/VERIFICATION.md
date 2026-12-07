# Verification — Assignment 4 AFM report

What was run, what it proves, what it does not. One section per gate; this file is the
record for the report's gates (#54 numbers, #55 PDF), the single command and the model
document (#56), and grows as #57 lands.

## The numbers gate — `report/check_numbers.py`

```bash
uv run python -m report.check_numbers                     # the committed report
uv run python -m report.check_numbers path/to/other.pdf   # any candidate, e.g. #53's assembly
```

`report/numbers_source.py` recomputes every number the report prints as text: 26 values the
builder computes itself (the five benchmark runs, the cone transition force, the prose
claims of section 5) and 250 cells of Tables 1–7, all from `afmsim` and
`report/tables.py`. `check_numbers.py` then looks for each of those strings in the PDF's
text layer and refuses any numeral in the report body that no registration explains.

**Measured, 2026-12-07, committed PDF (39 pages, md5 `19061341315b175a6adcaf218d66a9f7`):**

| Command | Output |
|---|---|
| `python -m report.check_numbers` | `PASS: 276 registered numbers are printed in Assignment_4_AFM_Simulator_Report.pdf and every other number in the body is one of them` (exit 0) |
| body numerals audited | 347 after exemptions, 241 distinct — each explained by a registration |
| numerals removed as non-claims | 111 (458 before exemptions) — page footers, citation markers, cross-references, section numbers, equation numbers |
| `python -m pytest -q` | `24 passed in 75.04s` (8 pre-existing + 16 new) |

**The gate was watched failing.** Changing one committed constant — LDPE
`hamaker_j` 5.0e-20 → 5.2e-20 in `afmsim/materials.py`, nothing else — and running the gate
against the unchanged PDF gave `FAIL: 95 of 276 registered numbers could not be accounted
for` and exit 1: 95 failures, of which the value failures name the registration
(`combined_hamaker_soft_1e20: '9.85' is not printed in the report body`) and the token
failures name the stale printed number (`'9.66' appears in the report body but no
registration recomputes it`). Reverting the constant returns the gate to PASS. The four
unit tests in `tests/test_numbers_gate.py` hold the same edge: a perturbed number, an
unregistered number, each exemption class, and a registry that must not read the PDF.

**The PDF is current.** Rebuilding the report (`python -m report.generate_pdf_report`,
1m19s, 39 pages) reproduced the committed body text layer character for character
(16,540 chars, compared in full) and passed the gate. The PDF bytes differ (build
timestamp), the text does not.

## What this check cannot reach

Named so the PASS is not read as wider than it is.

1. **Numbers typeset as LaTeX math.** `report/mathrender.py` renders each formula to a PNG
   and embeds the image; the characters do not exist in the text layer. The builder makes
   191 `IM(...)` calls, and the inputs whose only printed form is math are invisible here.
   Verified absent from the body text on 2026-12-07: `R_a = 10.0 nm`,
   `R_tip = 15.0 nm`, `d = 4.0 nm`, `θ_c = 18°`, `ℓ_c = 22 nm`, `σ_t = 9 nm`,
   `Δx = 1.96 nm`, the `500 nm` domain, the `R_s = 40 nm → 60 nm` sphere test,
   `1.6 σ_y = 19.2 MPa`, the silica yield pressure `11.2 GPa`, `4.3 %`, and the sweep
   ranges `R_tip = 3–50 nm`, `F = 1–45 nN`, `R_a = 2–35 nm`, `d = 2–25 nm`.
   A change to one of those, with the text layer untouched, passes the gate.
   (Most material constants are also printed as Table 1 cells — `72.0 GPa`, `0.1456`,
   `51.4536`, `6.5 / 11.01`, `5.0 / 9.66` — so those *are* covered; the gap is real only
   where math is the sole carrier.)
2. **The seven figures** (`figure(...)` in `generate_pdf_report.py`): axes, legends and
   annotations are pixels, and the plotted values are never text.
3. **The cover page**: the submission date `06.12.2026` and two student numbers. Identity,
   not a model output, and outside the audited body by design.
4. **The References section**: years, volumes, page ranges, DOIs, ISBN. Bibliographic
   metadata; `check_pdf.py` is the gate that resolves each DOI through doi.org.
5. **Appendix A**: verbatim source and a pytest log. Its numbers are code, exercised by
   pytest, not claims about the model.
6. **Units.** The registry holds bare numerals, so `4.76` printed as `4.76 µm` would pass.
   Recorded as a limit by `test_the_gate_matches_numbers_not_units`.
7. **Precision below the printed digit.** The comparison is on the printed string: a
   change from 4.764 to 4.760 nm keeps `4.76` and passes.
8. **Physical truth.** The gate proves the PDF agrees with the committed code. It cannot
   say the code is right: a shared misconception between builder and registry passes.
9. **Provenance of the file.** Nothing ties this PDF's bytes to a commit hash. #53 names
   the submitted file, its path and its md5.

## One command — `tools/check_all.py` (#56)

```bash
python3 assignments/04-afm-simulator/tools/check_all.py     # from the repository root
```

It runs three steps in order, one line each, and stops at the first failure: `pytest`, then
`report/check_numbers.py`, then `report/check_pdf.py`. Measured 2026-12-07 on the branch that
carries this file, from the repository root, with the assignment's `.venv` (pypdf 6.21.4):

```
check_all: assignments/04-afm-simulator
python:    /home/oboda/.hermes/kanban/boards/ee4005-a4-afm/workspaces/t_4bdb0064/assignments/04-afm-simulator/.venv/bin/python
pdf:       /home/oboda/.hermes/kanban/boards/ee4005-a4-afm/workspaces/t_4bdb0064/assignments/04-afm-simulator/report/Assignment_4_AFM_Simulator_Report.pdf
PASS  pytest     84.8s  32 passed in 84.37s (0:01:24)
PASS  numbers    63.0s  PASS: 276 registered numbers are printed in Assignment_4_AFM_Simulator_Report.pdf and every other number in the body is one of them
PASS  pdf         2.8s  RESULT: PASS (7 checks)
RESULT: PASS (3 steps) in 150.7s
```

**The command was watched failing, and it failed in the first step only.** Changing one number in
`docs/model.md` (`moves Ra by 0.10 nm` → `0.12 nm`) with the PDF and the code untouched gives:

```
FAIL  pytest     85.2s  1 failed, 31 passed in 84.73s (0:01:24)
      E       AssertionError: Ra moved at 2.5 nN: 'moves Ra by 0.10 nm' is not in docs/model.md
RESULT: FAIL at step 1 of 3 (pytest), exit 1
```

Steps 2 and 3 did not start. Reverting the number returns the run to PASS. `--offline` passes
`--offline` to the PDF check and reports the DOI skip; `--pdf other.pdf` checks a candidate.

## The model document and its test (#56)

`docs/model.md` declares seven approximations, each with its code path and the numbers it moves:
elastic contact with no adhesion, plasticity or viscoelasticity; the curvature sum
`1/R_eff = 1/R_tip + kappa`; the clip to [0.25, 2.5]/R_tip; the fitted non-contact footprint at
c = 0.5; the single axisymmetric tip apex; no feedback dynamics; the 0.3 nm van der Waals floor.

`tests/test_model_doc.py` recomputes **61** numbers from `afmsim` and requires each exact string in
the document, plus the presence of the six required assumptions (8 tests, of which 6 are
parametrized on the assumptions). It runs inside step 1 of `check_all.py` and costs about 12 s.

**Seen failing in both directions.** One edited number in the document fails it (above). Changing
one constant in the code does too: `sigma_y` 12.0 → 12.5 MPa for LDPE in `afmsim/materials.py`,
nothing else, gives

```
FAILED tests/test_model_doc.py::test_every_claim_is_printed_in_the_document
E  assert not {'yield threshold': '20.0 MPa (1.6 sigma_y)',
               'default force past yield': '1.79 x the 20.0 MPa',
               'Table 3 force past yield': '3.01 x the 20.0 MPa',
               'elastic envelope closes': 'F = 0.439 nN', ...}
1 failed, 7 passed in 11.62s
```

Five claims move with that constant. Reverting returns 8 passed.

What it cannot say: whether the model is right. It compares the document with the code, and only
for the shipped configuration (seed 42, `R_tip` 15 nm, 2.5 nN contact / 4 nm non-contact, LDPE);
no other preset is quoted in the document.

## Rebuilding the report (#56)

`report/README.md` carries the page map and the commands. The rebuild was run from the same fresh
venv (pypdf 6.21.4, reportlab 5.1.3, Matplotlib from the cache):

| Step | Command | Result |
|---|---|---|
| cover | `python -m report.make_cover` | `cover.pdf` regenerated; page identical, PDF ID new |
| figures | committed | Figures 1–7 are in `report/figures/`; the two live captures need Windows |
| build | `python -m report.generate_pdf_report` | 39 pages, 68.3 s, md5 `0c07926ed8b7dceea24760fc62da5ae2` |
| compare | text layer against the committed PDF | 101,678 characters, identical |

The committed PDF stays at md5 `19061341315b175a6adcaf218d66a9f7`: its bytes were built in an
earlier environment, and nothing in this branch changes the text. The pypdf 7.3.0 failure recorded
under Environment below is why the rebuild pins `pypdf<7`.

## What #56's gates cannot reach

- The figures' axes, legends and pixels, and the two Windows captures, are not checked by any
  step; `make_figures.py` cannot run its capture half on Linux (`ctypes.windll`).
- Appendix A embeds ten `afmsim` modules and `tests/test_afmsim.py`; its printed log shows the
  eight tests of the original suite, not the 32 that now pass, and it does not carry
  `tests/test_numbers_gate.py` or `tests/test_model_doc.py`.
- Nothing ties the submitted PDF's bytes to the commit that carries it.
- `.venv` is not committed and `uv.lock` still is not (#57); the rebuild above re-created the
  environment from the floors in `pyproject.toml` plus `pypdf<7`.

## Environment

`report/generate_pdf_report.py` fails on pypdf 7.3.0, the version in the assignment's
`.venv`: `DeprecationError: Calling PageObject.replace_contents() for pages not assigned
to a writer ... removed in pypdf 7.0.0` in `_prepend_cover`. The rebuild above ran with
pypdf 6.21.4 installed outside the venv. `uv.lock` is not committed yet (#57); until it
is, a fresh checkout does not reproduce this build.
