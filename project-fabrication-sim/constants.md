# Constants and closed-form checks — P2 thermal-budget simulator

**Ticket:** #69 (research, `effort:p2-fabrication`). **Branch:** `research/p2-constants`.
**Scope:** the constants and closed-form expressions for the decided kernel: Deal–Grove thermal
oxidation (dry O₂ and wet H₂O, Arrhenius rates, the (111)→(100) 1.68 factor, initial-oxide τ,
silicon consumption) and two-step dopant diffusion (erfc predeposition, Gaussian drive-in,
junction depth against `C_B`), plus the thermal-budget `√(Dt)` accumulation.

Every number below carries the slide, table or page it came from. Values marked **not plotted**
or **not reached** are gaps, not guesses.

## 0. Source keys

| Key | Source |
|---|---|
| **D04** | `~/MAIN/02-UNI/Sem_11/EE4005 Nano-and Micro-Scale System Design/Fab/Notes/2026 EE4005 04 Oxidation.pdf` — slide numbers are the printed deck slide numbers (PDF has 14 pages / 28 slides). |
| **D05** | `~/MAIN/02-UNI/Sem_11/EE4005 Nano-and Micro-Scale System Design/Fab/Notes/2026 EE4005 05 Dopant Introduction.pdf` — printed deck slide numbers (PDF has 32 pages / 64 slides). |
| **P** | Plummer, Deal & Griffin, *Silicon VLSI Technology: Fundamentals, Practice and Modeling* (Prentice Hall, 2000). Chapter 6 (oxidation) and Chapter 7 (dopant diffusion); specific table/figure/page cited in each row. |
| **ICW4** | `~/MAIN/02-UNI/Sem_11/EE4005 Nano-and Micro-Scale System Design/Fab/ICW/ICW4.docx` — current 2026 problem, **no answer key in the vault**. |
| **Digest 04/05** | Vault one-page digests `Study/Fab/Digest 04 Oxidation.md` and `Study/Fab/Digest 05 Dopant introduction.md`, used only as finding aids; every value below is checked against D04/D05 or P. |

Slide numbers below are the numbers printed on the slides, not PDF page numbers.

## 1. Constants table

### 1.1 Universal constants and conversions

| Symbol | Value | Units | Validity range | Source (page/slide/table) |
|---|---:|---|---|---|
| `k` | 8.62 × 10⁻⁵ | eV/K | all temperatures | D05 s20 table; ICW4 header |
| `T₀` | 273.15 | K | `T[K] = T[°C] + 273.15` | ICW4 header |
| `k_B` in SI | 1.380649 × 10⁻²³ | J/K | all temperatures | SI definition (not used directly; eV form above is the course value) |

### 1.2 Deal–Grove oxidation constants

All oxidation rate constants below are for **1 atm total pressure and (111) silicon** unless the
row says otherwise. For **(100)**, `C₂` is divided by 1.68; `B` and `τ` are unchanged
(D04 s16 note under Table 6.2; D04 s17).

| Symbol | Value | Units | Validity range | Source (page/slide/table) |
|---|---:|---|---|---|
| `C₁`, dry O₂ (B) | 7.72 × 10² | μm²/h | 1 atm, (111), 700–1200 °C | D04 s16, Table 6.2 |
| `E₁`, dry O₂ (B) | 1.23 | eV | 1 atm, (111) | D04 s16, Table 6.2 (plot label on s15 reads 1.24 eV) |
| `C₂`, dry O₂ (B/A) | 6.23 × 10⁶ | μm/h | 1 atm, (111), 700–1200 °C | D04 s16, Table 6.2; for (100): `C₂/1.68 = 3.708 × 10⁶ μm/h` |
| `E₂`, dry O₂ (B/A) | 2.0 | eV | 1 atm, (111) | D04 s16, Table 6.2 |
| `C₁`, wet H₂O (B) | 3.86 × 10² | μm²/h | 1 atm, (111), 700–1200 °C | D04 s16, Table 6.2, **H₂O** row |
| `E₁`, wet H₂O (B) | 0.78 | eV | 1 atm, (111) | D04 s16, Table 6.2, H₂O row |
| `C₂`, wet H₂O (B/A) | 1.63 × 10⁸ | μm/h | 1 atm, (111), 700–1200 °C | D04 s16, Table 6.2, H₂O row; for (100): `C₂/1.68 = 9.702 × 10⁷ μm/h` |
| `E₂`, wet H₂O (B/A) | 2.05 | eV | 1 atm, (111) | D04 s16, Table 6.2, H₂O row |
| `C₁`, wet O₂ (95 °C bubbler, alternative ambient) | 2.14 × 10² | μm²/h | 1 atm, (111) | D04 s16, Table 6.2, “Wet O₂” row; not the default wet ambient |
| `E₁`, wet O₂ | 0.71 | eV | 1 atm, (111) | D04 s16, Table 6.2, Wet O₂ row |
| `C₂`, wet O₂ | 8.95 × 10⁷ | μm/h | 1 atm, (111) | D04 s16, Table 6.2, Wet O₂ row; for (100): `C₂/1.68 = 5.327 × 10⁷ μm/h` |
| `E₂`, wet O₂ | 2.05 | eV | 1 atm, (111) | D04 s16, Table 6.2, Wet O₂ row (plot on s15 labels 1.96 eV; use the table value 2.05 eV) |
| `(B/A)₁₁₁ / (B/A)₁₀₀` | 1.68 | — | (111) vs (100), 1 atm | D04 s16 note to Table 6.2; D04 s17 |
| `(B/A)₁₁₀ / (B/A)₁₀₀` | 1.45 | — | (110) vs (100), 1 atm | D04 s16, equation below table |
| `A₁₀₀ / A₁₁₁` | 1.68 | — | follows from `(B/A)₁₁₁ = 1.68(B/A)₁₀₀` with `B` fixed | D04 s16; D04 s19–s20 worked example |
| Si consumed below original interface | 0.44 | fraction of `x_ox` | thermal SiO₂, all T | D04 s6 |
| SiO₂ above original interface | 0.56 | fraction of `x_ox` | thermal SiO₂, all T | D04 s6 |

#### Initial-oxide time shift τ

`τ` is the empirical Deal–Grove time offset for a pre-existing oxide. Values in the deck tables
are **hours**, are for (111) but are orientation-independent (only `C₂` is divided for (100)).
For an arbitrary initial oxide thickness `x_i`, use `τ = (x_i² + A x_i)/B`.

| T (°C) | τ dry O₂ (h) | τ wet H₂O (h) | Source |
|---:|---:|---:|---|
| 1200 | 0.027 | 0 | D04 s13, Table 2 (dry) and Table 1 (wet) |
| 1100 | 0.067 | 0 | D04 s13 |
| 1000 | 0.37 | 0 | D04 s13 |
| 920 | 1.40 | 0 | D04 s13 |
| 800 | 9.0 | — | D04 s13 (wet table stops at 920 °C) |
| 700 | 81.0 | — | D04 s13 |

### 1.3 Dopant diffusion constants

`D = D₀ exp(−E_A / kT)`, with `T` in kelvin and `k = 8.62 × 10⁻⁵ eV/K`.

| Symbol | Value | Units | Validity range | Source (page/slide/table) |
|---|---:|---|---|---|
| `D₀`, B | 1.0 | cm²/s | intrinsic diffusivity fit; `C < n_i`; 600–1200 °C plot | D05 s20, table `D₀`; P Table 7.3, p. 349 |
| `E_A`, B | 3.5 | eV | intrinsic | D05 s20; P Table 7.3 |
| `D₀`, P | 4.70 | cm²/s | intrinsic diffusivity fit; `C < n_i`; 600–1200 °C plot | D05 s20; P Table 7.3 |
| `E_A`, P | 3.68 | eV | intrinsic | D05 s20; P Table 7.3 |
| `D₀`, As | 9.17 | cm²/s | intrinsic diffusivity fit; `C < n_i`; 600–1200 °C plot | D05 s20; P Table 7.3 |
| `E_A`, As | 3.99 | eV | intrinsic | D05 s20; P Table 7.3 |

The same table on D05 s20 also lists, for reference: Si `D₀ = 560 cm²/s, E_A = 4.76 eV`; In
`1.2, 3.5`; Sb `4.58, 3.88`. These are not species in the chosen parameter set.

High-concentration (extrinsic) diffusion, field-enhanced diffusion and polysilicon grain-boundary
diffusion are **outside this intrinsic kernel** (D05 s26–s28).

#### Computed `D(T)` at the sweep temperatures

Using the `D₀/E_A` values above (`k = 8.62 × 10⁻⁵ eV/K`, `T = T°C + 273.15`):

| Species | D (900 °C) | D (1000 °C) | D (1100 °C) | D (1200 °C) | Units |
|---|---:|---:|---:|---:|---|
| B | 9.31 × 10⁻¹⁶ | 1.41 × 10⁻¹⁴ | 1.44 × 10⁻¹³ | 1.07 × 10⁻¹² | cm²/s |
| P | 7.38 × 10⁻¹⁶ | 1.29 × 10⁻¹⁴ | 1.48 × 10⁻¹³ | 1.22 × 10⁻¹² | cm²/s |
| As | 6.71 × 10⁻¹⁷ | 1.49 × 10⁻¹⁵ | 2.10 × 10⁻¹⁴ | 2.07 × 10⁻¹³ | cm²/s |

Cross-check: D05 s23–s24 quotes B at 900 °C = 9.3 × 10⁻¹⁶ and at 1100 °C = 1.43 × 10⁻¹³ cm²/s;
the table reproduces both after rounding. P at 980 °C = 7.5 × 10⁻¹⁵ cm²/s from the vault’s 2023
ICW4 solution is also reproduced (7.53 × 10⁻¹⁵).

#### Solid solubility `C_s` (equilibrium chemical solubility)

Values are from the Plummer Fig. 7.4 curves (P §7.2.1, Fig. 7.4, p. 340; reproduced on D05 s6)
as tabulated on the authoritative course handout Tuttle EE 432/532, slide 14, which cites the same
figure (its footnote gives p. 376; the Plummer chapter 7 text read here places Fig. 7.4 on p. 340 —
same figure, page-number discrepancy noted). Units: atoms cm⁻³. Blanks mean the curve is **not
plotted** at that temperature on Fig. 7.4 — do not invent an extrapolation.

| Species | 800 °C | 900 °C | 1000 °C | 1100 °C | 1200 °C |
|---|---:|---:|---:|---:|---:|
| B | 7.00 × 10¹⁹ | 1.20 × 10²⁰ | 2.00 × 10²⁰ | 2.70 × 10²⁰ | 2.70 × 10²⁰ |
| P | — (curve starts ≈ 860 °C) | 7.00 × 10²⁰ | 1.20 × 10²¹ | 1.30 × 10²¹ | 1.50 × 10²¹ |
| As | — | — | — | 2.00 × 10²¹ | 2.00 × 10²¹ |

Validity: maximum equilibrium **chemical** solubility, 1 atm, silicon; the electrically active
concentration can be lower (D05 s6; especially for As, where inactive As₄V complexes form,
P §7.2.1). The As curve is drawn only from 1100 °C upward on Fig. 7.4, so **no `C_s(As)` is sourced
below 1100 °C**; the tool should mark that input unavailable rather than extrapolate it.

### 1.4 Oxide properties not used by the thermal-budget kernel (for report prose only)

| Symbol | Value | Units | Source |
|---|---:|---|---|
| `ε_r` of SiO₂ | 3.9 | — | D04 s9 |
| Breakdown field | 1–1.5 × 10⁷ | V/cm | D04 s9 |
| Refractive index | 1.46 at 633 nm | — | D04 s9 |
| Density, dry oxide | 2.25 | g/cm³ | D04 s18 |
| Density, wet oxide | 2.15 | g/cm³ | D04 s18 |

## 2. Closed-form expressions and validity ranges

### 2.1 Deal–Grove oxidation

**Master equation** (D04 s11):

`x₀²/B + x₀/(B/A) = t + τ`

Equivalent solution for thickness after time `t`:

`x₀ = (A/2) [ sqrt(1 + 4B(t+τ)/A²) − 1 ]`, with `A = B/(B/A)`.

Solving for time to reach a target thickness `x₀`:

`t = x₀²/B + x₀/(B/A) − τ`.

Asymptotes (D04 s12):
- small `x₀`: `x₀ ≈ (B/A)(t + τ)` — reaction-limited, linear;
- large `x₀`: `x₀ ≈ sqrt(B(t + τ))` — diffusion-limited, parabolic.

Arrhenius rates (D04 s14, s16; P Table 6.2):

`B = C₁ exp(−E₁/kT)`, `B/A = C₂ exp(−E₂/kT)`.

**Orientation correction** (D04 s16–s17; P Table 6.2 note): tabulated `C₂` values are for (111).
For (100): `C₂,100 = C₂,111 / 1.68`; equivalently `(B/A)₁₀₀ = (B/A)₁₁₁ / 1.68` and
`A₁₀₀ = 1.68 A₁₁₁`. `B` and `τ` are unchanged. For (110): `(B/A)₁₁₀ = 1.45 (B/A)₁₀₀`.

**Initial oxide** (D04 s13): `τ = (x_i² + A x_i)/B`. For a multi-leg dry–wet–dry recipe, each leg
uses the previous thickness `x_prev` to find the equivalent time at the new leg’s conditions
(`t_eq = x_prev²/B_new + x_prev/(B/A)_new − τ_new`), then adds the leg time and solves for the new
`x`; the s19–s20 worked cycle is the template.

**Silicon consumption** (D04 s6): `d_Si = 0.44 x_ox` below the original interface;
`0.56 x_ox` of oxide lies above it.

### 2.2 Dopant diffusion

Fick’s second law, constant `D` (D05 s9):

`∂C/∂t = D ∂²C/∂x²`.

Arrhenius diffusivity (D05 s20): `D = D₀ exp(−E_A/kT)`.

**Case I — constant-source predeposition** (D05 s11–s12):

`C(x,t) = C_s erfc( x / (2√(Dt)) )`

`Q = ∫₀^∞ C(x,t) dx = 2 C_s √(Dt/π)`.

At the junction `x = x_j`, `C(x_j,t) = C_B`, so

`C_B/C_s = erfc( x_j / (2√(Dt)) )`, or `x_j = 2√(Dt) erfc⁻¹(C_B/C_s)`.

Valid when the surface concentration is held at `C_s` (solid solubility), the wafer is
semi-infinite (`√(Dt) <<` wafer thickness), `D` is constant/intrinsic, and no dopant is lost.

**Case II — limited-source drive-in** (D05 s15):

`C(x,t) = Q/√(πDt) · exp[ −(x/(2√(Dt)))² ]`

`C(0,t) = Q/√(πDt)`.

Junction condition:

`C_B = C(0,t) exp[−(x_j/(2√(Dt)))²]`

`x_j = 2√(Dt) √( ln( C(0,t)/C_B ) )`.

Valid when the total dose `Q` is fixed, no dopant leaves through the surface, `D` is constant,
and the initial profile is shallow enough to be treated as a surface delta function (for a
two-step process, `√(D₁t₁) << √(D₂t₂)`).

**Two-step predep + drive-in** (D05 s19; valid for `√(D₁t₁) << √(D₂t₂)`):

`C(x,t₁,t₂) = (2C₀₁/π) √(D₁t₁/D₂t₂) · exp[ −(x/(2√(D₂t₂)))² ]`

(equivalently, the Gaussian above with `Q = 2C₀₁√(D₁t₁/π)`).

**Thermal budget** (D05 s22):

`(Dt)_eff = Σ D_i t_i`; at constant `T`, `(Dt)_eff = D(T) Σ t_i`.

The effective diffusion length is `√((Dt)_eff)`. Because `D(T)` is exponential in `1/T`, the
highest-temperature step dominates.

## 3. Rate constants at the sweep temperatures (900–1200 °C)

### 3.1 Computed from the D04 s16 Arrhenius fits, with the 1.68 (100) correction applied

These are the clean continuous-temperature values for the simulator. `B` is the same for (100)
and (111); `(B/A)` and `A = B/(B/A)` are shown for (100).

**Dry O₂**

| T (°C) | B (μm²/h) | (B/A)₁₁₁ (μm/h) | (B/A)₁₀₀ = (B/A)₁₁₁/1.68 (μm/h) | A₁₀₀ = B/(B/A)₁₀₀ (μm) |
|---:|---:|---:|---:|---:|
| 900 | 0.004029 | 0.01604 | 0.009549 | 0.4220 |
| 1000 | 0.01048 | 0.07584 | 0.04514 | 0.2320 |
| 1100 | 0.02369 | 0.2860 | 0.1702 | 0.1392 |
| 1200 | 0.04797 | 0.9004 | 0.5359 | 0.08951 |

**Wet H₂O (H₂O row of Table 6.2)**

| T (°C) | B (μm²/h) | (B/A)₁₁₁ (μm/h) | (B/A)₁₀₀ = (B/A)₁₁₁/1.68 (μm/h) | A₁₀₀ = B/(B/A)₁₀₀ (μm) |
|---:|---:|---:|---:|---:|
| 900 | 0.1725 | 0.2560 | 0.1524 | 1.132 |
| 1000 | 0.3162 | 1.258 | 0.7489 | 0.4221 |
| 1100 | 0.5305 | 4.904 | 2.919 | 0.1817 |
| 1200 | 0.8298 | 15.89 | 9.458 | 0.08773 |

### 3.2 Deck s13 tabulated (111) values, with the 1.68 correction shown

The s13 tables are the values the deck’s own worked examples use. They are **(111)** values;
`(B/A)₁₀₀` and `A₁₀₀` in the last two columns apply the required 1.68 factor.

**Dry oxidation (Table 2, (111))**

| T (°C) | A₁₁₁ (μm) | B (μm²/h) | (B/A)₁₁₁ (μm/h) | τ (h) | A₁₀₀ = 1.68 A₁₁₁ (μm) | (B/A)₁₀₀ = (B/A)₁₁₁/1.68 (μm/h) |
|---:|---:|---:|---:|---:|---:|---:|
| 1200 | 0.040 | 0.045 | 1.12 | 0.027 | 0.0672 | 0.6696 |
| 1100 | 0.090 | 0.027 | 0.30 | 0.067 | 0.1512 | 0.1786 |
| 1000 | 0.165 | 0.0117 | 0.071 | 0.37 | 0.2772 | 0.04221 |
| 920 | 0.235 | 0.0049 | 0.0208 | 1.40 | 0.3948 | 0.01241 |
| 800 | 0.370 | 0.0011 | 0.0030 | 9.0 | 0.6216 | 0.00177 |
| 700 | — | — | 0.00026 | 81.0 | — | — |

**Wet oxidation (Table 1, (111))**

| T (°C) | A₁₁₁ (μm) | B (μm²/h) | (B/A)₁₁₁ (μm/h) | τ (h) | A₁₀₀ = 1.68 A₁₁₁ (μm) | (B/A)₁₀₀ = (B/A)₁₁₁/1.68 (μm/h) |
|---:|---:|---:|---:|---:|---:|---:|
| 1200 | 0.05 | 0.720 | 14.40 | 0 | 0.084 | 8.571 |
| 1100 | 0.11 | 0.510 | 4.64 | 0 | 0.1848 | 2.760 |
| 1000 | 0.226 | 0.287 | 1.27 | 0 | 0.3797 | 0.7559 |
| 920 | 0.50 | 0.203 | 0.406 | 0 | 0.840 | 0.2417 |

The deck’s own worked example (D04 s19–s20) confirms the factor: it uses `A = 0.84 μm` at
920 °C wet and `A = 0.277 μm` at 1000 °C dry, exactly `1.68 × 0.50` and `1.68 × 0.165`.

## 4. Hand-worked numeric cases (arithmetic shown)

### 4.1 Dry oxidation: 100 nm at 1000 °C on (100) → **2.85 h**

From D04 s13 Table 2 (111): `B = 0.0117 μm²/h`, `A₁₁₁ = 0.165 μm`, `τ = 0.37 h`.
Apply the (100) factor: `A₁₀₀ = 1.68 × 0.165 = 0.2772 μm` (the s19 example quotes `0.277 μm`).

`x₀ = 0.1 μm`

`x₀²/B = (0.1)² / 0.0117 = 0.01 / 0.0117 = 0.8547 h`

`x₀ / (B/A)₁₀₀ = x₀ A₁₀₀ / B = 0.1 × 0.2772 / 0.0117 = 2.3692 h`

`t = 0.8547 + 2.3692 − 0.37 = 2.8539 h ≈ 2.85 h`.

Cross-check on (111) (no 1.68): `t = 0.8547 + 0.1 × 0.165/0.0117 − 0.37 = 1.895 h`.
The (100) wafer takes 2.85 h; the (111) wafer takes 1.90 h, because the linear rate constant is
1.68× larger on (111) (D04 s17).

Using the s16 Arrhenius constants instead gives `B = 0.01048`, `(B/A)₁₀₀ = 0.04514`, hence
`t = 0.01/0.01048 + 0.1/0.04514 − 0.37 = 2.80 h`; the 1.7 % difference from 2.85 h is the
s13-table vs Arrhenius-fit rounding discussed in §5.

### 4.2 Wet oxidation: 500 nm at 1100 °C on (100) → **0.67 h**

From D04 s13 Table 1 (111): `B = 0.510 μm²/h`, `A₁₁₁ = 0.11 μm`, `τ = 0`.
Apply the (100) factor: `A₁₀₀ = 1.68 × 0.11 = 0.1848 μm`.

`x₀ = 0.5 μm`

`x₀²/B = 0.25 / 0.510 = 0.4902 h`

`x₀ A₁₀₀ / B = 0.5 × 0.1848 / 0.510 = 0.1812 h`

`t = 0.4902 + 0.1812 − 0 = 0.6714 h ≈ 0.67 h`.

Using the s16 H₂O Arrhenius fit at 1100 °C gives `B = 0.5305`, `(B/A)₁₀₀ = 2.919 μm/h`,
`A₁₀₀ = 0.1817 μm`, hence `t = 0.25/0.5305 + 0.5/2.919 = 0.6426 h`; the s13 table value 0.67 h is
the one reproduced in Digest 04 and the deck.

### 4.3 Arrhenius rate evaluation (expression `B = C₁e^{−E₁/kT}`, `B/A = C₂e^{−E₂/kT}`)

**Dry O₂ at 1000 °C:** `T = 1273.15 K`, `kT = 8.62 × 10⁻⁵ × 1273.15 = 0.10975 eV`.

`E₁/kT = 1.23/0.10975 = 11.208`; `exp(−11.208) = 1.357 × 10⁻⁵`;
`B = 7.72 × 10² × 1.357 × 10⁻⁵ = 0.01048 μm²/h`.

`E₂/kT = 2.0/0.10975 = 18.224`; `exp(−18.224) = 1.217 × 10⁻⁸`;
`(B/A)₁₁₁ = 6.23 × 10⁶ × 1.217 × 10⁻⁸ = 0.07584 μm/h`;
`(B/A)₁₀₀ = 0.07584/1.68 = 0.04514 μm/h`.

**Wet H₂O at 1100 °C:** `T = 1373.15 K`, `kT = 0.11837 eV`.

`E₁/kT = 0.78/0.11837 = 6.590`; `exp(−6.590) = 1.374 × 10⁻³`;
`B = 3.86 × 10² × 1.374 × 10⁻³ = 0.5305 μm²/h`.

`E₂/kT = 2.05/0.11837 = 17.319`; `exp(−17.319) = 3.009 × 10⁻⁸`;
`(B/A)₁₁₁ = 1.63 × 10⁸ × 3.009 × 10⁻⁸ = 4.904 μm/h`;
`(B/A)₁₀₀ = 4.904/1.68 = 2.919 μm/h`.

### 4.4 Initial-oxide τ (expression `τ = (x_i² + A x_i)/B`)

For `x_i = 20 nm = 0.02 μm` dry O₂ at 1000 °C on (100): `A₁₀₀ = 0.2772 μm`, `B = 0.0117 μm²/h`.

`τ = (0.02² + 0.2772 × 0.02)/0.0117 = (0.0004 + 0.005544)/0.0117 = 0.508 h`.

The s13 Table 2 value `τ = 0.37 h` at 1000 °C dry corresponds to `x_i ≈ 15 nm`
(`(0.000225 + 0.2772 × 0.015)/0.0117 = 0.375 h`). Use the tabulated `τ` when the recipe is
expressed as “initial oxide = tabulated τ”; use the formula when the tool is given an explicit
`x_i`.

### 4.5 Silicon consumption (expression `d_Si = 0.44 x_ox`, `0.56 x_ox` above)

For `x_ox = 100 nm`: silicon consumed below the original interface = `0.44 × 100 = 44 nm`;
oxide above the original interface = `0.56 × 100 = 56 nm`; total oxide = `44 + 56 = 100 nm`.
For `x_ox = 500 nm`: `220 nm` consumed, `280 nm` above.

### 4.6 Diffusivity evaluation (`D = D₀ exp(−E_A/kT)`)

For B at 900 °C: `T = 1173.15 K`, `kT = 8.62 × 10⁻⁵ × 1173.15 = 0.10113 eV`,
`E_A/kT = 3.5/0.10113 = 34.610`, `exp(−34.610) = 9.308 × 10⁻¹⁶`,
`D = 1.0 × 9.308 × 10⁻¹⁶ = 9.31 × 10⁻¹⁶ cm²/s`.

For P at 1000 °C: `kT = 0.10975 eV`, `E_A/kT = 3.68/0.10975 = 33.532`,
`exp(−33.532) = 2.736 × 10⁻¹⁵`, `D = 4.70 × 2.736 × 10⁻¹⁵ = 1.29 × 10⁻¹⁴ cm²/s`.

For As at 1000 °C: `E_A/kT = 3.99/0.10975 = 36.357`, `exp(−36.357) = 1.623 × 10⁻¹⁶`,
`D = 9.17 × 1.623 × 10⁻¹⁶ = 1.49 × 10⁻¹⁵ cm²/s`.

(All values match the computed table in §1.3 and the deck’s B values on s23–s24.)

### 4.7 Predeposition: erfc junction + dose (D05 s23–s24 deck example) → **x_j ≈ 41.8 nm, Q ≈ 1.1 × 10¹⁴ cm⁻²**

Example from D05 s23–s24 (boron into n-type silicon, **not** the current ICW #4 — see §5):
`C₀ = C_s = 1.3 × 10²⁰ cm⁻³`, `C_B = 1 × 10¹⁶ cm⁻³`, `D = 9.3 × 10⁻¹⁶ cm²/s` at 900 °C,
`t = 10 min = 600 s`.

Diffusion length:

`√(Dt) = √(9.3 × 10⁻¹⁶ × 600) = √(5.58 × 10⁻¹³) = 7.47 × 10⁻⁷ cm`

`2√(Dt) = 1.494 × 10⁻⁶ cm = 14.94 nm`.

Junction condition `C_B/C_s = erfc(x_j/(2√(Dt)))`:

`1 × 10¹⁶ / 1.3 × 10²⁰ = 7.692 × 10⁻⁵`.

The deck writes `erfc(2.8) = 7.7 × 10⁻⁵` and takes `u = 2.8`; the exact inverse of `7.692 × 10⁻⁵`
is `u = 2.796` (and `erfc(2.8) = 7.50 × 10⁻⁵`). Either gives the same rounded junction depth:

`x_j = 2.796 × 14.94 nm = 41.8 nm` (with `u = 2.8`: `41.8 nm`).

Dose:

`Q = 2 C_s √(Dt/π) = 2 × 1.3 × 10²⁰ × √(5.58 × 10⁻¹³/π)`
`= 2.6 × 10²⁰ × 4.214 × 10⁻⁷ = 1.096 × 10¹⁴ ≈ 1.1 × 10¹⁴ cm⁻²`.

### 4.8 Drive-in: Gaussian with inherited Q (D05 s24) → **x_j ≈ 1.076 μm**

Same example continued: `Q = 1.1 × 10¹⁴ cm⁻²`, `D₂ = 1.43 × 10⁻¹³ cm²/s` at 1100 °C,
`t₂ = 60 min = 3600 s`, `C_B = 1 × 10¹⁶ cm⁻³`.

`D₂t₂ = 1.43 × 10⁻¹³ × 3600 = 5.148 × 10⁻¹⁰ cm²`

`2√(D₂t₂) = 2 × 2.269 × 10⁻⁵ = 4.538 × 10⁻⁵ cm = 453.8 nm`.

Surface concentration:

`C(0,t₂) = Q/√(π D₂t₂) = 1.1 × 10¹⁴ / √(π × 5.148 × 10⁻¹⁰)`
`= 1.1 × 10¹⁴ / 4.021 × 10⁻⁵ = 2.74 × 10¹⁸ cm⁻³`.

Junction condition `C_B = C(0,t₂) exp[−(x_j/2√(D₂t₂))²]`:

`C(0)/C_B = 2.74 × 10¹⁸ / 1 × 10¹⁶ = 274`

`ln(274) = 5.613`, `√5.613 = 2.369`

`x_j = 4.538 × 10⁻⁵ cm × 2.369 = 1.075 × 10⁻⁴ cm = 1.075 μm ≈ 1.076 μm` (deck rounds to
1.076 μm).

Cross-check with the combined two-step prefactor on D05 s19:

`(2C₀₁/π) √(D₁t₁/D₂t₂) = (2 × 1.3 × 10²⁰/π) × √(5.58 × 10⁻¹³/5.148 × 10⁻¹⁰)`
`= 8.276 × 10¹⁹ × 0.03292 = 2.725 × 10¹⁸ cm⁻³`, the same `C(0)`.

Validity check: `√(D₁t₁)/√(D₂t₂) = 7.47 × 10⁻⁷ / 2.269 × 10⁻⁵ = 0.0329 << 1`, so the
delta-doping/Gaussian drive-in is valid.

### 4.9 Thermal budget (expression `√((Dt)_eff)`, `(Dt)_eff = Σ D_i t_i`)

Take the same two steps for boron: 900 °C for 600 s, then 1100 °C for 3600 s.

`D₁t₁ = 9.3 × 10⁻¹⁶ × 600 = 5.58 × 10⁻¹³ cm²`

`D₂t₂ = 1.43 × 10⁻¹³ × 3600 = 5.148 × 10⁻¹⁰ cm²`

`(Dt)_eff = 5.58 × 10⁻¹³ + 5.148 × 10⁻¹⁰ = 5.154 × 10⁻¹⁰ cm²`

`√((Dt)_eff) = √(5.154 × 10⁻¹⁰) = 2.270 × 10⁻⁵ cm = 227 nm`.

The 1100 °C step contributes `5.148 × 10⁻¹⁰ / 5.154 × 10⁻¹⁰ = 99.9 %` of the budget — the
highest-temperature step dominates, as D05 s22 states.

### 4.10 One admissible ICW #4 design (current 2026 problem; no official answer key)

ICW #4 asks for a phosphorus predep into boron-doped silicon with `C_B = 2 × 10¹⁴ cm⁻³`,
`Q = 1 × 10¹⁵ cm⁻²`, `T_max = 1175 °C`; the student chooses temperature and time. One systematic
solution (not the unique solution) is:

**Predep at 900 °C.** From the solid-solubility table, `C_s(P, 900 °C) = 7.00 × 10²⁰ cm⁻³`.
From `D₀/E_A`, `D_P(900 °C) = 7.38 × 10⁻¹⁶ cm²/s`. Solve `Q = 2 C_s √(Dt/π)` for `t`:

`Q/(2C_s) = 1 × 10¹⁵ / (1.4 × 10²¹) = 7.143 × 10⁻⁷ cm`

`√(Dt/π) = 7.143 × 10⁻⁷ cm`, `Dt = π (7.143 × 10⁻⁷)² = 1.603 × 10⁻¹² cm²`

`t = 1.603 × 10⁻¹² / 7.38 × 10⁻¹⁶ = 2172 s = 36.2 min`.

Predep junction: `C_B/C_s = 2 × 10¹⁴ / 7 × 10²⁰ = 2.857 × 10⁻⁷ = erfc(u)`, giving `u = 3.629`;
`2√(Dt) = 2 × 1.266 × 10⁻⁶ = 2.532 × 10⁻⁶ cm = 25.32 nm`;

`x_j,pre = 3.629 × 25.32 nm = 91.9 nm`.

**Drive-in at 1150 °C.** `D_P(1150 °C) = 4.70 exp(−3.68/(8.62 × 10⁻⁵ × 1423.15)) = 4.41 × 10⁻¹³ cm²/s`.
Solve the Gaussian junction condition for `x_j = 2000 nm = 2 × 10⁻⁴ cm` with `Q = 1 × 10¹⁵ cm⁻²`:

`x_j = 2√(D₂t₂) √( ln( Q/(√(πD₂t₂) C_B) ) )`.

Numerical solution: `t₂ = 1979 s = 0.550 h = 33.0 min`; then
`2√(D₂t₂) = 5.906 × 10⁻⁵ cm = 590.6 nm`, `C(0) = Q/√(πD₂t₂) = 1.91 × 10¹⁹ cm⁻³`, and
`2√(D₂t₂) √(ln(1.91 × 10¹⁹/2 × 10¹⁴)) = 2000 nm` by construction.

Validity: `√(D₁t₁)/√(D₂t₂) = 0.043 << 1`, so the drive-in delta-source approximation is valid.
This design uses `C_s(P, 900 °C)` from the solid-solubility table, not an invented value.

## 5. Discrepancies, traps and gaps

1. **Digest 05 combined-equation typo.** Digest 05 writes `C(x,t₁,t₂) = (2C₀₁/√π)√(D₁t₁/D₂t₂) exp[...]`.
   The slide itself (D05 s19, yellow box) has `(2C₀₁/π)√(D₁t₁/D₂t₂) exp[...]`. The `π` in the
   denominator is the correct substitution of `Q = 2C₀₁√(D₁t₁/π)` into `Q/√(πD₂t₂)`; use the
   slide form. Numeric check in §4.8 agrees with the slide value `2.74 × 10¹⁸ cm⁻³`.
2. **Deck example C_s(B, 900 °C).** D05 s23 quotes `C₀ = 1.3 × 10²⁰ cm⁻³` “from slide 6”; the
   Plummer Fig. 7.4 tabulation gives `1.20 × 10²⁰ cm⁻³` at 900 °C. The deck’s 41.8 nm and
   `1.1 × 10¹⁴ cm⁻²` are reproduced with `1.3 × 10²⁰`; with `1.2 × 10²⁰` the same procedure gives
   `u = 2.782`, `x_j = 41.6 nm`, `Q = 1.01 × 10¹⁴ cm⁻²`. Choose one explicitly in the simulator:
   use the Fig. 7.4 table for the parameter set, or the deck value when reproducing the deck
   check; do not mix them in one sweep.
3. **s13 tables vs s16 Arrhenius fits.** The s13 (111) tables and the s16 Arrhenius constants do
   not agree exactly (≈5–15 % at some temperatures). The deck’s own worked examples use s13; the
   continuous-T sweep should use s16 (`B = C₁ exp(−E₁/kT)`, `B/A = C₂ exp(−E₂/kT)` with
   `C₂,100 = C₂,111/1.68`). The hand checks in §4.1–4.2 use s13 so they reproduce 2.85 h and
   0.67 h.
4. **s16 table vs plot labels.** D04 s15 labels wet `E₂ = 1.96 eV` and dry `E₁ = 1.24 eV`;
   s16 Table 6.2 gives wet `E₂ = 2.05 eV` and dry `E₁ = 1.23 eV`. The table values are used in §3.
5. **erfc(2.8) rounding.** D05 s23 writes `erfc(2.8) = 7.7 × 10⁻⁵`; the exact value is
   `7.50 × 10⁻⁵`, and the inverse of `7.692 × 10⁻⁵` is `2.796`. The rounded root 2.8 is what the
   deck uses; the resulting `x_j` is 41.8 nm either way.
6. **As solid solubility below 1100 °C is not sourced.** Fig. 7.4 plots the As curve only from
   1100 °C; the table has no As entries at 900 or 1000 °C. An As predep at those temperatures has
   no sourced `C_s`; mark the input unavailable or restrict As predep to 1100–1200 °C.
7. **Plummer page access.** The authors’ PDF download form at
   `plummergriffinbook.stanford.edu/previous_book` is reCAPTCHA-gated; the official PDF was not
   opened. Plummer chapter 7 text and the authors’ chapter slide decks were read instead, and the
   page for Fig. 7.4 (p. 340) was checked there. The Tuttle handout’s footnote gives p. 376 for
   the same figure; page numbering differs between copies. Table 6.2 is reproduced verbatim on
   D04 s16. Nothing above is invented from a page that was not reached.
8. **ICW #4 vs the 41.8 nm / 1.1 × 10¹⁴ / 1.076 μm numbers.** Those three numbers are the
   **D05 s23–s24 boron-in-n-silicon worked example** (`C_B = 1 × 10¹⁶ cm⁻³`, `C_s = 1.3 × 10²⁰ cm⁻³`,
   `900 °C/10 min` predep, `1100 °C/60 min` drive-in). They are not the current ICW #4, whose
   problem is phosphorus into `C_B = 2 × 10¹⁴ cm⁻³` with `Q = 1 × 10¹⁵ cm⁻²` and no answer key in
   the vault. Section 4.10 gives one admissible ICW #4 design using the sourced P constants.
