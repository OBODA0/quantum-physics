# Verification: Canvas 2845 submission readback (#98)

State on 2026-12-21, 00:12 +03. The owner uploaded the intermediate report to Canvas on 2026-12-20 at 20:58:38Z. The Canvas API readback ran at 2026-12-21 00:12 +03, which is 2026-12-20T21:12Z, on host 10.0.0.2 in container 180 using the token at `/home/oboda/.secrets/canvas_token`. Worktree `/home/oboda/.hermes/cache/scratch/w98`, branch `work/p2-submission-readback`.

## Canvas readback

Request: `GET https://canvas.agu.edu.tr/api/v1/courses/741/assignments/2845/submissions/self?include[]=submission_history`

Course 741, EE4005-S1 / NANO- AND MICRO-SCALE SYSTEM DESIGN CAPSULE-S1. Assignment 2845, Intermediate report, 8.0 points, due 2026-12-20T20:59:59Z.

| Field | Value |
|---|---|
| Submission id | 90357 |
| State | `submitted` |
| submitted_at | 2026-12-20T20:58:38Z |
| Attempt | 1 |
| Late | false |
| graded_at | null |
| score | null |
| Submission type | `online_upload` |
| Attachment filename | `1797800317_905__P2.2-report.docx` |
| Attachment size | 569192 bytes |
| Canvas file id | 81452 |
| submission_history length | 1, same attachment in the single attempt |

## Submitted file

The owner's humanised file is `/home/oboda/Desktop/P2.2-report.docx`, 569192 bytes, sha256 `a4c17fa96754ccb8ca305509dce62551e883a34a557db46fa8fb832ae712dcf6`.

The repo copy is `project-fabrication-sim/report/report-submitted.docx`, 569192 bytes, sha256 `a4c17fa96754ccb8ca305509dce62551e883a34a557db46fa8fb832ae712dcf6`. `cmp` reported no difference, so the copy matches the source byte for byte.

## Difference from the gate record

Issue #98 acceptance calls for the single `report/report.docx` that passed gate #77 as the uploaded file. The uploaded file is the owner's `P2.2-report.docx`, not the repo `report/report.docx`. The repo `report/report.docx` has sha256 `a428931ad972b9c9426b82085072cfc592c9c2ab43c4bff9ce2a169f034012e3`.

Gate #77 in draft PR #208 measured ZeroGPT 45.9% on the repo build and did not pass. The owner submitted `P2.2-report.docx` at 2026-12-20T20:58:38Z anyway. This record reruns no gate and rebuilds nothing. The submission is ungraded as of the readback.

## Tests

`uv run pytest -q` in `project-fabrication-sim`:

```text
220 passed in 1.03s
```
