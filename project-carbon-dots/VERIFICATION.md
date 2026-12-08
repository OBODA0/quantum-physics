# Verification

What was run, what it proves, what is not verified. One entry per close-out, newest first.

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
