# Verification — Project II

What was run, what it proves, what it does not. One row per claim that matters, with the command
and its output. This file is written by the ticket that runs the check, not from memory.

## State on 2026-12-07

| Claim | Command | Result |
|---|---|---|
| The three graded parts, their weights and their deadlines | Canvas API `/courses/741/assignments`, assignments 2844, 2845, 2846 | 2844 due `2026-12-13T20:59:59Z` = 13 Dec 23:59 +03, 2 pts; 2845 due `2026-12-20T20:59:59Z`, 8 pts, page limit 10, AI >30 % costs 50 %; 2846, 10 pts, 15 min, week of 4 Jan |
| The team is two members | Canvas discussion 4760, entry dated 2026-11-29 | "Mohamed Oboda Mert Solmaz" |
| The fabrication reference book resolves | `curl -o /dev/null -w '%{http_code}' -L https://plummergriffinbook.stanford.edu/previous_book` | `200` |

## Not verified

- No simulation exists, so no model, no constant and no result in this project is verified yet.
- The AI-detection score cannot be checked until report prose exists.
- The page count is only true from a compiled and downloaded PDF, and only once the report is written.
