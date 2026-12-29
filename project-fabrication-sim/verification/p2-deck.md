# Verification: presentation deck (#212)

Date: 2026-12-21. Branch: `work/p2-deck`. Claim: `claims/mo-deck.md`.

Updated 2026-12-29 in #245: slide 3 scopes the (110) factor as background, slide 6 carries the GUI dopant-panel caveat, and the 5 to 15 % table-vs-fit spread is labelled inferred wherever the deck states it. Rebuild counts and checks are in `verification/p2-truth-fixes.md`.

## What was built

- `project-fabrication-sim/presentation/build_deck.py` builds `project-fabrication-sim/presentation/deck.pptx` from the report PNGs, the study CSVs and `report/tables/table_handcheck.md`. The script does not regenerate any figure.
- `deck.pptx` has 13 slides at 13.333 x 7.5 in, which is 16:9.
- `timing-and-handover.md` holds the per-slide times, the 3:00 buffer row and the scripted handover sentence.
- Every slide has speaker notes. Each note opens with the speaker and that slide's time, for example `Speaker 1, 0:20.` or `Speaker 2, 1:35.`.

## Commands and output

- Build: `uv run python presentation/build_deck.py` wrote `presentation/deck.pptx` with 13 slides.
- Tests: `uv run pytest -q` gave `220 passed in 0.80s`.
- python-pptx version: `1.0.2`, from `uv run python -c "import pptx; print(pptx.__version__)"`.
- Zip determinism: the zip bytes are not deterministic across builds separated in time. Two builds four seconds apart had different sha256 values, `7046ed451d1f65754bdfa84d6f40c5b60b10381176d75fff4b9018d3e40fcd99` and `ad4b72d2f48222d0a784a6e93dcd76166c0ce014a26ea49f1a1261d9e5005690`, because the 94 zip entries carry the build clock time. The extracted contents of the two builds are identical by `diff -rq`. Checked instead: 13 slides, 13 notes XML parts, 3 media PNGs, identical slide text and notes, and parsed speaker-note times summing to 720 s.

## Slide count and sources

| # | Slide | Figure | Text and number sources |
|:---:|:---|:---|:---|
| 1 | Title | none | `report/manuscript.md` front matter lines 1-4: title, authors, affiliation. |
| 2 | Aim and fabsim | none | `report/manuscript.md` abstract line 5 and sections a, b, e. `900 to 1200 °C`, `dry O2` and `wet H2O`, `(100)` and `(111)`, `1e14 to 1e17 cm^-3` from `report/tables/table_parameters.md`; `38.7 nm` and `389.5 nm` from `figures/oxidation_sweep.csv` rows `temperature_c=1000`, `orientation=100`, `rate_model=arrhenius`, `ambient=dry/wet`, column `thickness_after_1h_nm`. Six hand checks from `report/tables/table_handcheck.md`. |
| 3 | Theory: Deal-Grove oxidation | none | `report/manuscript.md` section a lines 11-13 and section c line 31. Equations from the same lines; `1.68`, `1.45` and `k = 8.62e-5 eV/K` from those lines. Slide text states (110) is theory only and the tool implements (100) and (111). |
| 4 | Theory: two-step dopant diffusion | none | `report/manuscript.md` section a lines 15-17 and section c lines 37-41. D0 and EA pairs from section c line 37, citing Plummer Table 7.3 and deck 05 slide 20. |
| 5 | Set A: five parameters | none | `report/tables/table_parameters.md` rows for temperature sweep, ambient, orientation, species and background C_B; #78 resolution on the five parameters. |
| 6 | Methods: CLI and GUI | none | `report/manuscript.md` section d lines 45-51 for the three kernels, six parameter groups, flags, `--step`, `--budget-step`, `--gui` and `Time: 2.85 h`. Caveat line on the GUI dopant panel from `report/manuscript.md` section b line 27, `README.md` lines 90-92 and `verification/p2-gui.md` lines 15-19: fixed C_s erfc predeposition, not two-step Gaussian drive-in. `220 tests` from `uv run pytest -q` on this branch. CLI syntax checked by running the commands in this branch. |
| 7 | Oxidation results | `report/figures/fig_oxidation.png` | `report/manuscript.md` Fig. 1 caption line 87 and section e lines 83-85. `389.5`, `38.7` from `figures/oxidation_sweep.csv` row T=1000, ambient wet/dry, orientation 100, rate_model arrhenius, column `thickness_after_1h_nm`; `868.1`, `178.8` from T=1200 rows; `54.4`, `450.5` from T=1000, orientation 111 rows. `1.68` from section a line 13 and section c line 31. Hand check `2.85 h`, `2.854 h`, `+0.0039 h`, `±0.005 h` from `report/tables/table_handcheck.md` row `Oxidation: 100 nm dry at 1000 °C, (100)`. `inferred 5 to 15 %` from section c line 33. `τ = 0` from the Fig. 1 caption. |
| 8 | Thermal budget | none | `report/tables/table_handcheck.md` row `Diffusion: Thermal budget ...`: `227 nm`, `227.8 nm`, `+0.75 nm`, `±1 nm`. `99.9 %` from `figures/diffusion_results.md` Table 1 row `Drive-in step share of (Dt)_eff (Deck 05)`, expected `0.999`. Recipe and C_B from `report/tables/table_parameters.md` and Fig. 2 caption. Equation from `report/manuscript.md` section a line 17. |
| 9 | Two-step profiles | `report/figures/fig_diffusion_profiles.png` | `report/manuscript.md` Fig. 2 caption line 95 and section e lines 91-93. `9.30836e-16 cm^2/s`, `1.09625e14 cm^-2`, `2.71708e18 cm^-3`, `1.078 µm` from `figures/diffusion_sweep.csv` row `case=deck05_handcheck` columns `predep_D_cm2_per_s`, `predep_Q_cm2`, `drivein_C0_cm3`, `drivein_xj_um`. `41.79 nm` from the same row `predep_xj_nm = 41.7869`; the raw value and `1.07781 µm` match `figures/diffusion_results.md` Table 1 rows `Predeposition x_j` and `Drive-in x_j`. Sweep temperatures, times and C_s from `report/tables/table_parameters.md` and `diffusion_results.md` Table 2. Doses `1.01193e14`, `5.25532e14`, `8.01492e15 cm^-2` from `figures/diffusion_sweep.csv` sweep rows. Validity ratios from `figures/diffusion_results.md` Table 2 column `sqrt(D1 t1)/sqrt(D2 t2)`. As C_s coverage from `report/manuscript.md` section c line 39 and section e line 93. |
| 10 | Junction depth against C_B | `report/figures/fig_diffusion_junction.png` | `report/manuscript.md` Fig. 3 caption line 97 and section e line 93. `1.45`, `0.817`, `2.07`, `1.487`, `1.58259`, `1.01680`, `273.798`, `203.698` from `figures/diffusion_sweep.csv` rows `case=sweep` at C_B `1e+14` and `1e+17`, columns `drivein_xj_um` and `predep_xj_nm`, matching `report/manuscript.md` Table 3 values. `10 log-spaced` C_B values from `table_parameters.md`. Deck 05 star values `41.79 nm`, `1.078 µm` from row `deck05_handcheck`; sweep B values `41.584 nm`, `1.07008 µm` from row `case=sweep`, species B, C_B `1e+16`; C_s `1.3e20` and `1.20e20` from `table_parameters.md` and section e line 93. |
| 11 | Hand-check: Deck 05 boron arithmetic | none | Table and footnotes from `report/tables/table_handcheck.md` rows `Predep x_j`, `Predep Q`, `Drive-in x_j` and `Thermal budget`: all analytic, tool, offset and tolerance values copied verbatim. Formulas from `report/manuscript.md` section a lines 15 and 17. D1 and D2 `9.3e-16`, `1.43e-13 cm^2/s` from section e line 118 and `figures/diffusion_results.md` Table 1 note. Recipe values from `report/tables/table_parameters.md` and Fig. 2 caption. `0.84 %` and `2.74e18` against `2.71708e18 cm^-3` from `figures/diffusion_results.md` Table 1 row `Drive-in C(0,t) (Deck 05)`. `13 rows` within 1 % from section e line 118. |
| 12 | Conclusion | none | `report/manuscript.md` section f lines 122-128 for every sentence and number. `389.5`, `38.7`, `868.1`, `178.8`, `54.4`, `450.5` also in `figures/oxidation_sweep.csv` rows T=1000 and T=1200; `1.44899`, `0.81721`, `2.06714`, `1.48720` in `figures/diffusion_sweep.csv` sweep rows at C_B `1e+14` and `1e+17`. Source differences from section f line 128, labelled inferred for the 5 to 15 % spread, and `figures/diffusion_results.md` Table 2. |
| 13 | References | none | `report/manuscript.md` References lines 132-142, entries [1] to [6], copied with hyphenated ranges and straight quotes. |

## Figures

All three images are the report PNGs inserted without regeneration, at 6.1 in height on the right side of their slides.

| Figure | Path | Pixels | Slide | Placed size |
|:---|:---|:---|:---:|:---|
| Fig. 1 | `report/figures/fig_oxidation.png` | 1033 x 1417 | 7 | 4.45 x 6.10 in |
| Fig. 2 | `report/figures/fig_diffusion_profiles.png` | 1035 x 1525 | 9 | 4.14 x 6.10 in |
| Fig. 3 | `report/figures/fig_diffusion_junction.png` | 1033 x 1463 | 10 | 4.31 x 6.10 in |

## Timing and handover

Slide times from the speaker notes were parsed back and summed: 720 s, which is 12:00. Slides 1 to 7 carry 360 s = 6:00 for [Speaker 1]; slides 8 to 13 carry 360 s = 6:00 for [Speaker 2]. The buffer row is 3:00 and the slot total is 15:00, in `presentation/timing-and-handover.md`.

The scripted handover sentence reads `[Speaker 1] hands over to [Speaker 2] after the oxidation results`. It closes the speaker notes of slide 7 and sits between slides 7 and 8 in the timing table.

## Layout check

The 13 slides were rendered to scratch PNGs outside the repository and inspected for clipping, overflow and overlap. No text or figure is clipped and no element overlaps a footer. Figure axis labels and legends are readable at the placed height. No PDF was added to the presentation folder.

## Not verified

- Rehearsal timing is a plan, not a recorded run; rehearsal is #100.
- Presenter names are placeholders [Speaker 1] and [Speaker 2] until the members fill them in.
- The deck was checked in LibreOffice rendering. A PowerPoint font substitution for the Unicode symbols µ, °, τ, Σ, √, π and ± was not checked on Windows.
