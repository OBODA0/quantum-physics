# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.

## 2026-12-26 - page-by-page read of the revised submission PDF (#232)

- Branch `mo/p1-reread`, worktree `/home/oboda/Projects/quantum-physics-wt/reread`, base `main`
  `f72d175`; no source changed and no PDF rebuilt in this pass. The committed PDFs are
  byte-identical to the #230 record: `paper/main.tex` sha256
  `0a9ecf7795813534d0b3628330c66ecb27868e5579465671e90be586aa2d0ff6`,
  `paper/supporting-information.tex` sha256
  `231d3248c8d36ea075f0cc3b56e6bc081ab21cb1cbf93cfbaf944236b55e79da`, `paper/main.pdf` sha256
  `01c88209fb98251ba53cd7620e59c2d35b4bec32635de3cc523f7c50aa8a623f` (3 pages),
  `paper/supporting-information.pdf` sha256
  `17fdc2459d60210b52b806021827d31f71f8ad151162d7895d5c7db7e9455454` (5 pages),
  `paper/submission.pdf` sha256
  `ab078bea7bfe133185ab02752bb9387802cbf5c89ac9c93b15d73f032a0462f7` (8 pages). The finishing
  commit adds only this entry and deletes `claims/mo-p1-reread.md`.
- Ran: `mkdir -p /home/oboda/.hermes/cache/scratch/reread && pdftoppm -r 150 -png
  project-carbon-dots/paper/submission.pdf /home/oboda/.hermes/cache/scratch/reread/page` -> 8 PNGs
  (`page-1..8`); every page read at 100% with `vision_analyze`, plus 300 dpi crops of the p.1 title
  block and abstract, the p.1 footer, Figs 1-2 and captions, Table S2, Fig. S1 caption, Table S3,
  Fig. S2 caption, Table S4 and the agreement sentence below it. `pdfinfo`: `main.pdf` 3 pages
  (612 x 792 pts, letter), `supporting-information.pdf` 5 pages (595.276 x 841.89 pts, A4),
  `submission.pdf` 8 pages (612 x 792 pts, letter); `sha256sum` of all five files matches the #230
  entry. `pdftotext` checks: abstract 46 words; body token count for `TODO`, `FILL`, `MEASURE`, `⟨`,
  `??` all 0; p.1 carries `Per-tube volumes, the transfer tool and the settle time were not
  recorded.` and no `unresolved` or `5.0 mL` audit parenthetical in Experimental; p.2 carries
  `With one run per sample, a size change cannot be separated from settling during the
  measurement.`; p.3 `Notes and references` lists entries 1-11.
- Page-by-page findings (defects: none; every page clean):
  - Submission p.1 (article p.1): template header `Journal Name` / `ARTICLE TYPE`, title
    "Ammonia-derived carbon dots from lemon and onion juice: microwave on-time and the role of
    ammonia", authors "Mohamed Oboda and Mert Solmaz", affiliation footnote intact; abstract 46
    words, readable in one block, leads "At matched 93 s on-time ammonia raised the
    photoluminescence peak/A350 proxy 6.3-fold, 131.5 to 831.6, while the peak stayed at
    433.9-438.9 nm. This reads as surface-state emission, not size tuning."; `1 Introduction` and
    `2 Experimental` with run-in `Synthesis.` and `Characterisation.`; Experimental ends the
    synthesis paragraph with "Per-tube volumes, the transfer tool and the settle time were not
    recorded." and has no leftover audit parentheticals; columns and footer clear, footer reads
    `Journal Name, [year], [vol.], 1–3 | 1` at 300 dpi (the page-range `3` sits in a hyperref box).
  - Submission p.2 (article p.2): Fig. 1 (PL emission spectra C0/A/B/C/D, axes `Wavelength (nm)`
    400-700 and `PL intensity (a.u.)` 0-200, legends inside the plot) and Fig. 2 (PL peak
    intensity vs microwave on-time, axes 56/75/93/122 s and 0-250, C0 open square) sit at the top
    of the two columns, both captions complete and unclipped at 300 dpi; `3 Results and
    discussion` with `Absorption.`, `Emission.`, `Effect of ammonia and on-time.`, `Size.`,
    `Mechanism.`, `Quantum yield.`; the Size paragraph carries the one-run/settling sentence;
    footer `2 | Journal Name, [year], [vol.], 1–3`.
  - Submission p.3 (article p.3): `Conclusions`, `Data availability` (wide `\texttt` path spacing
    stays inside the column), `Conflicts of interest`, `Acknowledgements`, `Notes and references`
    1-11 all present and unclipped (entry 11 ends `1999, 76, 1260.`); footer `Journal Name,
    [year], [vol.], 1–3 | 3`; article ends on p.3, lower half blank.
  - Submission p.4 (SI p.1): opens `Supporting information` with the matching title, authors and
    department; `1 Samples and synthesis charges` with Table S1 (5 rows x 6 columns) and `2 UV-Vis
    absorption and photoluminescence` with Table S2 (5 rows x 11 columns), both complete inside the
    margins and legible at 300 dpi; page number `1` centred at the bottom.
  - Submission p.5 (SI p.2): Fig. S1 (UV-Vis 300-800 nm, `Absorbance` 0.00-0.40, legend C0/A/B/C/D)
    with complete caption below; `3 Dynamic light scattering` with Table S3 (3 rows x 7 columns)
    inside the margins and legible at 300 dpi; `4 Instrument settings` starts; page number `2`.
  - Submission p.6 (SI p.3): Fig. S2 (Z-average 0-2500 nm vs on-time 75/93/122 s, PdI labels
    0.645/0.137/0.112, `DLS, n = 1 per sample`) with complete caption; `Photoluminescence.` and
    `DLS.` continuations; `5 Synthesis record and deviations` with `Microwave and heating.` and
    `Failed 12.00 mL runs.`; ends "Both charges were"; page number `3`.
  - Submission p.7 (SI p.4): opens with `discarded.`; `Drying time and on-times.`, `Deviations.`,
    `Not recorded.`; `6 Literature comparison` heading and its one-sentence intro; lower half blank
    because Table S4 is kept together on p.8; page number `4`.
  - Submission p.8 (SI p.5): Table S4 caption, all 7 columns and 5 rows inside the margins and
    legible at 300 dpi (`Study`, `Precursor`, `Heating`, `Additives`, `Purification`, `Size`,
    `Absorption; emission, QY`; rows Monte-Filho 2019, He 2018, Nazar 2024, Ren 2020 (review),
    This work); agreement sentence below complete; `7 Figures and source files` ends complete;
    page number `5`.
- Accepted observations (cosmetic, not defects, same reasons as the #28 and #230 entries):
  - The RSC template's supplied header/footer artwork prints `Journal Name`, `ARTICLE TYPE`,
    `Cite this: DOI: 00.0000/xxxxxxxxxx`, `Received Date`/`Accepted Date` and `Journal Name,
    [year], [vol.]`; body placeholder count is 0 by the gate and there is no journal/DOI for a
    course submission.
  - `hyperref` boxes around citation numbers and the page-range `3` in `1–3` (template default).
  - Author line has no superscript `a` while the affiliation footnote carries `a` (unchanged from
    the supplied template).
  - Main is US letter and SI is A4 (template defaults); the merged `submission.pdf` therefore
    holds letter pages 1-3 and A4 pages 4-8 (pdfinfo reports the first page's 612 x 792 pts); the
    `pdfunite` merge of the two committed PDFs is intended and both sizes print inside their
    margins.
  - Fig. 1, Fig. 2 and Fig. S1 legends print `NH3` without a subscript; Fig. 2's `C0` label sits
    inside the frame near the bottom axis; both legible.
  - SI p.4 opens with the single-word continuation `discarded.` and leaves its lower half blank
    because Table S4 uses `[H]` to stay with its agreement sentence on p.5; layout choice made in
    #230, no content lost.
  - Table S4's 7 narrow columns hyphenate/wrap words (`Domestic mi-/crowave`, `dial-/ysis`) and
    leave wide gaps in short cells; every cell is inside the margins and legible at 300 dpi, no
    overlap and no clipped glyphs.
  - `Data availability` justified lines have wide word spacing around the long `\texttt` paths;
    text stays within the column.
  - PDF metadata Title/Author empty (not set by either source); does not affect printing.
- Gate, from the worktree root at the content tree (`python3 project-carbon-dots/tools/check_paper.py`)
  -> rc 0:

```
placeholders  ok    0 open
abstract      ok    46 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Proves: all 8 pages of the revised submission PDF (3 article + 5 SI) were looked at at 100% with
  crops on the title block, footers, figures and all four tables, and contain no defect: new
  abstract readable and correct, Experimental de-audited, Size one-run/settling sentence present,
  Tables S1-S4 and Figs S1-S2 inside margins and legible, page breaks correct (article ends p.3,
  SI opens p.4), footers/page numbers present, no placeholder tokens, nothing overlapping or cut
  at the margins; page counts 3 / 5 / 8 and all sha256s match the #230 record; the gate passes.
- Not verified: no human teammate cold read in this pass and no Overleaf build (same local TeX
  Live merge recorded in #230; no Overleaf account, #125); PDFs were not rebuilt because no
  source changed; the gate cannot check page count.

## 2026-12-26 - tighten the article: normalised-proxy lead, de-audit, SI Table S4, merged submission PDF (#230)

- Branch `mo/p1-revise`, worktree `/home/oboda/Projects/quantum-physics-wt/revise`; content commit
  `cc95b24` on top of `main` `f62f922`; review follow-up commit `4d07d60` on the same branch; this
  closing commit adds only this entry (the claim was deleted in `1ab07b3`). Final tree:
  `main.tex` sha256 `0a9ecf7795813534d0b3628330c66ecb27868e5579465671e90be586aa2d0ff6`,
  `supporting-information.tex` sha256
  `231d3248c8d36ea075f0cc3b56e6bc081ab21cb1cbf93cfbaf944236b55e79da`, `main.pdf` sha256
  `01c88209fb98251ba53cd7620e59c2d35b4bec32635de3cc523f7c50aa8a623f` (3 pages, 1164982 bytes),
  `supporting-information.pdf` sha256
  `17fdc2459d60210b52b806021827d31f71f8ad151162d7895d5c7db7e9455454` (5 pages, 448042 bytes),
  `submission.pdf` sha256
  `ab078bea7bfe133185ab02752bb9387802cbf5c89ac9c93b15d73f032a0462f7` (8 pages).
- Review follow-up (`4d07d60`, addressing `REVIEW: block 1ab07b3` on PR #231): (a) `literature/notes.md`
  He 2018 corrected against the committed full text — Reports now carries hydrothermal 120 C 3 h,
  ethanol/dichloromethane work-up and 10000 rpm 15 min, 3.1 nm mean (2.0-4.5 nm), abs max 283 nm,
  emission max 482 nm at ex 410 nm (430-530 nm over ex 330-490 nm) and QY 16.7 % at ex 410 nm
  (quinine sulfate); "Does not report" now says no microwave route, no time series, no ammonia-free
  control; Monte-Filho notes likewise record the 340 nm abs max, 425 nm at ex 340 nm and 440 nm at
  ex 380 nm facts; (b) `literature/AUDIT.md` `he2018lemon` row `supports` extended to cover those
  full-text values the way the gate parses it (row format unchanged; `key in audit` still holds);
  (c) SI Table S4 Ren 2020 optical cell changed from "Review; emission origin discussed; no primary
  spectra or QY" (an inference) to `n.r. (review)`; (d) `main.tex` Mechanism sentence now reads "at
  the same 93 s, power and volume, ammonium hydroxide raises the peak/A350 proxy 6.3-fold (831.6
  against 131.5; raw peak 11.7-fold, with A350 0.2829 against 0.1534) and narrows the band by
  14.8 nm." Numbers unchanged. Rebuilt and re-recorded: main 3 pages, SI 5 pages, submission 8
  pages; gate re-run rc 0 with the same output; `pdfinfo submission.pdf` Pages 8; no undefined
  citation/reference in `main.log`; no overfull box in the SI log.
- What changed in the article (`project-carbon-dots/paper/main.tex`, sha256 before the follow-up
  `f465a1ac14f6dc568f15dc945704d2fdf5ca725f1102ce3f779af740a67c0e95`):
  1. Abstract now 46 words (gate: `abstract ok 46 words (limit 50)`), leads with the proxy:
     "Carbon dots were made from lemon and onion juice and ammonium hydroxide in a domestic
     microwave. At matched 93 s on-time ammonia raised the photoluminescence peak/A350 proxy
     6.3-fold, 131.5 to 831.6, while the peak stayed at 433.9-438.9 nm. This reads as surface-state
     emission, not size tuning." Before: "…At matched 93 s on-time ammonia raised the
     photoluminescence peak intensity 11.7-fold, from 20.16 to 235.26 a.u., while the peak stayed at
     433.9-438.9 nm…" The raw pair is dropped from the abstract (does not fit the 50-word limit beside
     the A350 values).
  2. Results `Effect of ammonia and on-time.` leads with the matched-pair proxy (C 831.6 vs C0
     131.5, 6.3-fold) and quotes the raw 235.26 vs 20.16 a.u. (11.7-fold) beside A350 0.2829 vs
     0.1534 with the one-sentence caveat that the 1.84-fold absorbance difference makes the raw ratio
     partly absorbance and the proxy the matched comparison. No number deleted; proxy and raw series
     each listed non-monotone (A 880.7, B 426.9, C 831.6, D 541.3; raw 197.46, 66.47, 235.26, 51.15).
  3. Conclusions: "at the matched 93 s the peak/A350 proxy (831.6 against 131.5) rises 6.3-fold and
     the band narrows from 104.3 to 89.5 nm; on raw peaks, whose absorbances differ, the rise is
     11.7-fold." Falsification sentence kept unchanged.
  4. Experimental `Synthesis.`: removed both audit parentheticals ("(recorded for A to D; the 5.0 mL
     reported for C0 cannot fit a 4 mL tube and is unresolved)" and "the log does not record the
     transfer tool, the settle time or the recovered volume") and replaced with the final sentence
     "Per-tube volumes, the transfer tool and the settle time were not recorded." Kept "about 3.0 mL
     of ultra-pure water", "13 to 15 h at 4 C" as the written procedure, and the no-centrifuge /
     no-filter / dialysis-skipped deviation sentence. The removed details stay in SI §5
     (`Synthesis record and deviations`): verified there — `Not recorded.` lists transfer tool,
     settle time and recovery volumes and states the 5.0 mL C0 figure cannot fit a 4 mL tube and is
     unresolved, and `Deviations.` repeats the transfer tool/settle time/recovered volume sentence.
  5. Size paragraph: added "With one run per sample, a size change cannot be separated from settling
     during the measurement." No number added.
- SI (`project-carbon-dots/paper/supporting-information.tex`, sha256
  `eecb6d324bf0d0154fb23101b7293c1d412b4b20f8fca33b049a28204be44351`): new section
  `6 Literature comparison` after §5 and before `Figures and source files`, with Table S4 and a
  `% source:` line naming `literature/notes.md`, `literature/AUDIT.md` and the two committed full
  texts. `\usepackage{float}` and `[H]` placement added so the table and its agreement sentence stay
  together on one page (the SI has no page limit; the new page count is 5).
  Table S4 rows and sources: Monte-Filho 2019 (lemon+onion 20:2 v/v, 1450 W domestic microwave 6 min
  optimum 40 mL, 25 % v/v NH4OH, 6000 rpm 30 min + 1 kDa dialysis 24 h, mean 6.15 nm 4.23-8.22 nm
  TEM, abs max 340 nm, emission max 425 nm at ex 340 nm, 440 nm used at ex 380 nm, QY 23.6 % — all
  from notes.md/AUDIT.md and the committed full text); He 2018 (lemon juice, hydrothermal 120 C 3 h,
  ethanol 60 mL per 80 mL juice, CH2Cl2 wash 2-3x + 10000 rpm 15 min, 3.1 nm mean 2.0-4.5 nm TEM,
  abs max 283 nm, emission max 482 nm at ex 410 nm, 430-530 nm over ex 330-490 nm, QY 16.7 % at ex
  410 nm — notes.md/AUDIT.md and the committed full text; notes.md's earlier "no QY reported" line is
  overridden by the committed full text); Nazar 2024 (Arabica coffee grounds, microwave 5-10 min,
  additives/purification n.r., DLS 10.12 nm, emission 455 nm at ex 365 nm, QY 6.01 %, absorption n.r.
  — notes.md/AUDIT.md, abstract level); Ren 2020 review (citric acid, temperature/time/solvent
  control the optics, n.r. elsewhere — notes.md/AUDIT.md, abstract level); This work (lemon+onion
  10:1, 800 W domestic microwave 10 s bursts 56-122 s, NH4OH 30-33 %, paper filter + 4 C settle
  13-15 h, no centrifuge/0.22 um filter/dialysis, DLS 1.4-2.3 um aggregates B-D with A/C0 not
  measured, UV-Vis from 300 nm max 300-307 nm, emission 433.9-438.9 nm at ex 350 nm, no absolute QY,
  proxy only — figures/numbers.csv and main.tex). `n.r.` cells are defined in the caption. The
  sentence after the table quantifies agreement only from stated peaks: our 433.9-438.9 nm band is
  9-14 nm above Monte-Filho's 425 nm maximum at 340 nm excitation (1-6 nm below the 440 nm they use
  at 380 nm), 16-21 nm below Nazar's 455 nm at 365 nm, and inside He's 430-530 nm range over ex
  330-490 nm; agreement is in wavelength only, at different excitation wavelengths. Differences
  computed: 433.9-425 = 8.9, 438.9-425 = 13.9, 440-438.9 = 1.1, 440-433.9 = 6.1, 455-438.9 = 16.1,
  455-433.9 = 21.1, 430 <= 433.9 <= 438.9 <= 530.
- New script `project-carbon-dots/tools/build_submission.py` (stdlib only; sha256
  `61ac0d76229106bcb1fc6b4676876b13695081a498bb3b73a191cf20f690914b`): checks both inputs exist,
  reports `pdfinfo` page counts, merges article-then-SI with `/usr/sbin/pdfunite` (qpdf
  `--empty --pages` fallback), verifies the output page count equals the sum, prints the output
  page count and sha256, exits non-zero on a missing input or tool failure.
- Ran (worktree root), main build in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode
  main.tex` (pass 1, rc 0); `bibtex main` (rc 0, `rsc 2016/08/22 v3.1f`); `pdflatex
  -interaction=nonstopmode main.tex` (pass 2, rc 0); pass 3 (rc 0), no undefined citation or
  reference; final pass output `Output written on main.pdf (3 pages, 1164982 bytes).`,
  `Transcript written on main.log.`; `pdfinfo main.pdf` -> `Pages: 3`. Main article: **3 pages**
  (limit 3); sha256 `01c88209fb98251ba53cd7620e59c2d35b4bec32635de3cc523f7c50aa8a623f`.
- Ran, SI: `pdflatex -interaction=nonstopmode supporting-information.tex` twice (rc 0 both),
  final pass output `Output written on supporting-information.pdf (5 pages, 448042 bytes).`,
  `Transcript written on supporting-information.log.`, no overfull box and no undefined reference;
  `pdfinfo supporting-information.pdf` -> `Pages: 5`. SI: **5 pages** (no page limit);
  sha256 `17fdc2459d60210b52b806021827d31f71f8ad151162d7895d5c7db7e9455454`. Build byproducts
  removed; only the PDFs added under `paper/`.
- Ran: `python3 project-carbon-dots/tools/build_submission.py` -> rc 0, printed `main.pdf: 3 pages`,
  `supporting-information.pdf: 5 pages`, `submission.pdf: 8 pages`, sha256
  `ab078bea7bfe133185ab02752bb9387802cbf5c89ac9c93b15d73f032a0462f7`; `pdfinfo
  paper/submission.pdf` -> `Pages: 8`, `Page size: 612 x 792 pts (letter)`; `pdftotext -f 1 -l 1`
  contains the title "Ammonia-derived carbon dots from lemon and onion juice: microwave on-time and
  the role of ammonia" and the new abstract; `pdftotext -f 4 -l 4` opens `Supporting information`;
  p.8 carries Table S4. Submission: **8 pages** (3 + 5).
- Page images read with vision (`pdftoppm -r 130`, scratch `rev230`): main p.2/p.3 and SI p.4/p.5 —
  new Results sentence fits the column, Conclusions intact with 11 references, Table S4 clean inside
  the margins with the caption, agreement sentence and §7 on SI p.5, no clipping or overlap. Two
  drafts earlier in this pass are superseded: 4-page SI without `[H]` split Table S4 from its
  caption; an interim sentence said "within 6 nm of 440 nm" and was corrected to "1 to 6 nm below".
- Gate, from the worktree root at the content tree (`python3 project-carbon-dots/tools/check_paper.py`)
  -> rc 0:

```
placeholders  ok    0 open
abstract      ok    46 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: 8 pages is the local TeX Live 2026 `pdfunite` merge (no Overleaf build, #125); the
  merged PDF has not been submitted or read by a human; the SI table cites notes.md/AUDIT.md facts
  for Nazar and Ren at abstract level only (no full text committed for either); the gate does not
  check the new script or page count. `build_submission.py` exits 1 on a missing input (code path
  checked by reading; the missing-input branch was not executed against a real deletion).

## 2026-12-25 - page-by-page final read of the printed PDFs and internal-review record (#28, #35)

- Scope: visual read of all 7 pages of the frozen PDFs in `project-carbon-dots/paper/`:
  `main.pdf` (3 pages, US letter 612 x 792 pts, sha256
  `e47a2e8219ff32e9fcb697d61924da79bf4d043703e096f4fd36709cfe5f0dfe`) and
  `supporting-information.pdf` (4 pages, A4 595.276 x 841.89 pts, sha256
  `c0a7dcc6556dc1471e0a3f48424c44bd8afaf572ca19a7346b105c9b078170d8`). No source changed in
  this pass: `paper/main.tex` sha256
  `e6b7020ad66278d2f1298afef918be6956e6e3df64efc8bcc1538111475ac42c`,
  `paper/supporting-information.tex` sha256
  `b6205b5b9845fb9a270cdca2c0e8c9abb28ee0ef72b49b225abd064d4cba7fbd`, `paper/references.bib`
  sha256 `a66140d67ad79f64f725bfee6cba283bb8b550362c4cf4a4d92cd1f7bbf2ba27`, all identical to
  the freeze entry. The PDFs are byte-identical to the frozen files built from base commit
  `141ab9728b6011e84ff761f7adb7a58bb3800f7e` (#34, #11, #13). The finishing commit adds only
  this entry and deletes `claims/mo-p1-finalread.md`.
- Ran: `mkdir -p /home/oboda/.hermes/cache/scratch/finalread && pdftoppm -r 150 -png
  project-carbon-dots/paper/main.pdf /home/oboda/.hermes/cache/scratch/finalread/main &&
  pdftoppm -r 150 -png project-carbon-dots/paper/supporting-information.pdf
  /home/oboda/.hermes/cache/scratch/finalread/si` -> 7 PNGs (`main-1..3`, `si-1..4`); every page
  read with `vision_analyze`, with 300-400 dpi crops of the title block, all three footers,
  Fig. 1, Fig. 2, Fig. S1, Fig. S2, Table S1, Table S2 and Table S3. `pdfinfo`: main `Pages: 3`,
  `Page size: 612 x 792 pts (letter)`, Creator `LaTeX with hyperref`, Producer `pdfTeX-1.40.29`,
  CreationDate `Fri Dec 25 21:00:51 2026 +03`, empty Title/Author; SI `Pages: 4`, `Page size:
  595.276 x 841.89 pts (A4)`, Creator `TeX`, Producer `pdfTeX-1.40.29`, CreationDate
  `Fri Dec 25 21:00:58 2026 +03`, no Title. `sha256sum` of both PDFs matches the hashes above.
  `pdftotext -layout` read for the reference list (11 entries, numbered 1-11) and the three SI
  tables.
- Page-by-page findings (defects: none; every page clean):
  - Main p.1: header `Journal Name` / `ARTICLE TYPE`, title "Ammonia-derived carbon dots from
    lemon and onion juice: microwave on-time and the role of ammonia", authors "Mohamed Oboda
    and Mert Solmaz", affiliation footnote "a Department of Electrical and Electronics
    Engineering, Abdullah Gul University, Kayseri, Turkiye."; abstract 48 words, readable, in
    one paragraph; headings `1 Introduction`, `2 Experimental` with run-in `Synthesis.` and
    `Characterisation.`; no figure/table; columns end mid-sentence and continue on p.2; footer
    `Journal Name, [year], [vol.], 1–3 | 1`. Checked the footer at 400 dpi: it is `1–3`, not
    `1–?` (the 150 dpi read had misread the en dash).
  - Main p.2: `3 Results and discussion` with run-in `Absorption.`, `Emission.`, `Effect of
    ammonia and on-time.`, `Size.`, `Mechanism.`, `Quantum yield.`. Fig. 1 (PL emission spectra
    C0/A/B/C/D) and Fig. 2 (PL peak intensity vs microwave on-time) sit at the top of the two
    columns; axes and units legible (`Wavelength (nm)`, `PL intensity (a.u.)`, ticks 400-700 and
    0-200; `Microwave on-time (s)`, `PL peak intensity (a.u.)`, ticks 56/75/93/122 and 0-250);
    legends inside the plots do not cover the curves; both captions complete and unclipped; text
    flows correctly between columns; footer `2 | Journal Name, [year], [vol.], 1–3`.
  - Main p.3: `Conclusions`, `Data availability`, `Conflicts of interest`, `Acknowledgements`,
    `Notes and references`; references 1-11 all present and numbered 1-11, none clipped or cut
    at the margin (entry 11 wraps to a second line and ends "1999, 76, 1260."); no figures or
    tables; footer `Journal Name, [year], [vol.], 1–3 | 3`; lower half blank.
  - SI p.1: title block matches the paper (title, authors, department), `1 Samples and synthesis
    charges` with Table S1 (5 rows, 6 columns), `2 UV-Vis absorption and photoluminescence` with
    Table S2 (5 rows, 11 columns); both tables fit within the margins, headers aligned, no
    clipped or overlapping cells; text continues to p.2 after "peak position, peak intensity".
  - SI p.2: Fig. S1 at top with caption below; axes `Wavelength (nm)` (300-800) and `Absorbance`
    (0.00-0.40), legend legible, no clipping or overlap; continuation paragraph; `3 Dynamic
    light scattering` with Table S3 (3 rows, 7 columns) complete inside the margins; `4
    Instrument settings` starts and continues on p.3.
  - SI p.3: Fig. S2 at top with caption below; axes `Microwave on-time (s)` (ticks 75/93/122)
    and `Z-average (nm)` (0-2500), PdI labels 0.645/0.137/0.112 and `DLS, n = 1 per sample`
    legible, no clipping or overlap; `UV-Vis.` continuation, `Photoluminescence.`, `DLS.`, `5
    Synthesis record and deviations` (`Microwave and heating.`, `Failed 12.00 mL runs.`); ends
    "Both charges were" and continues on p.4.
  - SI p.4: opens with the continuation `discarded.`; `Drying time and on-times.`,
    `Deviations.`, `Not recorded.`, `6 Figures and source files`; no figures or tables; all text
    within margins; page number 4 centered at the bottom.
- Accepted observations (not defects, answered in writing):
  - The RSC template's own header/footer artwork prints `Journal Name`, `ARTICLE TYPE`,
    `Cite this: DOI: 00.0000/xxxxxxxxxx`, `Received Date`/`Accepted Date` and
    `Journal Name, [year], [vol.]`. These are the supplied template placeholders, not body
    placeholders (`TODO`/`⟨FILL`/`⟨MEASURE`/`??` count is 0 by the gate); there is no journal
    name or DOI for a course submission, and the template preamble is kept as supplied.
  - `hyperref` draws thin coloured link boxes around citation numbers, figure references and the
    `LastPage` page-range digit (`3`). This is the template's default `\usepackage{hyperref}`
    behaviour (the preamble says not to disable packages); text remains legible; accepted
    without editing the template preamble.
  - The author line has no superscript `a` while the affiliation footnote carries marker `a`.
    Both authors share the single affiliation and the footnote is present; the same author line
    was in the supplied template commit and no content is missing; accepted.
  - Main is US letter (612 x 792 pts) because the template uses the default `article` class
    paper size; SI is A4 (595.276 x 841.89 pts) because `supporting-information.tex` sets
    `a4paper`. Neither is a defect of the template as supplied.
  - Neither PDF has a Title/Author string in its metadata (`main.pdf` has empty Title/Author,
    `supporting-information.pdf` has no Title line). Creation dates are 2026-12-25 21:00:51 and
    21:00:58 +03; metadata is not set by either source and this does not affect printing or the
    page count; accepted.
  - `pdftotext -layout` extracts the footer's `Journal Name, [year], [vol.], 1–3` glyphs in a
    vertical/odd order because the footer is the supplied `head_foot/RF.pdf` graphic; the 400
    dpi render shows a clean single horizontal line on every page. Extraction artefact only;
    accepted.
  - Figure legends print `NH3` (not a subscript) in Fig. 1, Fig. 2 and Fig. S1; cosmetic, from
    `figures/make_figures.py`, labels legible; accepted.
  - Fig. 2's `C` label sits near the top frame and `C0` near the bottom axis; both are inside
    the axes and legible; accepted.
  - SI Table S1's `Multiple of t_d` column prints the planned multipliers (1.87 / 2.50 / 3.12 /
    4.06 x 30 s = 56.1 / 75.0 / 93.6 / 121.8 s, delivered as 56 / 75 / 93 / 122 s); the caption
    says "on-time as a multiple" and "by the 10 s burst" (main adds "resolution"). Main
    Experimental states planned vs delivered, and the multipliers come from
    `experiment-steps.md`; left as written because changing a numeric caption needs the author
    and no number is wrong; accepted.
  - SI p.4 opens with the single-word continuation `discarded.` from the p.3 sentence; no
    content lost; accepted as normal page-break flow.
  - Main p.3 `Data availability` justified lines have wide word spacing around the long
    `\texttt{project-carbon-dots/...}` paths; text stays within the column, legible; accepted.
- Claims check for #35: every number in the paper traces to `figures/numbers.csv` or the three
  session logs (plus `experiment-steps.md` for the planned multipliers). Verified counts:
  Table S2 has 50/50 numeric cells identical to `figures/numbers.csv` (programmatic cell-by-cell
  check: 5 rows x 10 numeric columns, 0 mismatches); Table S1 has 24 numeric cells matching
  `data/2026-12-08-synthesis/log.md` and `experiment-steps.md`; Table S3 has 23 numeric values
  matching `data/2026-12-12-dls/log.md`; the main text carries 42 distinct measured/derived
  result values (5 A350, 5 PL peak positions, 5 FWHM, 5 PL peak intensities, 5 peak/A350
  proxies, 5 derived folds/spreads 11.7 / 6.3 / 14.8 / 4.6 / 5.0, 3 Z-average diameters, 3 PdI,
  4 DLS peak size/% values, 2 cell positions), each traced to `figures/numbers.csv` or the DLS
  log; the synthesis, instrument-setting and process numbers trace to the three logs and
  `experiment-steps.md` (computed folds re-checked: 235.26/20.16 = 11.7, 831.6/131.5 = 6.3,
  104.3-89.5 = 14.8 nm, 235.26/51.15 = 4.6, 438.93-433.93 = 5.0 nm, 1427/1000 = 1.4 and
  2261/1000 = 2.3 um). These were verified by the fresh-agent reviewers on #220 (`0dabcc27`,
  regenerated `numbers.csv` and spot-checked raw exports), #222 (`b50cf9e0`, checked every
  number against `numbers.csv`, the three logs and `experiment-steps.md`), #223 (`04691019`,
  Table S2 cell-by-cell against `numbers.csv` plus S1/S3/settings), #226 (`8142ec9c`, confirmed
  no number changed and multipliers match `experiment-steps.md`), #227 (`6379638a`, re-traced
  S1/S3 values and units), and #228 (`303658f5`, verified the committed PDFs are the compile
  of the base sources); #219 (`1f6c73d3`) verified the data copies/logs and #224 (`76bdc3ac`)
  audited the 11 references. This final read re-ran the Table S2 check (50/50) and the
  arithmetic folds above.
- Internal review record for #35 (not a teammate read; recorded as answered in writing):
  - Fresh-agent reviews on the PRs this session, each at its head sha with verdict:
    #218 `d2b1107b` PASS (after block at `6423a53a`); #219 `1f6c73d3` PASS (after block at
    `43d25ba9`); #220 `0dabcc27` PASS; #221 `cae8f071` PASS; #222 `b50cf9e0` PASS (after block
    at `b0c25633`); #223 `04691019` PASS; #224 `76bdc3ac` PASS (pass at `33a39f67`,
    blocked at `4fb220f0` on VERIFICATION ordering, passed again at `76bdc3ac`);
    #226 `8142ec9c` PASS; #227 `6379638a` PASS; #228 `303658f5` PASS.
  - Claims check: recorded above (every number traced to `figures/numbers.csv` and the logs;
    counts and reviewers named).
  - Human teammate cold read: NOT recorded. No human teammate read has been recorded for this
    paper; the cold read required by #35 is outstanding and is not claimed here. The only reads
    on record are the fresh-agent reviews above and the automated/agent page reads.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` at the finishing tree before
  committing -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Proves: all 7 printed pages (3 main + 4 SI) were looked at at 100% (with zooms on the
  title block, footers, figures and tables) and contain no defect: figures legible with units
  and readable ticks, captions and tables unclipped, references 1-11 complete, no body
  placeholder text, nothing overlapping or cut at the margins; page counts and sha256s match
  the frozen build from `141ab9728b6011e84ff761f7adb7a58bb3800f7e`; the gate passes; and the
  internal-review record names each fresh-agent verdict and states that the human cold read is
  not recorded.
- Not verified: no human teammate cold read exists (outstanding, #35 stays open); the 3-page
  and 4-page counts are the local TeX Live 2026 build, not an Overleaf build (no Overleaf
  account, #125); PDF Title/Author metadata is empty; the PDFs were not rebuilt in this pass
  because no source changed.

## 2026-12-25 - freeze: gate at the base commit, compile main and SI, record the PDFs (#34, #11, #13)

- Base commit: `141ab9728b6011e84ff761f7adb7a58bb3800f7e` on `mo/p1-build` (also `main` at the time
  of the freeze). `paper/main.tex` sha256
  `e6b7020ad66278d2f1298afef918be6956e6e3df64efc8bcc1538111475ac42c`,
  `paper/supporting-information.tex` sha256
  `b6205b5b9845fb9a270cdca2c0e8c9abb28ee0ef72b49b225abd064d4cba7fbd`, `paper/references.bib` sha256
  `a66140d67ad79f64f725bfee6cba283bb8b550362c4cf4a4d92cd1f7bbf2ba27`. No paper content was
  edited; the finishing commit adds only `paper/main.pdf`, `paper/supporting-information.pdf` and
  this entry, and deletes `claims/mo-p1-freeze.md`.
- Gate (#11) at base commit `141ab9728b6011e84ff761f7adb7a58bb3800f7e`, from the worktree root,
  `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Build (#34, #13), local TeX Live 2026 on Arch Linux (`pdfTeX 3.141592653-2.6-1.40.29`, BibTeX
  `0.99e`) — no Overleaf build and no Overleaf URL, no Overleaf account is available (see #125).
  The PDFs were built from base commit `141ab9728b6011e84ff761f7adb7a58bb3800f7e`.
  - In `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
    `bibtex main` (rc 0, `rsc 2016/08/22 v3.1f`, no missing-field warning); `pdflatex
    -interaction=nonstopmode main.tex` (pass 2, rc 0); `pdflatex -interaction=nonstopmode main.tex`
    (pass 3, rc 0); no undefined citation or reference in pass 3.
    Output, pass 3: `Output written on main.pdf (3 pages, 1164807 bytes).` and `Transcript written
    on main.log.` `pdfinfo main.pdf`: `Pages: 3`, `Creator: LaTeX with hyperref`, `Producer:
    pdfTeX-1.40.29`, `CreationDate: Fri Dec 25 21:00:51 2026 +03`, empty `Title`. Main article:
    **3 pages** (limit 3). `paper/main.pdf` sha256
    `e47a2e8219ff32e9fcb697d61924da79bf4d043703e096f4fd36709cfe5f0dfe`.
  - In `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode
    supporting-information.tex` twice (rc 0 both passes), no errors, no undefined references.
    Output, pass 2: `Output written on supporting-information.pdf (4 pages, 432029 bytes).`;
    `Transcript written on supporting-information.log.` `pdfinfo supporting-information.pdf`:
    `Pages: 4`, `Creator: TeX`, `Producer: pdfTeX-1.40.29`, `CreationDate: Fri Dec 25 21:00:58 2026
    +03`, no `Title` line. Supporting information: **4 pages** (no page limit).
    `paper/supporting-information.pdf` sha256
    `c0a7dcc6556dc1471e0a3f48424c44bd8afaf572ca19a7346b105c9b078170d8`.
  - Build byproducts (`main.aux`, `main.log`, `main.out`, `main.bbl`, `main.blg`,
    `supporting-information.aux`, `supporting-information.log`, `supporting-information.out`) were
    removed; only the two PDFs were added under `paper/`.
- Gate re-run at the finishing tree (PDFs and this entry added, `claims/mo-p1-freeze.md` deleted,
  before committing), from the worktree root, `python3 project-carbon-dots/tools/check_paper.py` ->
  rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: the 3-page and 4-page counts are the local TeX Live 2026 build, not an Overleaf
  build (same as #36, no Overleaf account, see #125); the compiled PDFs have not been through a
  second human read or submission upload; the gate cannot check the page count.

## 2026-12-25 - reference audit pass: 11 citations checked against sources, audit rows and bib fields corrected (#32)

- Commit: `0a2c61178b167a2ca36209d498129025fb903888` on `mo/p1-refaudit` (the commit carrying
  `literature/AUDIT.md` and `paper/references.bib`; this finishing commit adds only this entry and
  deletes `claims/mo-p1-refaudit.md`). `paper/main.tex` sha256
  `d786bf97594d6c4e906be9808fb89565face486f22e4d8fbf3012dd10d80d85a` (unchanged).
- What changed: `literature/AUDIT.md` re-checked every DOI on 2026-12-25 (all 11 `doi.org` 302 to
  the publisher; Crossref metadata for all 11; publisher pages 403 for ACS/AIP/Wiley/RSC, 503 for
  Springer, 200 for Elsevier/MDPI). `he2018lemon` and `montefilho2019lemon` are now marked full text
  read with their committed files (`literature/pdfs/lemon/he2018_Material-and-Optical-Propert.txt` and
  `.../montefilho2019_Synthesis-of-highly-fluoresc.txt`); the other nine stay abstract-only and say
  so. Each row's `supports` names the paper section and what the sentence relies on. `nazar2024coffee`
  row records that DLS 10.12 nm and QY 6.01 % are in the abstract but are not quoted in main.tex;
  the `ren2020citric` sentence matches the abstract. `references.bib`: added article-number `pages`
  from Crossref/OpenAlex for `he2018lemon` (175), `ding2020surface` (231101) and `vandam2017single`
  (1702098), and the missing `number = {9}` for `feryforgues1999quantum`. Year, journal, volume,
  pages, DOI, title and author list matched Crossref for all 11 entries; no other field changed.
- Citation sentences checked: 11 keys / 13 `\cite` sites in `paper/main.tex`. No key is cited
  without a bib entry and no bib entry is uncited (11 cited keys = 11 entries). Full-text rows
  (`he2018lemon`, `montefilho2019lemon`) match their sentences, including the 6 min / 1450 W / 40 mL
  optimum and 24 h 1 kDa dialysis. Two limits reported for the author, main.tex not edited:
  `feryforgues1999quantum` is cited for "standards and matched absorbances in the dilute limit" and
  sits beside the 0.05 inner-filter limit, none of which is in its abstract (its abstract only
  describes a general relative-QY procedure and pitfalls; no full text is committed); and
  `gu2019tailoring` is N-doped graphene and graphitic carbon nitride quantum dots, not carbon dots,
  though its abstract supports excitation-dependent emission.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
  `bibtex main` (rc 0, no missing-pages warning and no error); `pdflatex -interaction=nonstopmode
  main.tex` (pass 2, rc 0); `pdflatex -interaction=nonstopmode main.tex` (pass 3, rc 0); no undefined
  citation or reference in pass 3 (0 matching warnings).
- Output tail, pass 3: `Output written on main.pdf (3 pages, 1164563 bytes).` and
  `Transcript written on main.log.`; `pdfinfo main.pdf | grep Pages` -> `Pages:           3`.
- `pdftotext main.pdf - | tail -120` read: "Notes and references" lists 11 entries numbered 1-11;
  refs 2, 3 and 8 now print article numbers 231101, 175 and 1702098 instead of the `year` placeholder
  the missing-pages warning produced.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: nine of the eleven sources were read at abstract level only (no full text committed
  in `literature/pdfs/`); publisher landing pages were not read behind the 403/503 bot walls; the
  feryforgues and gu2019 sentence limits above wait on the author; the 3-page count is the local
  TeX Live 2026 build, not an Overleaf build; `main.pdf` is not committed.

## 2026-12-25 - finalise figures and tables (#29)

- Commit: `4096e9145bc3fa3ea033e34eb60216d75f399527` (the commit carrying
  `paper/supporting-information.tex`; this finishing commit adds only this entry and deletes
  `claims/mo-p1-finaltables.md`). `paper/supporting-information.tex` sha256
  `b6205b5b9845fb9a270cdca2c0e8c9abb28ee0ef72b49b225abd064d4cba7fbd`; `paper/main.tex` unchanged
  at sha256 `e6b7020ad66278d2f1298afef918be6956e6e3df64efc8bcc1538111475ac42c`.
- What changed, all in `supporting-information.tex` prose/comments:
  - `Table~S2` was never cited in the SI text; added one sentence before the column-definition
    paragraph: "Table~S2 lists the UV-Vis and photoluminescence values for each tube."
  - Added `% source:` comment lines directly above Table S1
    (`project-carbon-dots/data/2026-12-08-synthesis/log.md; project-carbon-dots/experiment-steps.md`)
    and Table S3 (`project-carbon-dots/data/2026-12-12-dls/log.md`); Table S2 already carried
    `% source: project-carbon-dots/figures/numbers.csv`. All three paths exist. No numbers,
    captions' meaning, template preamble, abstract or `main.tex` changed.
- Citation order verified: main.tex cites `fig:pl` (line 169) before `fig:time` (line 178), both
  floats cited; SI cites Table S1 (line 33), Fig. S1 (line 67), Table S2 (line 106), Fig. S2 and
  Table S3 (line 118) in ascending order within each series; every float/table is cited.
- DPI verified with PIL `Image.open(p).info["dpi"]`: all eight PNGs (paper/ and figures/:
  `fig1_uvvis`, `fig2_pl`, `fig3_pl_vs_time`, `fig4_dls`) report `(299.9994, 299.9994)` ~ 300 dpi,
  and each paper/ copy is byte-identical to its figures/ counterpart (same sha256).
- Units verified from `figures/make_figures.py`: fig1 axes Wavelength (nm) / Absorbance
  (dimensionless); fig2 Wavelength (nm) / PL intensity (a.u.); fig3 Microwave on-time (s) / PL
  peak intensity (a.u.); fig4 Microwave on-time (s) / Z-average (nm). Table headers: S1 has
  On-time (s), Juice mix (mL), Water (mL), NH4OH stock (mL) (Multiple of t_d dimensionless); S2 has
  `t_on` (s), wavelengths/FWHM (nm), `I_PL,peak` (a.u.) (absorbances and ratio dimensionless);
  S3 has Z-average (d.nm), Count rate (kcps), Peaks by intensity d.nm (%), Position (mm) (PdI and
  Record dimensionless). No axis or column header is missing units.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1,
  rc 0); `bibtex main` (rc 2, the three pre-existing `pages is a missing field` notices for
  `ding2020surface`, `he2018lemon`, `vandam2017single`; all 11 references in the .bbl);
  `pdflatex -interaction=nonstopmode main.tex` (pass 2, rc 0); `pdflatex -interaction=nonstopmode
  main.tex` (pass 3, rc 0), no undefined citation or reference. Output: `Output written on
  main.pdf (3 pages, 1164780 bytes).`; `pdfinfo main.pdf | grep Pages` -> `Pages: 3`.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode
  supporting-information.tex` twice (rc 0 both passes), no errors, no undefined references.
  Output: `Output written on supporting-information.pdf (4 pages, 432029 bytes).`; `pdfinfo
  supporting-information.pdf | grep Pages` -> `Pages: 4`.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: no human review of the one added SI sentence and source comments; the 3-page and
  4-page counts are the local TeX Live 2026 build, not an Overleaf build; `bibtex` rc 2 is the
  pre-existing missing `pages` fields in `references.bib`, unchanged in this PR; `main.pdf` and
  `supporting-information.pdf` are not committed.

## 2026-12-25 - fix the two citation overclaims flagged by #32 (#225)

- Commit: `5c7b660f681fd17ab81d32a5ebd2c00861fdaa6e` (the commit carrying `paper/main.tex` and
  `literature/notes.md`; this finishing commit adds only this entry and deletes
  `claims/mo-p1-citefix.md`). `paper/main.tex` sha256
  `e6b7020ad66278d2f1298afef918be6956e6e3df64efc8bcc1538111475ac42c`.
- What changed, and what did not:
  - Quantum yield: the sentence no longer says Fery-Forgues states "standards and matched
    absorbances in the dilute limit"; it credits the source only with "the relative fluorescence
    quantum yield procedure and its pitfalls", and the 0.05 inner-filter limit stands as a stated
    working limit with the A350 values (0.0945 to 0.2829) as the reason the samples are not in the
    dilute limit a relative comparison needs. Citation kept.
  - `gu2019tailoring` (N-doped graphene and graphitic carbon nitride quantum dots, not carbon dots):
    the Introduction now separates the single-carbon-dot excitation-dependence claim
    (`vandam2017single,dhenadhayalan2016states`) from "is likewise reported for nitrogen-doped
    graphene and carbon nitride quantum dots" (`gu2019tailoring`), and the Mechanism paragraph says
    "other quantum dots" instead of "other carbon dots". `literature/notes.md` heading and report
    line corrected to name the two materials.
  - Optional multiplier wording: "The on-times were planned as 1.87, 2.50, 3.12 and 4.06 times the
    drying time t_d measured on C0 (30 s, bracketed 20 to 30 s by the 10 s burst resolution),
    delivered as 56, 75, 93 and 122 s; C is 93 s to match C0." This follows `experiment-steps.md`
    lines 78-81 (targets 56.1 / 75.0 / 93.6 / 121.8 s, counted as 56 / 75 / 93 / 122 s; C is 93 s to
    match C0) and drops the false "93 s on-time is 3.12 t_d".
  - No other sentence changed; numbers unchanged; 11 citation keys before and after; abstract 48
    words; template preamble unchanged; `references.bib` untouched.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
  `bibtex main` (rc 2, the three pre-existing `pages is a missing field` notices for
  `ding2020surface`, `he2018lemon`, `vandam2017single`; the .bbl carries all 11 references);
  `pdflatex -interaction=nonstopmode main.tex` (pass 2, rc 0); `pdflatex -interaction=nonstopmode
  main.tex` (pass 3, rc 0); no undefined citation or reference in pass 3.
- Output tail, pass 3: `Output written on main.pdf (3 pages, 1164780 bytes).` and
  `Transcript written on main.log.`
- `pdfinfo main.pdf | grep Pages` -> `Pages:           3`.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: no human review of the reworded sentences yet; the 3-page count is the local TeX
  Live 2026 build, not an Overleaf build; `feryforgues1999quantum` is still read abstract-only (the
  abstract was re-read on OpenAlex on 2026-12-25 and describes a general relative-QY procedure and
  pitfalls, not the inner-filter limit); `gu2019tailoring` abstract re-read on OpenAlex the same day
  confirms NGQDs and g-C3N4 CNQDs; `bibtex` rc 2 is the pre-existing missing `pages` fields in the
  bib, unchanged in this PR; `main.pdf` is not committed.

## 2026-12-25 - supporting information document (#31)

- Commit: this commit on `mo/p1-si` (parent `94e4a76`). `paper/supporting-information.tex`
  sha256 `e0c8cf00e53d238bd99b9057f21431b772642a9c10d57027c53ee221c6696d31`; `paper/main.tex`
  unchanged at sha256 `d786bf97594d6c4e906be9808fb89565face486f22e4d8fbf3012dd10d80d85a`.
  `paper/fig1_uvvis.png` and `paper/fig4_dls.png` are byte-identical copies of
  `figures/fig1_uvvis.png` and `figures/fig4_dls.png`.
- What changed: added `paper/supporting-information.tex` (article class, 11 pt A4) with
  Fig. S1 (UV-Vis 300-800 nm), Fig. S2 (DLS Z-average with PdI), Table S1 (samples, on-times
  and charges), Table S2 (the UV-Vis/PL values from `figures/numbers.csv`), Table S3 (DLS
  summary), instrument settings, synthesis record and deviations, and a figures/source
  section. The two PNGs cited by the main text were copied into `paper/`. `paper/main.tex`
  is untouched: its `(ESI Fig. S1)` and `(ESI Fig. S2)` citations match this numbering. The
  claim `claims/mo-p1-si.md` is deleted in this commit.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode
  supporting-information.tex` twice (rc 0 both passes), no errors, no overfull boxes, no
  undefined references or citations.
- Output: `Output written on supporting-information.pdf (4 pages, 431946 bytes).`;
  `pdfinfo supporting-information.pdf | grep Pages` -> `Pages: 4`.
- Main article checked unchanged: pass 1 (rc 0), `bibtex main` (rc 2, the same three
  `pages is a missing field` notices), passes 2 and 3 (rc 0) -> `Output written on main.pdf
  (3 pages, 1164536 bytes).`; `pdfinfo main.pdf | grep Pages` -> `Pages: 3`.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Numbers: Table S1 from `experiment-steps.md` and `data/2026-12-08-synthesis/log.md`;
  Table S2 transcribed cell-by-cell from `figures/numbers.csv` and checked programmatically
  against it; Table S3 and DLS settings from `data/2026-12-12-dls/log.md`; UV-Vis/PL
  settings from `data/2026-12-10-uv-vis-pl/log.md`. Multiples 1.87/2.50/3.12/4.06 and
  3.12 x 30 = 93.6 s are from `experiment-steps.md`; the 6.34/6.97 mmol and +/-4.8 % stock
  figures are from the synthesis log.
- Read: all 4 rendered pages of `supporting-information.pdf`: figures and tables within
  margins, no overlap, no placeholder tokens, captions legible.
- Proves: the SI compiles to a 4-page A4 PDF holding the two cited spectra figures, the
  three tables, the instrument settings and the recorded deviations; the main article still
  compiles to 3 pages and the gate passes.
- Not verified: `supporting-information.pdf` is not committed (build/freeze step #13); the
  page counts are the local TeX Live build, not Overleaf; no human review of the SI; the
  unresolved log items (stock assay never read, C0 5.0 mL water volume, per-tube vs bulk-mix
  charging, `t_d` 20-30 s bracket) are carried as unresolved.

## 2026-12-25 - review fixes: hedged 23.6 %, corrected Monte-Filho gap, Experimental attributions (#27)

- Commit: this commit on `mo/p1-draft` (parent `b0c25633846d628c85c7ec002c2cef5b366f3e42`, the sha
  that was blocked at review). `paper/main.tex` sha256
  `d786bf97594d6c4e906be9808fb89565face486f22e4d8fbf3012dd10d80d85a`.
- What changed: the Introduction no longer quotes 23.6 % (it says "a high photoluminescence quantum
  yield and a 6.15 nm mean size"); the value appears once, in the Quantum yield paragraph, with the
  not-comparable hedge. The Introduction gap sentence now states what Monte-Filho et al. actually
  report (a quantum-yield optimum at 6 min, 1450 W, 40 mL; no emission spectra, peak position or band
  width across that series; no ammonia-free control) and the same correction is in
  `literature/notes.md` (not a one-way door). The Experimental Synthesis paragraph now attributes the
  water added (~3.0 mL for A to D; 5.0 mL reported for C0, unresolved), the settle time (written
  procedure 13 to 15 h, log silent), the transfer tool (syringe, pipette or slow pour) and the
  decide-skipped dialysis, and adds the `t_d` bracket (30 s, 20 to 30 s; on-times 1.87 / 2.50 / 3.12 /
  4.06 times `t_d` from `experiment-steps.md`). Data availability now says `analyse.py` produces the
  UV-Vis and PL values and the DLS values are transcribed in the DLS log. All 11 citations, the
  abstract (48 words) and the template preamble are unchanged.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
  `bibtex main` (rc 2, the same three `pages is a missing field` notices for `ding2020surface`,
  `he2018lemon`, `vandam2017single`); `pdflatex -interaction=nonstopmode main.tex` (pass 2, rc 0);
  `pdflatex -interaction=nonstopmode main.tex` (pass 3, rc 0); no undefined citation or reference.
- Output tail, pass 3: `Output written on main.pdf (3 pages, 1164536 bytes).` and
  `Transcript written on main.log.`
- `pdfinfo main.pdf | grep Pages` -> `Pages:           3`.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Not verified: no human review of the revised prose yet; the page count is the local TeX Live 2026
  build, not an Overleaf build; the `t_d` 20-30 s bracket and the 5.0 mL C0 water volume are still
  unresolved in the synthesis log and only reported as unresolved here; the hedge wording follows the
  reviewed file (stock 30 to 33 % NH3) because the "~2x-11x ammonia range" from #16 has no derivation
  in the repo.

## 2026-12-25 - the paper sections drafted in the RSC template (#27)

- Commit: `7eaaab90dcd3fd1c6b800ee3951237292c0f6876` (the last text commit on `mo/p1-draft`;
  this finishing commit adds only this entry and deletes `claims/mo-p1-draft.md`).
  `paper/main.tex` sha256 `14f4eca9cb69c86a5279d054f7b6cb92705cd979da979cadf56e7958c15e56d0`.
  The preamble is the template's verbatim except two documented touches: the no-op abstract
  environment below, and the `\rule[-{\figrulesep}]`/`\rule[{\figrulesep}]` braces removed in the three
  `\topfigrule`/`\botfigrule`/`\dblfigrule` definitions, which the template carried and which
  `calc.sty` on TeX Live 2026 rejects (`! Package calc Error: \figrulesep invalid at this point`),
  aborting every compile until removed; no geometry, font, spacing or package was changed.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
  `bibtex main` (rc 2, three `pages is a missing field` notices for `ding2020surface`,
  `he2018lemon`, `vandam2017single` - the `.bbl` carries all 11 references and the `pages` field is
  absent in the bib, unchanged); `pdflatex -interaction=nonstopmode main.tex` (pass 2, rc 0);
  `pdflatex -interaction=nonstopmode main.tex` (pass 3, rc 0); no undefined citation or reference in
  pass 3.
- Output tail, pass 3: `Output written on main.pdf (3 pages, 1163299 bytes).` and
  `Transcript written on main.log.`
- `pdfinfo main.pdf | grep Pages` -> `Pages:           3` (letter, 1163299 bytes).
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 0:

```
placeholders  ok    0 open
abstract      ok    48 words (limit 50)
citations     ok    11 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    8 sections
tables        ok    no generated tables yet

all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).
```

- Abstract environment choice: the RSC template's title block puts the abstract in a `tabular` cell
  as plain text, so the gate's `\begin{abstract}...\end{abstract}` regex finds nothing. The
  template's preamble loads `article` at 9 pt with two columns, so LaTeX's built-in `abstract`
  environment already exists; the preamble adds `\renewenvironment{abstract}{}{}` (an empty
  environment) after the packages and before `\begin{document}`, and the abstract text inside the
  tabular cell is wrapped in `\begin{abstract}...\end{abstract}`. The visual layout is the template's
  (no heading, same cell, same font); the gate counts 48 words.
- Figures: `paper/fig2_pl.png` (sha256 `21522e1f...8bbe`) and `paper/fig3_pl_vs_time.png` (sha256
  `89df2c30...7e37e`) are byte-identical copies of the committed `figures/` PNGs; `fig1_uvvis.png`
  and `fig4_dls.png` are moved to the supporting information (#31) and are cited in the text as ESI
  Fig. S1 and S2. Captions carry the units, settings and `n = 1, no error bars`.
- Keys cited (all 11, each for what `literature/AUDIT.md` supports): `cui2021carbon` (framing),
  `ding2020surface` (surface states dominate), `he2018lemon` (lemon precursor, oxygen surface
  groups), `montefilho2019lemon` (microwave lemon/onion route, 23.6 %, 6.15 nm, dialysis),
  `nazar2024coffee` (microwave 5-10 min, 455 nm), `ren2020citric` (time/temperature/solvent control
  properties), `gurel2026fluorophores` (molecular fluorophores alongside particles),
  `vandam2017single`, `gu2019tailoring` and `dhenadhayalan2016states` (excitation-dependent emission /
  distinct emissive states), `feryforgues1999quantum` (relative QY
  method with standards). No new bib entry, `references.bib` unchanged.
- Numbers: every value in the text is from `figures/numbers.csv` (commit 11bfcc8) or
  `data/2026-12-12-dls/log.md`; derived folds computed: 235.26/20.16 = 11.67, 831.6/131.5 = 6.32,
  104.3 - 89.5 = 14.8 nm, 235.26/51.15 = 4.60, peak spread 438.93 - 433.93 = 5.0 nm.
- Proves: the four required sections plus the abstract exist in the RSC template, compile to a
  3-page PDF with all 11 audited references resolved, the gate passes, and the abstract is 48 words.
- Not verified: no human review of the draft prose or of the compiled pages yet (only an automated
  read of the rendered pages); the 3-page count is this local TeX Live build, not an Overleaf build
  (no Overleaf URL exists yet); the 20-30 s bracket on the drying time `t_d` inherited from the
  synthesis log is stated in the text but the on-times are operator reports, not stopwatch traces;
  `main.pdf` is not committed (the build step #13 records it per the template PR precedent).
- Claim: `claims/mo-p1-draft.md` did not name `VERIFICATION.md`; it was added after review and the
  claim is deleted in the same commit.

## 2026-12-25 - figures from the committed data and numbers (#12)

- Commit: `eec9c47a6262fee4d028905a7b2d3a349bfd0373` (the commit carrying `figures/make_figures.py`
  and the four PNGs; this finishing commit on `mo/p1-figures` adds only this entry and releases
  `claims/mo-p1-figures.md`).
- Ran, from the repository root: `python3 project-carbon-dots/figures/make_figures.py` -> rc 0,
  after deleting the four PNGs, so every figure was regenerated from the committed inputs
  (`data/2026-12-10-uv-vis-pl/`, `figures/numbers.csv`, the DLS table parsed from
  `data/2026-12-12-dls/log.md`):

```
wrote project-carbon-dots/figures/fig1_uvvis.png (151840 bytes, 300 dpi)
wrote project-carbon-dots/figures/fig2_pl.png (146375 bytes, 300 dpi)
wrote project-carbon-dots/figures/fig3_pl_vs_time.png (84964 bytes, 300 dpi)
wrote project-carbon-dots/figures/fig4_dls.png (72142 bytes, 300 dpi)
```

- Output files (sha256):
  - `figures/fig1_uvvis.png`, 151840 bytes, `0287a075b08ed1dcba69373d7490cda17757ed378510ad45004be814e64c7213`
  - `figures/fig2_pl.png`, 146375 bytes, `21522e1f67b3965f20118a9a75d01451fea068e2d6e39f640777b38369cf8bbe`
  - `figures/fig3_pl_vs_time.png`, 84964 bytes, `89df2c309ef5b64b8aea8e06c939d3309ba26a062b7e9c89b925c32e4187e37e`
  - `figures/fig4_dls.png`, 72142 bytes, `eba0ef27998972bd579545aaca93ac9222e1f3dd7ad8ded034b96e1235694d49`
  - `figures/make_figures.py`, `418cadd234e260ec2537f67b957b1f987ce9aec16ed0b21d695e6701035a6a00`
- Re-running the script on a clean tree reproduces all four PNGs byte-identically (`sha256sum -c`
  after deleting and regenerating them: four `OK` lines). `PIL.Image` reports 1410x959 px (fig1)
  and 1409x959 px (fig2-4), dpi (299.9994, 299.9994), mode RGBA.
- Conventions: fig1 plots the exported absorbance values (1 nm grid, 300-800 nm) with no smoothing
  or blank subtraction; fig2 plots the exported PL intensity (Cary Eclipse, Ex 350 nm, 360-700 nm)
  as recorded, no baseline subtraction and no smoothing (the processed peak intensities live in
  fig3); fig3 plots `pl_peak_int` from `figures/numbers.csv` against on-time with A-D connected in
  on-time order (56, 75, 93, 122 s) and C0 (93 s, no ammonia) as a separate open square; fig4 plots
  the Z-average parsed from the DLS log table with PdI annotated on each point, notes n = 1, and
  cites `data/2026-12-12-dls/log.md` as the source. Sample labels are C0, A, B, C, D; the legend
  carries each on-time and C0 is marked "no NH3".
- Read: each of the four PNGs opened and checked (axes carry units, legend readable, curves and
  points visible, labels not clipped).
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 1:

```
placeholders  ok    0 open
abstract      FAIL  no abstract environment
citations     ok    0 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    5 sections
tables        ok    no generated tables yet

1 check(s) failed; the page count is verified on Overleaf, not here.
```

- Proves: one committed script regenerates all four figures, at 300 dpi, from the committed
  UV-Vis/PL exports, `figures/numbers.csv`, and the DLS log table with no manual export or
  hand-edited image, and destroys and rebuilds them identically.
- Not verified: no human visual review yet (only file properties, script output and an automated
  image read); matplotlib is required and is installed for `/usr/bin/python3` here, not for every
  interpreter on PATH (the script re-executes itself under `/usr/bin/python3` if its own
  interpreter lacks it); fig1/fig2 show raw exported spectra, so they include the PMT baseline
  offset and do not match the baseline-subtracted peak values in fig3; the DLS position confound
  recorded in `data/2026-12-12-dls/log.md` (c93 at 1.05 mm against b75/d122 at 4.65 mm) is not
  drawn on fig4; the figures are not yet placed in `paper/main.tex` or captioned, and the paper
  page count is checked on Overleaf, not here.

## 2026-12-25 - analysis script and numbers table from the UV-Vis/PL exports (#10)

- Commit: `ba630274f1d64a728baba477d9639cba52daebd1` (the commit carrying `tools/analyse.py` and
  `figures/numbers.csv`; this finishing commit on `mo/p1-analysis` adds only this entry and
  releases `claims/mo-p1-analysis.md`).
- Ran, from the repository root: `python3 project-carbon-dots/tools/analyse.py` -> rc 0,
  `wrote project-carbon-dots/figures/numbers.csv (5 samples, n=1 each)` (run after deleting the
  previous output, so the file was regenerated from the committed exports alone). Output file
  sha256 `4d168bd4038bb2d63c3cfc6bfa087c8f13365589c8fbd37d54b6b651f53e705d`:

```
sample,on_time_s,A300,A350,A400,A800,lam_abs_max_nm,pl_peak_nm,pl_fwhm_nm,pl_peak_int,ratio_peak_over_A350
C0,93,0.2763,0.1534,0.0949,0.0045,300.0,438.93,104.3,20.16,131.5
A,56,0.3625,0.2242,0.1066,0.0071,300.0,438.93,89.0,197.46,880.7
B,75,0.4227,0.1557,0.0840,0.0076,300.0,435.00,92.6,66.47,426.9
C,93,0.3914,0.2829,0.1438,0.0190,307.0,438.03,89.5,235.26,831.6
D,122,0.2026,0.0945,0.0562,0.0076,300.0,433.93,92.0,51.15,541.3
```

- Conventions are in the module docstring: UV-Vis values are exact 1 nm grid samples (350 nm is
  a grid point in all five files); `lam_abs_max_nm` is the raw maximum over 300-800 nm with no
  smoothing and no blank subtraction; PL baseline is the mean of the scan at >= 650 nm, subtracted
  before a 5-point moving average; the peak is the smoothed grid maximum; FWHM is the
  half-maximum level with linear interpolation between the bracketing grid samples. n = 1 per
  sample, so no mean or standard deviation is computed.
- Calibration against the teammate's class comparison CSV (`student=Mert` rows): A350 matches to
  the printed 3 decimals on all five tubes; PL peak, FWHM, intensity and ratio agree within 0.5 %
  (e.g. C0 FWHM 104.3 vs 104.0, ratio 131.5 vs 130.9; D FWHM 92.0 vs 91.8). The teammate's
  `lam_abs_nm` matches (300, 300, 307, 300, 300) but its `A_peak` is slightly lower than the raw
  maximum on four tubes (e.g. b75 0.412 vs the export's 0.4227 at 300 nm); the script reports the
  raw export value and was not tuned to the comparison file, which it does not read.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 1:

```
placeholders  ok    0 open
abstract      FAIL  no abstract environment
citations     ok    0 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    5 sections
tables        ok    no generated tables yet

1 check(s) failed; the page count is verified on Overleaf, not here.
```

- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 99747 bytes,
  md 50959 chars, md sha256 87a0232907010a15 stamped in the PDF`, rc 0.
- Proves: one committed, standard-library-only script regenerates every UV-Vis/PL number in
  `figures/numbers.csv` from the committed exports in `data/2026-12-10-uv-vis-pl/` with no manual
  path or constant edits, and destroys and rebuilds the file identically.
- Not verified: whether the class-comparison `A_peak` discrepancy is a smoothing or window
  difference in the teammate's script (their script was not read or run); whether a solvent blank
  was measured (not recorded, none in the exports, no blank subtraction performed); the
  instrument's own resolution/accuracy beyond the recorded data interval; DLS numbers (not in this
  table - transcribed separately in `data/2026-12-12-dls/log.md`; A and C0 were not measured by
  DLS); and any paper sentence, since this PR adds no prose.

## 2026-12-25 - RSC article template lands as `paper/main.tex` and compiles locally (#36)

- Commit: `6423a53adeb412c4a636d03c7c92afc1878e6dfd` (the template commit the compile ran on;
  this finishing commit on `mo/p1-paper-template` adds only this entry and releases
  `claims/mo-p1-paper-template.md`, and changes no file under `paper/`). `paper/main.tex` sha256
  `b26a1ac42c50325df3aa3a4e674738110eeb357b78ab4abc4392cd6eb8086958`; the body is the template's
  placeholder body (`Title of the article`, `Abstract text goes here.`, `Text.`), no drafted text.
- Ran, in `project-carbon-dots/paper/`: `pdflatex -interaction=nonstopmode main.tex` (pass 1, rc 0);
  `bibtex main` (rc 2, `I found no \citation commands---while reading file main.aux` - expected
  while the placeholder body has no `\cite`, the `.bbl` is empty); `pdflatex -interaction=nonstopmode
  main.tex` (pass 2, rc 0); `pdflatex -interaction=nonstopmode main.tex` (pass 3, rc 0). No
  missing-package errors; pass 3 has no undefined-reference warnings (pass 1 only has the first-pass
  `LastPage`/label warnings), and the remaining warnings are font-shape/layout notices from the
  template packages.
- Output tail, pass 3: `Output written on main.pdf (1 page, 866518 bytes).` and
  `Transcript written on main.log.`
- `pdfinfo main.pdf | grep Pages` -> `Pages:           1` (612 x 792 pts letter, 866518 bytes).
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> rc 1:

```
placeholders  ok    0 open
abstract      FAIL  no abstract environment
citations     ok    0 cited keys resolve
bib entries   ok    11 entries with doi/url and audit row
sections      ok    5 sections
tables        ok    no generated tables yet

1 check(s) failed; the page count is verified on Overleaf, not here.
```

- The `abstract` FAIL is genuine and disclosed: the RSC template puts the abstract in the
  twocolumn title block, not a LaTeX `abstract` environment, so the gate's regex does not find it;
  the gate is unchanged and the drafting ticket handles the abstract. `sections` finds 5 headings
  (the four template sections plus the template's empty `\section*{}` spacing call).
- Not verified: the page count of the final paper content - the single page is the template's
  placeholder body, not the paper text. No sample, measurement or drafted prose is in this compile.
- Claim note: `claims/mo-p1-paper-template.md` did not name `VERIFICATION.md` (it named
  `paper/main.tex`, `paper/head_foot/`, `paper/main.pdf`); this entry was added after review and the
  claim is deleted in the same commit.

## 2026-12-09 18:42 - A–D ran; the log now says what it cannot support

- PR #144 (head `4417c2ce`, first commit `37f10fa`), and PR #143 `dea1bd4` which landed the same file
  with no entry — **this entry covers both**, which is why there is one and not two.
- **Run:** A, B, C, D on 9 December 2026, in that order, on-times **56 / 75 / 93 / 122 s** reported as
  planned, **~3.0 mL** of ultra-pure water added after heating. Handed in the same day.
- **Proves:** the 4 mL tubes survive the full ladder — D at 122 s completed without fracture. That was
  the open risk left by the tumbler at 11:50 on 9 December, and it is closed.
- **Resolves** the 2026-12-09 04:05 line "Only C0 has completed a run". It was true when written and
  is not true now.
- **Not resolved, and not recoverable:** `t_d` was **not observed on any of the four** — the liquid
  disappeared in sunlight. **30 s stays a single operator reading**, bracket 20–30 s, so no rung's
  delivered intensity is known, only its on-time.
- **No colour, foam, smoke or recovered volume** on any of A–D. The log therefore carries **no
  observational evidence that charring increased from A to D**; that claim must come from UV-Vis/PL
  or not be made.
- **The assay on the bottle was never read.** 0.4025 mL delivers **6.34 mmol NH₃ at 30 %** and
  **6.97 mmol at 33 %**, against **6.66 mmol** assumed — **±4.8 %** on the assay, which is the
  charge variable separating A–D from C0. Only C shares C0's on-time; A, B and D do not.
- **Charging method unresolved:** per-tube as the card requires, or the bulk mix the operator asked
  for before the run. If bulk, it is a deviation the card forbids. The log does not settle it.
- **Unverified:** that ~2.25 mL was recovered per tube, that any filtrate was clear, the settle and
  storage time at 4 °C, and the handover clock time.

## 2026-12-09 04:30 - scope: one commit edited `route-1` outside the claim it held

- Commit: `083c64b5`, 2026-12-08 22:21, "Design of record: 12.00 mL at 320 W, five samples, C0 as the
  drying probe".
- The claim: `claims/mo-12ml-five-samples.md` named `route-1-lemon-onion-ammonia.md` as "**§0-§2 and the
  batch plan**". The commit also changed **§3**, the TA-session list: items 11-15 renumbered to 12-16,
  "three tubes" became "five tubes", and "Five samples: C0, A, B, C, D" was added.
- Not a data error. The edit is the consequence of the five-sample design and §3 still describes the run
  of record, which is five tubes, C0 plus A-D. No number changed.
- What was missing is this line. The claim is a write lock, not a description of intent, and a commit
  that works outside its own `files:` line should say so when it lands. Nobody collided because there was
  one writer; the record is not evidence that the rule held.
- Ruling: if a change is needed outside the claim, widen the claim in its own push first. If it is
  already committed, record the breach here in the commit that notices it, which is this one.

## 2026-12-09 04:05 - the vessel change reaches the documents of record

- Commit: the pass closes on `mo/drop-c0`. The claim `claims/mo-design-of-record.md` was deleted by
  `34f3fa7` on `main`, **not by a commit on the branch**: `git log --diff-filter=D origin/main..HEAD --
  claims/mo-design-of-record.md` is empty, and the deletion reaches the branch through a merge. Earlier
  wording here said the closing commit deleted it, which the history does not support.
- What changed: **the design of record is 2.00 mL at 800 W in the TA's 4 mL sample tubes**, one tube at
  a time and uncapped, in 10 s on / 10 s off bursts with the door shut and paused with STOP, on-times
  **56 / 75 / 93 / 122 s** at the **measured `t_d` = 30 s**, C0 being the ammonia-free probe already
  run. The 12.00 mL / 320 W / 6 cm glass design is withdrawn at every setting: two household vessels
  fractured on it. Recorded as the 2026-12-09 row in `experiment-plan.md`, which supersedes the 22:00
  charge / vessel / samples row and the 22:40 trial row.
- Why: the first fracture came at **11:50 of a run planned for 12:00** at 320 W, i.e. after about eight
  minutes of dry-hot residue; the second vessel broke on its replacement, at a setting the log does
  **not** record. The TA's tubes then carried C0 through **93 s of on-time, 63 s of it dry, intact** —
  the same dry-hot condition that broke both glasses. 2.00 mL is the 12.00 mL charge divided by six
  with the ratio held: 1.100 juice + 0.4975 water + 0.4025 ammonia = 2.0000 mL, so four doped samples
  draw **1.61 mL**, 12.9 %, of the 12.5 mL of stock and the spare is real for the first time.
- Verified: `grep -rn "Run of record: 12.00" --include=*.md . | grep -v VERIFICATION.md` -> **0**
  lines. `grep -rn "10.47 mL" --include=*.md . | grep -v VERIFICATION.md` -> **1** line,
  `route-1-lemon-onion-ammonia.md:41`, where the figure is named as the underived value being replaced
  rather than asserted: the row now states 2.415 mL per 12.00 mL charge and 10.06 mL in the mix
  (50 x 0.2013), and says neither 4 x 2.415 nor 50 x 0.2013 gives 10.47. The exclusions are necessary
  and are the same trap as `21 / 33 / 45` below: this entry quotes the very strings it checks for, so
  an unfiltered grep matches this file. `grep -c "2026-12-09 03:55" experiment-plan.md` -> **1**, the
  new decision row. `python3 project-carbon-dots/tools/build_day_plan.py --check` -> fresh, after the
  PDF was rebuilt because the supersession boxes changed the markdown.
- **Not reconciled, and marked as such:** `synthesis-day-plan.md` still carries the retired scale in
  its body — 19 lines naming 320 W, the 97 s dry time, 31.1 kJ, 26.7 W/g, the 50.00 mL mix and the
  clock from Tuesday 18:30. It now opens with a **supersession box** saying in the first line that
  the design below is not the run that happens and that no figure in it should be quoted for the tube
  run. Recomputing that document's arithmetic at 2.00 mL is a separate job; rewriting half of it at
  04:00 would have been its own defect.
- **Still not measured:** C0's colour, its recovered volume, and whether 5.0 mL of water was really
  added to a 4 mL tube that holds 4 mL. All three are marked *not recorded* in
  `data/2026-12-08-synthesis/log.md` and only the operator can fill them.
- **Unverified:** that the 4 mL tubes survive C and D. Only C0 has completed a run, and it is the
  lightest rung. `t_d` = 30 s is an operator reading bracketed **20-30 s**, so every rung inherits
  that band and C is the paper's optimum only inside it.

## 2026-12-08 22:45 - the design of record: 12.00 mL at 320 W, five samples, C0 as the drying probe

- Commit: the commit that closes this pass on `mo/drop-c0` and deletes `claims/mo-12ml-five-samples.md`.
- What changed: **the charge is 12.00 mL, the setting is 320 W, and there are five samples** - C0 (no
  ammonia) and A / B / C / D - in a **glass of 6 cm internal diameter and 8 cm headroom** (~226 mL, 19 x
  the charge), from **5 x 4 mL tubes that are exactly enough and have no spare** (buy a pack first).
  **There is no trial aliquot: C0 is the drying probe.** C0 is heated continuously at 320 W with the
  door shut and watched; the second the visible liquid disappears is **t_d**, the four doped on-times are
  **1.87 / 2.50 / 3.12 / 4.06 x t_d** written on the tubes before the mix is made, and C0 is stopped at
  **3.12 x t_d** so the control stays time-matched to rung C. The 3:02 / 4:03 / 5:04 / 6:35 printed
  everywhere are the **prediction at t_d = 97 s**, not a schedule. One 10:1 juice mix of **40.0 mL**
  (36.4 strained lemon + 3.6 strained onion) feeds every charge at **6.60 mL**; the four doped charges
  are drawn from a **50.00 mL** mix (27.50 juice + 12.44 water + 10.06 stock) made fresh at the start,
  and **C0 never comes from that jug**. The ammonia is always added **last, slowly, into the diluted
  juice**; it is never added to undiluted juice.
- Arithmetic: 12.00 = 6.00 lemon + 0.60 onion + 2.40 water + **2.415 stock (31.5 % w/w) + 0.585 make-up**
  = 12.000 mL, i.e. 0.30 x 40 mL, so the 20:2:8:10 ratio is untouched. At 30 % the pair is 2.535 + 0.465
  and at 33 % 2.307 + 0.693; on a literal (v/v) label, 1.626 + 1.374. The charge's NH3 is **3.328 M**,
  our matched target on an assumed w/w basis - the paper publishes no molarity, and the literal reading
  would be 2.239 M (2.24 M). Water: 4 x 2.985 + 5.400 = **17.34 mL into the charges**, plus 25 mL of
  dispersion and 2.5 mL to wet the paper. Juice: 5 x 6.60 = **33.00 mL of 10:1 mix (30.00 lemon + 3.00
  onion)** drawn from a **40.0 mL** mix (36.4 + 3.6) so pouring loss cannot short the last portion.
  Stock: 4 x 2.415 = **9.66 mL of 12.5 (77 %)**, 2.84 mL spare, no trial spend; 10.06
  mL as actually drawn from the 50.00 mL mix (80 %, 2.44 mL spare); worst case 10.14 mL at a 30.0 %
  label. Power density 320 W / 12 g = **26.7 W/g** against the paper's 22.5 W/g (+19 %). Drying 12 g
  takes 2.594 kJ/g x 12 = **31.1 kJ** = **97 s** at 320 W; the optimum is 8.10 kJ/g x 12 = 97.2 kJ =
  **303 s**, a ratio of **3.12** - identical to the paper's 360 s / 115 s. The four rungs are therefore
  **1.87 / 2.50 / 3.12 / 4.06 x drying: every rung is past dryness**, and D is deliberately over-heated.
  C0 can be the probe because the 0.68 g of ammonia in a doped charge adds only ~0.93 kJ to the 31.1 kJ
  of drying (3 %). Calorimetry: 500 g water, 120 s at 320 W -> **18.3 K** expected; 12 K would be 209 W.
  Dispersion: 5.0 mL added (0.5 cake + 0.6 paper + 0.2 spare), **3.7 mL** drawn into the tube.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `built synthesis-day-plan.pdf: 15 pages`,
  rc 0; then `--check` -> `fresh: pdf 98360 bytes, md 49647 chars, md sha256 1fc19d596d4fe548 stamped in
  the PDF`, rc 0; `pdfinfo` -> `Pages: 15`, Subject carries
  `md-sha256=1fc19d596d4fe548fcd0526dd8f570b87ae3d761aebc4151070fa969331c3a46`; `sha256sum` of the
  markdown `1fc19d596d4fe548fcd0526dd8f570b87ae3d761aebc4151070fa969331c3a46` (**49647 chars**, 50052
  bytes); PDF **98360 bytes**, **15 pages**.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`abstract` and
  `sections`: `paper/main.tex missing`), rc 1 - the same two pre-existing baseline failures as every
  commit since `043e4d1`, not caused by this change.
- Ran: `python3 tools/check_tracker_tags.py` -> `tracker labels   ok    123 issues and 15 pull requests,
  every one names its project`, rc 0.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 12.0` -> `3.328 M in 12.00 mL`,
  matched stock `2.536 / 2.416 / 2.306 mL` at 30 / 31.5 / 33 %, `1.625 mL ... + 1.375 mL` on the v/v
  reading, rc 0. The documents carry 2.415 / 2.535 / 2.307 and 1.626 / 1.374: the tool divides to full
  precision and the tables carry the millilitre-third a 1 mL syringe resolves, a 1 uL difference stated
  where the table is printed.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 2.5` -> `3.328 M in 2.50 mL`, stock
  `0.528 / 0.503 / 0.480 mL`, rc 0. Kept as a gate because the gate list names it; the 2.50 mL aliquot
  is **superseded** and the design runs no trial.
- Superseded designs, deleted from the live documents and recorded here: the **40 mL lab batch** (20.0 mL
  lemon, 100 mL beaker), the **20 mL batch**, the **15 mL batch**, the **10 mL polypropylene tube** with
  its 4.00 mL charge, the **2.00 mL charge in a 4 mL tube** with 2x headroom, and the **4.00 mL charge in
  a wide-mouth cup** with the 0.65 / 1.00 / 1.35 x 4 x t_d ladder. None of their tables, rungs or tube
  counts survives in a live row.
- Ran: the stale-design grep over `project-carbon-dots/` for `4.00 mL`, `2.00 mL`, `0.805`, `3.019`,
  `2.013`, `six 4 mL tubes`, `15.0 mL`, `15 mL`, `20 mL`, `40 mL`, `0.65`, `1.35`, `21 / 33 / 45` ->
  **zero** hits for `3.019`, `2.013`, `six 4 mL tubes`, `15.0 mL`. **`21 / 33 / 45` is not zero and
  never can be: every hit is in this file**, because the ledger quotes the string it greps for. Re-run
  `grep -rn "21 / 33 / 45" --include=*.md .` and every line listed will be a `VERIFICATION.md` line.
  Every other hit
  falls into one of five classes, none of them a live charge: (1) **the new charge's own arithmetic** -
  2.415 and 0.585, and the "2.00 mL" / "20 mL" hits are the substring inside "12.00 mL"; (2) **the
  paper's 40 mL reference scale**, which is the source's, not a design of ours; (3) **historical
  decisions-log rows** in `experiment-plan.md`, each now opening with a superseded marker (the 4.00 mL
  charge rows, the 2.00 mL tube row, the 8.1 mL / 0.805 mL dose rows) and the dated entries below this
  one, which are deliberately not rewritten; (4) `docs/instructor-meeting.md:38`, contemporaneous minutes
  of the 2026-12-02 meeting recording what was said then, not a design row of this run; (5)
  `tools/build_day_plan.py:33`, where `1.35` is a CSS line-height.
- Changed: `experiment-steps.md` rewritten as a bench card (158 lines: juice method, C0 probe, the four
  multipliers, the 50.00 mL mix, heat/cool/work-up, stop rules, log fields - no Wednesday, no TA
  questions, no shopping list); `synthesis-day-plan.md` rewritten (599 lines) and its PDF rebuilt;
  `synthesis/route-1-lemon-onion-ammonia.md` §0-§2, the batch plan and the failure rows (146 lines);
  `experiment-plan.md` § Decision, § Design, § Measurement, § Timeline and the decisions log (238 lines);
  `tools/ammonia_match.py` docstring; this entry.
- Not fixed here: `AGENTS.md` lines 67-68 still describe the plan as using a 0.22 um filter, and the
  proposal to remove that phrase (and the one naming a no-ammonia control) is **still unapplied pending
  the user's literal consent**. The control half of that proposal is now moot - C0 is back in the design
  as the drying probe - and the 0.22 um half is still wrong for this run. The file is untouched.
- Not verified: **no sample exists and nothing has been measured.** t_d has not been read, so the four
  on-times are 1.87 / 2.50 / 3.12 / 4.06 x a number that does not exist yet, and 3:02 / 4:03 / 5:04 /
  6:35 are the prediction at 97 s. 26.7 W/g is the dial's 320 W over 12 g and the real coupling is
  lower. The tube count is exactly five with no spare, so a single broken tube costs a sample.

## 2026-12-08 - the vessel and the charge are replaced: 4.00 mL in a wide-mouth cup

- Commit: the commit that closes this pass on `mo/drop-c0` and deletes `claims/mo-cup-4ml.md`.
- What changed: the reaction vessel is a **wide-mouth microwave-safe cup** - at least 16 mL, ideally
  50-100 mL - and the charge is **4.00 mL**, exactly 0.10 of the published 40 mL; the trial is **1.00 mL
  in the same cup**, and the ladder is **0.65 / 1.00 / 1.35 x 4 x t_dry**, with a readiness table in
  `experiment-steps.md` and `synthesis-day-plan.md` §4a (t_dry 4 s -> 16 s -> 10 / 16 / 22 s;
  5 -> 20 -> 13 / 20 / 27; 6 -> 24 -> 16 / 24 / 32; 7 -> 28 -> 18 / 28 / 38; 8 -> 32 -> 21 / 32 / 43).
  The Wednesday clock moves to a **22:30** fridge-in and a **13:30** pour-off into a handover tube, 15 h
  later. **The tube-based 2.00 mL version is superseded**: every live row that carried it is rewritten,
  and the rows kept for history say so where they stand.
- Arithmetic: **4.00 mL = 0.10 x 40 mL**, so the reagent ratio and the NH3 concentration are untouched -
  **3.33 M, the same 3.33 M as the published route's** - because a concentration is a ratio and does
  transfer with scale, unlike an energy. The charge is 2.00 lemon + 0.20 onion + 0.80 vessel water +
  0.805 stock (31.5 % w/w) + 0.195 make-up = 4.000 mL; the trial is 0.500 + 0.050 + 0.200 + 0.201 +
  0.049 = 1.000 mL. Three runs plus the trial use 3 x 0.805 + 0.201 = **2.62 mL of the 12.5 mL** stock,
  21 % of it. Power density 800 W / 4.0 g = **200 W/g** against the source's 22.5 W/g (900 W useful into
  its 40 g) and half the 400 W/g a 2.00 mL tube took; drying 4.0 mL is 10.4 kJ, about 13 s at full
  coupling and 26 s at 50 %, which is the window the readiness table is built on.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `built synthesis-day-plan.pdf: 16 pages`,
  rc 0; then `--check` -> `fresh: pdf 100865 bytes, md 53624 chars, md sha256 88ce2a05e68ce620 stamped in
  the PDF`, rc 0. The pdf byte count moves by a few bytes between builds because the PDF carries a
  creation date; the stamp the check compares is the markdown's sha256, and that is what stays equal.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 4.0` -> target **3.328 M** in
  4.00 mL, matched stock **0.845 / 0.805 / 0.769 mL** at 30 / 31.5 / 33 %, and 0.542 + 0.458 mL on the
  literal (v/v) reading; `--charge 1.0` -> **0.211 / 0.201 / 0.192 mL**, 0.135 + 0.115 mL. Every volume
  printed in the day plan §5a and in the bench card is one of those two runs.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex
  missing` x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its
  project`.
- Ran: `grep -rn '2.00 mL\|1.50 mL\|21 / 33 / 45\|0.403' project-carbon-dots/` -> every hit falls into one
  of four classes, none of them a live charge: the **lemon-juice volume of the new charge** (2.00 mL
  of the 4.00 mL); the **superseded 10:30-16:00 table** and the history rows that are marked superseded
  where they stand, including this entry's own sentence that the tube version is superseded; the
  **400 W/g comparison** that explains the cup's 200 W/g; and the **older dated entries below**, which
  record the tube design, the 21 / 33 / 45 s default and the 0.403 mL dose as they stood that evening and
  are deliberately not rewritten. No live row carries the old charge.
- Changed: `experiment-steps.md` rewritten; `synthesis-day-plan.md` header, §1, §3, §4, §4a, §5, §5a,
  §6, §7, §8, §9, §10, §11, §12, §13 and §14; `route-1-lemon-onion-ammonia.md` §0-§2 and the batch plan;
  `experiment-plan.md` the superseded § Design line and eight decisions rows; `tools/ammonia_match.py`
  docstring; the PDF rebuilt.
- Not verified: **no sample exists and nothing has been measured**, so t_dry has not been read and the
  readiness table is arithmetic, not a measurement. 200 W/g is the label's 800 W over 4.0 g and the real
  coupling is lower, so every on-time is a lower bound that rung B's colour corrects by one recorded
  factor - the endpoint calibration stands, and no joule-per-millilitre dose is reintroduced anywhere.


## 2026-12-08 21:20 - the kilojoule dose model is withdrawn; the heating clock is calibrated from dryness

- Commit: the commit that closes the review of `ce85e52d` and deletes `claims/mo-endpoint-dose.md`.
- What was wrong: the heating ladder was built on the paper's 1450 W x 6 min, divided by its 40 mL and
  rescaled per millilitre. That quotient cannot be an energy the charge absorbs. A 40 mL
  charge is 40 g; it takes 13.4 kJ to reach 100 C and 90.4 kJ to vaporise, so 103.8 kJ takes it to a dry
  residue. The printed product is 5.03x that, and the ratio is the same 5.03x at 2.00 mL against 5.2 kJ,
  because rating x timer / volume is not a property of the sample. The paper names its oven (Brastemp
  BMS45BBBNA, 1400 W nominal / 900 W useful), so its 1450 W is a label rather than delivered power, and
  its 6 min is the time to a dry, charred residue - the "brownish black solid" of its Methods - not a
  dose. Four more review rows were open: the Wednesday clock ran one slot out, the filter note counted
  five uses against four filters, `experiment-plan.md` still printed the five-sample design, and the PR
  body named two released claims where the branch releases five.
- What it is now: the parameter is **on-time measured from the moment the charge reaches a dry, dark
  residue**. The 0.50 mL trial in 10 s bursts records **t_dry**, the on-time at which the liquid is gone
  and the residue turns dark brown to black; the 2.00 mL charge takes about **4 x t_dry** at the same
  coupling, and the rungs are **0.65 / 1.00 / 1.35 x that** - A just past dryness, B the published
  endpoint, C well past the char. 21 / 33 / 45 s remain only as the planned default for t_dry about 8 s,
  labelled as pending the trial and not as a dose match, with the single-burst resolution limit stated.
  The 800 W is-rated-into-~1-kg caveat and the single-factor rescale ("if B comes out pale, multiply all
  three on-times by one recorded factor") are kept, and a dry-out abort row was added. The day plan's
  cannot-claim section now states that the published energy cannot be reproduced and states why. The
  Wednesday clock matches the card slot for slot (13:15 container / 13:45 hold to the light / 14:15
  photo / 14:45 print / 15:30 leave); the filter note reads "three samples and one spare"; the plan of
  record's sample count is three samples plus the trial, and its section Design is marked the superseded
  40 mL lab design with a pointer to the day plan and the card.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `built synthesis-day-plan.pdf: 15 pages`;
  then `--check` -> `fresh: pdf 97901 bytes, md 50879 chars, md sha256 33e8549f754c2a02 stamped in the
  PDF`, rc 0; `pdfinfo` -> `Pages: 15`, Subject carries the same sha256.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing`
  x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its
  project`.
- Ran: the review-pattern grep over `project-carbon-dots/` for the four literals named in the review ->
  three hits, all in this file, each line opening `Superseded 2026-12-08 20:45`; no live document
  carries the model.
- Changed: `synthesis-day-plan.md` header, §3 heating and separation rows, §4 bullets, §4a (rewritten),
  §5 gate 2, §6 filter note, §7 run sheet and both clocks, §9, §10, §11, §12 and §14, and its PDF;
  `experiment-steps.md` (trial endpoint, clock paragraph, labels, run steps, abort and behind-schedule
  rules); `route-1-lemon-onion-ammonia.md` §2 step 4, the batch plan and the oven-too-weak row;
  `experiment-plan.md` § Design, § Measurement and two decisions-log rows; this file.
- Not fixed here: `AGENTS.md:67` still names a no-ammonia control batch and a 0.22 um filter. It is a
  one-way door and the human is handling it; this branch does not touch it and does not claim it fixed.
- Not verified: no sample exists and nothing has been measured, so t_dry has not been read; 21 / 33 / 45 s
  are a default, not a result, and which charge the tubes take still depends on the foam trial.

## 2026-12-08 21:10 - the review of head 16c09855 is reconciled: one foam rule, one clock, one vessel, one filtration order

- Commit: the commit that deletes `claims/mo-review-fixes.md` and releases the two stale claims.
- What was wrong: the foam rule read a 0.50 mL trial's peak as a quarter of the 2.00 mL foam, which is out
  by 2x - a peak at half the tube is a 4x expansion, so a 2.00 mL charge foams to 8 mL in a 4 mL tube, not
  to the brim. The day plan filtered on Wednesday after the 16 h settle while the bench card filtered on
  Tuesday; the card poured the top liquid into a "handover tube" that the one-vessel design does not have;
  the day plan ran a 10:30-16:00 clock with a 16:00 settle beside a card that runs 18:30-21:20; the card
  printed 0.405 mL of ammonia stock against the tool's 0.403 mL, and the water budget charged 3 x 3.5 mL
  for a dispersion that is 3.5 mL in total.
- What it is now: the foam rule is an expansion ratio *r* = peak / 0.50 mL with the charge bounded by
  *r* x charge <= 3.5 mL, so a peak of about 0.9 mL (*r* = 1.75) sends the tubes to the 1.50 mL fallback,
  and above *r* = 2 the 10 s burst protocol is the only safeguard; one filtration, on Tuesday after
  cooling, into the spare receiver and straight back into the sample's own tube; the filtrate settles
  overnight in that tube and is handed over in it, with no decant and no second filtration; the evening
  card is the run of record and the 10:30-16:00 block is kept as superseded history; the dose is 0.403 +
  0.097 mL at 31.5 % w/w, with the 30 % and 33 % pairs printed beside it.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 2.0` -> 0.423 / 0.403 / 0.384 mL of
  stock at 30 / 31.5 / 33 %, target **3.328 M**; `--charge 1.5` -> 0.317 / 0.302 / 0.288; `--charge 0.5` ->
  0.106 / 0.101 / 0.096.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `built synthesis-day-plan.pdf: 15 pages`; then
  `--check` -> `fresh: pdf 92779 bytes, md 45291 chars, md sha256 3515131d1902eabc stamped in the PDF`, rc 0;
  `pdfinfo` -> `Pages: 15`.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing`
  x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its project`.
- Changed: `experiment-steps.md`; the day plan's header, §3, §4a, §5, §5a, §6, §7, §8, §12 and §13 plus its
  PDF; `route-1-lemon-onion-ammonia.md` §0-2; `experiment-plan.md` § Timeline and the three dated decision
  rows; this file, whose 20:55 entry carried the same water over-count and the same rounded ammonia dose.
- Not fixed here: `AGENTS.md:67` still names a no-ammonia control batch and a 0.22 um filter. The edit was
  refused by the write guard on agent-instruction files, so it needs a human or an approved session; the
  claim `claims/mo-review-fixes.md` names it, so the authorisation exists and the edit does not.
- Not verified: no sample exists and nothing has been measured. 21 / 33 / 45 s were then read as energy lower
  bounds; that reading was withdrawn at 20:45, when they became the planned default for t_dry about 8 s, and
  which charge the tubes take still depends on a trial that has not been run.

## 2026-12-08 20:55 - the vessels are 4 mL tubes, the charge is 2.00 mL, and the run measures nothing

- Commit: the commit that deletes `claims/mo-rescale-4ml.md`.
- Fact 1, the vessel: the reaction vessels are **4 mL polypropylene sample tubes**, not 10 mL, so every charge is **2.00 mL** - 0.05 of the published 20:2:8:10 recipe, **2x headroom**: lemon 1.00 / onion 0.10 / water 0.40 / 30-33 % NH3 stock 0.403 / make-up water 0.097 mL (0.423 + 0.077 at 30 %, 0.384 + 0.116 at 33 %). The fallback, used only if the trial's foam peak reaches about 0.9 mL, is **1.50 mL** (0.0375 of the published charge): 0.75 / 0.075 / 0.30 / 0.302 / 0.073 mL. All three tubes take the same charge, whichever it is, or the series is not comparable.
- Fact 2, no instrument: there is **no cuvette and no UV lamp** available to the student, so the home part makes **no measurement of any kind**. Every sentence that justified the dispersion by a cuvette needing a liquid has been deleted: the dispersion exists so the sample can be settled, filtered and handed over as a liquid, and all UV-Vis and PL numbers come from the TA's session with the TA's cuvette and the TA's instruments. That is what the brief's 7/20 step asks for.
- Fact 3, one vessel: the isolation needs no second container. After the 16 h settle the whole tube is poured through the paper filter, sediment included, and back into the same rinsed tube; the paper retains the settled aggregates. Decanting the top two thirds first is kept as the **alternative** with its cost - one extra receiving container per sample - because it only ever protected the paper from clogging, and at 3.5 mL that risk is negligible. Fallback: a cloudy filtrate means the paper was too coarse, so it settles again in the same tube and the top liquid is handed over. The dispersion is **3.5 mL in the same 4 mL tube**.
- **Superseded 2026-12-08 20:45, arithmetic only:** all from 522 kJ / 40 mL = **13.05 kJ per mL**: 13.05 x 2.00 = **26.1 kJ**; at 800 W that is 33 s, and 64 / 101 / 138 % of it is 16.7 / 26.4 / 36.0 kJ = **21 / 33 / 45 s** (2 x 10 s bursts + 1 s; three + 3 s; four + 5 s). On the 1.50 mL fallback, 19.6 kJ = 25 s, ladder **16 / 25 / 34 s**. The per-millilitre model is withdrawn: see the 20:45 entry. The volumes below stand. Ammonia: 3 x 0.403 + 0.101 (trial) = **1.31 mL** of the 12.5 mL in hand. Water: 3 x (0.40 + 0.097) + 3 x **1.5** + 0.12 = **6.1 mL**, about 8 mL with rinsing - the dispersion is 3.5 mL *total* per tube, so it adds 1.5 mL to a 2.00 mL charge, not 3.5 mL.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 2.0` -> target **3.328 M** in 2.00 mL; matched stock 0.423 / 0.403 / 0.384 mL at 30 / 31.5 / 33 %; 0.271 mL of stock plus 0.229 mL extra water on the literal (v/v) reading, and 2.53 M if the make-up water is left out.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, **13 pages**.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 82987 bytes, md 39068 chars, md sha256 23552b9c13822389 stamped in the PDF`, rc 0.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its project`.
- Changed: `experiment-steps.md` rewritten at 2.00 mL with the 10 s burst pattern, the mug of water, the one-vessel filter and the two statements that nothing is measured at home; day plan sections 1, 3, 4a, 5, 5a, 6, 7, 8, 9, 10, 11, 12, 13 and 14; `route-1-lemon-onion-ammonia.md` steps 1-6, the home-run note and step 11; `experiment-plan.md` five dated rows corrected and two added; `tools/ammonia_match.py` docstring; the PDF rebuilt.
- Not verified: **no sample exists and nothing has been measured**, so 21 / 33 / 45 s are energy lower bounds that the trial has not corrected, and which charge the tubes finally take depends on that trial. No page count for the paper, which is not this document's gate. The foam rule is arithmetic, not a measurement, and it was corrected on 2026-12-08 21:10: the trial's peak divided by its 0.50 mL charge is the expansion ratio, and a charge is safe while that ratio times the charge stays under 3.5 mL.

## 2026-12-08 - the no-ammonia control batch is dropped and the run is rescaled to 4.0 mL tubes

- Superseded on the vessel, the scale and the isolation by the entry above: the tubes are 4 mL with a 2.00 mL charge, the dispersion is 3.5 mL in the same tube, and the run measures nothing at home. Kept as written for the record of what was decided at 19:25.

- Commit: the commit that deletes `claims/mo-drop-c0.md`.
- Decision 1: C0, the no-ammonia control batch, is removed from the route-1 run of 2026-12-08. Three production tubes remain and the quarter-scale trial stays. Recorded in `experiment-plan.md` decisions log; the reason is that the brief asks for a varied synthesis parameter, not a reagent control, and Monte-Filho 2019, the paper the route follows, runs no control (its full text names one only inside a reference title).
- Decision 2: the run is scaled to **4.00 mL in a 10 mL polypropylene tube**, 0.10 of the published 40 mL - 2.00 / 0.20 / 0.80 / 0.81 / 0.19 mL - with the solid dispersed to 10 mL. The tubes are the only vessel and 12.5 mL of the 30-33 % stock is all there is; the day uses 2.63 mL of it, so the ammonia is not the binding constraint. The published ratio and the 3.33 M dose survive, because concentration does not scale.
- Decision 3 (superseded 2026-12-08 20:45 on its dose basis): the ladder is **42 / 66 / 90 s** at 800 W = 64 / 101 / 138 % of the 52.2 kJ a 4.0 mL charge needs, from 522 kJ / 40 mL = 13.05 kJ per mL. Those seconds were read as lower bounds, so the 1.0 mL trial ran first in 20 s steps and its total set the middle rung; the labels carried the measured seconds and were written only after the trial.
- Decision 4: **no 365 nm source was available**, so there is no emission photograph. The handover page carries a white-light photograph and the sentence that no UV photograph was taken, and the emission figure comes from the TA's PL spectrum. `experiment-steps.md` is rewritten at this scale and supersedes PR #141.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 4.0` -> target 3.328 M, matched stock volumes 0.845 / 0.805 / 0.769 mL at 30 / 31.5 / 33 %, and 0.542 mL of stock plus 0.458 mL extra water on the literal (v/v) reading.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 11 pages, 78,113 bytes.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 78113 bytes, md 34273 chars, md sha256 362557427fd57a56 stamped in the PDF`, rc 0.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its project`.
- Changed: day plan sections 1, 3, 4, 4a, 5, 5a, 6, 7, 9, 10, 11, 12, 13 and 14 carry the 4.0 mL charge, the seconds ladder, the 20 s burst pattern, the 10 mL dispersion and the absent UV source; `route-1-lemon-onion-ammonia.md` steps 1-6 and 15 follow; `experiment-plan.md` gains four dated rows; `experiment-steps.md` is rewritten; `tools/ammonia_match.py` takes `--charge`.
- Not verified: **no reagent control**, so the emission cannot be attributed to carbon dots over the molecular fluorophores that dialysis would have removed, and the paper must say so. **No emission photograph**, so the run has no optical evidence of its own and the claim rests entirely on the TA's PL measurement. **No measured on-time yet**: 42 / 66 / 90 s are energy lower bounds and the trial has not been run. No measurement of any kind; no sample exists yet.

## 2026-12-08 - oven read from the label: 800 W output, ladder rescaled by energy

- Commit: the commit that deletes `claims/mo-microwave-power.md`; trigger was the photograph of the oven's rating label (Arcelik MD 820) at 12:22 and the maker's manual for the model family, whose technical data reads *power consumption 230-240 V ~ 50 Hz, 1200 W; output 800 W; operating frequency 2450 MHz*.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 10 pages (was 9), WeasyPrint 70.0, 73,612 bytes.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 73612 bytes, md 28877 chars, md sha256 e86f8c4fc612de35 stamped in the PDF`, rc 0.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), the same baseline as every commit since `043e4d1`.
- Read: page 3 of the rebuilt PDF at 100 % - the 4a table renders with no clipping and no overlap; pages 1, 3-4 re-read after the rebuild.
- Arithmetic (superseded 2026-12-08 20:45; the per-millilitre model is withdrawn in the entry at the top): published dose 1450 W x 6 min = 522 kJ; our output 800 W, so 522 kJ needs 10 min 52 s. The ladder was 4 / 6 / 8 min = 192 / 288 / 384 kJ = 37 / 55 / 74 % of that, i.e. the rung the plan called "the published optimum" was 55 % of the published energy. Rescaled to **7 / 11 / 15 min on-time** = 336 / 528 / 720 kJ = 64 / 101 / 138 %, which is 3.9 / 6.1 / 8.3 min at the paper's 1450 W and 10 / 16 / 22 min of wall clock with the 2-on/1-off pattern.
- Changed: new section 4a carries the label, the manual, the energy table and both caveats; the heating row, the batches row, the ladder bullets, gate 2, the run sheet (`C0` 13:00, `T7` 13:30, `T11` 14:00, `T15` 14:35, disperse 15:10, settle 16:00 unchanged), sections 9, 11, 12 and 13 follow it; `route-1-lemon-onion-ammonia.md` step 4 now states the dose in on-time at 800 W; `experiment-plan.md` gains a deviations row; `docs/instructor-meeting.md:87` keeps the minutes as spoken and gains one dated superseded line. The batch labels moved from T4/T6/T8 to **T7/T11/T15**, recorded in `experiment-plan.md` in the same commit, because the old labels meant minutes and the minutes changed.
- Not verified: that 800 W actually reaches 40 mL. The rating is with a ~1 kg water load (IEC 60705) and a 40 mL load couples far less efficiently, so every figure above is an upper bound; the quarter-scale trial at 12:30 measures where this oven sits. Also not verified is whether the paper's 1450 W is input or output - if input, its output is ~970 W and the matched on-time is ~9 min. No measurement of any kind; no sample exists yet.

## 2026-12-08 - day plan: ammonia basis, procedure of record, batch labels

- Commit: this branch (`mo/day-plan-review-fixes`) at its final commit; triggers were the review of `0b154bf8`, then the review of `14f11616`, both blocking. This entry is the close-out: the claim is released in this same commit.
- Claim: `claims/mo-day-plan-review-fixes.md` named six paths and this branch writes seven - `tools/ammonia_match.py` was added under the same claim, after the reviewer pointed out the omission, and that is recorded here because amending a claim after the fact proves nothing. The claim is deleted by this commit, per `AGENTS.md` "delete the claim in the push that finishes the work".
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py` -> reference 3.328 M on the w/w reading, 2.239 M on the literal (v/v) reading; matched stock volumes 8.46 / 8.05 / 7.69 mL at 30 / 31.5 / 33 %; if the label is by volume, 5.42 mL of the 31.5 % stock **plus 4.58 mL extra water to 40.0 mL** - the make-up water is part of the dose, since 5.42 mL alone leaves 35.4 mL at 2.53 M.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 9 pages, WeasyPrint 70.0.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf <n> bytes, md <n> chars, md sha256 <hash> stamped in the PDF`. The check is content-based: the build stamps the markdown's sha256 into the PDF's Subject metadata, so it cannot pass vacuously on a fresh checkout the way an mtime comparison did.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), identical to the base commit and pre-existing per the 2026-12-02 entry.
- Changed: §5a states the basis it assumes and stops calling 3.33 M published; `route-1-lemon-onion-ammonia.md` carries the 8.1 mL dose and marks steps 7-9 as replaced for the home run; `experiment-plan.md` records the reagent substitution, the home-run deviations, the T4/T6/T8/C0 names and the 4x vessel multiple.
- Not verified: the bottle's own label basis (gate 1 on the day) - if it reads NH3 by volume, the dose is 5.42 mL plus 4.58 mL extra water and the log must say so. No page count from Overleaf, because no TeX here and the day plan is not the paper. No measurement of any kind; no sample exists yet.

## 2026-12-02 - scaffolding only

- Ran: `python3 project-carbon-dots/tools/check_paper.py` on a tree with no `paper/main.tex`.
- Result: every paper check fails, as expected; nothing is started.
- Not verified: anything physical. No synthesis, no sample, no measurement, no paper.

Template for a real entry:

```
## 2026-12-__ - <what changed>
- Commit: <sha>
- Ran: python3 project-carbon-dots/tools/check_paper.py -> all checks passed
- Ran: Overleaf build <url> -> N pages, references N entries
- Read: pages 1-3 of paper/main.pdf at 100 %
- Not verified: <what still waits, and on what>
```
