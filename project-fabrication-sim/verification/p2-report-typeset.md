# Report typesetting (#200)

State on 2026-12-20. The base manuscript is the #199 merge at `297a799`.
Commands ran in `project-fabrication-sim/` with `uv`, Python 3.14.9 and
LibreOffice 26.8.3.1. `VERIFICATION.md` is unchanged.

## Build

| Command | Output |
|---|---|
| `uv run python report/build.py report/manuscript.md --out report/report.docx` | `Wrote DOCX: report/report.docx`, `Wrote PDF: report/report.pdf`, `Page count: 8` |
| `uv run python report/build.py report/fixtures/fixture.md --out report/fixtures/fixture.docx` | `Wrote DOCX: report/fixtures/fixture.docx`, `Wrote PDF: report/fixtures/fixture.pdf`, `Page count: 1` |
| `uv run pytest -q` | `217 passed in 0.86s` |

The fixture build overwrote the tracked fixture outputs. Those two files were
restored after the page count check, so this branch does not change them.

The built PDF is US Letter 612 x 792 pt with 8 pages, 3 raster images and 2
tables with 18 and 7 rows. Section headings are A. THEORETICAL BACKGROUND
through F. CONCLUSION. Reference entries [1] to [6] are present.

## Subscripts and superscripts

`report/build.py` renders `_{...}` as a subscript run and `^{...}` as a
superscript run in prose. The braces are required. `report/BUILD.md` documents
the markup, the `$...$` math path and the interaction with bold, italic, code
spans and citation brackets.

The manuscript now uses `C_{B}`, `(Dt)_{eff}`, `x_{i}`, `x_{j,di}`,
`x_{j,pre}`, `T_{max}`, `E_{A}`, `D_{0}`, `D_{P}`, `x_{prev}`, `t_{eq}`,
`B_{new}`, `(B/A)_{new}` and `τ_{new}`. Unicode subscripts and superscripts
such as `cm⁻³`, `x₀²` and `D₁t₁` stay Unicode. `O2` and `H2O` in the results
and conclusion prose became `O₂` and `H₂O`, and `sqrt(D1 t1)/sqrt(D2 t2)`
became `sqrt(D₁ t₁)/sqrt(D₂ t₂)`.

A parser check ran `report/build.py`'s `add_inline` on `C_{B}, (Dt)_{eff},
x^{2}, *C_{s}*, **D_{i}**, `a_b.py`, [1]`. Output: `C` followed by a subscript
`B`, `(Dt)` followed by a subscript `eff`, `x` followed by a superscript `2`,
italic `C` followed by a subscript `s`, bold `D` followed by a subscript `i`,
`a_b.py` in Consolas, and plain `, [1]`.

Markdown check after conversion, with backtick spans, image targets and
`_{...}` markup removed: 0 literal `_`, 0 `^` and 0 `~`. Markup count is
114 subscripts and 0 superscripts.

Before and after `pdftotext` snippets. Before at `297a799`:

```
46:the junction condition C_B/C_s = erfc(x_j/(2√(Dt))) [2], [4].
58:The thermal budget of a sequence is (Dt)_eff = Σ D_i t_i,
```

After the rebuild:

```
46:junction condition CB/Cs = erfc(xj/(2√(Dt))) [2], [4].
57:The thermal budget of a sequence is (Dt)eff = Σ Di ti, and
```

Checks with `pdftotext report/report.pdf -` and document XML:

| Check | Before `297a799` | After |
|---|---|---|
| PDF characters `_`, `^`, `~` | 193 `_`, 0 `^`, 0 `~` | 80 `_`, 0 `^`, 0 `~`; no `_{` or `^{` |
| DOCX runs with subscript, superscript | 0, 0 | 114, 0 |
| DOCX paragraph alignment `w:jc` | left 47, center 19, right 28, both 40 | left 87, center 19, right 28, both 0 |
| DOCX runs with `_`, `^`, `~` by font | not counted | Consolas 67, other fonts 0 |

The 80 remaining `_` characters in the PDF text are file names inside
monospace code spans, for example `oxidation_sweep.csv`. No run outside
Consolas carries `_`, `^` or `~`. The 114 subscript runs are the converted math
identifiers. The report has 0 superscript runs because the manuscript has no
ASCII `^`; its superscripts are Unicode characters.

## Word spacing

`report/ieee-style.json` sets `paragraph.body_alignment` to `left`.
`report/build.py` reads it with `body_alignment(style)` and applies it to the
abstract, index terms, body paragraphs, list items and references. Headings,
the title, captions and table cells keep their own alignment.

```diff
   "paragraph": {
     "body_first_line_indent_in": 0.2,
     "reference_hanging_in": 0.2,
-    "equation_number_width_in": 3.5
+    "equation_number_width_in": 3.5,
+    "body_alignment": "left"
   }
```

`report/build.py` changed each prose `WD_ALIGN_PARAGRAPH.JUSTIFY` to
`body_alignment(style)`. No `w:jc w:val="both"` paragraph remains in the
report DOCX.

Word gaps were measured with `pdftotext -bbox-layout report/report.pdf
layout.html`. A Python parser read each `<line>` and `<word>` and computed
`next xMin - prev xMax` between consecutive words on the same line. Body
statistics use line height 8 to 12.5 pt; the after body row excludes one
Table II entry where the `²` glyph and `±5e12` neighbour give 7.57 pt.

| Metric | Before `297a799` | After |
|---|---:|---:|
| Largest gap on any line | 13.81 pt (`and` to `project-`) | 7.57 pt (`²` to `±5e12`) |
| Lines with a gap over 10 pt | 38 | 0 |
| Largest body prose gap | 13.81 pt | 2.78 pt |
| Body prose gaps over 5 pt | 545 | 0 |

All 8 pages were rendered with `pdftoppm -png -r 80 report/report.pdf ...`.
Page 2 was inspected as an image: inline identifiers show true subscripts,
body lines are left-aligned with even spacing and headings stay centered.

## Not verified

- Page count, line wrapping and gaps come from the LibreOffice PDF export;
  Word can wrap lines differently.
- Visual inspection covered page 2 of the 8 rendered pages. The other pages
  were checked by page count, text extraction, image and table counts, not
  viewed as images.
- The 80 remaining `_` characters in the PDF text come from file names in
  code spans. Removing them would mean renaming the files.
- `^{...}` superscript markup is implemented and passed the parser check. The
  manuscript has no ASCII `^` or `~` to convert.
