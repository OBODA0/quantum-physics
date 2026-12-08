# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.

## 2026-12-08 - the no-ammonia control batch is dropped and the run is rescaled to 4.0 mL tubes

- Commit: the commit that deletes `claims/mo-drop-c0.md`.
- Decision 1: C0, the no-ammonia control batch, is removed from the route-1 run of 2026-12-08. Three production tubes remain and the quarter-scale trial stays. Recorded in `experiment-plan.md` decisions log; the reason is that the brief asks for a varied synthesis parameter, not a reagent control, and Monte-Filho 2019, the paper the route follows, runs no control (its full text names one only inside a reference title).
- Decision 2: the run is scaled to **4.00 mL in a 10 mL polypropylene tube**, 0.10 of the published 40 mL - 2.00 / 0.20 / 0.80 / 0.81 / 0.19 mL - with the solid dispersed to 10 mL. The tubes are the only vessel and 12.5 mL of the 30-33 % stock is all there is; the day uses 2.63 mL of it, so the ammonia is not the binding constraint. The published ratio and the 3.33 M dose survive, because concentration does not scale.
- Decision 3: the ladder is **42 / 66 / 90 s** at 800 W = 64 / 101 / 138 % of the 52.2 kJ a 4.0 mL charge needs, from 522 kJ / 40 mL = 13.05 kJ per mL. Those seconds are lower bounds, so the 1.0 mL trial runs first in 20 s steps and its total sets the middle rung; the labels carry the measured seconds and are written only after the trial.
- Decision 4: **no 365 nm source was available**, so there is no emission photograph. The handover page carries a white-light photograph and the sentence that no UV photograph was taken, and the emission figure comes from the TA's PL spectrum. `experiment-steps.md` is rewritten at this scale and supersedes PR #141.
- Ran: `python3 project-carbon-dots/tools/ammonia_match.py --charge 4.0` -> target 3.328 M, matched stock volumes 0.845 / 0.805 / 0.769 mL at 30 / 31.5 / 33 %, and 0.542 mL of stock plus 0.458 mL extra water on the literal (v/v) reading.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py` -> `synthesis-day-plan.pdf`, 11 pages, 78,138 bytes.
- Ran: `python3 project-carbon-dots/tools/build_day_plan.py --check` -> `fresh: pdf 78138 bytes, md 34303 chars, md sha256 4e4a4c331146af58 stamped in the PDF`, rc 0.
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
