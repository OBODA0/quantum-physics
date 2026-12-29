# Verification: one-page interview defence sheet (#210)

Checked on 2026-12-21 in the worktree `/home/oboda/.hermes/cache/scratch/w210`, branch
`work/p2-defence-sheet`, based on `main` at `292edae`. The deliverable is
`project-fabrication-sim/presentation/defence-sheet.md`; this file is its evidence.

Updated 2026-12-29 in #245: the sheet marks (110) as tabulated background not implemented, and quotes the report's 1.8 % instead of 1.7 %. The two affected rows below were updated; the four fixes and checks are in `verification/p2-truth-fixes.md`.

Sources read, with the commit each was taken from:

- `project-fabrication-sim/report/manuscript.md`, `VERIFICATION.md`, `report/tables/table_handcheck.md`, `report/tables/table_parameters.md`, `figures/oxidation_results.md`, `figures/diffusion_results.md` and `figures/sensitivity_results.md`: worktree at `292edae`.
- `project-fabrication-sim/constants.md`: `origin/research/p2-constants` at `2de7091`.
- `project-fabrication-sim/references.md`: `origin/research/p2-references` at `4f2b1a8`.
- `project-fabrication-sim/verification/p2-report-audit.md`: `origin/work/report-audit` at `f4abed1`, the head of closed PR #207. Findings F1 to F7 were read from that branch.
- CLI help from `uv run python -m fabsim --help` in the worktree.

## Claims and sources

Line numbers below are from the files read on 2026-12-21.

| Sheet value or claim | Source file, line or row | What was checked |
|:---|:---|:---|
| Oxidation x₀²/B + x₀/(B/A) = t + τ; τ = (xᵢ² + A xᵢ)/B | `report/manuscript.md` L11, L13, L31; `constants.md` L141-151, L165-168; `references.md` row DG65 L8 | Equation and initial-oxide form match the report and constants table. |
| (B/A)₁₁₁ = 1.68 (B/A)₁₀₀; (B/A)₁₁₀ = 1.45 (B/A)₁₀₀; B and τ unchanged | `report/manuscript.md` L13, L31; `constants.md` L54-55, L161-163; `references.md` row DECK04 L9 | Factors, slides s16 to s17 and unchanged B and τ checked. The tool implements (100) and (111) only; (110) is tabulated background. |
| Multi-leg recipes chain each leg's thickness into the next | `report/manuscript.md` L13, L35; `constants.md` L165-168 | Equivalent-time chaining matches §a and §c. |
| Predeposition C(x,t) = C_s erfc[x/(2√(Dt))], Q = 2C_s√(Dt/π), C_B/C_s = erfc[x_j/(2√(Dt))] | `report/manuscript.md` L15, L39; `constants.md` L181-192 | Forms match §a, §c and constants table. |
| Drive-in C(x,t) = Q/√(πDt) exp[-(x/(2√(Dt)))²] | `report/manuscript.md` L15, L41; `constants.md` L194-208 | Gaussian form matches §a, §c and constants table. |
| Junction depth against C_B from 1e14 to 1e17 cm⁻³ for B, P and As | `report/manuscript.md` L69, L93; `report/tables/table_parameters.md` row L13; `figures/diffusion_results.md` L42-44 | Ten log-spaced values and three species checked. |
| (Dt)_eff = Σ D_i t_i and √((Dt)_eff) | `report/manuscript.md` L17, L41; `constants.md` L216-221 | Sum and effective length checked. |
| Shipped six-parameter CLI and flags | `report/manuscript.md` L27, L45; CLI help; `README.md` L60-91 | `--ambient`, `--temperature-c`, `--orientation`, `--rate-model`, `--initial-oxide-nm`, `--thickness-nm` or `--time-h`, `--step`, dopant flags and `--budget-step` are in the help. |
| `--step AMBIENT:TEMP_C:TIME_H`, `--budget-step TEMP_C:TIME_S`, `--gui` Tkinter window | `report/manuscript.md` L27, L45; CLI help; `README.md` L73-91 | Flag names and GUI description match the CLI help and README. |
| Sweep and sensitivity scripts, CSV data and figures ship | `report/manuscript.md` L45; `figures/oxidation_results.md` L3-4; `figures/diffusion_results.md` L3-4; `figures/sensitivity_results.md` L3-4 | Driver scripts, CSV files and PNG/PDF outputs exist in `project-fabrication-sim/figures/`. |
| Closed forms only; no PDE solver, mesh or moving boundary | `report/manuscript.md` L45, L49; `constants.md` L181-208 | §d states the closed-form choice and the absent numerical process simulator. |
| Intrinsic diffusion only; no concentration-dependent D, field-enhanced or grain-boundary diffusion | `report/manuscript.md` L15, L49; `constants.md` L91-92, L124-125; `figures/sensitivity_results.md` L100 | §a, §c, constants table and sensitivity limits checked. |
| Oxidation and diffusion independent, no coupling | `report/manuscript.md` L27, L41, L45; `constants.md` L2-7, L181-221 | The kernels and CLI treat the two branches separately. |
| Semi-infinite wafer, constant D and temperature per step, no surface loss or segregation | `report/manuscript.md` L15, L41, L49, L128; `constants.md` L191-192, L206-208 | Assumptions match §a, §c, §f and constants table. |
| One-dimensional planar; no wafer maps, 2-D effects or LOCOS bird's beak | `report/manuscript.md` L49 | §d states one dimension and planar scope and names LOCOS bird's beak and trench corners as out of scope. |
| No calibration against measured wafers; validation uses hand checks, deck examples and cross-checks | `report/manuscript.md` L51, L101-118; `figures/sensitivity_results.md` L101 | Report validation is hand checks and cross-checks; sensitivity note says no measured data. |
| C_s lookup, two-step combined prefactor and fabsim.plots planned, not built | `report/manuscript.md` L27, L45 | §c and §d list the three items as planned, not built. |
| k = 8.62e-5 eV/K; T₀ = 273.15 K | `constants.md` L30-31; `report/manuscript.md` L31, L37; `references.md` rows DECK05 L10 and ICW4 L11 | Values and sources [4], [5] checked. |
| Dry O₂ C₁/E₁ = 7.72e2/1.23; C₂/E₂ = 6.23e6/2.0 | `constants.md` L42-45; `report/manuscript.md` L31; `references.md` rows PLUMMER L7 and DECK04 L9 | Values, units and [2], [3] checked. |
| Wet H₂O C₁/E₁ = 3.86e2/0.78; C₂/E₂ = 1.63e8/2.05 | `constants.md` L46-49; `report/manuscript.md` L31; `references.md` rows PLUMMER L7 and DECK04 L9 | Values, units and [2], [3] checked. |
| τ = 0.37 h dry at 1000 °C | `constants.md` L70, L259; `report/manuscript.md` L33, L51; `references.md` row DECK04 L9 | Row and slide s13 checked. The 1100 °C dry τ discrepancy 0.067 vs 0.076 h is recorded in `references.md` L9, L19. |
| D₀/E_A: B 1.0/3.5; P 4.70/3.68; As 9.17/3.99 cm²/s, eV | `constants.md` L81-86; `report/manuscript.md` L37; `references.md` rows PLUMMER L7, DECK05 L10, FAIR81 L12 | Values match Plummer Table 7.3 and D05 s20; [6] is provenance only. |
| C_s(B, 900 °C) 1.3e20 deck and 1.20e20 Fig. 7.4; C_s(P, 900 °C) 7.00e20; C_s(As, 1100 °C) 2.00e21 | `constants.md` L116-120, L477-482; `report/manuscript.md` L25, L39; `references.md` rows PLUMMER L7 and DECK05 L10 | Values, temperatures and source split checked. |
| Deal-Grove master equation source [1] | `references.md` row DG65 L8; `report/manuscript.md` L11, L132; `constants.md` L141-143 | DOI, title and Eq. (12) match. |
| Oxidation hand inputs B = 0.0117 μm²/h, A₁₀₀ = 0.2772 μm, τ = 0.37 h | `constants.md` L280-289; `VERIFICATION.md` L80-83; `report/tables/table_handcheck.md` row L5; `report/manuscript.md` L51 | Inputs, 1.68 factor and τ checked. |
| x₀²/B = 0.8547 h, x₀/(B/A)₁₀₀ = 2.3692 h, t = 2.8539 h | `constants.md` L285-289; `report/manuscript.md` L51, L107; `figures/oxidation_results.md` row L37 | Recomputed with Python: 0.85470 + 2.36923 − 0.37 = 2.85393 h. |
| Oxidation analytic 2.85 h, tool 2.854 h, difference +0.0039 h, tolerance ±0.005 h | `report/tables/table_handcheck.md` row L5; `report/manuscript.md` L107, L116; `VERIFICATION.md` L80 | Row, difference and tolerance checked. |
| Predep inputs 900 °C, 600 s, C_s = 1.3e20 cm⁻³, C_B = 1e16 cm⁻³, D = 9.3e-16 cm²/s | `constants.md` L369-371, L104; `report/manuscript.md` L25, L91; `figures/diffusion_results.md` row L14, note L28 | Deck 05 inputs and rounded D checked. |
| √(Dt) = 7.47e-7 cm; 2√(Dt) = 14.94 nm | `constants.md` L375-377 | Hand value checked; kernel exact values are 7.46994e-7 cm and 14.9399 nm. |
| C_B/C_s = 7.692e-5; u = erfc⁻¹ = 2.796 | `constants.md` L379-386; `constants.md` §5 item 5 L490-492 | Ratio and inverse checked; deck uses rounded 2.8, exact inverse 2.796. |
| Predep x_j analytic 41.8 nm, tool 41.79 nm, difference −0.013 nm, tolerance ±0.05 nm | `report/tables/table_handcheck.md` row L7; `report/manuscript.md` L109, L116; `constants.md` L386; `figures/diffusion_results.md` L21 | Value, rounding and tolerance checked. |
| Q = 2C_s√(Dt/π) = 1.096e14 cm⁻²; analytic 1.1e14; difference −3.7e11; tolerance ±5e12 cm⁻² | `constants.md` L388-391; `report/tables/table_handcheck.md` row L8; `report/manuscript.md` L110, L116; `figures/diffusion_results.md` L20 | Recomputed Q = 1.09576e14 cm⁻²; row and tolerance checked. |
| Drive-in 1100 °C, 3600 s, D₂ = 1.43e-13 cm²/s; D₂t₂ = 5.148e-10 cm²; 2√(D₂t₂) = 453.8 nm | `constants.md` L393-400 | Inputs and arithmetic checked. |
| C(0,t₂) = 2.74e18 cm⁻³; ln(274) = 5.613; √5.613 = 2.369 | `constants.md` L402-413 | Recomputed with rounded inputs; matches constants table. |
| Drive-in x_j 1.075 μm by arithmetic, deck 1.076 μm, tool 1.078 μm, difference +0.0018 μm, tolerance ±0.005 μm | `constants.md` L413-414; `report/tables/table_handcheck.md` row L9; `report/manuscript.md` L111, L116; `figures/diffusion_results.md` L23 | Arithmetic, deck rounding, tool value, difference and tolerance checked. |
| Budget sum 5.154e-10 cm²; √((Dt)_eff) = 227 nm; tool 227.8 nm; difference +0.75 nm; tolerance ±1 nm | `constants.md` L426-434; `report/tables/table_handcheck.md` row L10; `report/manuscript.md` L112, L116; `figures/diffusion_results.md` L24; `VERIFICATION.md` L102 | Recomputed 5.15358e-10 cm² and 227.015 nm; row and tolerance checked. |
| 1100 °C leg carries 99.9 % of the budget | `constants.md` L436-437; `figures/diffusion_results.md` L25 | Share checked as 0.99892. |
| D04 s13 table vs s16 Arrhenius fits: inferred 5 to 15 % spread | `report/manuscript.md` L33, L47, L85, L128; `constants.md` §5 item 3 L483-487; `verification/p2-report-audit.md` F2 L103-113 | Text matches; the audit marks the range as inferred because no script computes it. |
| At 1000 °C dry: 2.8539 h table, 2.80 h fit | `report/manuscript.md` L85; `figures/oxidation_results.md` rows L37, L39; `constants.md` L295-297 | Both values checked in results table. |
| Sheet and report state 1.8 %; exact 1.75 % rounds to 1.8 %, audit F1 | `report/manuscript.md` L85; `constants.md` L296; `verification/p2-report-audit.md` F1 L89-101 | Recomputed (2.85 − 2.80)/2.85 = 1.754 %; F1 proposed 1.8 %, applied in #245. |
| C_s(B, 900 °C) 1.3e20 Deck 05 vs 1.20e20 Fig. 7.4; with 1.20e20 x_j = 41.6 nm and Q = 1.01e14 cm⁻² | `constants.md` L477-482; `report/manuscript.md` L25, L39; `figures/diffusion_results.md` L32, L36 | Split and alternative outputs checked; constants §5 item 2 gives 41.6 nm and 1.01e14 cm⁻². |
| ICW #4 design is one admissible solution, not a key; no script produces its values | `report/manuscript.md` L23; `constants.md` L439-469; `references.md` row ICW4 L11 and note L18; `verification/p2-report-audit.md` F7 L171-178 | Report wording, missing key and audit F7 checked. |
| As predeposition at 1100 °C; no lower As C_s on Fig. 7.4; delta-source ratios 0.130, 0.03283 B, 0.02884 P | `report/manuscript.md` L39, L128; `constants.md` L120, L493-495; `figures/diffusion_results.md` L32, L38, L40; `report/tables/table_parameters.md` row L14 | Values and reason checked. |
| Drive-in C(0,t) largest cross-check offset 0.84 % on 2.74e18 cm⁻³ against 2.717e18 cm⁻³; all 13 within 1 % | `report/manuscript.md` L5, L118, L126; `figures/diffusion_results.md` L22, rows L14-26 | Row 9 value and all 13 relative differences checked against the 1 % tolerance. |
| Reference [6] not read to its abstract; [2] read through chapter slides and front matter, not book pages | `verification/p2-report-audit.md` F4 L130-143 and F5 L145-157; `references.md` rows PLUMMER L7 and FAIR81 L12 | Read-depth caveats checked. |

## Checks run

- All arithmetic in the sheet was recomputed with `uv run python` in the project environment, including the oxidation time, predeposition dose and junction, drive-in junction and thermal budget. Results match the values in Table II.
- `uv run pytest -q` in `project-fabrication-sim/` on the worktree: `220 passed in 1.05s`.
- Word count: `wc -w project-fabrication-sim/presentation/defence-sheet.md` gave `798`.
- Report build outputs were not touched. `git diff --name-only main` on the finished branch lists only the claim deletion, `project-fabrication-sim/presentation/defence-sheet.md` and `project-fabrication-sim/verification/p2-defence-sheet.md`.
- No PDF was created or changed.

## Not verified

- The sheet does not quote measured wafer data; no such data exists in the project.
- The 5 to 15 % spread remains inferred per audit F2. The sheet labels it inferred.
- The source files `constants.md` and `references.md` live on separate research branches, not on `main`. Every value cited from them was read at the branch commit named above.
