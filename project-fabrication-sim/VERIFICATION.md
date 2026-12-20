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

## Diffusion predeposition kernel (#174)

| Claim | Command | Result |
|---|---|---|
| The D05 s23-s24 boron example gives D(900 C), Q and x_j at C_B = 1e16 | `uv run python -c "from fabsim.diffusion import predeposition; r = predeposition(900.0, 600.0, 'B', 1.3e20); print(f'D={r.D_cm2_per_s:.3e} Q={r.Q_cm2:.3e} xj_nm={r.profile.junction_depth_cm(1e16)*1e7:.1f} regime={r.regime}')"` | `D=9.308e-16 Q=1.096e+14 xj_nm=41.8 regime=constant-source (unlimited source, surface held at C_s)` |
| Diffusivity, erfc profile, dose and junction tests cover the 600-1200 C range, x >= 0, t = 0 and C_B < C_s boundaries from both sides, and the full suite stays green | `uv run pytest -q` | `100 passed in 0.18s` |
| The D0 table check can fail: setting the B row to 1.1 makes the deck example and constant check fail, then restoring 1.0 returns the suite to green | `uv run pytest -q tests/test_diffusion.py::test_predeposition_deck05_boron_example tests/test_diffusion.py::test_sourceless_constant_values_match_table` | `2 failed in 0.05s` on the mutated copy |

The diffusion commands ran in `project-fabrication-sim/` with `uv` and Python 3.14.9. The mutation row was a deliberate temporary edit to the B `D0` value, reverted before the full suite run above.

### Not verified for #174

- The intrinsic diffusivity fit is enforced only inside the sourced 600-1200 C range; below or above that range the code raises and no extrinsic or high-concentration diffusion is implemented (D05 s26-s28).
- The constant-source erfc branch assumes a semi-infinite wafer, constant intrinsic D, surface held at C_s and no dopant loss. The limited-source Gaussian drive-in, the two-step profile, the solid-solubility lookup and the thermal-budget sum are separate tickets.
- The package `__init__.py`, CLI, README and `oxidation.py` were not changed, so the CLI has no diffusion option yet.
