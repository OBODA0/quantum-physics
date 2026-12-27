# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.


## 2026-12-27 (follow-up) - post-audit polish after the first rebuild

Found while re-reading the rebuilt PDFs against the audits:
- Fig. S3 was 3 stacked panels at \textwidth = taller than the A4 text block: LaTeX logged
  "Float too large for page by 105.68 pt" and the caption fell off (no "Figure S3" text in
  si.pdf at ae6c83d). Constrained the graphic with height=0.84\textheight, keepaspectratio; the
  caption is back and the float warning is gone.
- Table S2 and S3 overflowed the right margin (overfull hbox 62.8 pt and 30.3 pt; words up to
  x = 589 pt on a 595 pt page with a 533 pt text edge). Set \tabcolsep 2.2 pt / 3 pt; no overfull
  boxes remain in si.pdf.
- SI CIE line overflowed (36.98 pt) -> math range rewritten; \emergencystretch 1.5em added; two
  long \texttt dataless paths in S1 allowbreaks so the overfull hbox there is gone.
- "vial(s)" -> "tube(s)" for the 4 mL polypropylene containers in si.tex (5 places) and
  main.tex:217 ("label or tube exchange"), keeping "glass vessel" for the preliminary 12 mL
  runs, which were soda-lime glass.
- main.tex: overfull 7.21 pt at line 129 unchanged (template furniture); 17 Type 1 + 1 CID
  TrueType + 2 CID Type 0C, 0 Type 3; si.pdf all Type 1.
- Gate: all checks passed. pdfinfo: main 3 pp (letter), si 6 pp (A4).
- sha256: main.pdf ce38d703461af716171f66ff00232fc40a70bfd37a6ae9c529a7e05101d94010 (1611342 B);
  si.pdf fd49dbe1a9d53f9704d033fe03a74a44b8f3644918671b18790baf433a70f07b (3117691 B).

## 2026-12-27 - audit fixes (#234-#241) applied, figures/tables regenerated, main/si rebuilt

Applied the findings of the eight audit comments (#234-#241) on branch `ms/p1-carbon-dots-report`
(head base f5268e4) in one commit on a worktree:
- Text/citation fixes in `paper/main.tex`: hyperref `hidelinks`; intro rewritten so every citation
  supports its sentence (cui2021carbon, he2018lemon, montefilho2019lemon, gurel2026fluorophores,
  ren2020citric, ding2020surface); 3.33 M NH3 stated as a w/w target inferred from the 25 % v/v
  reference ammonia (which reports no molarity) and per-tube volumes marked as not recorded;
  boiling-test sentence no longer cites Monte-Filho; preliminary runs say second power unrecorded;
  tubes (not glass vials) named correctly; C0 5.0 mL flagged as exceeding the 4 mL tube; PL scan
  rate 600 nm/min added; DLS cell positions and single-record (n = 1) caveats added; DLS record
  pairs (645/646, 647/648, 649/650) disclosed; C=N removed from the n->pi* assignment;
  "confirming" -> "consistent with"; ren2020citric no longer cited for the over-carbonization or
  quantum-confinement claims; 93 s maximum margin over 56 s stated as 0.65 %; "cannot isolate" ->
  "does not isolate"; CIE range fixed to <= 0.007, lambda_em spread to 6.1 nm, shift to 3.0 nm;
  Urbach range split (doped 607-852 meV, R^2 0.9963-0.9996; C0 564 meV, R^2 0.978) with the
  aggregate-scattering caveat; "true linewidths" -> "apparent linewidths (uncorrected detector
  response)"; Fig. 2 caption SD definition fixed; conclusions add 0.22 um filtration.
- `paper/si.tex`: Fig. S1(f) caption (two visible labels), C0 103 nm (was 104), section no longer
  says "Complete" DLS report, DLS record-pair note, Table S2 caption (records 645/648/650, St Dev
  clarification, B Peak 2 num/vol values), Urbach split in text + Fig. S4 caption, Jacobian shift
  39-74 meV, "apparent linewidths", approximate CIE standard observer wording, Table S1 column
  widths and "4 mL sample tubes".
- `figures/make_all_figures.py`: "A*" -> "A" everywhere, Fig. 2a C0 lambda_em legend key added,
  C0 annotation removed, legend "± peak-width St Dev", Fig. 1b x range to 700 nm, Fig. S3 relaid
  as three stacked full-width panels (report text now readable at print size), docstring corrected
  (DLS numbers are transcribed literals in DLS_DATA, not parsed from the PDFs), output list complete.
- Copied the corrected records from `main`: `literature/notes.md`, `literature/AUDIT.md`,
  `data/2026-12-08-synthesis/log.md` (A-D run of record) and `experiment-steps.md`.
- Regenerated all figures/tables with `/usr/bin/python3 figures/make_all_figures.py` (rc 0);
  regenerated tables match `computed_metrics.json`; spot checks against table values unchanged.
- Compiled with full TeX Live 2026: main.pdf **3 pages** (612 x 792 pt; `pdflatex` x2 + `bibtex
  main` + `pdflatex` x2), si.pdf **6 pages** (A4, `pdflatex` x2; grew from 4 because Fig. S3 is now
  three stacked panels). Fonts: main 17 Type 1 + 1 CID TrueType (ArialMT) + 2 CID Type 0C
  (MyriadPro header art), 0 Type 3; si all Type 1.
- Gate: `python3 project-carbon-dots/tools/check_paper.py` -> all checks passed (abstract 47 words,
  11 cited keys resolve, 11 bib entries with audit rows, 5 sections, tables name existing sources).
- sha256: `main.pdf` `24350fa0bf1456bbaad41e1ad39fcd0ca8531bfeddbd3304667e7ae74475176a` (1611341 B);
  `si.pdf` `a847f22ebf85529d86dc49fa36d21dfd3d9ee4061b08d5b6084217d93942f5a8` (3117681 B).
- Not verified: full visual read of every page after rebuild; the DLS record-selection rationale
  (records 645/648/650 only) is not documented anywhere beyond the exported parameter tables.

## 2026-12-26 22:55 - main.pdf and si.pdf rebuilt on full TeX Live (Type 1 fonts)

- Rebuilt `project-carbon-dots/paper/main.tex` (`pdflatex` x2, `bibtex main`, `pdflatex` x2) and
  `si.tex` (`pdflatex` x2) on the full TeX Live 2026 (Arch) install instead of TinyTeX.
  Reason: the TinyTeX build had fallen back to **Type 3 bitmap fonts** for the sans face
  (`droidsans`: title, author line, abstract, all section headings), which render soft when zoomed
  and lose the `ff`/`fi`/`fl` ligatures in the text layer (pdftotext returned "Eect", "eciency",
  "ltration"). On full TeX Live the same package loads its Type 1 SFSS fonts.
- Checked: `pdffonts main.pdf` -> 17 Type 1 (SFSS1440, SFSS1000, SFSS0900, SFSS1200, SFSS0800,
  CharterBT, NimbusRomNo9L, SFTT0800/SFTT0900, CM) plus 1 CID TrueType (ArialMT) and 2 CID Type 0C
  (MyriadPro, from the header art), no Type 3; `pdffonts si.pdf` -> all Type 1 CM. `pdftotext main.pdf`
  now returns "Effect of microwave", "efficiency", "filtration" intact. `pdfinfo`: main **3 pages**
  (612 x 792 pt), si **4 pages** (A4).
- Gate: `python3 project-carbon-dots/tools/check_paper.py` -> all 6 checks passed (0 open
  placeholders, abstract 47 words, 11/11 citations, 11/11 bib entries, 5/4 sections, tables name
  existing sources).
- sha256 at this build: `main.pdf` `b7cc70e71e4a82fea5a3e207a773a17bddb07fb69bc1bd318b9721ffefd14061` (1608623 B);
  `si.pdf` `e1647b24c50b84163b81dc180d008221cb30198e96632ceb3607215534500d17` (2884756 B).
  (Both were superseded by the f5268e4 rebuild, which committed main.pdf a5bc59e0... 1608846 B and
  si.pdf 2884695 B without a VERIFICATION entry; superseded again by the 2026-12-27 entry below.)
- Page 1 rendered and inspected after rebuild: header/logo/title/abstract/columns unchanged and
  sharp.
- Not verified: visual read of pages 2-3 and of si.pdf after this rebuild (only page 1 checked).
## 2026-12-26 - raw data ingested, figures/tables generated, RSC paper and SI drafted

- Added raw instrument exports under `project-carbon-dots/data/`:
  - `2026-12-10-uvvis/` (5 GENESYS 10S UV-Vis CSVs + `log.md`)
  - `2026-12-10-pl/` (Cary Eclipse `mert.csv`, `mert.FBSW` + `log.md`)
  - `2026-12-12-dls/` (9 Malvern Zetasizer PDFs for B75, C93, D122 + `log.md`)
  - `2026-12-08-synthesis/photos/` (7 key synthesis workflow photographs)
- Ran: `python project-carbon-dots/figures/make_all_figures.py` -> generated `fig1_uvvis_pl.png`,
  `fig2_trends_dls.png`, `figS1_synthesis_photos.png`, `figS2_normalized_pl.png`,
  `figS3_dls_reports.png`, `computed_metrics.json`, `paper/tables/optical_dls_summary.tex`, and
  `paper/tables/dls_full_table.tex`. Visually inspected `fig1_uvvis_pl.png`, `fig2_trends_dls.png`,
  `figS1_synthesis_photos.png`, and `figS3_dls_reports.png` at 300 dpi (fixed minor legend overlap
  on Fig. 2a and top crop on Fig. S1f).
- Wrote `project-carbon-dots/paper/main.tex` (RSC two-column template, <= 50-word abstract, 11/11
  audited references cited) and `project-carbon-dots/paper/si.tex` (Supporting Information).
- Ran: `python project-carbon-dots/tools/check_paper.py` -> all 6 checks passed (0 open
  placeholders, abstract 47 words, 11/11 citations resolve, 11/11 bib entries audited, 5/4
  required sections + references, all generated tables name existing sources).
- Compiled `paper/main.tex` and `paper/si.tex` locally with TinyTeX (TeX Live 2026, `pdflatex` +
  `bibtex`, official RSC Journals template with `head_foot/*.pdf` assets):
  - `paper/main.pdf`: **3 pages** (`1–3`), 11/11 RSC references with Crossref-verified article
    numbers; visually inspected pages 1–3 (Table 1 footnote centered, all figures crisp, balanced
    columns, zero overflow).
  - `paper/si.pdf`: **4 pages**, all 4 SI figures and 3 SI tables compiled cleanly.
- Not verified: whether vials A and B were swapped prior to UV-Vis/PL measurement (reported
  transparently under raw exported labels in both main article and SI Section S4).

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
