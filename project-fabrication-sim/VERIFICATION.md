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

## State on 2026-12-20

| Claim | Command | Result |
|---|---|---|
| `fabsim` runs from a clean clone and prints its CLI help | `uv run python -m fabsim --help` | `usage: fabsim [-h] --ambient {dry,wet} --temperature-c TEMPERATURE_C` (exit 0); clean clone of `work/p2-skeleton` at `bc1875f`, `uv` installed 15 packages with Python 3.14.9 |
| The dry worked case matches constants table section 4.1 for 100 nm at 1000 C on (100) | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100` | `Time: 2.85 h` (section 4.1 gives 2.8539 h) |
| The wet worked case matches constants table section 4.2 for 500 nm at 1100 C on (100) | `uv run python -m fabsim --ambient wet --temperature-c 1100 --orientation 100 --thickness-nm 500` | `Time: 0.67 h` (section 4.2 gives 0.6714 h) |
| The time input returns the matching oxide thickness | `uv run python -m fabsim --ambient wet --temperature-c 1100 --orientation 100 --time-h 0.6714` | `Thickness: 500.0 nm` |
| Tests cover the thin and thick regimes, degenerate parameters, table gaps and the CLI | `uv run pytest -q` | `48 passed in 0.15s` |
| Every tabulated constant row names its D04 s13 table | `uv run pytest -q tests/test_oxidation.py::test_every_table_row_names_its_source` | `1 passed in 0.01s` |

The clean clone was `git clone --depth 1 --branch work/p2-skeleton https://github.com/OBODA0/quantum-physics.git`. The commands ran in `project-fabrication-sim/` with no existing `.venv`.

## Not verified

- The two worked cases use the D04 s13 table values. The D04 s16 Arrhenius rate fits, multi-step oxidation, dopant diffusion and the thermal-budget sum are not in this package yet; ticket #93 builds the rest of the kernel.
- D04 s13 prints no A or B for the 700 C dry row, so the lookup raises an error for that row and does not extrapolate. The wet table stops at 920 C.
- The Tkinter GUI and the NumPy/Matplotlib exports do not exist yet.
- The AI-detection score cannot be checked until report prose exists.
- The page count is only true from a compiled and downloaded PDF, and only once the report is written.
