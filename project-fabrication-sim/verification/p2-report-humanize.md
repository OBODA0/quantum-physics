# Report humanise pass (#76) — evidence

Date: 2026-12-20. Branch `work/report-humanize2` from main `4edd7c5`.
Ticket #76: review, edit and humanise the report draft.

The owner self-humanised the draft through a paraphraser (`report-selfhumanized-1.docx`)
and asked the agent to fix the copy-paste damage and deliver the file as
`report-humanized-1.docx` for a second detector loop. This pass ports the owner's
humanised prose into `report/manuscript.md` and rebuilds the report.

## Detector baseline (ZeroGPT, same section chunking)

- main `c334f42`: 98.4 % overall (front+§A–B 100 %, §C–D 100 %, §E 98.2 %, §F+refs 92.7 %)
- owner's humanised text: front+§A–B 0.0 %, §C–D 32.3 %, §E 17.9 %, §F+refs 0.0 %, overall ~16.7 %
  (comment https://github.com/OBODA0/quantum-physics/issues/76#issuecomment-7893407089, ticket #76)
- This pass: source = the owner's paragraphs verbatim; only the restorations below; §C–D chunk not re-edited here (left for the owner's second loop / #77 gate).

## What was kept from the owner's text

Every prose paragraph (abstract, §a–§f, figure captions, table notes where the owner
rewrote them) is the owner's wording. 30 prose paragraphs + 3 figure captions.

## What was restored from main (mechanical only)

- Structure: YAML title/authors/affiliation, headings `## a)`–`## f)`, `###` subsections,
  `### References`.
- Tables I and II: verbatim from main (TABLE I 18 rows, incl. the owner copy's lost
  `Diffusion: Drive-in time | 3600 s` row; TABLE II 7 rows), captions and table notes
  from main.
- References [1]–[6]: from main (italics markers intact).
- Dropped citations re-inserted in their sentences: [1] ×1, [2] ×4, [3] ×4, [4] ×4
  (counts verified against main: no missing citation marker).
- Dropped numbers/clauses re-inserted: abstract sweep range `1e14 to 1e17 cm⁻³`;
  §b `Fig. 7.4`; §c `44 nm`, `56 nm`, `220 nm and 280 nm` (the copy had `0.22 x₀` and
  `0.28 x₀`); §c CLI dopant flags (`--background-cm3`, `--surface-cm3`, `--dose-cm2`,
  `--budget-step`); §d `slide 13/16`, `(100) factor`, `slide 05`, `erfc(2.8)`, `DECK04 row`;
  §d `1100 °C` on the As C_s sentence; §e `389.5`, `868.1`, `136.0 ... at 900 °C against
  9.3 nm dry`, `Table 1`; §e.3 `±0.005 h`, `3.17 h`, `0.643 h`, `2.74e18 cm⁻³`; §f `1000 °C`,
  `on (100) silicon`, `0.81721`, `1.48720`, `Q = 1.09625e14`/`1.1e14`.
- Garbled sentences repaired to main's facts: "second law of fick" → Fick;
  "The model assumes that the initial-oxide offset is present, i.e. τ" → "With τ the
  model includes the initial-oxide offset"; §e.3 tolerance garble ("the last quoted digit
  of the rounded hz value ...") → the main sentence; §e.2 "the value of the diffusion
  coefficient used in the deck" → the deck C_s value; §f "B and P sweeps were performed
  at 1000 °C" removed (Table I: B and P predeposit at 900 °C); `[1, [3]`, `[3, [4]`,
  `[2, 4]` → `[1], [3]` / `[3], [4]` / `[2], [4]`; "boroff" → "Deck 05 boron".
- Typography: plain `CB`, `Cs`, `xj`, `xi`, `EA`, `(Dt)eff`, `teq`, `xprev`, `Bnew`, `τnew`
  converted to `C_{B}`, `C_{s}`, `x_{j}`, `x_{i}`, `E_{A}`, `(Dt)_{eff}` etc.; `cm-3` →
  `cm⁻³`; Fig. 1 caption marker clause added (`D04 s13 Table 1 and Table 2 rate rows at
  920, 1000, 1100 and 1200 °C`).

## Invariant diff vs main

Script over `manuscript.md` vs main, per line, after stripping `_{..}`/`^{..}` markup:

- missing `[n]` citation markers: none
- missing numeric tokens: none (main's number multiset is a subset of the new text)
- extra numeric tokens (wording, not new facts): `6` (§d "six"), `500.0` (§d CLI output),
  `10` (§e intro "10 values"), `111` (§e figure text), `100`/`1000`/`1` (§e wording
  repeats), `10` (Fig. 3 caption "10 values"), `1` (§f "1 dimension")

## Build and tests (in the worktree, after the edit)

- `uv run python report/build.py report/manuscript.md --out report/report.docx` →
  `Wrote DOCX`, `Wrote PDF`, `Page count: 8`
- `pdfinfo report/report.pdf` → `Pages: 8`, `Page size: 612 x 792 pts (letter)`
- fixture build: `Page count: 1`
- `uv run pytest -q` → `220 passed in 1.04s`
- `report-humanized-1.docx` = byte copy of `report/report.docx`
- docx structure: 2 tables ([18, 7] rows, 2 and 5 cols), 3 inline images,
  headings A–F + References, table row `Diffusion: Drive-in time | 3600 s` present,
  no raw `^`/`~`/`_{`/`^{` in the text (remaining `_` only in code-font file paths)

## Not verified here

- ZeroGPT re-score of the final built text is not recorded in this file (the owner's
  second loop and #77 measure it); the owner's source text measured 0–32.3 % per chunk
  (~16.7 % overall) before the restorations.
- Word layout (only the LibreOffice PDF export is checked).
