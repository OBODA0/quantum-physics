# Verification: report gate and AI score (#77) — BLOCKED ON SCORE

State on 2026-12-20, 23:50 +03 (20:50 UTC). Commands ran in the worktree
`/home/oboda/.hermes/cache/scratch/w77` on branch `work/report-gate`, stacked on
the unmerged #76 PR #206 head `215f8fb` because #96 (audit; changes no report
text) and #76 were still open at cutoff. This file records only #77; the shared
`project-fabrication-sim/VERIFICATION.md` stays untouched.

## Gate output

| Check | Command | Result |
|---|---|---|
| Report builds to page count inside 6-10 | `uv run python report/build.py report/manuscript.md --out report/report.docx` | `Wrote DOCX: report/report.docx`; `Wrote PDF: report/report.pdf`; `Page count: 8` |
| PDF agrees on page count and size | `pdfinfo report/report.pdf \| grep -E "Pages\|Page size"` and pypdf | `Pages: 8`; `Page size: 612 x 792 pts (letter)`; `pypdf pages: 8` |
| Layout fixture stays one page | `uv run python report/build.py report/fixtures/fixture.md --out /home/oboda/.hermes/cache/scratch/w77-fixture.docx` | `Page count: 1` |
| Package test suite passes | `uv run pytest -q` | `220 passed in 1.01s` |
| Tracker labels pass | `python3 tools/check_tracker_tags.py` | `tracker labels   ok    155 issues and 46 pull requests, exactly one effort:<slug> each` (exit 0) |
| Figures and tables regenerate byte-identically | `report/figures/make_report_figures.py`, `report/tables/make_report_tables.py`, sha256 before/after | `DETERMINISTIC: figure/table bytes unchanged` |
| DOCX structure and citations | python-docx check | `sections 3 columns 1,2,1`; headings A–F; citations `[1]=10 [2]=26 [3]=40 [4]=36 [5]=6 [6]=2`; `images 3 tables 2`; image widths `[3.2, 3.2, 3.2]` in; table rows `[18, 7]`, columns `[2, 5]`, grid `[3.5, 3.501]` in; `sub/sup runs 94 0`; `placeholders/TODO: []` |
| No raw `_`, `^`, `~` outside code in PDF/DOCX | pdftotext + python-docx run-font check | **FAIL**: pdf raw `_ ^ ~`: `94 0 0`; docx runs by font `{('Times New Roman', '_'): 73, ('Consolas', '_'): 21}`; **73 non-code underscores in Times New Roman across 19 prose paragraphs**; markdown raw `_` outside code/markup: 62. No raw `^` or `~`. |
| Rebuild leaves tracked report files unchanged in content | unzip compare `word/document.xml` | `document.xml identical? True`; only ZIP/PDF timestamps differ; restore tracked bytes to keep the tree clean |

The raw underscore failure comes from file paths and `C_{B}`/`x_{j}` identifiers
typed bare in the humanised `manuscript.md` without backticks or `_{...}` markup,
so they render as plain Times New Roman rather than Consolas or a subscript run.

## AI-detection score (2026-12-20)

Extracted plain text from the built `report/report.docx` (37,812 chars, 6,321
words) and ran ZeroGPT in the four section chunks used for the #76 baseline.

| Detector | Date | Score | Note |
|---|---|---:|---|
| **ZeroGPT** | 2026-12-20 | **45.9 % overall** (character-weighted) | chunks: front+§A–B **38.1 %**, §C–D **60.1 %**, §E **28.4 %**, §F+refs **69.6 %** |
| Sapling web | 2026-12-20 | no score | "Unexpected error" on our text and on its own sample; detector unavailable |
| GPTZero web | 2026-12-20 | no score | input accepted, Scan button produced no result / unresponsive in browser |
| QuillBot, Copyleaks | 2026-12-20 | no score | Cloudflare challenge blocked the page |

The detector chosen in A2 was not recorded in the repo; the #67/#76 rule requires
every accessible detector. Only ZeroGPT returned a score. Baseline on pre-#76
`origin/main` `c334f42` was 98.4 % with the same chunking.

## Findings and action needed — BLOCKED ON SCORE

- **45.9 % overall is 15.9 points above the 30 % hard limit and 30.9 points above
  the 15 % target.** Do not upload this text to Canvas 2845. #77 does not rewrite
  prose; the students/owner must revise #76 before upload.
- Highest chunks: **§F Conclusion + references 69.6 %**, **§C–D model + methods
  60.1 %**, front+§A–B 38.1 %; §E 28.4 %. Everything above the 30 % line is in
  §F, §C, §D and front+§A–B.
- Paragraphs with strongest AI phrasing signal (exact opener + reason):
  1. §d ¶1: "The simulation methods evaluate these closed forms directly..." —
     404 words, 40.4 w/sentence (70–92-word sentences), formulaic opener.
  2. §c ¶1: "The kernels directly evaluate the closed form answers of §a." —
     26.1 w/sentence, "It can be used"/"in order to".
  3. §c ¶4: "The model performs a calculation of Fick's second law..." — 36.2
     w/sentence, sd 4.2 (uniform long sentences, low burstiness).
  4. §b ¶4: "Thermal-budget tracking can be used for the entire flow." — 25.0
     w/sentence, formulaic opener/"is planned".
  5. §e oxidation ¶1: "Fig. 1 shows the oxidation sweep..." — 41.2 w/sentence,
     "is shown" passive.
  6. §f ¶1: "The following Python kernels are used to implement..." — 37.5
     w/sentence, formulaic opener.
  7. §c ¶5: "Constant-source predeposition uses C(x,t) = C_s erfc(...)" — 32.8
     w/sentence.
  8. §c ¶3: "With τ the model includes the initial-oxide offset." — 30.6
     w/sentence, formulaic opener.
  9. §b ¶2: "The depth and shape of the junction ... are also determined..." —
     28.2 w/sentence, "NOT a right answer" aside.
  10. §c ¶6: "Limited-source drive-in uses C(x,t) = ..." — 25.6 w/sentence.
- **Second gate failure:** restore `_{...}` markup or code spans for the 62 bare
  underscores (73 `_` characters in non-code Times New Roman runs) so PDF/DOCX
  contain `_`, `^`, `~` only in Consolas file names/subscript runs.

## Not verified

- #96 audit and #76 PR #206 were still open when this gate ran; the gate is on
  `215f8fb` and must be re-run after both merge before upload.
- Sapling and GPTZero scores were unavailable; no other free detector loaded.
- Page count comes from the LibreOffice PDF export; Word may wrap differently.
- #98 Canvas upload is out of scope for #77.
