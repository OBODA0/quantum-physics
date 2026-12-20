# Verification: report figures and tables (#75)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/report-figures` with `uv` and Python 3.14.9. This file records only #75;
the shared `project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The report figure script regenerates three page-width figures at 300 dpi and its captions file from the study CSV files | `uv run python report/figures/make_report_figures.py` | `wrote .../report/figures/fig_oxidation.png and fig_oxidation.pdf`; same for `fig_diffusion_profiles` and `fig_diffusion_junction`; `wrote captions.md` |
| The report table script regenerates both report tables from the study CSV files and the two verification comparison tables | `uv run python report/tables/make_report_tables.py` | `wrote .../report/tables/table_parameters.md`; `wrote .../report/tables/table_handcheck.md` |
| The three PNG figures are about 3.5 in wide at 300 dpi | PIL size check below | `fig_diffusion_junction.png 1033x1463` (3.443 in wide); `fig_diffusion_profiles.png 1035x1525` (3.45 in wide); `fig_oxidation.png 1033x1417` (3.443 in wide) |
| Rerunning both scripts gives identical figure and table bytes | sha256 before and after rerun below | `diff` returned empty and printed `DETERMINISTIC`; five hashes matched |
| `report/build.py` already embeds images and markdown tables; no extension was needed | `uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w75-fixture.docx` | `Wrote DOCX: .../w75-fixture.docx`, `Wrote PDF: .../w75-fixture.pdf`, `Page count: 1` |
| A probe manuscript with the three report figures and both report tables builds through the same script | probe build below | `Wrote DOCX: .../w75-probe.docx`, `Wrote PDF: .../w75-probe.pdf`, `Page count: 4`; `inline_shapes 3`; `tables 3`; image widths `[3.2, 3.2, 3.2]` in; table rows `[3, 18, 7]`; captions show `TABLE I`, `Fig. 1`, `Fig. 2`, `Fig. 3`, `TABLE II` |
| The package test suite stays green | `uv run pytest -q` | `193 passed in 0.64s` |

Exact `uv run python report/figures/make_report_figures.py` output:

```text
wrote /home/oboda/.hermes/cache/scratch/w75/project-fabrication-sim/report/figures/fig_oxidation.png and fig_oxidation.pdf
wrote /home/oboda/.hermes/cache/scratch/w75/project-fabrication-sim/report/figures/fig_diffusion_profiles.png and fig_diffusion_profiles.pdf
wrote /home/oboda/.hermes/cache/scratch/w75/project-fabrication-sim/report/figures/fig_diffusion_junction.png and fig_diffusion_junction.pdf
wrote captions.md
```

Exact `uv run python report/tables/make_report_tables.py` output:

```text
wrote /home/oboda/.hermes/cache/scratch/w75/project-fabrication-sim/report/tables/table_parameters.md
wrote /home/oboda/.hermes/cache/scratch/w75/project-fabrication-sim/report/tables/table_handcheck.md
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
$ sha256sum report/figures/fig_*.png report/tables/table_*.md > /tmp/h1.txt
$ uv run python report/figures/make_report_figures.py > /dev/null
$ uv run python report/tables/make_report_tables.py > /dev/null
$ sha256sum report/figures/fig_*.png report/tables/table_*.md > /tmp/h2.txt
$ diff /tmp/h1.txt /tmp/h2.txt && echo DETERMINISTIC
DETERMINISTIC
```

The five hashes compared by that run:

```text
f68747181a7a7eb7f85c34292cb5eb8fa4982d9d8ed99c1bb6aa9fc6a51e7504  report/figures/fig_oxidation.png
0c46be66b239d895a87be9d7c862c4e6d73a40d409611ed8c9d029552fbacc7c  report/figures/fig_diffusion_profiles.png
2c6418fb1f6268d72e5e908811673a69d6c8d653c1aa30638b88829bbbfb0f74  report/figures/fig_diffusion_junction.png
c17bf30c40b4551b0595814f46f8789a4698cb9596cd1e2c9058ece49b5e4d9f  report/tables/table_parameters.md
4849d9d38f30df226dee17f72263d665bec320e930078a423fb4ec2093f2c774  report/tables/table_handcheck.md
```

Exact fixture build:

```text
$ uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w75-fixture.docx
Wrote DOCX: /home/oboda/.hermes/cache/scratch/w75-fixture.docx
Wrote PDF: /home/oboda/.hermes/cache/scratch/w75-fixture.pdf
Page count: 1
```

Exact probe build and DOCX check. The probe file `/home/oboda/.hermes/cache/scratch/w75-probe.md` is a scratch copy of `report/fixtures/fixture.md` with the three image lines and the two table files inserted before the references section. It is not committed.

```text
$ uv run python report/build.py /home/oboda/.hermes/cache/scratch/w75-probe.md --out /home/oboda/.hermes/cache/scratch/w75-probe.docx
Wrote DOCX: /home/oboda/.hermes/cache/scratch/w75-probe.docx
Wrote PDF: /home/oboda/.hermes/cache/scratch/w75-probe.pdf
Page count: 4

$ uv run python -c "from docx import Document
d = Document('/home/oboda/.hermes/cache/scratch/w75-probe.docx')
print('inline_shapes', len(d.inline_shapes))
print('tables', len(d.tables))
print('paragraph captions', [p.text[:60] for p in d.paragraphs if p.text.startswith('TABLE') or p.text.startswith('Fig.')])
print('image widths in', [round(s.width / 914400, 2) for s in d.inline_shapes])
print('table rows', [len(t.rows) for t in d.tables])"
inline_shapes 3
tables 3
paragraph captions ['TABLE I\nWorked oxidation cases for the fixture.', 'Fig. 1. Silicon thermal oxidation sweep, 900 to 1200 °C.', 'Fig. 2. Two-step dopant diffusion profiles.', 'Fig. 3. Junction depth against background concentration C_B.', 'TABLE I\nParameters and sweep conditions for the oxidation an', 'TABLE II\nHand-check comparison of the closed-form kernels ag']
image widths in [3.2, 3.2, 3.2]
table rows [3, 18, 7]
```

Exact test output tail:

```text
$ uv run pytest -q
........................................................................ [ 37%]
........................................................................ [ 74%]
.................................................                        [100%]
193 passed in 0.64s
```

## What each report artifact reads and writes

- `report/figures/make_report_figures.py` reads `figures/oxidation_sweep.csv`, `figures/diffusion_profiles.csv`, and `figures/diffusion_sweep.csv` (written by `figures/make_oxidation.py` and `figures/make_diffusion.py`). It writes `report/figures/fig_oxidation.{png,pdf}`, `fig_diffusion_profiles.{png,pdf}`, `fig_diffusion_junction.{png,pdf}`, and `report/figures/captions.md`. Captions name the script and input CSV for each figure.
- `report/tables/make_report_tables.py` reads the three study CSV files and the comparison tables in `VERIFICATION.md` (#178) and `verification/p2-diffusion-proof.md` (#179). It writes `report/tables/table_parameters.md` and `report/tables/table_handcheck.md`. Both files use the build.py `**TABLE ...**` caption markup and carry a table note naming the script and input files. Hand-check tool values are rounded to four significant figures and differences to two significant figures, with analytic values and tolerances copied from the verification tables.

## Not verified

- The full manuscript with #185 §e prose is not on this branch, so the final page count with all figures and tables inline is not measured. The probe build and the fixture build only check the embedding path.
- LibreOffice rendered the DOCX and PDF; Word layout and Word page count are not checked.
- Figures were inspected at 300 dpi with the vision check described in the PR; print output on paper is not checked.
