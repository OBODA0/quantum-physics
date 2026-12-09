# Verification — Assignment 4 AFM report

What was run, what it proves, what it does not. One section per gate; this file is the
record for the report's gates (#54 numbers, #55 PDF), the single command and the model
document (#56), and the clean-room rebuild from a fresh clone (#57).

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
`report/check_numbers.py`, then `report/check_pdf.py`. Measured 2026-12-07 in the clean-room clone
of the commit that carries this file, from the repository root, with the venv `uv sync --frozen`
built (pypdf 7.3.0, 67 tests):

```
check_all: assignments/04-afm-simulator
python:    /home/oboda/.hermes/cache/scratch/cleanroom-2/assignments/04-afm-simulator/.venv/bin/python
pdf:       /home/oboda/.hermes/cache/scratch/cleanroom-2/assignments/04-afm-simulator/report/Assignment_4_AFM_Simulator_Report.pdf
PASS  pytest    236.7s  67 passed in 236.17s (0:03:56)
PASS  numbers    62.0s  PASS: 276 registered numbers are printed in Assignment_4_AFM_Simulator_Report.pdf and every other number in the body is one of them
PASS  pdf         2.5s  RESULT: PASS (7 checks)
RESULT: PASS (3 steps) in 301.2s
```

The same command measured 150.7 s and 32 tests when #56 wrote it; the suite grew when the
submission (#53) and numbers (#54) branches merged, and one test builds the real 39-page base.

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

## Rebuilding the report

`report/README.md` carries the page map and the commands. Measured 2026-12-07 in the clean-room
clone, with the lock's reportlab 5.1.3 and pypdf 7.3.0:

| Step | Command | Result |
|---|---|---|
| build | `python -m report.generate_pdf_report` | 39 pages, 65.6 s, md5 `230bc1626c326d9c1b96f7769a12401a` |
| compare | text layer against the committed PDF | 101,678 characters, identical on 39/39 pages |

`#56` measured the same build at `0c07926ed8b7dceea24760fc62da5ae2` on pypdf 6.21.4 — an environment
`uv.lock` deliberately does not describe. Both differ from the committed file's
`19061341315b175a6adcaf218d66a9f7`, which was written by an earlier environment again. The
difference is packing, not drawing: against the committed file, all 39 page content streams are
byte-identical, all 175 image streams decode to identical bytes, and all 8 embedded font subsets
are identical; the files differ in object count (385 against 382) and size (7,610,087 against
7,528,937 bytes). Which package produces those 81 KB is not isolated — reportlab's writer is the
suspect, not a measured fact.

**The committed 39-page PDF is never rewritten by this branch**, and neither are the figures in
`report/figures/`.

## The clean room — a fresh clone and a frozen lock (#57)

The question this answers: a fresh clone on a second host rebuilds the submitted PDF byte for byte.

```bash
git clone --depth 1 --branch mo/a4-verification https://github.com/OBODA0/quantum-physics.git cleanroom-2
cd cleanroom-2/assignments/04-afm-simulator
uv sync --frozen
```

`uv sync --frozen` printed `Using CPython 3.14.9`, `Installed 19 packages in 129ms`, and the exact
versions `pypdf==7.3.0`, `reportlab==5.1.3`, `numpy==2.5.5`, `scipy==1.18.1`,
`matplotlib==3.11.2`, `pytest==9.2.0`. It builds `.venv/` from the lock and fails rather than
resolve anything else.

Both hosts ran the same commit, `d3aef53`, cloned from GitHub — never a working tree, never a venv:

| Step | Alfred — Linux 7.3.6, Python 3.14.9 | LXC 180 — Debian 13, Python 3.13.5 |
|---|---|---|
| `.venv/bin/python -m pytest -q` | `67 passed in 238.92s` | `67 passed in 405.55s` (inside check_all) |
| `python3 assignments/04-afm-simulator/tools/check_all.py` | `RESULT: PASS (3 steps) in 301.2s` (pytest 236.7 s, numbers 62.0 s, pdf 2.5 s) | `RESULT: PASS (3 steps) in 516.5s` (pytest 406.2 s, numbers 107.4 s, pdf 2.9 s) |
| `.venv/bin/python report/submission.py verify` | `rebuilt md5 3783fa1541f37ac013fed31fce9eafc1`, `RESULT: PASS (same bytes, 42 pages, 18 sections)` | same md5, same result |
| `.venv/bin/python -m report.generate_pdf_report` | 39 pages, md5 `230bc1626c326d9c1b96f7769a12401a` | same md5 |

The hosts differ in kernel, distribution, Python minor and uv cache — the container's cache was
cold and it downloaded every wheel. Every PDF byte matched anyway:

```
19061341315b175a6adcaf218d66a9f7  committed 39-page file, unchanged
230bc1626c326d9c1b96f7769a12401a  rebuilt 39-page base, both hosts
3783fa1541f37ac013fed31fce9eafc1  submitted 42-page file, rebuild = submission_record.json
```

`pdfinfo` on the rebuilt submitted file reports `Pages: 42`, its footers run `Page 1 of 42` … `Page
42 of 42`, and the 18 sections are the record's. That md5 is the file #53 recorded; the rebuild
reproduces the bytes, not just the page count.

After the whole run, `git status --porcelain` in the clone names one file: the 39-page PDF that
`generate_pdf_report.py` writes at its own path, because this record ran it. Nothing else in the
tree moved — not the figures, not the submitted PDF, not `cover.pdf`.

A third clone of `35644ab` — the commit that first carried this section — was run the same way:
`RESULT: PASS (3 steps) in 313.5s`, and `submission.py verify` again rebuilt `3783fa…`. The commit
that carries the paragraph you are reading differs from it only in this file.

### The two things that stopped it

1. **pypdf 7 removed the call the generator made.** `_prepend_cover` called `merge_page` on a page
   no writer owned, which pypdf 7.0.0 rejects. `report/generate_pdf_report.py` now attaches the
   cover with `PdfWriter.add_page` first and merges the footer into that page, so the lock pins
   pypdf 7.3.0 with no ceiling. `tests/test_submission.py` pinned the old failure by name; it now
   pins the working merge, and registers DejaVuSans itself so the file runs alone (it only ever
   passed when another module in the suite had registered the font).
2. **tkinter.** On the Debian container `check_all.py` failed at step 1 before any test ran:
   `ModuleNotFoundError: No module named 'tkinter'`, 1 error during collection, exit 2, because
   `afmsim/cli.py` imports `gui` at module level and `tests/test_afmsim.py` imports `afmsim.cli`.
   tkinter is an OS package — `uv` cannot install it and a uv-managed CPython does not ship it.
   `apt-get install python3-tk` on that container, then `67 passed`. `report/README.md` now states
   the prerequisite instead of implying `uv sync` is enough.

   Not fixed in the source, deliberately: `afmsim/cli.py` is printed verbatim in Appendix A, so
   changing its imports would make the committed 39-page PDF show code the repository no longer
   contains, and rebuilding that PDF is a change to a graded record this ticket does not own.

## What is not verified

- **The two Windows captures.** `report/make_figures.py` calls `ctypes.windll` and `PrintWindow` for
  `terminal_screenshot.png` and `gui_screenshot.png`, so neither can be regenerated on Linux or
  macOS. The committed PNGs are the record of a run on Windows and this branch did not touch them:
  every check here reads figures whose making is unverified on these hosts.
- **No instrument data exists.** This is a simulator. Every number comes from `afmsim` and the
  report's builder, and no measurement validates the model. `check_numbers.py` and
  `tests/test_model_doc.py` prove the PDF agrees with the code; `tests/test_afmsim.py` proves the
  code matches closed-form values; nothing compares either with an AFM. `docs/model.md` lists the
  seven approximations that stand between the code and the physics.
- **The committed 39-page PDF's bytes are not reproduced by any committed environment.** Its text
  layer and its page content streams are, its md5 is not; see Rebuilding above.
- **Appendix A is stale by one environment.** Its printed log shows the eight tests of the original
  suite, not the 67 that now pass, and it does not carry the newer test files.
- **The lock's other interpreter branch.** `uv.lock` resolves `python_full_version < 3.12` and
  `>= 3.12` separately; only the latter was run (3.13.5 and 3.14.9). Windows and macOS were not run.
- **The DOI check needs the network.** Step 3 of `check_all.py` resolves 9 DOIs through doi.org
  unless `--offline` is passed. Both runs above had network access and passed.
- **The upload.** Canvas 3126 is #59 and is not part of this record.

## Environment

`assignments/04-afm-simulator/uv.lock` is the environment of record: uv 0.13.13 generated it and
`uv sync --frozen` builds exactly it. The earlier notes in this file about a hand-built venv,
`pypdf<7` and a fresh checkout not reproducing the build are obsolete; they remain in the file's
git history. Two facts stay outside the lock — tkinter, an OS package the suite imports, and the
interpreter itself, since the lock's marker branches are selected by the Python minor.
