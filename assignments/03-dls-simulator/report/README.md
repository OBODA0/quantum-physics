# report/

The submission artifact for assignment 3, and the scripts that build it.

## Document

`Assignment_3_DLS_Simulator_Report.pdf`, 66 pages: the approved cover page, 21 pages of
prose with 10 figures and 13 tables, 10 references, then three appendices.

| part | pages | content |
| --- | --- | --- |
| Cover | 1 | the course cover page used for assignments 1 and 2, date changed to 15.11.2026 (`make_cover.py`) |
| Title, abstract, answer | 2-3 | what was built, and the result in one paragraph |
| §1 What was asked | 3-4 | the debrief transcribed verbatim, the five uncertain readings (Table 1), what is inferred rather than stated |
| §2 Instrument and model | 5-7 | the measurement chain (Figure 1), `q`, Stokes-Einstein, `g1`/`g2`, the `d^6` weighting, the solvent models, the cumulant analysis and the inversion (equations 1-13) |
| §3 The simulator | 8-11 | the module map (Table 2), the GUI (Figure 2), the CLI transcript (Figure 3), the dashboard (Figure 4) and the base case (Table 3) |
| §4 The analysis chain | 11-13 | the cumulant fit and PDI against width (Table 4), inversion validation (Figure 5, Table 5), why two routes |
| §5 What each input does | 14-18 | size (Figure 6), polydispersity (Figure 7), aggregation (Figure 8, Table 6), solvent and temperature (Figure 9, Table 7), refractive index (Figure 10, Table 8), detector angle (Table 9) |
| §6 Limits | 18-21 | the approximation register (Table 10), the uncertainty budget (Table 11), the PDI noise floor (Table 12), what is not modelled, a reconciliation checklist for the digital brief (Table 13) |
| §7 Conclusion | 21 | which numbers a marker should take away |
| References | 22 | the ten audited sources, each resolved before the build |
| Appendix A | 23-64 | the code: all 12 `dlssim/` modules and 6 report scripts |
| Appendix B | 65 | constants and their provenance (Table 14), records of the build |
| Appendix C | 66 | the generated tables in full (Tables 15-17) |

## Rebuild

```
uv run python -m report.make_figures          # figures/, from the simulator
uv run python -m report.tables                # tables.md, the sweep tables
uv run python -m report.size_study            # size_table.md, the size sweep
uv run python -m report.generate_pdf_report   # the PDF
uv run python -m report.check_pdf             # self-contained, sections, DOI resolution
uv run python -m report.check_numbers         # every quoted number still matches the model
```

or all of it, with the tests, in one command:

```
uv run python -m tools.check_all              # prints "all steps passed"
```

`check_pdf.py` refuses a file that is missing a section marker, carries embedded files or
non-URL actions, has fewer than 25 pages, or contains a DOI that does not resolve through
the handle registry (`--offline` skips the network step). `check_numbers.py` recomputes the
66 numbers the text quotes and refuses a PDF that does not contain them; the builder and the
gate both read `numbers_source.py`, so those numbers cannot drift.

## Figures

| file | shows | in the PDF | drawn by |
| --- | --- | --- | --- |
| `figures/fig_chain.png` | the optical bench and the signal chain | Figure 1 | `measurement_chain()` |
| `figures/gui_screenshot.png` | the Tk interface running the base case, whole window | the record the two crops come from | `capture_gui.py` (a capture, checked in) |
| `figures/gui_inputs.png` | the input column of that window, cut in two and set side by side | Figure 2, top | `capture_gui.py`, measured crop |
| `figures/gui_outputs.png` | the results panel of the same window | Figure 2, bottom | `capture_gui.py`, measured crop |
| `figures/fig_cli.png` | three CLI sessions, rendered from the program's own output | Figure 3 | `cli_transcript()` |
| `figures/fig_dashboard.png` | the four-panel dashboard, base case | Figure 4 | `base_dashboard()` |
| `figures/fig_inversion.png` | recovered against input size, errors, truth against recovery | Figure 5 | `inversion_validation()` |
| `figures/fig_size_series.png` | the correlation and the recovery at 10, 50, 100, 500 nm | Figure 6 | `size_series()` |
| `figures/fig_polydispersity.png` | the bend in the semilog decay, PDI against width | Figure 7 | `polydispersity_series()` |
| `figures/fig_aggregation.png` | the cluster tail, the second mode, PDI against alpha | Figure 8 | `aggregation_series()` |
| `figures/fig_solvent_temperature.png` | decay time against temperature, water against ethanol | Figure 9 | `solvent_temperature()` |
| `figures/fig_refractive_index.png` | count rate against particle index, one curve at three indices | Figure 10 | `refractive_index()` |

Every figure except the GUI capture is drawn at build time from the simulator. The GUI
capture is a photograph of the running program, not a build product: it is checked in because
a screen capture is not reproducible pixel-for-pixel, and
`uv run python -m report.capture_gui` regenerates it on a virtual X display (Xvfb + Tk +
ImageMagick), so a capture never touches a desktop session.

Figure 2 is printed as the two crops, not as the whole window: at the 174 mm the page allows,
the window's text would land at 3 pt, which no one can read at 100 %. Each crop is placed so
that its 6x13 px text lands at 8-9 pt, and the cut positions are measured from the capture
(the plot canvas edge, the blank run nearest the middle of the input column, the results
panel's own fill colour) rather than typed in, so the script survives a layout tweak. The
window is captured at twice its interactive size on a virtual server at twice the dpi; because
that only works if the Tk that draws the widgets has fontconfig, `capture_gui.py` refuses to
run on a Tk that has a single, unscalable font and says so.

## Tables

- `tables.md`: polydispersity, aggregation, solvent/temperature, refractive index, detector
  angle and PDI noise floor, plus the noisy inversion. Generated by `report.tables`.
- `size_table.md`: the size sweep and the inversion residuals. Generated by
  `report.size_study`.
- `cover.pdf`: the cover page, regenerated from assignment 2's copy by `report.make_cover.py`
  (only the date run in the content stream changes).

Both markdown files are generated, never edited by hand; the PDF tables are built from the
same row functions, so the markdown and the PDF cannot disagree.
