# Brief intake — Assignment 4 (AFM)

Canvas assignment **3126**, course 741, read through the Canvas API at
**2026-12-07T05:24:15Z**. This file is a record, not an argument: it quotes the graded text, keeps
the fields the API returned, and marks every sentence that is this repository's reading rather than
the brief's words with *(inference)*.

Two sources, in the order they arrived.

1. **In-class whiteboard design assignment**, 2026-12-03. Two photographs,
   `docs/whiteboard_inputs.jpg` and `docs/whiteboard_outputs.jpg`, transcribed into `TASK.md`. It
   defines the interface (three input groups, three outputs) and states no rubric, no deadline and
   no file format.
2. **Canvas item, assignment 3126, "Assignment 4: AFM".** Created 2026-12-06T20:42:38Z, due
   2026-12-09T20:59:00Z, 10 points, `online_upload`.
   <https://canvas.agu.edu.tr/courses/741/assignments/3126>. Read 2026-12-07; the response carries
   no `posted_at` key, so the posting time quoted for it is its `created_at`.

The Canvas item is the graded brief: it carries `points_possible` 10.0 and the two clauses carry
`-(5p)` each. The whiteboard page is where the interface those clauses point at is written down; it
states no grading and no points.

## Canvas brief, verbatim

> In this assignment you are asked to
>
> -(5p) present your AFM simulator - make sure that you include the user interface photos and your code.
>
> -(5p) to discuss the following scenario: The AFM tip gets broken during imaging. Discuss how the image would look like before and after the tip gets broken. Think about how sharpness of the tip changes and comment based on this.

The description is three `<p>` paragraphs and nothing else — no image, no attachment, no link. The
quote above is character-identical to the API string except the two trailing `&nbsp;` entities on
the clause paragraphs, which are dropped here and kept in the raw HTML at the end of this file. The
leading hyphen, the missing space in `-(5p)` and the "to" repeated from the intro line are the
source's typography, quoted as they stand.

## The record

| field | value |
| --- | --- |
| course / assignment | 741 / 3126, "Assignment 4: AFM"; course `NANO-AND MICRO-SCALE SYSTEM DESIGN CAPSULE-S1`, code `EE4005-S1`, term `2026-2027 Fall` |
| URL | <https://canvas.agu.edu.tr/courses/741/assignments/3126> |
| created (`posted_at` absent) | 2026-12-06T20:42:38Z = 2026-12-06 23:42:38 +03, Sunday |
| updated | 2026-12-06T20:42:38Z, identical to `created_at` |
| due (`due_at`) | 2026-12-09T20:59:00Z = **2026-12-09 23:59 +03**, Wednesday |
| lock (`lock_at`) | **2026-12-09T20:59:59Z** = 2026-12-09 23:59:59 +03, 59 s after `due_at` |
| unlock (`unlock_at`) | null |
| points | `points_possible` 10.0, `grading_type` points, as 5 + 5 in the text |
| submission type | `submission_types` `['online_upload']` |
| file type | `allowed_extensions` `['pdf']` |
| attempts | `allowed_attempts` -1 |
| group | `group_category_id` null |
| rubric | no `rubric` key in the response; the only grading in the record is the 10 points split 5 + 5 in the prose |
| visibility | `published` true, `workflow_state` `published`, `visible_to_everyone` true, `locked_for_user` false, `only_visible_to_overrides` false |
| availability | `availability_status` `{status: open, date: 2026-12-09T20:59:59Z}` |
| item-level submission counters | `has_submitted_submissions` false, `graded_submissions_exist` false, `muted` true, `grader_count` 0 |

The two clock values are the brief's own (`due_at`, `lock_at`); the local times beside them are
Europe/Istanbul arithmetic — the course `time_zone` is `Europe/Istanbul`, UTC+03 in December — and
are not printed anywhere in the description.

### Submission state, read 2026-12-07

`GET /courses/741/assignments/3126/submissions/self` at 2026-12-07T05:24:15Z:

| field | value |
| --- | --- |
| submission id | 99978, user 1321 |
| `workflow_state` | **`unsubmitted`** |
| `submitted_at` | null |
| `submission_type` / `attempt` | null / null |
| `score` / `grade` / `entered_score` / `graded_at` | null, null, null, null |
| `late` / `seconds_late` / `missing` | false / 0 / false |
| `cached_due_date` | 2026-12-09T20:59:00Z |

Nothing is uploaded and nothing is graded. `missing: false` is the state while the item is open
(`availability_status` `open`); what the same field shows after the lock is not established by this
read. *(inference)*

## What the Canvas text does not state

Read as the whole description, the brief names no inputs, no outputs, no count of either, no report
length, no section structure, no file name, no figure or table requirement, no rubric beyond the
5 + 5, and no penalty clause. It does not say whether "your code" is a listing, an attached archive,
or a repository link, and it does not repeat the PS1/PS2 constraints that the Assignment 3 intake
recorded from the descriptions of assignments 960 and 1384 (`assignments/03-dls-simulator/docs/brief_intake.md`
§ Constraints carried from the course). Whether those course-wide constraints still bind this
submission is not stated in anything read here. *(inference)*

## Does the repository hold this statement?

No — not before this file.

| check | command, run from the repository root on 2026-12-07 | result |
| --- | --- | --- |
| any file in the working tree | `grep -rIl -F 'tip gets broken' .` (excluding `.venv`, `.git`, `__pycache__`) | no file |
| the clause-1 wording | `grep -rIl -F 'user interface photos' .` | no file |
| the whole history | `git log --all --oneline -S 'tip gets broken'` and `-S 'user interface photos'` | 0 commits each |
| the assignment id | `grep -rIl -F '3126' .` | 10 files: `docs/agents/tracker.md` (the `effort:a4-afm` row), four `uv.lock` files, one scattering-factor JSON and four literature text/XML files — id and hash fragments, no wording of the brief. This file is the eleventh |

What the repository holds instead:

- `assignments/04-afm-simulator/TASK.md` — a transcription of the **whiteboard**, dated 2026-12-03,
  with three input groups and three outputs. It is not the Canvas text and does not claim to be.
- `assignments/04-afm-simulator/docs/whiteboard_inputs.jpg` and `whiteboard_outputs.jpg` — the two
  photographs the transcription was made from.
- Issue #47, the map, whose body quotes both clauses. That is the tracker, not the repository, and a
  reader of a checkout does not see it.
- `assignments/04-afm-simulator/report/` — the 39-page PDF that the two clauses grade. It answers
  the whiteboard, and it does not contain either Canvas sentence.

## Requirement map, restated against the two graded clauses

| # | ask as the graded text words it | artifact in this repository | status on 2026-12-07 |
| --- | --- | --- | --- |
| C1a | "present your AFM simulator … include … your code" | PDF Appendix A, "Complete Runnable afmsim Package & Verification Suite", stated there as all 10 `afmsim/` modules plus `tests/test_afmsim.py`, 11 Python files | text present in the compiled PDF; that a grader accepts a code listing over a repository link is unproven — ticket #55 |
| C1b | "the user interface photos" | PDF Figures 1 and 2, captioned "Authentic live Windows PowerShell capture" and "Authentic live Windows desktop capture"; two rasters of 1478×907 and 1455×660 px sit on PDF page 4, under those captions (`pdfimages -list`) | present as screen captures. The brief says "photos"; whether a screen capture satisfies the word is not stated by the brief *(inference)* — ticket #55 |
| C2 | "The AFM tip gets broken during imaging … how the image would look like before and after … how sharpness of the tip changes" | none | absent. The 39 pages mention tip damage in two places: "gradual tip blunting are omitted from the equilibrium scan model" (§6) and the label `Blunt / worn`, which `sharpness_label` returns for `tip_radius_nm <= 28.0` (Appendix A) and which the sweep table applies at 40 and 50 nm. That is 5 of the 10 marks — issues #50, #51, #52 |

C1a and C1b are one clause worth 5 points; the artifacts that answer it are the appendix and the two
capture figures. C2 is the other 5 points, and no artifact in the repository addresses it: `grep` for
"tip gets broken" and for "broken tip" find nothing, and the only tip-damage text in the 39 pages is
the two mentions above.

## Inference index

Every sentence in this file that is a reading rather than a quote is listed here.

| # | inference | on what it rests | settled by |
| --- | --- | --- | --- |
| 1 | `lock_at` 20:59:59Z is a hard close, so there is no late upload window | `lock_at` sits 59 s after `due_at`; `late_policy_status` is null and no late policy is visible on the item | nothing further read; treat as hard |
| 2 | `group_category_id` null means an individual submission, 10 points per student | null is the assignment's own field; `/courses/741/group_categories` answers 403 for a student | the field |
| 3 | `allowed_extensions ['pdf']` with `online_upload` means exactly one PDF and no second file | one upload slot, one permitted extension | the field |
| 4 | a PowerShell/Tkinter screen capture satisfies the brief's "user interface photos" | the brief's word is "photos"; the report supplies captures | ticket #55 |
| 5 | the three whiteboard outputs are what clause 1 expects to be presented | clause 1 says "your AFM simulator" and names no output | ticket #55 |
| 6 | the PS1/PS2 course constraints still bind this submission | they are recorded on assignments 960 and 1384 and are absent from 3126 | nothing read yet |
| 7 | the deadline that stops the work is 2026-12-09 23:59 +03, not the UTC value | course `time_zone` `Europe/Istanbul`, UTC+03 in December | the conversion |

## How this was read

```text
GET https://canvas.agu.edu.tr/api/v1/courses/741/assignments/3126
GET https://canvas.agu.edu.tr/api/v1/courses/741/assignments/3126/submissions/self
GET https://canvas.agu.edu.tr/api/v1/users/self/profile          # identity: id 1321, Europe/Istanbul
```

The token is on CT 180 on BLACKWALL (`pct exec 180`), read as the `canvas-lms` skill describes. The
identity call is printed first so a wrong transport shows up before any field is trusted.

Raw description, as returned:

```html
<p>In this assignment you are asked to</p>
<p>-(5p) present your AFM simulator - make sure that you include the user interface photos and your code.&nbsp;</p>
<p>-(5p) to discuss the following scenario: The AFM tip gets broken during imaging. Discuss how the image would look like before and after the tip gets broken. Think about how sharpness of the tip changes and comment based on this.&nbsp;</p>
```
