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
| Canvas 2845 (Intermediate report) was submitted and is ungraded | `GET /courses/741/assignments/2845/submissions/self?include[]=submission_history` | `workflow_state submitted`, `submitted_at 2026-12-20T20:58:38Z`, `late false`, `attempt 1`, submission id 90357, file `P2.2-report.docx` 569192 B Canvas file id 81452, read back 2026-12-21 +03 via Canvas API, `graded_at null`, `score null`; see `verification/p2-submission.md` |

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

## State on 2026-12-20, oxidation kernel (#172)

| Claim | Command | Result |
|---|---|---|
| The oxidation kernel tests cover the table and Arrhenius rate models, orientation, tau, regime boundaries, multi-step sequences and the CLI | `uv run pytest -q` | `109 passed in 0.24s` |
| The CLI help lists the new rate model and initial oxide options | `uv run python -m fabsim --help` | exit 0; `[--rate-model {table,arrhenius}]` and `[--initial-oxide-nm INITIAL_OXIDE_NM]` in the usage line |
| The dry table worked case matches constants table section 4.1 | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100` | `Time: 2.85 h` (section 4.1 gives 2.8539 h) |
| The wet table worked case matches constants table section 4.2 | `uv run python -m fabsim --ambient wet --temperature-c 1100 --orientation 100 --thickness-nm 500` | `Time: 0.67 h` (section 4.2 gives 0.6714 h) |
| The dry Arrhenius fit reproduces the recorded 3.17 h | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --rate-model arrhenius --thickness-nm 100` | `Time: 3.17 h` with `tau: 0 h` (3.1698 h; adding the tabulated 0.37 h tau gives the 2.80 h of section 4.1) |
| The wet Arrhenius fit reproduces the recorded 0.643 h | `uv run python -m fabsim --ambient wet --temperature-c 1100 --orientation 100 --rate-model arrhenius --thickness-nm 500` | `Time: 0.64 h` with `tau: 0 h` (0.6425 h; section 4.2 gives 0.6426 h) |
| An explicit 20 nm initial oxide sets tau from `(x_i**2 + A x_i)/B` | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --initial-oxide-nm 20 --thickness-nm 100` | `tau: 0.508034 h`, `Time: 2.72 h` (section 4.4 gives tau 0.508 h and 2.7159 h) |
| The D04 s19-s20 wet-dry cycle chains 0.196 um into 0.213 um | `uv run pytest -q tests/test_oxidation.py::test_d04_s19_s20_wet_dry_cycle` | `1 passed in 0.03s` (second leg adds 17 nm; deck quotes 0.196 um and 0.213 um) |
| The linear and parabolic regime boundaries are hit from both sides | `uv run pytest -q tests/test_oxidation.py -k 'regime_for_'` | `6 passed, 92 deselected in 0.03s` |

The #172 kernel extends the single-step minimum from #70. The constants table split is kept as `rate_model="table"` (D04 s13 rows, 2.85 h dry and 0.67 h wet) and `rate_model="arrhenius"` (D04 s16 Table 6.2 fits, 3.17 h dry at tau = 0 and 0.6426 h wet). Dopant diffusion and the thermal-budget sum remain for later tickets.

## Hand-check proof for oxidation closed-form cases (#178)

| Case | Analytic value | Tool value | Difference | Tolerance |
|---|---:|---:|---:|---:|
| 100 nm dry at 1000 C, (100) | 2.85 h | 2.8539 h | 0.0039 h | ±0.005 h |
| 500 nm wet at 1100 C, (100) | 0.67 h | 0.6714 h | 0.0014 h | ±0.005 h |

The analytic values are the hand calculations in constants.md sections 4.1 and 4.2 on `research/p2-constants`, 2.8539 h and 0.6714 h rounded to three and two significant figures. Each tolerance is half the last quoted digit of the rounded value. The difference is the tool value minus the rounded analytic value. Both tests call `oxidize_step` with `rate_model="table"`, which reads the D04 s13 Table 2 dry row and Table 1 wet row for (100). The D04 s16 Arrhenius fit gives 3.17 h dry and 0.643 h wet, both outside the tolerance, so the tolerance respects the D04 s13 table constants and rejects the fit.

| Test | Mutation in a scratch copy | Command | Result |
|---|---|---|---|
| `test_dry_1000c_100nm_on_100_matches_table_hand_check` | `RATE_TABLE` dry 1000 C row, B from 0.0117 to 0.0127 | `uv run pytest -q tests/test_handcheck_oxidation.py` | `1 failed, 1 passed`; dry test failed at the B constant check, wet test passed |
| `test_dry_1000c_100nm_on_100_matches_table_hand_check` | `time_to_thickness_h`, subtract `tau_h` changed to add `tau_h` | `uv run pytest -q tests/test_handcheck_oxidation.py` | `1 failed, 1 passed`; tool returned 3.5939 h against 2.85 ± 0.005 h |
| `test_wet_1100c_500nm_on_100_matches_table_hand_check` | `RATE_TABLE` wet 1100 C row, B from 0.510 to 0.570 | `uv run pytest -q tests/test_handcheck_oxidation.py` | `1 failed, 1 passed`; wet test failed at the B constant check, dry test passed |
| `test_wet_1100c_500nm_on_100_matches_table_hand_check` | `time_to_thickness_h`, result multiplied by 1.05 | `uv run pytest -q tests/test_handcheck_oxidation.py::test_wet_1100c_500nm_on_100_matches_table_hand_check` | `1 failed`; tool returned 0.7049 h against 0.67 ± 0.005 h |

The mutations ran in scratch copies of the worktree under `/home/oboda/.hermes/cache/scratch/w178-mut-*`, and the worktree stayed unmodified. In the worktree, `uv run pytest -q` at the head of the PR runs `163 passed`, and `uv run pytest -q tests/test_handcheck_oxidation.py` runs `2 passed`.

### Not verified for #178

- The two tests call `oxidize_step` directly and not the CLI. They check the two constants.md table hand checks only, not other temperatures, other orientations, the Arrhenius fit as a target or multi-step sequences; `tests/test_oxidation.py` covers those.

## Diffusion drive-in kernel (#175)

| Claim | Command | Result |
|---|---|---|
| The D05 s23-s24 boron example (predep 900 C / 600 s, drive-in 1100 C / 3600 s at C_B = 1e16) gives x_j = 1.078 um and sqrt(Dt) = 227.6 nm against the constants.md section 4.8-4.9 values 1.076 um and 227 nm | `uv run python -c "from fabsim.diffusion import predeposition; from fabsim.drivein import drivein, thermal_budget; p = predeposition(900.0, 600.0, 'B', 1.3e20); r = drivein(1100.0, 3600.0, 'B', p.Q_cm2); b = thermal_budget('B', [(900.0, 600.0), (1100.0, 3600.0)]); xj = r.profile.junction_depth_cm(1e16); print(f'Q={p.Q_cm2:.3e} xj_um={xj*1e4:.3f} sqrtDt_nm={r.diffusion_length_cm*1e7:.1f} budget_nm={b.diffusion_length_cm*1e7:.1f}')"` | `Q=1.096e+14 xj_um=1.078 sqrtDt_nm=227.6 budget_nm=227.8` |
| Gaussian profile, junction branch C_B vs C(0,t), t and x boundaries, and per-step plus multi-step thermal budget tests cover both sides of each boundary, and the full suite stays green | `uv run pytest -q` | `189 passed in 0.59s` |
| The junction check can fail: removing the factor 2 from the Gaussian junction depth makes the deck example and the profile closure check fail, and restoring the factor returns the suite to green | `uv run pytest -q tests/test_drivein.py::test_deck05_boron_drivein_example tests/test_drivein.py::test_gaussian_profile_and_surface_concentration_expressions` | `2 failed in 0.05s` on the mutated copy |

The drive-in commands ran in `project-fabrication-sim/` with `uv` and Python 3.14.9. The deck output matches 1.076 um and 227 nm to within 0.3 %. The constants table uses the rounded D = 1.43e-13 cm^2/s on D05 s23-s24, and the kernel reuses D(T) = 1.439e-13 cm^2/s from `fabsim.diffusion.diffusivity` with no duplicated constant. The mutation row was a deliberate temporary edit to `fabsim/drivein.py`, reverted before the full suite run above.

### Not verified for #175

- The Gaussian branch does not enforce the delta-source validity ratio sqrt(D1*t1) much smaller than sqrt(D2*t2); the caller supplies Q from the predeposition step and must respect the assumption stated in constants.md section 2.2.
- The drive-in kernel has no CLI option, plot, or two-step combined prefactor function yet.
- The thermal-budget sum covers one species at a time; mixed-species sequences are not summed.

## State on 2026-12-20: report build chain

| Claim | Command | Result |
|---|---|---|
| The report build dependencies install from the lock in a clean virtual environment | `uv sync --locked` | `Installed 19 packages in 157ms`, including `python-docx==1.2.0` and `pypdf==7.4.2`, Python 3.14.9 |
| The markdown fixture builds to a two-column IEEE-style DOCX and a PDF | `uv run python report/build.py report/fixtures/fixture.md --out report/fixtures/fixture.docx` | `Wrote DOCX: report/fixtures/fixture.docx`, `Wrote PDF: report/fixtures/fixture.pdf`, `Page count: 1` |
| The DOCX has a full-width title block, a two-column body balanced by a final continuous break, the six IEEE sections in order, citation `[1]`, equation `(1)`, one table, and two references | `uv run python -c "import re; from docx import Document; from docx.oxml.ns import qn; d=Document('report/fixtures/fixture.docx'); cols=[c.get(qn('w:num')) for s in d.sections if (c:=s._sectPr.find(qn('w:cols'))) is not None]; print('sections',len(d.sections),'columns',','.join(cols)); print('headings',' / '.join(p.text.strip() for p in d.paragraphs if re.match(r'^[A-F][.]',p.text.strip()))); text=chr(10).join(p.text for p in d.paragraphs); print('citation [1]','[1]' in text,'citation [2]','[2]' in text,'equation','(1)' in text,'tables',len(d.tables),'table rows',len(d.tables[0].rows)); print('title',d.paragraphs[0].text)"` | `sections 3 columns 1,2,1`; `headings A. Theory / B. Application / C. Model / D. Methods / E. Results / F. References`; `citation [1] True citation [2] True equation True tables 1 table rows 3`; `title Fixture manuscript. Thermal oxidation and two-step diffusion in silicon` |
| The PDF is US Letter and has one page | `pdfinfo report/fixtures/fixture.pdf` | `Pages: 1`, `Page size: 612 x 792 pts (letter)` |
| The page count matches pypdf | `uv run python -c "from pypdf import PdfReader; print('pypdf pages:', len(PdfReader('report/fixtures/fixture.pdf').pages))"` | `pypdf pages: 1` |
| The pinned tool versions | `uv run python -c "from importlib.metadata import version; print('python-docx', version('python-docx'), 'pypdf', version('pypdf'))"` and `soffice --version` | `python-docx 1.2.0 pypdf 7.4.2`; `LibreOffice 26.8.3.1 680(Build:1)` |
| Existing simulator tests still pass with the added report dependencies | `uv run pytest -q` | `189 passed in 0.57s` |

The fixture output paths are `project-fabrication-sim/report/fixtures/fixture.docx` and
`project-fabrication-sim/report/fixtures/fixture.pdf`. A longer scratch manuscript built through
the same chain gave `Page count: 4` and balanced its last page into two columns; the fixture itself
is one page. `report/manuscript.md` was not created or modified by this ticket.
