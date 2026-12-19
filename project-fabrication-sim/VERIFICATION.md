# Verification — Project II

What was run, what it proves, what it does not. One row per claim that matters, with the command
and its output. This file is written by the ticket that runs the check, not from memory.

## State on 2026-12-07

| Claim | Command | Result |
|---|---|---|
| The three graded parts, their weights and their deadlines | Canvas API `/courses/741/assignments`, assignments 2844, 2845, 2846 | 2844 due `2026-12-13T20:59:59Z` = 13 Dec 23:59 +03, 2 pts; 2845 due `2026-12-20T20:59:59Z`, 8 pts, page limit 10, AI >30 % costs 50 %; 2846, 10 pts, 15 min, week of 4 Jan |
| The team is two members | Canvas discussion 4760, entry dated 2026-11-29 | "Mohamed Oboda Mert Solmaz" |
| The fabrication reference book resolves | `curl -o /dev/null -w '%{http_code}' -L https://plummergriffinbook.stanford.edu/previous_book` | `200` |

## State on 2026-12-19

| Claim | Command | Result |
|---|---|---|
| Canvas 2844 (Topic) was submitted and graded | `/courses/741/assignments/2844/submissions/self` | `workflow_state graded`, `score 2.0`, `graded_at 2026-12-14T09:36:40Z`, `late false`; `body null` (text entry not exposed, so the plan is kept as `topic-plan.docx`) |
| The report is due 2026-12-20 23:59 +03 and is **.docx only** | `.../assignments/2845` | `due_at 2026-12-20T20:59:59Z`, `points_possible 8.0`, `submission_types ['online_upload']`, `allowed_extensions ['docx']`, `group_category_id 150`; submission state `unsubmitted` |
| The presentation is due 2027-01-05 23:59 +03 and accepts pdf or pptx | `.../assignments/2846` | `due_at 2027-01-05T20:59:59Z`, `points_possible 10.0`, `allowed_extensions ['pdf','pptx']`; submission state `unsubmitted` |

## Not verified

- No simulation exists, so no model, no constant and no result in this project is verified yet.
- The AI-detection score cannot be checked until report prose exists.
- The page count is only true from a compiled and downloaded PDF, and only once the report is written.
