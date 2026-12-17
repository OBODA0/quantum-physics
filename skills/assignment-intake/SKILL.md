---
name: assignment-intake
description: Start a new assignment: read the brief, scaffold the folder, open the map and claim.
---

# Starting a new assignment

When a new assignment is announced (or a whiteboard/class note lands), do these before solving
anything. Assignment work is graded work: it lands through a branch and a PR, never straight to
`main`.

## 1. Find the brief of record

- Canvas course 741, **assignments tab**: the assignment record and its description note. The note
  is the instructor's debrief and what grades the work; announcements override logistics.
  API endpoints are in the `canvas-lms` skill and used through the CT 180 token as documented there.
- If the Canvas item is **not posted yet**: the whiteboard photograph or class note is the working
  requirement statement. Record that the Canvas item was absent and the date (recorded 2026-12-17,
  Assignment 6), and keep checking.
- Course files (`/courses/741/files`) and the relevant lecture deck for the topic; read the deck's
  argument, not just its formulas.
- If the sheet is a `.docx`, extract its equations (Word OMML): text extractors drop them silently.

## 2. Record the brief before solving

Write `assignments/<NN>-<slug>/docs/brief_intake.md` in the shape of Assignment 3/4 intakes: quote
the Canvas description verbatim, then a record table (`created_at`, `due_at`, `lock_at`,
`points_possible`, `submission_types`, `allowed_extensions`, `group_category_id`, submission state),
UTC values with Europe/Istanbul local times, and an inference index for anything that is a reading
rather than the brief's words. Keep the raw HTML at the end for a description-only brief.

## 3. Scaffold and track in the same pass

- Folder: `assignments/<NN>-<slug>/` with `README.md`, `TASK.md` (whiteboard/task spec, transcribed),
  `docs/` (whiteboard photo or sheet source), `pyproject.toml`. One script computes the report later;
  see the assignment's own gate (`pytest`, `report/check_pdf.py` or `tools/check_all.py`).
- Tracker: create `effort:<slug>` label (`gh label create effort:<slug> --description "<effort>"`)
  and the wayfinder map titled `Map: Assignment <NN> <topic>, route to a submitted PDF`, labelled
  `wayfinder:map` + `effort:<slug>`, with child tickets under it. See `docs/agents/tracker.md` and
  `skills/wayfinder/SKILL.md`.
- Claim the brief-intake/files with a `claims/<initials>-<slug>.md` commit pushed straight to
  `main` (the lock); delete the claim in the commit that finishes the work.
- If a teammate already scaffolded the folder, do not duplicate it: read what is there, update the
  map/claim, and add only what is missing.

## 4. Before merge and delivery

- Review: an independent reviewer posts `REVIEW: pass|block <sha>` at the head sha (`@gitreviewer` is
  the usual reviewer); the author merges only after a pass at that sha.
- Submission is one PDF through Canvas (check `submission_types` and `allowed_extensions`); record
  the readback: submission id, `workflow_state`, `submitted_at`, `attempt`, `score`, URL.
- Record what was and was not verified in `VERIFICATION.md` (root gate: `skills/verify/SKILL.md`).

## Pitfalls

- Canvas item absent is not permission to skip the map/label; it is only a missing brief.
- A whiteboard photo is not the graded brief; quote it, mark it as the working statement, and
  reconcile when Canvas posts.
- Do not push assignment work (code, report, scaffolding) directly to `main`; only claims go direct.
