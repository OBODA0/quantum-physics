# Verification — diffusion study (#177)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/diffusion-study`, with `uv` and Python 3.14.9. This file records only this
ticket; the shared `project-fabrication-sim/VERIFICATION.md` stays untouched.

## Evidence

| Claim | Command | Result |
|---|---|---|
| The driver regenerates the two figures, two CSVs, results table and captions from the CLI, and all 13 constants-table cross-checks pass | `uv run python figures/make_diffusion.py` | 13 `cross-check ok` lines (full stdout below); `wrote .../diffusion_profiles.csv (1205 rows), diffusion_profiles.png and diffusion_profiles.pdf`; `wrote .../diffusion_sweep.csv (31 rows), diffusion_junction.png and diffusion_junction.pdf`; `wrote diffusion_results.md and diffusion_captions.md` |
| The written CSV line counts match the reported row counts | `wc -l figures/diffusion_profiles.csv figures/diffusion_sweep.csv` | `1206 figures/diffusion_profiles.csv`; `32 figures/diffusion_sweep.csv` (1205 and 31 data rows plus the header) |
| The package test suite stays green | `uv run pytest -q` | `189 passed in 0.32s` |

Exact `uv run python figures/make_diffusion.py` stdout:

```text
cross-check ok: D(B, 900 C): got 9.30836e-16 cm^2/s (expected 9.31e-16 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: D(B, 1100 C): got 1.43934e-13 cm^2/s (expected 1.44e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: D(P, 900 C): got 7.37805e-16 cm^2/s (expected 7.38e-16 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: D(P, 1100 C): got 1.47851e-13 cm^2/s (expected 1.48e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: D(As, 1100 C): got 2.10221e-14 cm^2/s (expected 2.1e-14 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: D(As, 1200 C): got 2.07226e-13 cm^2/s (expected 2.07e-13 cm^2/s, source: constants.md section 1.3 computed D(T) table)
cross-check ok: Predeposition dose Q (Deck 05, C_s = 1.3e20): got 1.09625e+14 cm^-2 (expected 1.1e+14 cm^-2, source: constants.md section 4.7 (D05 s23-s24; recorded 1.1e14))
cross-check ok: Predeposition x_j at C_B = 1e16 (Deck 05): got 41.7869 nm (expected 41.8 nm, source: constants.md section 4.7 (D05 s23-s24; recorded 41.8 nm))
cross-check ok: Drive-in C(0,t) (Deck 05): got 2.71708e+18 cm^-3 (expected 2.74e+18 cm^-3, source: constants.md section 4.8 (D05 s24; hand value 2.74e18))
cross-check ok: Drive-in x_j at C_B = 1e16 (Deck 05): got 1.07781 um (expected 1.076 um, source: constants.md section 4.8 (D05 s24; recorded 1.076 um))
cross-check ok: Thermal budget sqrt((Dt)_eff) (Deck 05 two steps): got 227.755 nm (expected 227 nm, source: constants.md section 4.9 (D05 s22; recorded 227 nm))
cross-check ok: Drive-in step share of (Dt)_eff (Deck 05): got 0.998923 fraction (expected 0.999 fraction, source: constants.md section 4.9 (D05 s22; recorded 99.9 %))
cross-check ok: Validity ratio sqrt(D1 t1)/sqrt(D2 t2) (Deck 05): got 0.0328306 ratio (expected 0.0329 ratio, source: constants.md section 4.8 (D05 s24; recorded 0.0329))
wrote /home/oboda/.hermes/cache/scratch/w177/project-fabrication-sim/figures/diffusion_profiles.csv (1205 rows), diffusion_profiles.png and diffusion_profiles.pdf
wrote /home/oboda/.hermes/cache/scratch/w177/project-fabrication-sim/figures/diffusion_sweep.csv (31 rows), diffusion_junction.png and diffusion_junction.pdf
wrote diffusion_results.md and diffusion_captions.md
```

Exact `uv run pytest -q` output tail:

```text
........................................................................ [ 38%]
........................................................................ [ 76%]
.............................................                            [100%]
189 passed in 0.32s
```

Exact `wc -l figures/diffusion_profiles.csv figures/diffusion_sweep.csv` output:

```text
  1206 figures/diffusion_profiles.csv
    32 figures/diffusion_sweep.csv
  1238 total
```

## Sources for the expected values

The expected values in the cross-checks are the rounded numbers printed in
`project-fabrication-sim/constants.md` on branch `research/p2-constants` at
2de7091. The D(T) rows are the computed table in section 1.3. The hand-check
numbers are the Deck 05 boron example at C_B = 1e16 cm^-3 in sections 4.7 to
4.9 (D05 s23-s24 and D05 s22), not the ICW #4 design (section 5 item 8). The
sweep C_s rows are the solid-solubility table in section 1.3: B at 900 C is
1.20e20 cm^-3, P at 900 C is 7.00e20 cm^-3, As at 1100 C is 2.00e21 cm^-3.
The Deck 05 hand check keeps the deck value C_s = 1.3e20 cm^-3 quoted on D05
s23 and recorded in section 4.7. Section 5 item 2 says not to mix the Fig. 7.4
table C_s with the deck value in one sweep, so the hand-check row is stored
separately as `case=deck05_handcheck` and only the `case=sweep` rows are drawn
as curves in Figure 2.

## Not verified

- The figures are not embedded in the report manuscript; `project-fabrication-sim/report/` was not rebuilt in this branch.
- `project-fabrication-sim/VERIFICATION.md`, `fabsim/`, `tests/`, `README.md` and `plan.md` were not edited.
- The sweep uses the intrinsic Arrhenius D(T) only, inside the sourced 600 to 1200 C range; extrinsic diffusion and high-concentration effects are outside the kernel (D05 s26-s28; constants.md section 1.3).
- The As sweep recipe has delta-source validity ratio sqrt(D1 t1)/sqrt(D2 t2) = 0.130, larger than 0.033 for B and 0.029 for P, because the lowest sourced As C_s is at 1100 C. As drive-in is at 1200 C.
- The hand-check match is within 1 percent relative difference against rounded constants.md values; the kernel gives 1.07781 um for drive-in x_j against the recorded 1.076 um because it evaluates the exact Arrhenius D(T) instead of the rounded deck values.
