# P2 diffusion and thermal-budget hand-check proof (#179)

## What this checks

Four tests in `tests/test_handcheck_diffusion.py` compare the diffusion and thermal-budget kernels with the Deck 05 boron example from constants.md sections 4.7 to 4.9 on `research/p2-constants` at `2de7091`. The example holds `C_s = 1.3e20 cm^-3` at 900 C for 600 s, replaces the surface with a limited-source drive-in at 1100 C for 3600 s, and uses `C_B = 1e16 cm^-3`.

The checks assume the constant-source predeposition branch, a semi-infinite wafer, surface held at `C_s`, intrinsic constant `D`, and no dopant loss. They also assume the limited-source Gaussian drive-in branch with fixed inherited `Q`, a shallow initial delta profile, and no surface loss. Both branch assumptions are stated in constants.md section 2.2.

The checks do not cover the CLI, other temperatures or species, the combined two-step prefactor, or the delta-source validity ratio `sqrt(D1*t1) / sqrt(D2*t2) << 1`. `tests/test_diffusion.py` and `tests/test_drivein.py` cover the wider branches and boundaries.

## Cases and tolerances

| Case | Analytic value | Tool value | Difference | Tolerance |
|---|---:|---:|---:|---:|
| Predep junction depth at `C_B = 1e16`, 900 C / 600 s | 41.8 nm | 41.786949 nm | -0.013051 nm | +/- 0.05 nm |
| Predep dose `Q`, 900 C / 600 s, `C_s = 1.3e20` | 1.1e14 cm^-2 | 1.096252e14 cm^-2 | -3.748e11 cm^-2 | +/- 5e12 cm^-2 |
| Drive-in junction depth at `C_B = 1e16`, 1100 C / 3600 s | 1.076 um | 1.077806 um | +0.001806 um | +/- 0.005 um |
| Thermal budget `sqrt((Dt)_eff)`, 900 C / 600 s plus 1100 C / 3600 s | 227 nm | 227.754693 nm | +0.754693 nm | +/- 1 nm |

The difference is tool minus analytic.

The expected predeposition values come from constants.md section 4.7, which takes `C_s = 1.3e20 cm^-3`, `C_B = 1e16 cm^-3`, `D = 9.3e-16 cm^2/s`, and `t = 600 s` from D05 s23-s24 and states `x_j = 41.8 nm` and `Q = 1.096e14 cm^-2`, quoted as `1.1e14 cm^-2`. The 41.8 nm value has three significant figures, so half the last quoted digit is 0.05 nm. The `1.1e14 cm^-2` value has two significant figures, so half the last quoted digit is `0.05e14 = 5e12 cm^-2`.

The expected drive-in value comes from constants.md section 4.8, which inherits `Q = 1.1e14 cm^-2`, takes `D2 = 1.43e-13 cm^2/s` and `t2 = 3600 s`, computes `1.075e-4 cm`, and notes that the deck rounds to `1.076 um`. The deck prints four significant figures, but the inherited dose has two and the D value has three. Half a unit in the last place of `1.1e14` is `0.05e14`, and shifting `Q` by that amount moves `x_j` from 1.0737 um to 1.0824 um, a +/- 0.0044 um shift. The 3-figure D row adds 0.0017 um. The quadrature sum is 0.0047 um, rounded to a +/- 0.005 um tolerance. The tool computes `D(1100 C)` from the B Arrhenius rows in constants.md section 1.3 and inherits `Q` from the predeposition tool call.

The expected thermal-budget value comes from constants.md section 4.9, which sums `D1*t1 = 5.58e-13 cm^2` and `D2*t2 = 5.148e-10 cm^2` to `(Dt)_eff = 5.154e-10 cm^2` and gives `sqrt((Dt)_eff) = 2.270e-5 cm = 227 nm`. The quote 227 nm has three significant figures, with its last digit in the 1 nm place. The section uses `D = 1.43e-13 cm^2/s` from the deck, while the computed table in constants.md section 1.3 gives `1.44e-13 cm^2/s` for B at 1100 C. Both values have three significant figures and differ by one unit in their last digit. That one-unit difference gives 227.0 nm against 227.8 nm, a 0.8 nm spread. The +/- 1 nm tolerance is one unit in the last quoted digit of 227 nm and covers that D-row rounding.

## Commands and outputs

Run from `project-fabrication-sim/` in the worktree:

```text
$ uv run python -c "from fabsim.diffusion import predeposition; from fabsim.drivein import drivein, thermal_budget; p = predeposition(900.0, 600.0, 'B', 1.3e20); r = drivein(1100.0, 3600.0, 'B', p.Q_cm2); b = thermal_budget('B', [(900.0, 600.0), (1100.0, 3600.0)]); xj = r.profile.junction_depth_cm(1e16); print(f'predep_xj_nm={p.profile.junction_depth_cm(1e16)*1e7:.6f}'); print(f'dose_Q_cm2={p.Q_cm2:.6e}'); print(f'drivein_xj_um={xj*1e4:.6f}'); print(f'drivein_sqrtDt_nm={r.diffusion_length_cm*1e7:.6f}'); print(f'budget_sqrtDt_nm={b.diffusion_length_cm*1e7:.6f}')"
predep_xj_nm=41.786949
dose_Q_cm2=1.096252e+14
drivein_xj_um=1.077806
drivein_sqrtDt_nm=227.632050
budget_sqrtDt_nm=227.754693

$ uv run pytest -q tests/test_handcheck_diffusion.py
....                                                                     [100%]
4 passed in 0.03s

$ uv run pytest -q
........................................................................ [ 37%]
........................................................................ [ 74%]
.................................................                        [100%]
193 passed in 0.41s
```

`drivein_sqrtDt_nm` is printed for reference only. The thermal-budget test uses `thermal_budget` and checks `227.754693 nm`.

## Failure check for each test

Each mutation ran in a scratch copy of the worktree under `/home/oboda/.hermes/cache/scratch/w179-mut-*`. The worktree stayed unmodified. Each mutated copy changed one product expression, and the same test file ran with `uv run pytest -q tests/test_handcheck_diffusion.py`.

| Test | Scratch mutation | Result |
|---|---|---|
| `test_predeposition_junction_depth_matches_deck05_hand_check` | `fabsim/diffusion.py` in `junction_depth_cm`, factor `2.0` changed to `1.8` | `1 failed, 3 passed in 0.05s`; `assert 37.60825383222767 == 41.8 +/- 0.05` |
| `test_predeposition_dose_matches_deck05_hand_check` | `fabsim/diffusion.py` in `predeposition_dose`, factor `2.0` changed to `1.8` | `2 failed, 2 passed in 0.05s`; `assert 98662708805597.95 == 110000000000000.0 +/- 5.0e+12`; the drive-in test also failed at `1.0676275002067537 == 1.076 +/- 0.005` because it inherits `Q` |
| `test_drivein_junction_depth_matches_deck05_hand_check` | `fabsim/drivein.py` in `drivein_junction_depth_cm`, factor `2.0` changed to `1.8` | `1 failed, 3 passed in 0.04s`; `assert 0.9700255231876305 == 1.076 +/- 0.005` |
| `test_thermal_budget_diffusion_length_matches_deck05_hand_check` | `fabsim/drivein.py` in `thermal_budget`, `math.sqrt(Dt_total)` multiplied by `1.02` | `1 failed, 3 passed in 0.04s`; `assert 232.3097871020471 == 227.0 +/- 1` |

The pass-fail-pass sequence is the baseline `4 passed` above, the four failing runs in the scratch copies, and the final worktree run of `uv run pytest -q tests/test_handcheck_diffusion.py`, which returns `4 passed` after the mutations. The full suite in the clean worktree returns `193 passed`.

## Not verified

- The tests call the kernels directly and do not exercise the CLI.
- The tests check only the Deck 05 boron example at 900 C and 1100 C, not other temperatures, P or As, or the two-step combined prefactor.
- The tests do not enforce the delta-source validity ratio `sqrt(D1*t1) / sqrt(D2*t2) << 1`; the caller supplies the inherited dose and must respect the branch assumption in constants.md section 2.2.
