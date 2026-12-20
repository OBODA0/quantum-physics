# Verification: reference and number audit of the report (#96)

Checked on 2026-12-20 against the post-#76 humanised tree at `215f8fb` (the head of
#76 PR #206; #76 was still OPEN when this audit finished, so `origin/main` was
`4edd7c5`). This branch is stacked on that tree; merge #76 first. All commands ran
in a scratch worktree of that commit (`/home/oboda/.hermes/cache/scratch/w96`,
branch `work/report-audit`), never in the shared clone. This audit changes no
report text, table, number, figure or caption and does not edit `VERIFICATION.md`.

The build-tree inventory required by #96 is
`project-fabrication-sim/report/number_audit.md`: one table with every number in
the manuscript, its unit, where it appears, its producer, its kind and its audit
status.

## References

Every reference in `report/manuscript.md` resolves. Services and date for each
resolution: Crossref REST API (`api.crossref.org/works/<DOI>`), DOI handle
resolution (`https://doi.org/<DOI>`), publisher/author URL (`curl -L`), and local
vault files (`stat`, `pdfinfo`, `pdftotext`), all queried on **2026-12-20**.

| Ref | Reference (as printed) | Resolved via (service, 2026-12-20) | Resolution result | Metadata check | Read depth | Where it does the work |
|---|---|---|---|---|---|---|
| [1] | Deal and Grove, J. Appl. Phys. 36(12):3770-3778, 1965, doi 10.1063/1.1713945 | Crossref REST API (HTTP 200) + DOI handle (HTTP 302 -> `pubs.aip.org/jap/article/36/12/3770/164806/General-Relationship-for-the-Thermal-Oxidation-of`); full PDF at `lithoguru.com/scientist/CHE323/Deal_Grove_Model_JApplPhys_36_3770.pdf` (HTTP 200, 639035 B) | Resolved to publisher and full text | Crossref title "General Relationship for the Thermal Oxidation of Silicon", authors Deal and Grove, journal, vol. 36, no. 12, pp. 3770-3778, 1965-12-01, AIP Publishing: all match [1] | Full 9-page PDF read; Table II and p. 3773 values checked (`references.md` [1]) | First citation in §a (L11), the Deal-Grove relation; also §a limits/annotations, §b worked example and §c tau discrepancy - the source supplies each value it is cited for |
| [2] | Plummer, Deal and Griffin, *Silicon VLSI Technology*, Prentice Hall, 2000 | Publisher/author URL `https://plummergriffinbook.stanford.edu/previous_book` (HTTP 200) | Resolved to book landing page; no DOI printed or found | Book title, authors, year and city match [2]; official chapter slide sets Ch. 6 (20 slides) and Ch. 7 (29 slides) checked (`references.md` [2]) | **Not read to the book page:** the PDF download form is reCAPTCHA-gated. Front matter/TOC and publisher chapter slides were read; Table 6.2, Table 7.3 and Fig. 7.4 come from those slides and the Tuttle handout (`constants.md` §1.3, §5.7). See Findings F5 | §a models and limits, §c parameter table provenance, §e wording - values are attributed to the book where they come from its tables |
| [3] | Hah, "4. Oxidation", EE4005 deck 04, 28 slides, AGU, 2026 | Local vault file `.../EE4005 .../Fab/Notes/2026 EE4005 04 Oxidation.pdf`; no DOI or URL exists for course material (cited by name: Deck 04) | File exists, 996668 B; `pdfinfo` 14 pages = 28 slides | Title, author, course, term, deck 04, 28 slides, 2026 match; instructor name from `references.md` (deck title page is anonymous) | Full deck read (`references.md` [3]); s9, s11-s18 checked by `pdftotext` on 2026-12-20, including s13 tables, s15 labels, s16 Table 6.2 and factors | §a Arrhenius/orientation factors and silicon consumption, §c constants provenance and discrepancies, §d/§e sweep model and Table I rows - each cited value is on the named slide |
| [4] | Hah, "5. Dopant introduction", EE4005 deck 05, 64 slides, AGU, 2026 | Local vault file `.../Fab/Notes/2026 EE4005 05 Dopant Introduction.pdf`; no DOI or URL exists (cited by name: Deck 05) | File exists, 2080365 B; `pdfinfo` 32 pages = 64 slides | Title, author, course, term, deck 05, 64 slides, 2026 match | Full deck read (`references.md` [4]); s6, s20, s23-s24 checked by `pdftotext` on 2026-12-20 for the D0/EA table and boron worked example | §a Gaussian/drive-in equations, §b/§c D0/EA values and worked example, §d/§e diffusion sweep - cited values sit on the named slides |
| [5] | EE4005, "In-class work #4: predeposition and drive-in design", issued Nov. 30, 2026 | Local vault file `.../Fab/ICW/ICW4.docx`; no DOI or URL exists (cited by name: ICW #4) | File exists, 22086 B, dated 2026-11-30 | Brief problem values C_B = 2e14 cm^-3, Q = 1e15 cm^-2, Tmax = 1175 C and target xj = 2000 nm confirmed; no answer key (`references.md` [5], `constants.md` §4.10) | Full brief read (`references.md` [5]) | §b problem statement (cites [5] for brief values); §d root-finding reference; it does not contain the derived design values - see Findings F3 |
| [6] | Fair, "Concentration Profiles of Diffused Dopants in Silicon", in *Impurity Doping Processes in Silicon*, North-Holland, 1981, pp. 315-442, doi 10.1016/B978-0-444-86095-8.50012-4 | Crossref REST API (HTTP 200) + DOI handle (HTTP 200 -> `linkinghub.elsevier.com/retrieve/pii/B9780444860958500124`); OpenAlex W33139186 and Semantic Scholar metadata agree | Resolved to publisher metadata; paywalled page (ScienceDirect HTTP 403); no abstract in Crossref (`null`), OpenAlex or Semantic Scholar (`abstract: null`, publisher elided) | Crossref title, author FAIR, container *Impurity Doping Processes in Silicon*, pp. 315-442, 1981, Elsevier: all match [6] | **Not read to the abstract:** no accessible abstract text was found; see Findings F4 | §c provenance only (Plummer attributes D0/EA to Fair) - citation sits at the attribution, but read-depth criterion is not met |

Citation order check: the first body appearances in the post-#76 manuscript are
[1], [2], [3] on L11, [4] on L15, [5] on L23 and [6] on L37, i.e. first-appearance
order is exactly [1, 2, 3, 4, 5, 6]. There is no out-of-order first citation and
the reference list order matches. The deck references [3] (Deck 04), [4] (Deck 05)
and [5] (In-class work #4 / ICW #4) are cited by name, not by DOI or URL; no DOI
or URL exists for them, so each is resolved by its local vault file and slide
number, as the task's deck-reference note requires.

## Numbers

Inventory: `report/number_audit.md` lists **265 audited rows** covering
**857 numeric token occurrences** extracted from the whole post-#76 manuscript
(front matter, abstract, §a-§f prose, inline tables, captions, table notes and
reference entries). Coverage check: every extracted occurrence was assigned to a
row (`0 unclassified`), and the tokenizer counts were cross-checked
against the manuscript text. A value appearing in two roles (for example, a sweep
input and a literature value, or a closed-form check and a model output) has
separate rows with separate producers and statuses.

Kinds: model output (produced by a script in this repo), input constant (set by
a script or the sweep recipe), literature constant (from a cited source),
derived (shown hand calculation, difference, tolerance, closed-form check or
formula coefficient), inferred (an estimate not directly read or computed), and
locator (slide, table, figure, section, ticket, citation, DOI, page, year or
identifier token, not a measured quantity).

Summary of the table: 265 rows, 857 occurrences, zero unassigned. Every row is
`ok` except **12 rows** carrying findings:
- one numerical mismatch: `1.7 %` for `(2.85 - 2.80)/2.85 = 1.75... %` (F1);
- eight rows for the §b ICW #4 design values `7.38e-16`, `2172`, `36.2`, `91.9`,
  `1150`, `4.41e-13`, `1979`, `33.0` whose inline cited source is [5] only (F3);
- three inferred-value rows: `5` and `15` in the "5 to 15 %" range (4 and 3
  occurrences across §c/§d/§e/§f) and `15 nm` (the x_i inversion, §c), none
  labelled inferred (F2).

## Checks

All commands run in `/home/oboda/.hermes/cache/scratch/w96/project-fabrication-sim`
on the post-#76 commit, Python from the project `uv` environment.

- `uv run python report/build.py report/manuscript.md --out report/report.docx`
  -> `Page count: 8` (in 6-10). The rebuild rewrites tracked `report.docx`/`report.pdf`
  (LibreOffice metadata bytes differ); the worktree's generated files were restored
  afterwards so the audit commit touches no report artefact.
- `uv run python report/build.py report/fixtures/fixture.md --out report/fixtures/fixture.docx`
  -> `Page count: 1`.
- `uv run pytest -q` -> `220 passed in 0.81s`.
- Scratch-copy regeneration: `uv run python report/figures/make_report_figures.py`
  and `uv run python report/tables/make_report_tables.py` wrote the same
  `fig_*.png`, `fig_*.pdf`, `captions.md`, `table_parameters.md` and
  `table_handcheck.md` byte-for-byte (`sha256sum` before/after identical:
  `DETERMINISTIC`). No diff in the generated outputs.
- Reference resolution rows above were fetched fresh on 2026-12-20; the JSON
  capture is kept outside the repo at
  `~/.hermes/cache/scratch/audit96/ref_resolution_2026-12-20.json`.

## Findings

**F1 - numerical mismatch (rounding), `1.7 %` in §e.**
Exact quote: "With the tabulated τ = 0.37 h the fit returns 2.80 h to 100 nm,
which is 1.7 % less than the 2.85 h hand value from the same table row
(project-fabrication-sim/constants.md §4.1, branch research/p2-constants)."
Producer: `figures/oxidation_sweep.csv` row 1000 C dry (100) `time_to_target_h`
2.85393 (`oxidation_results.md` Table 2) and the Arrhenius fit 2.79975 h
(`3.16975 - 0.37`). The difference is `(2.85 - 2.80)/2.85 = 1.754 %`, or
`(2.85393 - 2.79975)/2.85393 = 1.896 %` using the unrounded values; neither is
1.7 % (both are 1.8 % to two significant figures, or 1.9 % for the unrounded
fit).
Proposed correction: write `1.8 %` (using the rounded 2.80 h and 2.85 h hand
values) and regenerate the table note; do not silently renumber. The value also
appears in `constants.md` §4.1 as 1.7 %, but the report is the graded artifact.

**F2 - inferred values not written as inferred, `5 to 15 %` and `x_i ≈ 15 nm`.**
Exact quotes: "There is approximately a 5 to 15% difference between the two
sources at several temperatures." (§c L33); the same range is restated at §d
L47, §e L85 ("5-15 %") and §f L128 ("5 to 15 %"); "the tabulated τ = 0.37 h
corresponds to x_i ≈ 15 nm [3]" (§c L35). Neither the 5-15 % spread nor the 15 nm inversion is computed by a
script or read from a table; they are estimates (`constants.md` §5.3 states
"approx. 5-15 %", and the 15 nm is an inversion of tau = 0.37 h using the model).
The words "approximately/about/range" acknowledge uncertainty but do not label
the value as inferred. Proposed correction: write "an inferred 5 to 15 % spread"
and "an inferred x_i ≈ 15 nm" (or compute both with an explicit script and table
row). Do not present them as directly sourced quantities.

**F3 - §b ICW #4 design values carry an incomplete producer citation.**
Exact quote: "One admissible design from the sourced constants uses a 900 °C
predeposition with C_s(P, 900 °C) = 7.00 × 10²⁰ cm⁻³ and DP(900 °C) =
7.38 × 10⁻¹⁶ cm²/s, which gives t = 2172 s or 36.2 min and a predeposition
junction x_j,pre = 91.9 nm. A 1150 °C drive-in with DP(1150 °C) =
4.41 × 10⁻¹³ cm²/s takes t₂ = 1979 s or 33.0 min and reaches 2000 nm by
construction [5]." Reference [5] (ICW4 brief) contains only the problem inputs,
not these derived values; no script in the repo computes them. Their only
producer is the hand calculation in `constants.md` §4.10 (branch
`research/p2-constants`), using `D0(P)=4.70 cm^2/s`, `E_A(P)=3.68 eV` and the
[5] inputs (`C_B=2e14 cm^-3`, `Q=1e15 cm^-2`, `Tmax=1175 C`, target 2000 nm). Proposed correction: name `constants.md` §4.10 (and its branch) or
add the design calculation to a script and cite the script row in this sentence;
do not let "[5]" look like the producer of derived numbers. (A script or
constants-row citation also satisfies "every number names its producer".)

**F4 - reference [6] not read to the abstract.**
Exact reference quote: "[6] R. B. Fair, "Concentration Profiles of Diffused
Dopants in Silicon," in *Impurity Doping Processes in Silicon*, F. F. Y. Wang,
Ed. Amsterdam, The Netherlands: North-Holland, 1981, pp. 315-442, doi:
10.1016/B978-0-444-86095-8.50012-4." The DOI resolves by Crossref (title,
author, pages, year, publisher match) but no abstract is available: Crossref
`abstract: null`; OpenAlex records no abstract; Semantic Scholar `abstract:
null` (publisher elided); ScienceDirect HTTP 403; the Elsevier linkinghub URL
returns only a refresh page. The manuscript itself notes the chapter "wasn't
read to the table" but does not disclose that the abstract was also not read.
Proposed correction: obtain the chapter abstract via the library/Elsevier and
read at least to it, or drop [6] from the reference list and cite [2]/[4] for
the attribution until the read-depth requirement is met. Do not claim [6] was
read to the abstract on current evidence.

**F5 - reference [2] not read to the book page (read depth caveat).**
Exact reference quote: "[2] J. D. Plummer, M. D. Deal, and P. B. Griffin,
*Silicon VLSI Technology: Fundamentals, Practice and Modeling*. Upper Saddle
River, NJ: Prentice Hall, 2000." The book URL resolves (HTTP 200) and metadata
matches, but the PDF form is reCAPTCHA-gated; only the front matter/TOC and
publisher chapter slides (Ch. 6 and Ch. 7) were read, not the book pages.
`references.md` records "NOT read to book page". Several report values (Table
6.2, Table 7.3, Fig. 7.4) are cited to [1]-[4] in the manuscript and come from
the slides/Tuttle handout (`constants.md` §1.3, §5.7), not the printed page.
Proposed correction: download the book PDF through the form (or library copy)
and verify pp. 340/349/351 and Table 7.3/Fig. 7.4 directly, then record the
page-level read; otherwise keep the limitation explicit in the reference audit.
No metadata is wrong; this is a read-depth finding under the #96 acceptance rule.

**F6 - Table I note misattributes the table-model rows to the Arrhenius sweep.**
Exact quote (§e Table I note, post-#76): "The Arrhenius sweep uses the D04 s13
table rows at 920, 1000, 1100, 1200 °C." In fact the Arrhenius sweep uses the
D04 s16 Arrhenius fits (as the caption and §e say: "The sweep lines use the D04
s16 Arrhenius fits with the (100) factor"), while the D04 s13 table rows at
920, 1000, 1100, 1200 °C are the separate table-model rows/open markers. The
producer is `report/tables/make_report_tables.py` (table note text), so the
number columns are correct but the provenance sentence is wrong. Proposed
correction: "The table-model rows use the D04 s13 table rows at 920, 1000,
1100, 1200 °C; the Arrhenius sweep uses the D04 s16 Table 6.2 fits." Regenerate
`table_parameters.md` and the report after editing the script.

**F7 - none of the derived ICW #4 design values has a script producer in this
repo.** This is the machine-checkable form of F3: `rg '2172|91\.9|1979|4\.41'
project-fabrication-sim --glob '*.py'` returns no producer for these values
(only `tests/test_handcheck_diffusion.py:57` has unrelated `2.796`/`14.94 nm`).
`constants.md` §4.10 is a constants-table row (hand calculation), so the
acceptance rule can be met by naming it explicitly; a script would make the
downstream sweep reproducible. Recorded as a finding rather than inventing a
producer. (No report edit was made in this audit.)

## Not verified

- Reference [6]'s abstract text: inaccessible; see F4. This is the one
  acceptance criterion not met by evidence.
- Reference [2]'s printed book pages: paywall/reCAPTCHA; see F5. The front
  matter, official chapter slides and web metadata were verified.
- The humanised `.docx` (`report-humanized-1.docx`) was not re-tokenised in this
  audit; the audit is against the post-#76 `report/manuscript.md` source that
  builds the report. The owner's #76 comment reports preserved digit/citation
  multisets and 8 pages; the build check here reproduces page count 8 from the
  post-#76 source.
- No detector run was made here (#67/#76 own that); no presentation claims were
  audited (#98/#77 own the Canvas upload).
