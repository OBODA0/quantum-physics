# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.

## 2026-12-08 - the no-ammonia control batch is dropped before the run

- Commit: the commit that deletes `claims/mo-drop-c0.md`.
- Decision: C0, the no-ammonia control batch, is removed from the route-1 run of 2026-12-08. Three batches remain - **T7, T11, T15** at 7 / 11 / 15 min on-time at 800 W - and the quarter-scale trial stays. Recorded in `experiment-plan.md` decisions log; the reason is that the brief asks for a varied synthesis parameter, not a reagent control, and Monte-Filho 2019, the paper the route follows, runs no control (its full text names one only inside a reference title).
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 10 pages, 73,411 bytes.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 73411 bytes, md 28919 chars, md sha256 5afd823f6b49c4df stamped in the PDF`, rc 0.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), the same baseline as every commit since `043e4d1`.
- Ran: `python3 tools/check_tracker_tags.py` -> `ok 123 issues and 15 pull requests, every one names its project`.
- Changed: day plan sections 3, 5 (gates 3 and 4), 5a, 6, 7, 9, 11, 12, 13 and 14 now carry three batches plus the trial; §7 loses the 13:00 C0 row and keeps every remaining clock; §14 gains the missing-control limit; `route-1-lemon-onion-ammonia.md` loses the control paragraph and the four-run batch plan; `experiment-plan.md` loses the control from the 2026-12-02 deviation list and gains the 2026-12-08 decision row.
- Not verified: **no reagent control**. Nothing in this run separates dot emission from the molecular fluorophores that dialysis would have removed, so the emission cannot be attributed to carbon dots over those by-products, and the paper must say so. The quarter-scale trial still measures the oven, as before. No measurement of any kind; no sample exists yet.

## 2026-12-08 - oven read from the label: 800 W output, ladder rescaled by energy

- Commit: the commit that deletes `claims/mo-microwave-power.md`; trigger was the photograph of the oven's rating label (Arcelik MD 820) at 12:22 and the maker's manual for the model family, whose technical data reads *power consumption 230-240 V ~ 50 Hz, 1200 W; output 800 W; operating frequency 2450 MHz*.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 10 pages (was 9), WeasyPrint 70.0, 73,612 bytes.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 73612 bytes, md 28877 chars, md sha256 e86f8c4fc612de35 stamped in the PDF`, rc 0.
- Ran: `python3 project-carbon-dots/tools/check_paper.py` -> `2 check(s) failed` (`paper/main.tex missing` x2), the same baseline as every commit since `043e4d1`.
- Read: page 3 of the rebuilt PDF at 100 % - the 4a table renders with no clipping and no overlap; pages 1, 3-4 re-read after the rebuild.
- Arithmetic: published dose 1450 W x 6 min = 522 kJ; our output 800 W, so 522 kJ needs 10 min 52 s. The ladder was 4 / 6 / 8 min = 192 / 288 / 384 kJ = 37 / 55 / 74 % of that, i.e. the rung the plan called "the published optimum" was 55 % of the published energy. Rescaled to **7 / 11 / 15 min on-time** = 336 / 528 / 720 kJ = 64 / 101 / 138 %, which is 3.9 / 6.1 / 8.3 min at the paper's 1450 W and 10 / 16 / 22 min of wall clock with the 2-on/1-off pattern.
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
