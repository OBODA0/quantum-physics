# Verification: report title, abstract, §e Results and §f Conclusion (#185)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` in the worktree
`/home/oboda/.hermes/cache/scratch/w199reb` on branch `w199-rebase` (the rebased
#185 branch pushed to `origin/work/report-results`) with `uv` and Python 3.14.9.
The report figures, tables and `verification/p2-report-figures.md` are
`origin/main`'s #195 versions, and `report/build.py` keeps main's token-width
allocation with #185's row-page properties on top. This file records only #185;
the shared `project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The manuscript with the title block, abstract, §e and §f and #195's reshaped report tables builds through the #184 chain to the two-column .docx and the PDF, and the page count is inside the 6 to 10 range | `uv run python report/build.py report/manuscript.md --out report/report.docx` | `Wrote DOCX: report/report.docx`; `Wrote PDF: report/report.pdf`; `Page count: 8` |
| pdfinfo and pypdf agree on 8 US Letter pages | `pdfinfo report/report.pdf \| grep -E "Pages\|Page size"` and `uv run python -c "from pypdf import PdfReader; print('pypdf pages:', len(PdfReader('report/report.pdf').pages))"` | `Pages: 8`; `Page size: 612 x 792 pts (letter)`; `pypdf pages: 8` |
| The .docx carries the title block, abstract, index terms, sections A to F with E Results and F Conclusion, citations [1] to [6], three figures and two tables | python-docx check below | `sections 3 columns 1,2,1`; six headings with `E. Results` and `F. Conclusion`; citations `[1]=10 [2]=26 [3]=40 [4]=36 [5]=6 [6]=2`; `images 3 tables 2`; image widths `[3.2, 3.2, 3.2]` in; table rows `[18, 7]`; table columns `[2, 5]`; table grid sums `[3.5, 3.501]` in |
| Every figure and table is cited in §e with its report-tree path and a caption that names the generating script and the data file | `grep -n "report/figures/fig_\|report/tables/table_" report/manuscript.md` and the caption check below | Table I path at manuscript line 55, Fig. 1 at line 83, Fig. 2 at line 91, Fig. 3 at line 93, Table II at line 101; captions `Fig. 1.`, `Fig. 2.`, `Fig. 3.`, `TABLE I`, `TABLE II` |
| The title, authors and affiliation are the two team members and the course line | python-docx check below | `title Silicon Thermal Oxidation and Two-Step Dopant Diffusion: A Closed-Form Thermal-Budget Simulator`; `Mohamed Oboda (2111011090) and Mert Solmaz (2311011039)`; `EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027` |
| The manuscript reports two studies on different parameter sets and conditions | CSV row check below | oxidation: 68 rows over 900 to 1200 °C, dry and wet, (100) and (111), 1 h thickness and time to 100 nm dry or 500 nm wet; diffusion: 31 rows, one Deck 05 hand-check row plus 30 sweep rows for B, P and As over ten C_B values from 1e14 to 1e17 cm⁻³, with two-step recipes that differ in species, C_s and drive-in temperature |
| The §e numbers match the committed CSV files and the generated results tables | CSV row check below | `900.0 dry 1h_nm= 9.3 t_target_h= 12.9539`; `1000.0 wet 1h_nm= 389.5 t_target_h= 1.45836`; `1200.0 wet 1h_nm= 868.1 t_target_h= 0.354148`; `table rows: [('1000.0', 'dry', '100', '49.1204', '2.85393'), ...]`; Deck 05 `9.30836e-16`, `1.09625e+14`, `41.7869`, `2.71708e+18`, `1.07781`; `B 1e+14 52.077 1.44899`, `B 1e+17 35.316 0.81721`; `As 1e+14 273.798 2.06714`, `As 1e+17 203.698 1.4872`; `diffusion_sweep rows: 31`, `profiles rows: 1205` |
| The new prose passes the unslop scan and has no placeholders | python scan below | every checked pattern returns 0; `placeholders []`; `new_words 2528`; manuscript `5868` words total |
| The existing simulator suite stays green with the merged #196/#197/#198/#195 work and the build-chain table change | `uv run pytest -q` | `217 passed in 0.57s` |
| The table width change leaves the layout fixture at one page | `uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w199reb/fixture-check.docx` | `Wrote DOCX: /home/oboda/.hermes/cache/scratch/w199reb/fixture-check.docx`, `Wrote PDF: /home/oboda/.hermes/cache/scratch/w199reb/fixture-check.pdf`, `Page count: 1` |
| The reshaped #195 tables render inside the 3.5 in column with whole headers and no mid-word breaks | python-docx grid check and `pdftotext -layout report/report.pdf -` | Table I (2 columns) grid widths `[1.486, 2.014]` in; Table II (5 columns) `[0.722, 0.667, 0.778, 0.722, 0.612]` in; every report-table column is at least 0.612 in; headers `Parameter Value` and `Case Analytic Tool Difference Tolerance` print whole; values and units print on one line |
| The committed report tree is clean after rebuilding and rerunning both report scripts | `git status --porcelain` | no output after the report commit |

## Build and page count

Exact `uv run python report/build.py report/manuscript.md --out report/report.docx` output:

```text
Wrote DOCX: report/report.docx
Wrote PDF: report/report.pdf
Page count: 8
```

Exact `pdfinfo report/report.pdf` lines and pypdf line:

```text
Pages:           8
Page size:       612 x 792 pts (letter)
pypdf pages: 8
```

The document has 8 pages, inside the 6 to 10 page requirement. The fixture build
still prints `Page count: 1`.

## .docx structure

Exact python-docx check and output:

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
print("image widths in", [round(s.width.inches, 2) for s in d.inline_shapes])
print("table rows", [len(t.rows) for t in d.tables])
print("table cols", [len(t.columns) for t in d.tables])
print("table grid in", [round(sum(int(c.get(qn("w:w"))) for c in t._tbl.tblGrid.findall(qn("w:gridCol"))) / 1440, 3) for t in d.tables])
caps = [p.text.strip() for p in d.paragraphs if re.match(r"^(Fig\. \d+\.|TABLE [IVX]+)", p.text.strip())]
for c in caps:
    print("caption:", c[:80])
print("title", d.paragraphs[0].text)
```

```text
sections 3 columns 1,2,1
headings A. Theoretical background / B. Application / C. Physical and mathematical model / D. Simulation methods and tools / E. Results / F. Conclusion
citations [1]=10 [2]=26 [3]=40 [4]=36 [5]=6 [6]=2
images 3 tables 2
image widths in [3.2, 3.2, 3.2]
table rows [18, 7]
table cols [2, 5]
table grid in [3.5, 3.501]
caption: TABLE I / Parameters and sweep conditions for the oxidation and diffusion studies.
caption: Fig. 1. Silicon thermal oxidation sweep from 900 to 1200 °C in 25 °C steps for d
caption: Fig. 2. Two-step dopant diffusion profiles. Panel (a) shows the Deck 05 boron ex
caption: Fig. 3. Junction depth against background concentration C_B over ten values from
caption: TABLE II / Hand-check comparison of the closed-form kernels against the analytic v
title Silicon Thermal Oxidation and Two-Step Dopant Diffusion: A Closed-Form Thermal-Budget Simulator
```

The first paragraphs after the title are the authors and affiliation
`Mohamed Oboda (2111011090) and Mert Solmaz (2311011039)` and
`EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027`, then `Abstract.` and
`Index Terms.`.

## Figure and table citations

`grep -n "report/figures/fig_\|report/tables/table_" report/manuscript.md` returns:

```text
55:... Table I lists the parameter sets of both (`project-fabrication-sim/report/tables/table_parameters.md`) ...
83:Fig. 1 shows the oxidation sweep ... (`project-fabrication-sim/report/figures/fig_oxidation.png`). ...
91:Fig. 2 gives the two-step profiles (`project-fabrication-sim/report/figures/fig_diffusion_profiles.png`). ...
93:Fig. 3 (`project-fabrication-sim/report/figures/fig_diffusion_junction.png`) plots the junction depth ...
101:Table II compares the kernels with the analytic hand values (`project-fabrication-sim/report/tables/table_handcheck.md`). ...
```

The captions in the built document name the generating script and the data file:
`make_report_figures.py` from `figures/*.csv` for Figs. 1 to 3 and
`make_report_tables.py` from `figures/*.csv` for Tables I and II, with the
parameter values of each figure in its caption.

## CSV row check

Exact python check and output:

```python
import csv

rows = list(csv.DictReader(open("figures/oxidation_sweep.csv")))
print("oxidation rows:", len(rows))
for r in rows:
    if r["rate_model"] == "arrhenius" and r["temperature_c"] in ("900.0", "1000.0", "1200.0") and r["orientation"] == "100":
        print(r["temperature_c"], r["ambient"], "1h_nm=", round(float(r["thickness_after_1h_nm"]), 1), "t_target_h=", round(float(r["time_to_target_h"]), 6))
print("table rows:", [(r["temperature_c"], r["ambient"], r["orientation"], r["thickness_after_1h_nm"], r["time_to_target_h"]) for r in rows if r["rate_model"] == "table" and r["temperature_c"] in ("1000.0", "1100.0") and r["orientation"] == "100"])
sweep = list(csv.DictReader(open("figures/diffusion_sweep.csv")))
print("diffusion_sweep rows:", len(sweep))
print("deck05:", {k: [r for r in sweep if r["case"] == "deck05_handcheck"][0][k] for k in ("predep_D_cm2_per_s", "predep_Q_cm2", "predep_xj_nm", "drivein_C0_cm3", "drivein_xj_um", "validity_ratio")})
for sp in ("B", "P", "As"):
    for cb in ("1e+14", "1e+16", "1e+17"):
        r = [x for x in sweep if x["case"] == "sweep" and x["species"] == sp and x["background_C_B_cm3"] == cb][0]
        print(sp, cb, round(float(r["predep_xj_nm"]), 3), round(float(r["drivein_xj_um"]), 5), "Q=", r["predep_Q_cm2"], "ratio=", round(float(r["validity_ratio"]), 6))
print("profiles rows:", len(list(csv.DictReader(open("figures/diffusion_profiles.csv")))))
```

```text
oxidation rows: 68
900.0 dry 1h_nm= 9.3 t_target_h= 12.9539
900.0 wet 1h_nm= 136.0 t_target_h= 4.7305
1000.0 dry 1h_nm= 38.7 t_target_h= 3.16975
1000.0 wet 1h_nm= 389.5 t_target_h= 1.45836
1200.0 dry 1h_nm= 178.8 t_target_h= 0.395047
1200.0 wet 1h_nm= 868.1 t_target_h= 0.354148
table rows: [('1000.0', 'dry', '100', '49.1204', '2.85393'), ('1000.0', 'wet', '100', '378.525', '1.53254'), ('1100.0', 'dry', '100', '110.207', '0.86337'), ('1100.0', 'wet', '100', '627.696', '0.671373')]
diffusion_sweep rows: 31
deck05: {'predep_D_cm2_per_s': '9.30836e-16', 'predep_Q_cm2': '1.09625e+14', 'predep_xj_nm': '41.7869', 'drivein_C0_cm3': '2.71708e+18', 'drivein_xj_um': '1.07781', 'validity_ratio': '0.0328306'}
B 1e+14 52.077 1.44899 Q= 1.01193e+14 ratio= 0.032831
B 1e+16 41.584 1.07008 Q= 1.01193e+14 ratio= 0.032831
B 1e+17 35.316 0.81721 Q= 1.01193e+14 ratio= 0.032831
P 1e+14 49.508 1.58259 Q= 5.25532e+14 ratio= 0.028839
P 1e+16 40.831 1.23455 Q= 5.25532e+14 ratio= 0.028839
P 1e+17 35.785 1.0168 Q= 5.25532e+14 ratio= 0.028839
As 1e+14 273.798 2.06714 Q= 8.01492e+15 ratio= 0.130029
As 1e+16 229.271 1.7026 Q= 8.01492e+15 ratio= 0.130029
As 1e+17 203.698 1.4872 Q= 8.01492e+15 ratio= 0.130029
profiles rows: 1205
```

The hand-check rows of `report/tables/table_handcheck.md` copy the analytic
values and tolerances of `VERIFICATION.md` (#178) and
`verification/p2-diffusion-proof.md` (#179); the offsets discussed in §e come
from `figures/diffusion_results.md` Table 1, whose largest relative difference
is 0.84 % on the drive-in surface concentration.

## Unslop scan

Exact python scan over the new sections (`## e) Results` to the end of §f) and
over the whole manuscript for placeholders:

```python
import re

t = open("report/manuscript.md").read()
new = t[t.index("## e) Results"):t.index("### References")]
for pat in ["—", "–", "additionally", "crucial", "delve", "enhance", "foster", "landscape", "pivotal", "showcase", "testament", "underscore", "vibrant", "utilize", "leverage", "serves as", "stands as", "boasts", "In order to", "it is important to note"]:
    print(pat, len(re.findall(pat, new, re.IGNORECASE)))
print("placeholders", re.findall(r"TODO|TBD|XXX|placeholder", t, re.IGNORECASE))
print("new_words", len(new.split()))
```

```text
— 0
– 0
additionally 0
crucial 0
delve 0
enhance 0
foster 0
landscape 0
pivotal 0
showcase 0
testament 0
underscore 0
vibrant 0
utilize 0
leverage 0
serves as 0
stands as 0
boasts 0
In order to 0
it is important to note 0
placeholders []
new_words 2528
```

`wc -w report/manuscript.md` prints `5868 report/manuscript.md`.

## Build-chain table width change

The rebased branch keeps `origin/main`'s `report/build.py` `add_table`
token-width allocation from #195, where each column first receives at least its
longest unbreakable token width and the remaining width goes to columns whose
full cells still need room. #185 keeps one addition on top of that function:
`cantSplit` on every table row and `tblHeader` on the header row, so a row never
splits across pages and the header repeats on a continued table. The diff of
`report/build.py` against `origin/main` is those six lines. The report tables
are #75's reshaped 2-column TABLE I and 5-column TABLE II, copied verbatim from
`report/tables/table_parameters.md` and `report/tables/table_handcheck.md` into
§e of the manuscript.

After the rebuild:

```text
table 0 widths in [1.486, 2.014] sum 3.5
table 1 widths in [0.722, 0.667, 0.778, 0.722, 0.612] sum 3.501
```

`pdftotext -layout report/report.pdf -` prints TABLE I's header as
`Parameter                      Value` and TABLE II's header as
`Case                 Analytic              Tool     Difference     Tolerance`
whole, with no mid-word breaks and each value plus unit on one line. The fixture
still builds at `Page count: 1` and the suite reports `217 passed in 0.57s`.

## Not verified

- The page count is from the LibreOffice PDF export; Word wraps lines differently and can move the count.
- The title block, tables and figures were read from the `.docx` XML and the PDF text and layout extraction, not opened in Word or printed.
