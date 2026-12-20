# Verification - CLI six parameters (#180)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/cli-six`, with `uv` and Python 3.14.9. This file records only #180; the
shared `project-fabrication-sim/VERIFICATION.md` stays untouched.

## What this checks

The CLI in `fabsim/cli.py` exposes the six parameter groups in
`uv run python -m fabsim --help`: temperature T, duration t and the multi-step
sequence, ambient dry or wet, orientation (100) or (111), dopant species B, P
or As with background C_B, and initial oxide x_i (tau). Each row below is one
runnable command and the output line it prints. The single-step oxidation flags
stay backwards compatible with the earlier commands and tests.

## Help output

Command:

```bash
uv run python -m fabsim --help
```

Exact stdout:

```text
usage: fabsim [-h] [--ambient {dry,wet}] [--temperature-c TEMPERATURE_C]
              [--orientation {100,111}] [--rate-model {table,arrhenius}]
              [--initial-oxide-nm INITIAL_OXIDE_NM]
              [--thickness-nm THICKNESS_NM | --time-h TIME_H]
              [--step AMBIENT:TEMP_C:TIME_H] [--species {B,P,As}]
              [--background-cm3 BACKGROUND_CM3] [--surface-cm3 SURFACE_CM3]
              [--predep-temp-c PREDEP_TEMP_C] [--predep-time-s PREDEP_TIME_S]
              [--drivein-temp-c DRIVEIN_TEMP_C]
              [--drivein-time-s DRIVEIN_TIME_S] [--dose-cm2 DOSE_CM2]
              [--budget-step TEMP_C:TIME_S]

Silicon thermal-budget simulator (Project II). Deal-Grove oxidation and two-
step dopant diffusion.

options:
  -h, --help            show this help message and exit

oxidation parameters:
  --ambient {dry,wet}   Oxidation ambient: dry (O2) or wet (H2O).
  --temperature-c TEMPERATURE_C
                        Process temperature in degrees Celsius; an exact D04
                        s13 table row for the table model, or 700-1200 C for
                        the Arrhenius fits.
  --orientation {100,111}
                        Silicon crystal orientation (default: 100).
  --rate-model {table,arrhenius}
                        Rate-constant source: 'table' uses D04 s13 (111) rows
                        with tabulated tau (default); 'arrhenius' uses D04 s16
                        Table 6.2 fits with tau = 0 unless --initial-oxide-nm
                        is given.
  --initial-oxide-nm INITIAL_OXIDE_NM
                        Initial oxide thickness in nm; sets tau = (x_i^2 + A
                        x_i)/B and overrides the tabulated tau.
  --thickness-nm THICKNESS_NM
                        Target oxide thickness in nm; prints the time to reach
                        it.
  --time-h TIME_H       Oxidation time in hours; prints the oxide thickness
                        reached.

multi-step oxidation sequence:
  --step AMBIENT:TEMP_C:TIME_H
                        Repeatable oxidation leg, for example wet:920:1 or
                        dry:1000:1. Each leg chains its final thickness into
                        the next leg as the initial oxide; --orientation and
                        --rate-model apply to every leg.

dopant diffusion parameters:
  --species {B,P,As}    Dopant species (intrinsic diffusivity table D05 s20).
  --background-cm3 BACKGROUND_CM3
                        Background concentration C_B in cm^-3 for the junction
                        depth.
  --surface-cm3 SURFACE_CM3
                        Constant-source surface concentration C_s in cm^-3 for
                        the erfc predeposition step.
  --predep-temp-c PREDEP_TEMP_C
                        Predeposition temperature in degrees Celsius (600-1200
                        C).
  --predep-time-s PREDEP_TIME_S
                        Predeposition time in seconds.
  --drivein-temp-c DRIVEIN_TEMP_C
                        Drive-in temperature in degrees Celsius (600-1200 C).
  --drivein-time-s DRIVEIN_TIME_S
                        Drive-in time in seconds.
  --dose-cm2 DOSE_CM2   Predeposition dose Q in cm^-2 for a standalone drive-
                        in; when a predeposition leg runs in the same command,
                        its dose is used.

thermal budget:
  --budget-step TEMP_C:TIME_S
                        Repeatable thermal-budget leg, for example 900:600.
                        Steps accumulate (Dt)_eff = sum D(T_i) t_i for
                        --species.
```

## Parameter scenarios

Run every command from `project-fabrication-sim/`.

| Parameter | Exact command | Output line | Source |
|---|---|---|---|
| Temperature T | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100` | `Temperature: 1000 C`; `Time: 2.85 h` | constants.md section 4.1 (D04 s13 Table 2) |
| Duration t and multi-step sequence | `uv run python -m fabsim --step wet:920:1 --step dry:1000:1 --orientation 100` | `Step 1: wet H2O at 920 C for 1 h, start 0.0 nm, end 196.0 nm, tau 0 h`; `Step 2: dry O2 at 1000 C for 1 h, start 196.0 nm, end 213.0 nm, tau 7.92451 h`; `Final thickness: 213.0 nm` | constants.md section 2.1; D04 s19-s20 worked wet-dry cycle |
| Ambient dry or wet | `uv run python -m fabsim --ambient wet --temperature-c 1100 --orientation 100 --thickness-nm 500` | `Ambient: wet H2O`; `Time: 0.67 h` | constants.md section 4.2 (D04 s13 Table 1) |
| Orientation (100) or (111) | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 111 --thickness-nm 100` | `Orientation: (111)`; `A: 0.165 um`; `Time: 1.89 h` | constants.md section 4.1 ((111) check gives 1.895 h; CLI prints two decimals) |
| Dopant species B, P, As and C_B | `uv run python -m fabsim --species B --background-cm3 1e16 --surface-cm3 1.3e20 --predep-temp-c 900 --predep-time-s 600 --drivein-temp-c 1100 --drivein-time-s 3600` | `Species: B`; `Background C_B: 1e+16 cm^-3`; `Q: 1.096e+14 cm^-2`; `Predep junction x_j: 41.8 nm`; `C(0,t): 2.717e+18 cm^-3`; `Drive-in junction x_j: 1.0778 um` | constants.md sections 1.3, 4.7 and 4.8 (D05 s20, s23-s24) |
| Initial oxide x_i (tau) | `uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --initial-oxide-nm 20 --thickness-nm 100` | `tau: 0.508034 h`; `Time: 2.72 h` | constants.md section 4.4 (tau = (x_i^2 + A x_i)/B) and section 4.1 formula |
| Thermal budget over steps | `uv run python -m fabsim --species B --budget-step 900:600 --budget-step 1100:3600` | `Thermal budget: 2 steps`; `D*t = 5.585e-13 cm^2`; `D*t = 5.182e-10 cm^2`; `(Dt)_eff: 5.187e-10 cm^2`; `Diffusion length sqrt((Dt)_eff): 227.8 nm` | constants.md section 4.9 (D05 s22; recorded 227 nm) |

## Sources for expected values

Every expected value comes from `project-fabrication-sim/constants.md` on
branch `research/p2-constants` at 2de7091. The oxidation scenarios use D04 s13
Table 1 and Table 2 rows with the (100) 1.68 factor and the section 4.1 to 4.4
checks. The sequence scenario reproduces the D04 s19-s20 wet-dry cycle in
section 2.1: wet H2O at 920 C for 1 h reaches 196 nm and dry O2 at 1000 C for
1 h reaches 213 nm. The orientation scenario uses the (111) row in section 4.1:
`A = 0.165 um` and `t = 1.895 h`; the CLI prints `1.89 h` with two decimals.

The dopant and thermal-budget scenarios reproduce the Deck 05 boron example
in sections 4.7 to 4.9 with `C_s = 1.3e20 cm^-3`, `C_B = 1e16 cm^-3`,
900 C for 600 s, and 1100 C for 3600 s. Section 4.7 records `Q = 1.1e14 cm^-2`
and `x_j = 41.8 nm`; the CLI prints the unrounded kernel dose `1.096e+14`.
Section 4.8 records `C(0,t) = 2.74e18 cm^-3` and `x_j = 1.076 um` from the
rounded deck values; the CLI prints `2.717e+18` and `1.0778 um` from the exact
Arrhenius `D` and the inherited exact dose. Section 4.9 records `227 nm`; the
CLI prints `227.8 nm`. The surface concentration `C_s = 1.3e20 cm^-3` is the
D05 s23 deck value recorded in section 4.7 and section 5 item 2 says not to
mix it with the Fig. 7.4 table value.

## Verify can fail

The tests in `tests/test_cli.py` cover the new CLI flags, the help groups, the
sequence chain, the (111) constants, the predep and drive-in junction output,
the two-step thermal budget, the standalone drive-in dose, and three validation
errors. They assume the kernels in `fabsim/oxidation.py`, `fabsim/diffusion.py`
and `fabsim/drivein.py` implement the constants.md expressions. They do not
cover other species or temperatures beyond these runs, the two-step combined
prefactor, the delta-source validity ratio, or the GUI.

One command reruns the new CLI tests:

```bash
uv run pytest -q tests/test_cli.py
```

Final clean run after the mutations:

```text
....................                                                     [100%]
20 passed in 0.25s
```

Each mutation ran in a scratch copy under
`/home/oboda/.hermes/cache/scratch/w180-mut/case1` to `case9`. The worktree
stayed unmodified. Each copy changed one product expression and ran the named
test with `.venv/bin/python -m pytest -q tests/test_cli.py::<test>` from the
copy.

| Test | Scratch mutation | Result |
|---|---|---|
| `test_help_lists_all_six_parameter_groups` | `fabsim/cli.py`: `--budget-step` changed to `--budget-leg` in the budget group | `1 failed in 0.16s`; missing `--budget-step` at `tests/test_cli.py:213` |
| `test_cli_sequence_wet_dry_chain` | `fabsim/oxidation.py` in `run_oxidation_sequence`: `initial_thickness_um=results[-1].end_thickness_um` changed to `initial_thickness_um=None` | `1 failed in 0.08s`; `Final thickness: 49.1 nm` instead of `213.0 nm` |
| `test_cli_orientation_111_uses_111_constants` | `fabsim/cli.py` in `_run_single_oxidation`: `args.orientation` changed to `"100"` in `lookup_constants` | `1 failed in 0.08s`; prints `Orientation: (100)` and `Time: 2.85 h` for the 111 run |
| `test_cli_predep_and_drivein_junction` | `fabsim/cli.py`: `dose_cm2 = predep.Q_cm2` changed to `0.5 * predep.Q_cm2` | `1 failed in 0.08s`; `C(0,t)` missing and drive-in `x_j` becomes `1.0090 um` |
| `test_cli_thermal_budget_accumulates_steps` | `fabsim/cli.py`: budget steps parsed as `[budget_step[0]]` only | `1 failed in 0.08s`; `Thermal budget: 1 steps` instead of 2 |
| `test_cli_standalone_drivein_uses_dose_flag` | `fabsim/cli.py`: `dose_cm2 = args.dose_cm2` changed to `1.0e14` | `1 failed in 0.08s`; `Q = 1.000e+14 cm^-2` instead of `1.100e+14` |
| `test_cli_sequence_rejects_single_step_flags` | `fabsim/cli.py`: sequence flag guard changed to `if False:` | `1 failed in 0.08s`; `assert 0 == 2` |
| `test_cli_budget_requires_species` | `fabsim/cli.py`: missing species raised changed to `args.species = "B"` | `1 failed in 0.08s`; `assert 0 == 2` |
| `test_cli_drivein_requires_dose_or_predep` | `fabsim/cli.py`: missing dose raise changed to `args.dose_cm2 = 1.0e14` | `1 failed in 0.08s`; `assert 0 == 2` |

Pass, fail, pass sequence: the baseline full suite ran `202 passed in 0.44s`
before the mutations, all nine mutated copies failed as listed, and the clean
worktree then ran `20 passed in 0.25s` for `tests/test_cli.py` and
`202 passed in 0.41s` for `uv run pytest -q`.

Full clean suite output tail:

```text
........................................................................ [ 35%]
........................................................................ [ 71%]
..........................................................               [100%]
202 passed in 0.41s
```

## Not verified

- The tests call the CLI and kernel outputs for the listed scenarios; they do not check other temperatures, species and ambient combinations, extrinsic diffusion, or the Tkinter GUI.
- `project-fabrication-sim/VERIFICATION.md`, `project-fabrication-sim/figures/`, `project-fabrication-sim/report/`, `project-fabrication-sim/plan.md` and `project-fabrication-sim/README.md` were not edited.
- The drive-in `1.0778 um` and predep `Q = 1.096e+14 cm^-2` differ from the rounded hand values `1.076 um` and `1.1e14 cm^-2` because the kernel uses the exact Arrhenius `D` and passes the exact predeposition dose; the difference is stated in constants.md sections 4.7 and 4.8 and in `verification/p2-diffusion-proof.md`.
