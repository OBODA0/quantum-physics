# Verification: report figures and tables (#75)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/report-figures` (rebased on `main` at `eb31192`) with `uv` and Python
3.14.9. This file records only #75; the shared
`project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The report figure script regenerates three page-width figures at 300 dpi and its captions file from the study CSV files | `uv run python report/figures/make_report_figures.py` | `wrote .../report/figures/fig_oxidation.png and fig_oxidation.pdf`; same for `fig_diffusion_profiles` and `fig_diffusion_junction`; `wrote captions.md` |
| The report table script regenerates both report tables from the study CSV files and the two verification comparison tables | `uv run python report/tables/make_report_tables.py` | `wrote .../report/tables/table_parameters.md`; `wrote .../report/tables/table_handcheck.md` |
| The three PNG figures are about 3.5 in wide at 300 dpi | PIL size check below | `fig_diffusion_junction.png 1033x1463` (3.443 in wide); `fig_diffusion_profiles.png 1035x1525` (3.45 in wide); `fig_oxidation.png 1033x1417` (3.443 in wide) |
| Rerunning both scripts gives identical figure and table bytes | sha256 before and after rerun below | `diff` returned empty and printed `DETERMINISTIC`; nine hashes matched (three PNG, three PDF, `captions.md`, two table markdown files) |
| `report/build.py` embeds images and markdown tables; its `add_table` gained the token-width allocation described below so report tables fit the 3.5 in column (fixture build unchanged) | `uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w195-fixture.docx` | `Wrote DOCX: .../w195-fixture.docx`, `Wrote PDF: .../w195-fixture.pdf`, `Page count: 1` |
| A probe manuscript with the three report figures and both report tables builds through the same script | probe build below | `Wrote DOCX: .../w195-probe.docx`, `Wrote PDF: .../w195-probe.pdf`, `Page count: 3`; `inline_shapes 3`; `tables 3`; image widths `[3.2, 3.2, 3.2]` in; table rows `[3, 18, 7]`; captions show `TABLE I`, `Fig. 1`, `Fig. 2`, `Fig. 3`, `TABLE II` |
| Both report tables fit the 3.5 in column with no broken header or value tokens | python-docx widths and `pdftotext -layout -f 3 -l 3` below | TABLE I column widths `[1.486, 2.014]` in; TABLE II column widths `[0.722, 0.667, 0.778, 0.722, 0.612]` in; every report-table column is at least 0.612 in; headers `Parameter Value`, `Case Analytic Tool Difference Tolerance` print whole; values and units print on one line (`2.85 h`, `1.096e14 cm⁻²`, `±5e12 cm⁻²`, `227.8 nm`) |
| The package test suite stays green | `uv run pytest -q` | `217 passed in 0.59s` |

Exact `uv run python report/figures/make_report_figures.py` output:

```text
wrote /home/oboda/.hermes/cache/scratch/w195fix/project-fabrication-sim/report/figures/fig_oxidation.png and fig_oxidation.pdf
wrote /home/oboda/.hermes/cache/scratch/w195fix/project-fabrication-sim/report/figures/fig_diffusion_profiles.png and fig_diffusion_profiles.pdf
wrote /home/oboda/.hermes/cache/scratch/w195fix/project-fabrication-sim/report/figures/fig_diffusion_junction.png and fig_diffusion_junction.pdf
wrote captions.md
```

Exact `uv run python report/tables/make_report_tables.py` output:

```text
wrote /home/oboda/.hermes/cache/scratch/w195fix/project-fabrication-sim/report/tables/table_parameters.md
wrote /home/oboda/.hermes/cache/scratch/w195fix/project-fabrication-sim/report/tables/table_handcheck.md
```

Exact PIL size check:

```text
$ uv run python -c "from PIL import Image; from pathlib import Path
for p in sorted(Path('report/figures').glob('*.png')):
    im = Image.open(p)
    print(p.name, im.size, 'width_in_at_300dpi', round(im.size[0]/300, 3), 'height_in', round(im.size[1]/300,3))"
fig_diffusion_junction.png (1033, 1463) width_in_at_300dpi 3.443 height_in 4.877
fig_diffusion_profiles.png (1035, 1525) width_in_at_300dpi 3.45 height_in 5.083
fig_oxidation.png (1033, 1417) width_in_at_300dpi 3.443 height_in 4.723
```

Exact determinism check:

```text
$ sha256sum report/figures/fig_*.png report/figures/fig_*.pdf report/figures/captions.md report/tables/table_*.md > /home/oboda/.hermes/cache/scratch/w195-h1.txt
$ uv run python report/figures/make_report_figures.py > /dev/null
$ uv run python report/tables/make_report_tables.py > /dev/null
$ sha256sum report/figures/fig_*.png report/figures/fig_*.pdf report/figures/captions.md report/tables/table_*.md > /home/oboda/.hermes/cache/scratch/w195-h2.txt
$ diff /home/oboda/.hermes/cache/scratch/w195-h1.txt /home/oboda/.hermes/cache/scratch/w195-h2.txt && echo DETERMINISTIC
DETERMINISTIC
```

The nine hashes compared by that run:

```text
f68747181a7a7eb7f85c34292cb5eb8fa4982d9d8ed99c1bb6aa9fc6a51e7504  report/figures/fig_oxidation.png
0c46be66b239d895a87be9d7c862c4e6d73a40d409611ed8c9d029552fbacc7c  report/figures/fig_diffusion_profiles.png
2c6418fb1f6268d72e5e908811673a69d6c8d653c1aa30638b88829bbbfb0f74  report/figures/fig_diffusion_junction.png
8de779d7b7f71b78af47fedce13eaf48bd153ec2420e50cf478e27ac269ef17f  report/figures/fig_oxidation.pdf
9d2f6aa9152bd718845e6898910973e1a40a85576c9fb661a4fa0bffc9939f42  report/figures/fig_diffusion_profiles.pdf
9871ba394f3e126e7741170b0d7f2403b05e8da4458151c36a9040982c09c4c8  report/figures/fig_diffusion_junction.pdf
7b22f87f3f5108b82256b896f762363d4467f39072a0d33e0363ac5bddbc0b4d  report/figures/captions.md
58736b6390e296862abcd1047c7389b77028a9abbc716742ded2c57f7d84dacc  report/tables/table_parameters.md
530a8d7601fc3f10821090a484652ba13e5a15ea3e6c2b3e04c0dfa8d0c1473f  report/tables/table_handcheck.md
```

Exact fixture build:

```text
$ uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w195-fixture.docx
Wrote DOCX: /home/oboda/.hermes/cache/scratch/w195-fixture.docx
Wrote PDF: /home/oboda/.hermes/cache/scratch/w195-fixture.pdf
Page count: 1
```

Exact probe build and DOCX check. The probe file
`/home/oboda/.hermes/cache/scratch/w195-probe.md` is a scratch copy of
`report/fixtures/fixture.md` with the three image lines and the two table files
inserted before the references section. It is not committed.

```text
$ uv run python report/build.py /home/oboda/.hermes/cache/scratch/w195-probe.md --out /home/oboda/.hermes/cache/scratch/w195-probe.docx
Wrote DOCX: /home/oboda/.hermes/cache/scratch/w195-probe.docx
Wrote PDF: /home/oboda/.hermes/cache/scratch/w195-probe.pdf
Page count: 3

$ uv run python -c "from docx import Document
d = Document('/home/oboda/.hermes/cache/scratch/w195-probe.docx')
print('inline_shapes', len(d.inline_shapes))
print('tables', len(d.tables))
print('paragraph captions', [p.text[:60] for p in d.paragraphs if p.text.startswith('TABLE') or p.text.startswith('Fig.')])
print('image widths in', [round(s.width / 914400, 2) for s in d.inline_shapes])
print('table rows', [len(t.rows) for t in d.tables])
for i, t in enumerate(d.tables):
    print(f'table {i} widths in', [round(c.width / 914400, 3) for c in t.columns])"
inline_shapes 3
tables 3
paragraph captions ['TABLE I\nWorked oxidation cases for the fixture.', 'Fig. 1. Silicon thermal oxidation sweep, 900 to 1200 °C.', 'Fig. 2. Two-step dopant diffusion profiles.', 'Fig. 3. Junction depth against background concentration C_B.', 'TABLE I\nParameters and sweep conditions for the oxidation an', 'TABLE II\nHand-check comparison of the closed-form kernels ag']
image widths in [3.2, 3.2, 3.2]
table rows [3, 18, 7]
table 0 widths in [0.467, 0.933, 0.7, 0.874, 0.526]
table 1 widths in [1.486, 2.014]
table 2 widths in [0.722, 0.667, 0.778, 0.722, 0.612]
```

Table 1 is TABLE I (two columns, 18 rows including the header) and table 2 is
TABLE II (five columns, seven rows including the header). Both total 3.5 in,
the column width from `ieee-style.json`: `(8.5 - 0.625 - 0.625 - 0.25) / 2`.
`report/build.py` was changed in `add_table` so that when the desired widths
exceed the column, each column first receives its longest unbreakable token width
and the remaining width goes to columns whose full cells still need room. That
keeps numeric value-plus-unit cells from breaking while long parameter and case
cells wrap at spaces. Nonbreaking spaces join each value and its unit.

Layout check on the table page:

```text
$ pdftotext -layout -f 3 -l 3 /home/oboda/.hermes/cache/scratch/w195-probe.pdf -
                                                                    TABLE II
                                      HAND-CHECK COMPARISON OF THE CLOSED-FORM KERNELS AGAINST THE
                                                               ANALYTIC VALUES.

Case                 Analytic             Tool     Difference    Tolerance
Oxidation: 100         2.85 h          2.854 h      +0.0039 h     ±0.005 h
Oxidation: 500         0.67 h         0.6714 h      +0.0014 h      ±0.005 h
Diffusion:           41.8 nm         41.79 nm       -0.013 nm     ±0.05 nm
Diffusion:        1.1e14 cm⁻²   1.096e14 cm⁻²    -3.7e11 cm⁻² ±5e12 cm⁻²
Diffusion:          1.076 µm         1.078 µm     +0.0018 µm     ±0.005 µm
Diffusion:            227 nm         227.8 nm        +0.75 nm        ±1 nm

                                 TABLE I
 PARAMETERS AND SWEEP CONDITIONS FOR THE OXIDATION AND DIFFUSION
                            STUDIES.
Parameter                      Value
Oxidation: Temperature sweep   900 to 1200 °C in 25 °C steps
Oxidation: Ambient             dry O₂, wet H₂O
Oxidation: Orientation         (100), (111)
Oxidation: Time                1.0 h
Oxidation: Dry target          100 nm
Oxidation: Wet target          500 nm
Oxidation: Rate models         Arrhenius sweep; D04 s13 table rows
Diffusion: Species             B, P, As
Diffusion: Background C_B      1e14 to 1e17 cm⁻³, 10 log-spaced values
Diffusion: Predep T            B 900, P 900, As 1100 °C
Diffusion: Predep time         600 s
Diffusion: Predep C_s          B 1.20e20, P 7.00e20, As 2.00e21 cm⁻³
Diffusion: Drive-in T          B 1100, P 1100, As 1200 °C
Diffusion: Drive-in time       3600 s
Diffusion: Depth grid          1 to 1e4 nm in 241 log-spaced points
Diffusion: Deck 05 C_B         1e16 cm⁻³
Diffusion: Deck 05 C_s         1.3e20 cm⁻³
```

The long Case cells wrap at spaces in the PDF (for example `Diffusion:` then
`Predep Q, 900` on the next line); no header word, number, or unit breaks
mid-token, and every value plus unit prints together on one line.

Exact test output tail:

```text
$ uv run pytest -q
........................................................................ [ 33%]
........................................................................ [ 66%]
........................................................................ [ 99%]
.                                                                        [100%]
217 passed in 0.59s
```

## What each report artifact reads and writes

- `report/figures/make_report_figures.py` reads `figures/oxidation_sweep.csv`, `figures/diffusion_profiles.csv`, and `figures/diffusion_sweep.csv` (written by `figures/make_oxidation.py` and `figures/make_diffusion.py`). It writes `report/figures/fig_oxidation.{png,pdf}`, `fig_diffusion_profiles.{png,pdf}`, `fig_diffusion_junction.{png,pdf}`, and `report/figures/captions.md`. Captions name the script and input CSV for each figure.
- `report/tables/make_report_tables.py` reads the three study CSV files and the comparison tables in `VERIFICATION.md` (#178) and `verification/p2-diffusion-proof.md` (#179). It writes `report/tables/table_parameters.md` and `report/tables/table_handcheck.md`. Both files use the build.py `**TABLE ...**` caption markup and carry a table note naming the script and input files. TABLE I has a Parameter column with the Study prefix and a Value column, with the unit carried on each value; TABLE II has Case (model prefixed), Analytic, Tool, Difference, and Tolerance columns, with each unit carried on the value and a nonbreaking space between them. Hand-check tool values are rounded to four significant figures and differences to two significant figures, with analytic values and tolerances copied from the verification tables.

## Not verified

- The full manuscript with #185 section e prose is not on this branch, so the final page count with all figures and tables inline is not measured. The probe build and the fixture build only check the embedding path.
- LibreOffice rendered the DOCX and PDF; Word layout and Word page count are not checked.
- Figures were inspected at 300 dpi; print output on paper is not checked.
