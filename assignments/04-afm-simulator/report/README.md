# report/ — the submitted PDF, page by page, and how to rebuild it

This directory builds `Assignment_4_AFM_Simulator_Report.pdf`: 39 pages, md5
`19061341315b175a6adcaf218d66a9f7`, from the committed figures, the committed cover and the
committed `afmsim` package.

**The file Canvas takes is one level up from this one.** `report/submission.py` (#53) rebuilds
this 39-page base and appends Appendix B, writing
`Assignment_4_AFM_Simulator_Report_Submitted.pdf` (42 pages) with `submission_record.json` beside
it; that module's docstring carries its `build`, `check` and `verify` commands. The page map below
is the 39-page base; Appendix B's three pages are mapped in the record.

| File | What it is |
|---|---|
| `Assignment_4_AFM_Simulator_Report.pdf` | the submitted report, 39 pages |
| `generate_pdf_report.py` | the builder: sections, tables, figures, Appendix A, cover merge |
| `tables.py` | Tables 1–7, each computed from `afmsim` at build time |
| `make_figures.py` | Figures 1–7: five Matplotlib plots and two live Windows captures |
| `make_cover.py` | `cover.pdf`, the first page |
| `cover.pdf` | the committed cover; the date on it is fixed at 06.12.2026 |
| `figures/` | the PNGs the builder embeds; generated, never hand-edited |
| `mathrender.py`, `math_cache/` | LaTeX to PNG, cached by content hash; formulas are images |
| `check_pdf.py` | gate: one self-contained PDF, sections, DOIs, no embedded files |
| `check_numbers.py` | gate: every printed number is the number the code computes |
| `numbers_source.py` | the 276 registrations `check_numbers.py` recomputes |
| `pytest_output.txt` | the `pytest -v` log that Appendix A prints verbatim |
| `../tools/check_all.py` | all three gates, one line per step |
| `submission.py`, `…_Submitted.pdf`, `submission_record.json` | #53's assembly: the 42-page file Canvas takes |

## Page map

Read off the committed PDF's text layer (page numbers are the footer's `Page N of 39`).

| Page | Content |
|---|---|
| 1 | cover: department, university, `Submitted on: 06.12.2026`, both student numbers |
| 2 | §1 Executive Summary & Design Assignment Alignment; §2 Physical Principles & Mathematical Formulation begins |
| 3 | §2 continues (Hertz–Sneddon contact, curvature coupling, yield check); §3 Simulator Interfaces: Live PowerShell CLI & Tkinter GUI begins |
| 4 | §3 ends; Figure 1 (PowerShell CLI capture), Figure 2 (Tkinter GUI capture); §4 Core Simulation Outputs: Real, Measured & Difference Maps begins |
| 5 | Figure 3 (soft surface, contact, 2.5 nN), Figure 4 (same surface, non-contact, 4 nm) |
| 6 | Figure 5 (same topography, hard surface); §5 Independent Verification, Convergence & Parametric Studies begins; Figure 6 (tip profiles, Hertz–Sneddon check) |
| 7 | Figure 7 (parametric study); Table 1 (material constants), Table 2 (sphere-on-sphere dilation, convergence) |
| 8 | Table 3 (25-seed benchmark), Table 4 (tip sharpness sweep), Table 5 (force sweep) |
| 9 | Table 6 (roughness sweep), Table 7 (hover distance and `c` sweep); §6 Limitations, Scope & Practical AFM Considerations; §7 Conclusion; References begins |
| 10 | References ends; Appendix A: Complete Runnable afmsim Package & Verification Suite begins, with the `pytest -v` log |
| 11 | Appendix A: `afmsim/__init__.py`, `afmsim/__main__.py` |
| 12–14 | Appendix A: `afmsim/cli.py` |
| 15–18 | Appendix A: `afmsim/gui.py` |
| 19–20 | Appendix A: `afmsim/materials.py` |
| 21–24 | Appendix A: `afmsim/physics.py` |
| 25–29 | Appendix A: `afmsim/plot.py` |
| 30–31 | Appendix A: `afmsim/simulator.py` |
| 32–33 | Appendix A: `afmsim/surface.py` |
| 34–35 | Appendix A: `afmsim/tip.py` |
| 36–39 | Appendix A: `tests/test_afmsim.py` |

The footer is drawn by `NumberedCanvas` with `COVER_PAGES = 1`, so every page carries its own
total; inserting a page renumbers all of them. `check_pdf.py` holds the nine headings as whole
lines, which is what catches a reflow that moves a section.

## Rebuild

From the repository root, on Linux or macOS:

```bash
cd assignments/04-afm-simulator

uv venv .venv
uv pip install numpy scipy matplotlib reportlab "pypdf<7" pytest

.venv/bin/python -m report.generate_pdf_report     # 39 pages, 68 s
.venv/bin/python tools/check_all.py                # the three gates, 151 s
```

Or from the repository root, with the assignment's `.venv` already built:

```bash
python3 assignments/04-afm-simulator/tools/check_all.py
```

`check_all.py` uses `assignments/04-afm-simulator/.venv/bin/python` when it exists and otherwise
the interpreter running it; `--python` names another.

`pypdf<7` is not optional until #57 commits `uv.lock`: on pypdf 7.3.0 the build fails in
`_prepend_cover` with `DeprecationError: Calling PageObject.replace_contents() for pages not
assigned to a writer ... removed in pypdf 7.0.0`. pypdf 6.21.4 builds the same pages.

| Command | Writes | Time, measured 2026-12-07 |
|---|---|---|
| `.venv/bin/python -m report.generate_pdf_report` | `Assignment_4_AFM_Simulator_Report.pdf`, 39 pages | 68.3 s |
| `.venv/bin/python -m report.make_cover` | `cover.pdf` (new PDF ID, same page) | 1.3 s |
| `.venv/bin/python -m report.make_figures` | the seven figures | five plots, then Windows only |
| `.venv/bin/python -m pytest -q` | nothing | 84.4 s, 32 tests |

**A rebuild is not byte-identical.** The text layer is: 101,678 characters, compared in full
against the committed PDF. The bytes are not: a rebuild md5 is `0c07926ed8b7dceea24760fc62da5ae2`
against the committed `19061341315b175a6adcaf218d66a9f7`, because the committed file was built in
an earlier environment. Replace the PDF only when the text has changed, and then update the md5
here.

**Two of the seven figures need Windows.** `make_figures.py` writes the five Matplotlib plots with
any interpreter, then calls `capture_real_powershell_cli()` and `capture_live_gui()`, which use
`ctypes.windll` and `PrintWindow`; on Linux they cannot run, and the two committed captures
(`figures/terminal_screenshot.png`, `figures/gui_screenshot.png`) are the record of the run on
Windows.

**Only regenerate what changed.** `cover.pdf` and `figures/*.png` are committed, so a text-only
change needs `generate_pdf_report.py` alone: the builder reads them, it does not rebuild them.
`make_cover.py` rewrites `cover.pdf` with a fresh PDF ID every run, so it will show as modified in
`git status` even when the page is unchanged.

## Gates

`tools/check_all.py` runs them in order and stops at the first failure:

| Step | Command | What passing means | Time |
|---|---|---|---|
| 1 | `pytest -q` | 32 tests: physics, CLI, and `tests/test_model_doc.py`, which holds `docs/model.md` to the code | 84.4 s |
| 2 | `report/check_numbers.py` | 276 registered values are printed in the body and no other numeral is | 63.0 s |
| 3 | `report/check_pdf.py` | 39 pages with a text layer, 9/9 headings, 9/9 DOIs resolving 200 at doi.org, no embedded files, 175 image objects | 2.8 s |

The times are one run on 2026-12-07; the first two steps move by about 20% with machine load.

`--offline` skips the DOI lookups and says so; `--pdf path/to/other.pdf` checks another candidate,
such as the assembled `Assignment_4_AFM_Simulator_Report_Submitted.pdf`.
Run the report's own copy of a step when diagnosing it: `python -m report.check_numbers` takes the
same PDF argument and prints one `FAIL:` line per number.

## What these gates cannot reach

`../VERIFICATION.md` lists it in full: numbers typeset as LaTeX math (images, no text layer), the
figures' pixels, the cover, the reference metadata, Appendix A, units, sub-precision changes, and
physical correctness. Two more limits belong to this directory:

- Appendix A embeds the ten `afmsim` modules and `tests/test_afmsim.py` only. It does not carry
  `tests/test_model_doc.py` or `tests/test_numbers_gate.py`, and its printed log shows the eight
  tests of the original suite, not the 32 that now exist.
- Nothing ties the PDF's bytes to a commit. The md5 above and the commit that carries this file are
  the only link.
