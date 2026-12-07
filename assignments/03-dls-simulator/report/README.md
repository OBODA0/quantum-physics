# report/

The submission artifact for assignment 3, and the scripts that build it.

## Document

`Assignment_3_DLS_Simulator_Report.pdf`, 57 pages: the course cover page, 10 pages of body
text with 6 figures and 5 tables, 10 references, then Appendix A, which prints the source of
the simulator and of the three report files that build the document.

The page numbers below are the page each heading, caption or appendix section is printed on
in that file; they are what `check_pdf.py` reads back.

| part | pages | content |
| --- | --- | --- |
| Cover | 1 | the AGU cover page, `Submitted on: 07.12.2026` (`make_cover.py`) |
| §1 Executive summary & classroom debrief | 2 | what was built and what it answers |
| §2 Physical principles & mathematical formulation | 2-4 | `q`, Stokes-Einstein, the Siegert relation, the `d^6` RGD weighting, the cumulant analysis; Figure 1 (p4) |
| §3 Simulator architecture, CLI & GUI | 3-5 | the module map, the CLI transcript and the Tk window; Figures 2 (p5) |
| §4 Core simulation results & whiteboard outputs | 5-6 | Figures 3 (dashboard, p6) and 4 (photon trace, p6) |
| §5 Detailed analysis: photon counts vs time, the Siegert link | 6-7 | Figure 5 (whiteboard comparison, p7) |
| §6 Parametric investigations & theoretical validation | 6-8 | the five sweep tables: solvents (p7), Stokes-Einstein benchmark (p7), size (p8), aggregation (p8), temperature (p8) |
| §7 The correlation shifts to the right | 8-11 | the graded second question: the four-link chain, the three other ways to move the curve, what separates them; Figure 6 (p9) |
| §8 Conclusion | 11 | what to take away, and the test count |
| References | 11-12 | the ten audited sources, each resolved before the build |
| Appendix A | 12-57 | the code, line for line: all 12 `dlssim/` modules plus `report/__init__.py`, `tables.py` and `generate_pdf_report.py` |

Appendix A prints 15 files and 3,087 non-blank source lines, and `check_pdf.py` reads every
one of those lines back out of the built PDF in order, so a re-wrapped or truncated line
fails the build.

## Rebuild

```
uv run python -m report.make_cover          # cover.pdf, the fixed vector cover page
uv run python -m report.make_figures        # figures/, from the simulator
uv run python -m report.shift_figure        # figures/fig_shift.png, Figure 6
uv run python -m report.tables              # tables.md, the sweep tables
uv run python -m report.size_study          # size_table.md, the size sweep
uv run python -m report.generate_pdf_report # the PDF
uv run python -m report.check_pdf           # self-contained, sections, appendix, DOI resolution
uv run python -m report.check_numbers       # every quoted number, table cell and Figure 6 value
```

or all of it, with the tests, in one command:

```
uv run python -m tools.check_all            # prints "all steps passed"
```

`check_pdf.py` refuses a file that is missing a required string, has a section heading out of
order, carries embedded files or non-URL actions, has fewer than 25 pages, whose appendix does
not reproduce the sources line for line, or that contains a DOI which does not resolve through
the handle registry (`--offline` skips the network step).

`check_numbers.py` recomputes every number the report quotes, every cell of the five tables,
and Figure 6's printed block, and refuses a PDF or a PNG that does not contain them. The
builder, the figure and the gate all import `numbers_source.py` and `tables.py`, so the text
cannot drift from the model: currently 230 quoted numbers and table cells plus 22 numbers on
the figure.

## Figures

Figures 1-5 are captures and renders kept in `figures/`; Figure 6 is drawn at build time. What
the marker sees is the printed page, so the file behind each figure is listed here.

| in the PDF | page | file | drawn by |
| --- | --- | --- | --- |
| Figure 1 | 4 | `figures/terminal_screenshot.png` | a PowerShell capture, checked in |
| Figure 2 | 5 | `figures/gui_inputs.png`, `figures/gui_outputs.png` | `capture_gui.py`, from `gui_screenshot.png` |
| Figure 3 | 6 | `figures/dls_dashboard.png` | a dashboard render, checked in |
| Figure 4 | 6 | `figures/dls_photon_counts_vs_time.png` | a photon-trace render, checked in |
| Figure 5 | 7 | `figures/dls_whiteboard_comparison.png` | a whiteboard comparison render, checked in |
| Figure 6 | 9 | `figures/fig_shift.png` | `report.shift_figure`, from the simulator |

Figure 6 is the only figure a gate can read: `shift_figure.py` writes its numbers into the
PNG's text chunk, and `check_numbers.py` compares that block with a fresh recomputation, so a
figure drawn from an older model fails even when the PDF has not been rebuilt. The other five
carry their labels in pixels only; the numbers their captions quote are checked as text.

Figure 2 is printed as two crops, not as the whole window: at the 174 mm the page allows, the
window's text would land at about 3 pt, which no one can read at 100 %. The capture is
rendered at twice its interactive size on a virtual display, the cut positions are measured
from the capture rather than typed in, and `capture_gui.py` refuses to run on a Tk build
without fontconfig, because that build renders every label in a single unscalable font.

## Tables

- `tables.md`: polydispersity, aggregation, solvent/temperature, refractive index, detector
  angle and PDI noise floor, plus the noisy inversion. Generated by `report.tables`.
- `size_table.md`: the size sweep and the inversion residuals. Generated by
  `report.size_study`.
- `cover.pdf`: the cover page, generated by `report.make_cover.py`; `SUBMISSION_DATE` there
  is the date printed on it and is also recorded in `VERIFICATION.md`.

Both markdown files are generated, never edited by hand; the PDF tables are built from the
same row functions, so the markdown and the PDF cannot disagree.
