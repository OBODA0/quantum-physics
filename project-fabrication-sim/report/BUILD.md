# Report build

`report/build.py` converts a markdown manuscript into a two-column IEEE-style
`.docx`, exports a PDF with LibreOffice, and prints the page count. The graded
file is the `.docx`; the PDF is for the page count and a layout check.

## Commands

Run from `project-fabrication-sim/`:

```bash
uv sync
uv run python report/build.py report/fixtures/fixture.md --out report/fixtures/fixture.docx
```

Build the report manuscript:

```bash
uv run python report/build.py report/manuscript.md --out report/build/manuscript.docx
```

The build writes the `.docx`, writes the matching `.pdf`, and prints:

```
Wrote DOCX: report/fixtures/fixture.docx
Wrote PDF: report/fixtures/fixture.pdf
Page count: 1
```

Options:

- `-o` or `--out` sets the `.docx` path. The default is the input path with a
  `.docx` suffix.
- `--pdf` sets the PDF path. The default is the output path with a `.pdf` suffix.
- `--no-pdf` writes only the `.docx`.
- `--style` sets the layout JSON. The default is `report/ieee-style.json`.

The PDF step runs `soffice --headless --convert-to pdf` with a temporary
LibreOffice profile, so it needs no display. LibreOffice 26.8 and `soffice` must
be on PATH. The page count reads the PDF with `pypdf`. No pandoc is needed.
Both Python dependencies, `python-docx` and `pypdf`, are pinned in
`pyproject.toml` and `uv.lock`.

## Layout

`report/ieee-style.json` holds the page, column, font and size values. The page
is US Letter with 0.625 in side margins, 0.75 in top margin, 1.0 in bottom
margin, a 0.25 in column gap, and two 3.5 in columns. The title block, abstract
and index terms span the full width. A continuous section break starts the
two-column body. Body text is Times New Roman 10 pt, left-aligned (ragged
right), with a 0.2 in first-line indent. References, captions and tables are
8 pt. Tables have horizontal rules only. The paragraph key
`paragraph.body_alignment` in `report/ieee-style.json` sets the alignment for
abstract, index terms, body paragraphs, list items and references; it defaults
to `left`. Left alignment replaces justification because LibreOffice spreads
words across a column when a long unbreakable identifier or formula cannot fit,
which leaves wide gaps. Headings, captions and table cells keep their own
alignment.

## Manuscript format

The builder accepts these markdown constructs:

- YAML front matter with `title`, `authors`, `affiliation`, `abstract` and
  `keywords`. A leading `# Title` is accepted when front matter has no title.
  `## Abstract`, `## Index Terms` and `## Keywords` sections are also accepted.
- Top-level sections as `## A. Theory` and so on. The six IEEE sections run in
  this order: A. Theory, B. Application, C. Model, D. Methods, E. Results,
  F. References. A heading without a letter gets the canonical letter from its
  name. Lowercase labels such as `a)` map to `A.` and so on. A wrong order stops
  the build with an error. `#` headings work too.
- Body paragraphs, `###` subheadings, `**bold**`, `*italic*`, inline code,
  `$...$` inline math, and `_{...}` subscript or `^{...}` superscript runs in
  prose. The braces are required: `C_{B}` renders C with subscript B,
  `(Dt)_{eff}` renders the subscript `eff`, and `x^{2}` renders a superscript 2.
  A `_` or `^` not followed by `{` stays a literal character. Markup works
  inside bold and italic spans, table cells and figure captions, and does not
  touch citation brackets such as `[1]`. The same markup is written as `C_B`
  inside `$...$` math, where LaTeX sub/superscript syntax applies.
- Display equations as `$$...$$` on their own lines. They are numbered in
  order. Common LaTeX commands map to Unicode, and `^` and `_` become
  superscript and subscript runs.
- Citations as literal `[1]` text in the prose. The references section lists
  matching entries such as `[1] Author, Title...`, one per paragraph separated
  by a blank line, with a hanging indent.
- Tables as markdown pipe tables. Put the caption line `**TABLE I.** Caption
  text.` immediately above the table. The separator row sets column alignment.
- Images as `![Caption text](relative/path.png)` on their own line. The caption
  renders below the image.

## Verification

`VERIFICATION.md` records the fixture build commands and the page count under
`State on 2026-12-20`. The fixture carries a title, abstract, the six sections,
citation `[1]`, a display equation, a table and two references. Open the
generated `.docx` in Word to confirm the layout before submission; LibreOffice
and Word wrap lines differently, so the page count can move.
