# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.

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
