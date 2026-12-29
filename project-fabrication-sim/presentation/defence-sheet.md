# Interview defence sheet: fabsim

EE4005 Project II. Mohamed Oboda and Mert Solmaz.

## What the tool computes

Three kernels evaluate closed forms.

Oxidation: x₀²/B + x₀/(B/A) = t + τ, with τ = (xᵢ² + A xᵢ)/B. Orientation changes only B/A: (B/A)₁₁₁ = 1.68 (B/A)₁₀₀ and (B/A)₁₁₀ = 1.45 (B/A)₁₀₀. The tool implements (100) and (111) and rejects (110), so the 1.45 factor is tabulated background only. Multi-leg recipes chain each leg's thickness into the next.

Predeposition: C(x,t) = C_s erfc[x/(2√(Dt))], Q = 2C_s√(Dt/π), C_B/C_s = erfc[x_j/(2√(Dt))]. Drive-in: C(x,t) = Q/√(πDt) exp[-(x/(2√(Dt)))²]. Junction depth is reported against C_B from 1e14 to 1e17 cm⁻³ for B, P and As.

Thermal budget: (Dt)_eff = Σ D_i t_i and √((Dt)_eff).

Shipped surface: six-parameter CLI, repeatable `--step AMBIENT:TEMP_C:TIME_H`, `--budget-step TEMP_C:TIME_S`, `--gui` Tkinter window, sweep and sensitivity scripts with CSV data and figures.

## What it does not do

- Closed-form kernels only. No discretised PDE solver or mesh, and no moving boundary.
- Intrinsic diffusion only. No concentration-dependent D, field-enhanced diffusion or grain-boundary diffusion.
- Oxidation and diffusion run independently with no coupling.
- erfc and Gaussian assumptions: semi-infinite wafer, constant D and temperature per step, no surface loss or segregation.
- One-dimensional planar model. No wafer maps, 2-D effects or LOCOS bird's beak.
- No calibration against measured wafers; validation uses hand checks, deck examples and cross-checks.
- A C_s lookup, two-step combined prefactor and fabsim.plots are planned, not built.

## Where each constant comes from

Units: C₁ in μm²/h, C₂ in μm/h, E₁ and E₂ in eV; D₀ in cm²/s, E_A in eV.

| Value | Source | constants.md section; other file |
|:---|:---|:---|
| k = 8.62e-5 eV/K; T₀ = 273.15 K | [4], [5] | §1.1; D05 s20, ICW4 header |
| Dry O₂: C₁/E₁ = 7.72e2/1.23; C₂/E₂ = 6.23e6/2.0 | [2], [3] | §1.2; Table 6.2 |
| Wet H₂O: C₁/E₁ = 3.86e2/0.78; C₂/E₂ = 1.63e8/2.05 | [2], [3] | §1.2; Table 6.2 |
| (B/A)₁₁₁ = 1.68 (B/A)₁₀₀; (B/A)₁₁₀ = 1.45 (B/A)₁₀₀ | [2], [3] | §1.2 and §2.1; D04 s16 to s17. Implemented for (100) and (111); (110) is background only |
| τ = 0.37 h dry at 1000 °C; τ = (xᵢ² + A xᵢ)/B; x₀²/B + x₀/(B/A) = t + τ | [1], [3] | §1.2 and §2.1; D04 s13; references.md DG65 |
| D₀/E_A: B 1.0/3.5; P 4.70/3.68; As 9.17/3.99 | [2], [4], [6] | §1.3; Plummer Table 7.3, D05 s20; Fair provenance |
| C_s: B 900 °C 1.3e20 deck, 1.20e20 Fig. 7.4; P 900 °C 7.00e20; As 1100 °C 2.00e21 | [2], [4] | §1.3 and §5 item 2; Fig. 7.4, D05 s6 |

## The two hand-checks as arithmetic

### Oxidation: 100 nm dry at 1000 °C on (100)

B = 0.0117 μm²/h, A₁₀₀ = 0.2772 μm (1.68 × 0.165), τ = 0.37 h.

x₀²/B = 0.8547 h. x₀/(B/A)₁₀₀ = 2.3692 h. t = 0.8547 + 2.3692 − 0.37 = 2.8539 h.

Analytic 2.85 h, tool 2.854 h, difference +0.0039 h, tolerance ±0.005 h.

### Deck 05 boron: predeposition and drive-in

Predep: 900 °C, 600 s, C_s = 1.3e20 cm⁻³, C_B = 1e16 cm⁻³, D = 9.3e-16 cm²/s. √(Dt) = 7.47e-7 cm, 2√(Dt) = 14.94 nm. C_B/C_s = 7.692e-5, u = erfc⁻¹ = 2.796. x_j: analytic 41.8 nm, tool 41.79 nm, difference −0.013 nm, tolerance ±0.05 nm. Q = 2C_s√(Dt/π) = 1.096e14 cm⁻², analytic 1.1e14, difference −3.7e11, tolerance ±5e12 cm⁻².

Drive-in: 1100 °C, 3600 s, D₂ = 1.43e-13 cm²/s. D₂t₂ = 5.148e-10 cm², 2√(D₂t₂) = 453.8 nm. C(0,t₂) = Q/√(πD₂t₂) = 2.74e18 cm⁻³. ln(274) = 5.613, √5.613 = 2.369. x_j = 1.075 μm by arithmetic, deck 1.076 μm, tool 1.078 μm, difference +0.0018 μm, tolerance ±0.005 μm.

Budget: (Dt)_eff = 9.3e-16 × 600 + 1.43e-13 × 3600 = 5.154e-10 cm². √((Dt)_eff) = 227 nm. Tool 227.8 nm, difference +0.75 nm, tolerance ±1 nm. The 1100 °C leg carries 99.9 %.

## Known weaknesses

Every number inherits these limits. No measured wafers calibrate the model.

- D04 s13 table vs s16 Arrhenius fits: inferred 5 to 15 % spread. At 1000 °C dry: 2.8539 h table, 2.80 h fit. The report states 1.8 % below the 2.85 h hand value; (2.85 - 2.80)/2.85 = 1.754 % (F1).
- C_s(B, 900 °C): 1.3e20 cm⁻³ Deck 05, 1.20e20 cm⁻³ Fig. 7.4. Hand check: deck value. Sweep: Fig. 7.4. With 1.20e20, x_j = 41.6 nm and Q = 1.01e14 cm⁻².
- ICW #4 design is one admissible solution, not a key; no script produces its values (F7).
- As predeposition runs at 1100 °C because Fig. 7.4 has no lower As C_s. Its delta-source ratio is 0.130 against 0.03283 B and 0.02884 P, so its drive-in tests the assumption hardest.
- Largest cross-check offset: drive-in C(0,t), 0.84 % on 2.74e18 cm⁻³ against 2.717e18 cm⁻³. All 13 stay within 1 %.
- Read depth: [6] was not read to its abstract; [2] through chapter slides and front matter, not book pages.
