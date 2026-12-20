# Verification for the sensitivity study (#182)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/sensitivity`, with `uv` and Python 3.14.9. This file records only this
ticket. The shared `project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The driver regenerates the sweep CSV, effect table, figure, results and captions from the kernels, and all 42 constants-table cross-checks pass | `uv run python figures/make_sensitivity.py` | 42 `cross-check ok` lines and 3 `model check ok` lines, full stdout below; wrote `sensitivity_sweep.csv (34 rows)`, `sensitivity_effect_table.csv (12 rows)`, `sensitivity_effect.png` and `.pdf`, `sensitivity_results.md` and `sensitivity_captions.md` |
| The written CSV line counts match the reported row counts | `wc -l figures/sensitivity_sweep.csv figures/sensitivity_effect_table.csv` | `35` and `13` lines, which is 34 and 12 data rows plus the header |
| The package test suite stays green | `uv run pytest -q` | `193 passed in 0.36s` |
| Rerunning the driver after the commit leaves the tree clean | `uv run python figures/make_sensitivity.py` then `git status --porcelain` | empty output; two consecutive runs also gave identical `sha256sum figures/sensitivity_*` lists |

Exact `uv run python figures/make_sensitivity.py` stdout:

```text
cross-check ok: Orientation factor (B/A)_111/(B/A)_100: got 1.68 ratio (expected 1.68 ratio, source: constants.md section 1.2 (D04 s16 note to Table 6.2; D04 s17))
cross-check ok: dry O2/H2O 1000 C (111) B: got 0.010475 um^2/h (expected 0.01048 um^2/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1000 C (100) (B/A)_100: got 0.0451446 um/h (expected 0.04514 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1000 C (100) A_100: got 0.232033 um (expected 0.232 um, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1100 C (111) (B/A)_111: got 0.285954 um/h (expected 0.286 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1100 C (100) (B/A)_100: got 0.170211 um/h (expected 0.1702 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1100 C (100) A_100: got 0.139201 um (expected 0.1392 um, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1100 C (100) B: got 0.0236935 um^2/h (expected 0.02369 um^2/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: wet O2/H2O 1100 C (100) B: got 0.530509 um^2/h (expected 0.5305 um^2/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: wet O2/H2O 1100 C (100) (B/A)_100: got 2.91898 um/h (expected 2.919 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: wet O2/H2O 1100 C (100) A_100: got 0.181744 um (expected 0.1817 um, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: wet O2/H2O 1000 C (100) (B/A)_100: got 0.74893 um/h (expected 0.7489 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: wet O2/H2O 1200 C (100) (B/A)_100: got 9.45833 um/h (expected 9.458 um/h, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: dry O2/H2O 1200 C (100) A_100: got 0.0895082 um (expected 0.08951 um, source: constants.md section 3.1 (D04 s16 Table 6.2))
cross-check ok: Initial-oxide tau, x_i = 20 nm, dry 1000 C (100), table model: got 0.508034 h (expected 0.508 h, source: constants.md section 4.4 (D04 s13))
cross-check ok: Initial-oxide tau, x_i = 15 nm, dry 1000 C (100), table model: got 0.374615 h (expected 0.375 h, source: constants.md section 4.4 (D04 s13))
cross-check ok: Time to 100 nm, dry 1000 C (100), table: got 2.85393 h (expected 2.85 h, source: constants.md section 4.1 (D04 s13 Table 2; D04 s16))
cross-check ok: Time to 100 nm, dry 1000 C (100), arrhenius, tau = 0.37 h: got 2.79975 h (expected 2.8 h, source: constants.md section 4.1 (Arrhenius fit with tau = 0.37 h))
cross-check ok: Time to 500 nm, wet 1100 C (100), table: got 0.671373 h (expected 0.67 h, source: constants.md section 4.2 (D04 s13 Table 1; D04 s16))
cross-check ok: Time to 500 nm, wet 1100 C (100), arrhenius: got 0.642538 h (expected 0.6426 h, source: constants.md section 4.2 (Arrhenius fit, tau = 0))
cross-check ok: D(B, 900 C): got 9.30836e-16 cm^2/s (expected 9.31e-16 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(B, 1000 C): got 1.41091e-14 cm^2/s (expected 1.41e-14 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(B, 1100 C): got 1.43934e-13 cm^2/s (expected 1.44e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(B, 1200 C): got 1.07125e-12 cm^2/s (expected 1.07e-12 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(P, 900 C): got 7.37805e-16 cm^2/s (expected 7.38e-16 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(P, 1000 C): got 1.28613e-14 cm^2/s (expected 1.29e-14 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(P, 1100 C): got 1.47851e-13 cm^2/s (expected 1.48e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(P, 1200 C): got 1.22006e-12 cm^2/s (expected 1.22e-12 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(As, 900 C): got 6.7125e-17 cm^2/s (expected 6.71e-17 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(As, 1000 C): got 1.48867e-15 cm^2/s (expected 1.49e-15 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(As, 1100 C): got 2.10221e-14 cm^2/s (expected 2.1e-14 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: D(As, 1200 C): got 2.07226e-13 cm^2/s (expected 2.07e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349))
cross-check ok: C_s(B, 900 C): got 1.2e+20 cm^-3 (expected 1.2e+20 cm^-3, source: constants.md section 1.3 solid-solubility table (Plummer Fig. 7.4; D05 s6))
cross-check ok: C_s(P, 900 C): got 7e+20 cm^-3 (expected 7e+20 cm^-3, source: constants.md section 1.3 solid-solubility table (Plummer Fig. 7.4; D05 s6))
cross-check ok: C_s(As, 1100 C): got 2e+21 cm^-3 (expected 2e+21 cm^-3, source: constants.md section 1.3 solid-solubility table (Plummer Fig. 7.4; D05 s6))
cross-check ok: Predeposition dose Q (Deck 05, C_s = 1.3e20): got 1.09625e+14 cm^-2 (expected 1.1e+14 cm^-2, source: constants.md section 4.7 (D05 s23-s24; recorded 1.1e14))
cross-check ok: Predeposition x_j at C_B = 1e16 (Deck 05): got 41.7869 nm (expected 41.8 nm, source: constants.md section 4.7 (D05 s23-s24; recorded 41.8 nm))
cross-check ok: Drive-in C(0,t) (Deck 05): got 2.71708e+18 cm^-3 (expected 2.74e+18 cm^-3, source: constants.md section 4.8 (D05 s24; recorded 2.74e18))
cross-check ok: Drive-in x_j at C_B = 1e16 (Deck 05): got 1.07781 um (expected 1.076 um, source: constants.md section 4.8 (D05 s24; recorded 1.076 um))
cross-check ok: Thermal budget sqrt((Dt)_eff) (Deck 05 two steps): got 227.755 nm (expected 227 nm, source: constants.md section 4.9 (D05 s22; recorded 227 nm))
cross-check ok: Drive-in step share of (Dt)_eff (Deck 05): got 0.998923 fraction (expected 0.999 fraction, source: constants.md section 4.9 (D05 s22; recorded 99.9 %))
cross-check ok: Validity ratio sqrt(D1 t1)/sqrt(D2 t2) (Deck 05): got 0.0328306 ratio (expected 0.0329 ratio, source: constants.md section 4.8 (D05 s24; recorded 0.0329))
model check ok: Deal-Grove master equation for 19 oxidation rows, max relative residual 2.22e-16
model check ok: C(x_j) = C_B for 36 diffusion profiles, max relative residual 3.77e-15
model check ok: thermal budget sum for 18 rows, max relative residual 2.22e-16
wrote /home/oboda/.hermes/cache/scratch/w182/project-fabrication-sim/figures/sensitivity_sweep.csv (34 rows)
wrote /home/oboda/.hermes/cache/scratch/w182/project-fabrication-sim/figures/sensitivity_effect_table.csv (12 rows)
wrote sensitivity_effect.png and sensitivity_effect.pdf
wrote sensitivity_results.md and sensitivity_captions.md
```

Exact `wc -l figures/sensitivity_sweep.csv figures/sensitivity_effect_table.csv` output:

```text
  35 figures/sensitivity_sweep.csv
  13 figures/sensitivity_effect_table.csv
  48 total
```

Exact `uv run pytest -q` output tail:

```text
........................................................................ [ 37%]
........................................................................ [ 74%]
.................................................                        [100%]
193 passed in 0.36s
```

Exact post-commit rerun check:

```text
$ uv run python figures/make_sensitivity.py > /dev/null
$ git status --porcelain
(no output)
```

## Sources for the expected values

The expected values in the cross-checks are the rounded numbers printed in
`project-fabrication-sim/constants.md` on branch `research/p2-constants` at
2de7091. Oxidation rate constants and the 1.68 orientation factor are in
sections 1.2 and 3.1, which record the D04 s16 Table 6.2 fit and the D04 s17
orientation note. The initial-oxide tau checks are in section 4.4 (D04 s13).
The oxidation hand times are in sections 4.1 and 4.2 (D04 s13 Table 1 and
Table 2, with the D04 s16 Arrhenius fit). The diffusivity rows are the computed
D(T) table in section 1.3 (D05 s20; Plummer Table 7.3, p. 349). The
solid-solubility rows are the Fig. 7.4 table in section 1.3 (Plummer Fig. 7.4,
p. 340, reproduced on D05 s6): B at 900 C is 1.20e20 cm^-3, P at 900 C is
7.00e20 cm^-3 and As at 1100 C is 2.00e21 cm^-3. The Deck 05 hand checks are in
sections 4.7 to 4.9 (D05 s22, s23 and s24). They use the deck value
C_s = 1.3e20 cm^-3 quoted on D05 s23 and recorded in section 4.7. The sweep
rows use the Fig. 7.4 table rows and do not mix the two, per section 5 item 2.

## Not verified

- The figure is not embedded in `project-fabrication-sim/report/`; the report was not rebuilt in this branch.
- `project-fabrication-sim/VERIFICATION.md`, `fabsim/`, `fabsim/cli.py`, `tests/`, `report/`, `plan.md` and `README.md` were not edited.
- The diffusion kernel is intrinsic only. Extrinsic diffusion, high-concentration effects, field enhancement and grain-boundary diffusion are outside it (D05 s26-s28; constants.md section 1.3).
- The As species recipe predeposits at 1100 C and drives in at 1200 C because no As C_s is sourced below 1100 C (constants.md section 1.3 and section 5 item 6). The species comparison includes that recipe temperature difference.
- The temperature sweep covers 1000 to 1200 C. A 900 C drive-in would raise the delta-source ratio sqrt(D1 t1)/sqrt(D2 t2) to 0.408, so 900 C is excluded.
- All outputs are model values from the kernels. No measured data is part of this study.
