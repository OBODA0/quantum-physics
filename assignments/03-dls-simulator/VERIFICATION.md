# Verification - assignment 3 (DLS simulator, report)

What was run on the build host (Alfred, Omarchy; repo at
`/home/oboda/Projects/Nano capsule/quantum-physics/assignments/03-dls-simulator`), what each
check proves, and what it does not.

Build date: 2026-11-15 (clock read on the host, 17:24 +03:00). Python 3.14.9 from the frozen
lock file.

## What was run

| # | command | result |
| --- | --- | --- |
| 1 | `uv run python -m pytest -q` | 18 tests pass (13 physics, 5 end-to-end) |
| 2 | `uv run python -m tools.check_all` | `all steps passed` |
| 3 | `uv run python -m report.check_pdf` | PASS: 66 pages, no embedded files, 12 URI links, 7 DOIs resolve through the handle registry |
| 4 | `uv run python -m report.check_numbers` | PASS: 66 quoted numbers match the model |
| 5 | clean room: `git clone` to `/tmp/q3`, `uv sync --frozen`, `uv run python -m tools.check_all` | `all steps passed`, and `git status --short` empty afterwards |

## What each check proves

- **Tests (18).** Stokes-Einstein at 100 nm in water to 2 %, the inverse-diameter scaling, the
  scattering vector at backscatter, the contrast factor vanishing at index match, the form
  factor limits, the ISO factor of two in the PDI, faster decay for smaller particles, warmer
  solvent shortening the decay, the intensity mean sitting above the number mean, aggregation
  raising both z-average and PDI, the inversion recovering a single 100 nm size, the 0.2
  threshold constant, an unknown solvent refused, and the CLI producing both figures. These
  are physics and plumbing checks; they are not a validation against experiment.
- **`check_pdf`.** The PDF is one self-contained file: the required sections are present in
  the text layer, there are no embedded files, every annotation is a URL (no file launches),
  it is longer than 25 pages, and every DOI printed in the reference list resolves through
  `doi.org/api/handles`. A citation that did not resolve would fail the gate rather than ship.
- **`check_numbers`.** The 66 numbers quoted in the prose and in the tables are recomputed
  from `numbers_source.py` at gate time and searched for in the extracted PDF text. A stale
  build, or an edit that changes a figure without rebuilding, fails here.
- **Clean room.** A fresh clone builds the same PDF from the committed sources alone: the
  figures, the tables, the numbers and the document are all regenerated, and the working tree
  stays clean, which means the committed PDF is byte-identical to the one the build produces
  (reportlab runs with `rl_config.invariant = 1`, and the only image that is not generated is
  the GUI capture, which is committed with the sources).

## What is NOT verified

- **The brief itself.** No Canvas item existed when this was built. The report is written
  against the in-class debrief transcribed in `docs/brief_intake.md`; if the digital brief
  asks for anything else, `report/README.md` and `TASK.md` say which parts would change
  (§6.5 of the report).
- **Experimental validation.** Nothing here is compared with a measured correlation function
  from a real instrument or with published DLS data. The model is checked against its own
  inputs and against the equations it implements; that is consistency, not accuracy.
- **The physics approximations.** The `0.35 P_sphere + 0.65 P_Guinier` blend is not a Mie
  solution, the aggregate population is a second lognormal mode rather than a fractal
  aggregate, the photon trace is illustrative, and the count-rate model is a stated
  instrument model with a 15-2500 kcps clip. Each is declared in the report (Table 10) and in
  `docs/model.md`.
- **The noise model.** Correlation noise is additive on `g2-1` and clipped at zero, which is
  one-sided; the report measures what that does to the inversion (-12.6 to -15.9 %) and to
  the PDI (0.00-0.22 across seeds at 1 % noise) instead of claiming the numbers are
  instrument-grade. A Poisson or multi-tau noise model would need a physics change and a test.
- **The z-average's scatter.** In this model the z-average is computed from the moments of the
  input distribution, so it carries no fitting noise. An instrument would fit it from the
  same noisy curve. This is declared in the report (Table 10) and is a real limitation of the
  verification, not a hidden one.
- **PBS and toluene constants.** They are in the code but their `n` and `eta` values are
  stated handbook numbers without a line-checked source in the audit. They are not used for
  any claim in the report.
- **Zeta potential.** Not modelled, and not claimed anywhere.
- **The GUI screenshot.** It is a real capture of the program running on a virtual X display
  (Xvfb `:97`), not a mock-up, but it is a capture: its pixels are not reproduced by
  `tools.check_all`. The capture script is committed so it can be regenerated.

## Reproduce

```
cd assignments/03-dls-simulator
uv sync --frozen
uv run python -m tools.check_all
```

The only step that needs the network is the DOI resolution inside `check_pdf.py`; add
`--offline` to skip it.

## 2026-12-07 - Appendix A, byte-exact (issue #81)

The appendix used to break every source line wider than 94 characters at a space and indent
the continuation (`_wrap_code`), which split 117 lines of `report/generate_pdf_report.py` and
5 of `dlssim/plot.py`, and it never printed `report/__init__.py`. Both are fixed; the build now
prints each file line for line and `check_pdf` reads the appendix back to prove it.

What changed, in `report/generate_pdf_report.py` and `report/check_pdf.py`:

| item | before | after |
| --- | --- | --- |
| files in Appendix A | 14 | 15 (`report/__init__.py` added) |
| `report/generate_pdf_report.py` in the appendix | 835 printed lines for a 718-line file (+117) | every non-blank line of the file, 754 of them after this change |
| `dlssim/plot.py` in the appendix | 535 printed lines for a 530-line file (+5) | 530 of 530 |
| code face | Courier, standard encoding | DejaVuSansMono, embedded |
| a line over the frame | wrapped at a space | set smaller, never broken |
| gate | `check_pdf` could not import (`DOIS` absent) | `appendix: 15 files, 2696 source lines verbatim (ok)` |

The face had to change with the wrap: under Courier's standard encoding a `•` in
`generate_pdf_report.py` extracted as U+007F, so the copy-out was not the source either. DejaVu
Sans Mono is embedded, so `•`, `—`, `–`, `°`, `µ` and the umlauts in the reference list print and
extract as themselves.

The manifest is now one function, `appendix_manifest()`, used by both the appendix and the gate,
so a file cannot be printed in one place and forgotten in the other. `check_appendix()` reads
the appendix out of the built PDF and requires every non-blank source line, in order, after its
heading.

| # | command | result |
| --- | --- | --- |
| 1 | `uv run python -m report.generate_pdf_report` | 48 body pages; then the pre-existing pypdf 7.0.1 `DeprecationError` in `_prepend_cover` (#45), so the built file has no cover |
| 2 | `uv run python -m report.check_pdf --offline` | `appendix : 15 files, 2696 source lines verbatim (ok)`; five other needles still fail, all pre-existing: `173 deg`, `Appendix A: the code`, `Appendix B: constants and records`, `Appendix C: the generated tables`, `github.com/OBODA0/quantum-physics` |
| 3 | append a line to `dlssim/mie.py`, do not rebuild, run check 2 | `FAIL: dlssim/mie.py stops after 61 printed lines, at source line 78; the appendix goes on to dlssim/plot.py` - the check can fail |
| 4 | `uv run python -m pytest -q` | 19 passed |

What this proves. The appendix of a rebuilt PDF is the source: 15 files, 2696 non-blank lines,
each compared character for character against the file it came from. A source edited without a
rebuild, or a reflow reintroduced, fails the gate instead of shipping.

What it does not prove. Blank lines are not compared, because a PDF text copy does not carry
them; the only difference between the printed block and the file is those lines and the running
header and footer. The committed PDF is unchanged by this branch - it is still the 50-page file
with the wrapped appendix, and #45 owns the rebuild that replaces it. The cover page is missing
from the measured build for the pypdf reason above, and the appendix page range is quoted on the
coverless build (pages 8-48 of 48; 9-49 of 49 with the cover).

## 2026-12-07 - Figure 6, the rightward shift (issue #43)

`report/shift_figure.py` draws `report/figures/fig_shift.png` from four cases that all share
the instrument settings in `report/cases.py` (water, 25 C, 173 deg, 632.8 nm, one q, beta
0.85): d0 = 20, 50, 120 nm with no clusters, and alpha = 0 against 0.25 at d0 = 50 nm. The
d0 = 50 nm, alpha = 0 curve is drawn in both panels, so the two sweeps share it. Each curve
carries its half-decay point (g2 - 1 = beta / 2, interpolated in log tau), and the legend
prints Gamma-bar, D_z, PDI and tau_1/2 for that curve; the same block is embedded in the PNG
as the `ShiftNumbers` text chunk.

| # | command | result |
| --- | --- | --- |
| 1 | `uv run python -m pytest -q` | 24 passed |
| 2 | `uv run python -m report.shift_figure` | wrote `report/figures/fig_shift.png`; printed the block below |
| 3 | `uv run python -m report.check_numbers` | `PASS: Figure 6 prints 22 numbers that match the model`; the PDF leg still fails 53 of 66 (below) |
| 4 | the same gate on a PNG whose block was edited by hand (16.42 -> 16.99) | `FAIL: fig_shift.png: the printed block is stale at line 2 ...` - the check can fail |

The block the gate compares:

```
curve       Gamma/1e3 s^-1  D_z/um2 s^-1    PDI  tau_half/us
20 nm                16.42         23.58  0.010         21.1
50 nm                 6.58          9.45  0.010         52.7
120 nm                2.77          3.98  0.010        125.3
a = 0.00              6.58          9.45  0.010         52.7
a = 0.25              5.24          7.53  0.240         68.8

tau_half(120 nm / 20 nm) = 5.93
tau_half(a = 0.25 / a = 0.00) = 1.30
```

What it proves. At fixed q the half-decay moves right by 5.93x when the diameter moves by
6x, and z-average by 5.93x (20.80 -> 123.27 nm): the shift is the inverse-diameter law acting
on the lag axis, measured on the curve, not asserted. Turning 25 % of the scattered intensity
into clusters at the same d0 moves the half-decay right by only 1.30x while PDI goes from
0.010 to 0.240 and the z-average to 65.12 nm: a cluster is not a bigger particle, and the
cumulant PDI is what separates the two.

What it does not prove. tau_1/2 is interpolated between samples of a 220-point log grid, so
it carries a grid error of about 0.1 %; it is not an instrument precision. Nothing here is
compared with a measured correlation function. The half-decay marker is a property of the
simulated curve as sampled, and the script raises rather than snapping the marker when the
grid does not bracket beta / 2.

Two pre-existing defects this change does not fix, both recorded in `TASK.md`:

1. **`numbers_source.py` was unimportable on `main`.** The `0a7a8eb` merge kept an older
   `report/tables.py` and dropped the `*_rows()` interface that `numbers_source.py`,
   `make_figures.py` and `check_numbers.py` import, so the number gate could not start. The
   row functions are restored from `13adc9c`; only that interface is back, and the writer
   that regenerated `tables.md` from them is not, because the committed `tables.md` predates
   the PDI = mu2 / Gamma^2 correction in `2e7aa29`.
2. **The PDF leg of `check_numbers` fails 53 of 66 numbers on the committed PDF.** That was
   measured before this change (the committed 50-page PDF is not the build `check_numbers`
   was written against); this change neither causes nor worsens it. The rebuild that adds
   section 6 also rebuilds the PDF and is where those 53 are resolved.

## 2026-12-07 - the delivered PDF, rebuilt and gated (issue #45)

The submitted file is now the artifact the build produces, and both gates pass on it. The
PDF is 57 pages: the cover page, 10 pages of body text (pp. 2-11) with 6 figures and 5 tables,
and Appendix A (pp. 12-57, 15 files, 3087 non-blank source lines read back out of the PDF in
order). Section 7, "The correlation shifts to the right", is new: pp. 8-11, Figure 6 on p. 9,
and the conclusion moved from 7 to 8.

| # | command | result |
| --- | --- | --- |
| 1 | `uv run python -m pytest -q` | 24 passed in 6.52s |
| 2 | `uv run python -m tools.check_all` | `all steps passed` |
| 3 | `uv run python -m report.check_pdf` | PASS: 57 pages, 144383 characters, no embedded files, 12 URI links, appendix `15 files, 3087 source lines verbatim (ok)`, the 10 references' 6 DOIs all resolve through the handle registry with handle responseCode 1 |
| 4 | `uv run python -m report.check_numbers` | `PASS: 230 quoted numbers and table cells match the model`; `PASS: Figure 6 prints 22 numbers that match the model` |
| 5 | clean room: `git clone --branch mo/a3-scenario` to a scratch directory, `uv sync --frozen`, `uv run python -m tools.check_all` | `all steps passed`; `git status --short` empty; the rebuilt PDF is byte-identical to the committed one (md5 `12b9bdbd0b0551cf6339ab137d5c4f5d`) |

### What had to be repaired for those gates to mean anything

1. **The cover.** pypdf 7.0.1 (locked) removed `PageObject.replace_contents()`, which
   `merge_page()` calls, so every build since the lock update died in `_prepend_cover` and left
   a coverless file. The cover is now attached to the `PdfWriter` before the footer is stamped
   onto `writer.pages[0]`. The build works on the locked pypdf with no `--with 'pypdf<7'`, and
   the printed date is one constant, `SUBMISSION_DATE` in `report/make_cover.py` (07.12.2026),
   so a rebuild is byte-identical and the cover cannot keep claiming an old submission date.
2. **The base case was two different cases.** `report/cases.py` `BASE` had
   `aggregation=0.08`, whose outputs (z 56.37 nm, PDI 0.0883, tau_c 0.1651 ms, 173.6 kcps)
   appear nowhere in the document, while `dlssim/cli.py` and `dlssim/gui.py` default to 0.14
   and every caption, the dashboard capture and Tables 3-5 quote the 0.14 case (z 59.5 nm,
   PDI 0.1433 fitted / 0.1164 exact, tau_c 0.1741 ms, Gamma-bar 5743.4 s^-1, D_z 8.249
   um^2/s). `BASE` is now 0.14 and the docstring says why. Nothing else moved: the 0.14
   values were already the ones in the file.
3. **The number gate was measuring the wrong thing.** `check_numbers` compared
   `quoted_numbers()` against the PDF, but the builder never consumed that dictionary: it was
   a list of values from `report/tables.py` that no build printed, which is why the old gate
   failed 52 of 66 on a PDF that was internally consistent. The gate now checks three things
   that the document actually prints: the caption and prose numbers (`quoted_numbers`, 31
   entries), section 7's numbers (`quoted_shift_numbers`, 42 entries) and every non-header cell
   of the five typeset tables (157 cells) - 230 values in total - and compares Figure 6's
   `ShiftNumbers` block with a fresh recomputation (22 values). `quoted_numbers` itself was
   reduced from 66 entries, many of them for numbers no build ever printed, to the 31 the text
   carries.
4. **`check_pdf`'s needles.** Five `REQUIRED_TEXT` strings described a 66-page, ten-figure,
   three-appendix build that has not existed for weeks (`173 deg`, `Appendix A: the code`,
   `Appendix B: constants and records`, `Appendix C: the generated tables`,
   `github.com/OBODA0/quantum-physics`). The list now names text this build prints
   (`Siegert`, `Rayleigh-Gans`, `Figure 6`, `Appendix A: the complete Python source code`), the
   repository URL is printed in the appendix introduction rather than assumed present, and a
   new `SECTIONS` list requires the ten top-level headings to appear in document order, so a
   dropped or renumbered section fails the gate instead of silently moving the page map.
5. **`report/README.md`** described the same 66-page document: its page map, its ten figures
   and its three appendices. It now describes the 57-page file that exists, figure by figure
   with the file behind each one, and records which figures a gate can read.

### What this proves

The committed PDF is the file `tools.check_all` produces from the committed sources, every
number printed in its prose, captions, the five tables and Figure 6 is recomputed at gate time
and found in it, the appendix is the source line for line, and the ten references' DOIs
resolve. Section 7's four-link chain is stated with each claim tagged measured, cited or
inferred, and the numbers behind the measured tags are the ones the gate checks.

### What it does not prove

- **Not an experiment.** Every number is the simulator's. Nothing here is compared with a
  measured correlation function or with published DLS data; the report says so in section 7.4
  and in Table 3's caption.
- **Inferred claims stay inferred.** That a cluster share and a size increase cannot be
  separated on the curve alone, that the second inverted population's diameter is good to a
  few percent, and that aggregation would leave a photoluminescence band where it was are
  arguments from the model, tagged `inferred` in the text, not measurements.
- **Five of the six figures are pixels.** Figures 1-5 carry their labels in the image, so a
  text gate cannot read them; only the numbers their captions quote are checked. Figure 6 is
  the one a gate can read.
- **The 5.5 d0 cluster factor is the model's own.** No external source is claimed for it, and
  section 7.4 says so rather than dressing it as literature.
- **AI detection and grader behaviour.** Neither is observable from this repository, and
  neither is claimed anywhere in the report.
- **The Canvas record.** This file proves what the artifact contains. What was uploaded, when,
  and under which attempt is issue #46, read back from the LMS API after the upload - not
  inferred from a 200.
