# CHANGELOG — Assignment 6 (`microscopesim`)

Revision log addressing expert review tasks **T1–T13** and hard rules **R1–R5** on branch `ms/a6-review-fixes`.

## T1. Resolution Definitions vs. Condenser Coherence Ratio
- **Before:** Table 1 and readouts reported only the matched-condenser Abbe limit $d_{\text{Abbe}} = \lambda/(2\,\text{NA})$ (`1.100, 0.550, 0.275 µm`) despite using $\text{NA}_c = 0.45\,\text{NA}_o$, and did not clarify that Rayleigh $0.61\lambda/\text{NA}$ applies to self-luminous incoherent point sources.
- **After:** Added `effective_abbe_resolution_um` = $\lambda / (\text{NA}_o + \text{NA}_c) = \lambda / (1.45\,\text{NA})$ (`1.517, 0.759, 0.379 µm` at 550 nm for NA `0.25, 0.50, 1.00`) alongside $d_{\text{Abbe}}(\sigma=1)$ and self-luminous Rayleigh in Table 2, CLI, GUI, docstrings, and tests. Added condenser-ratio study ($\sigma \in \{0.25, 0.45, 0.70, 1.00\}$, Fig. 5): $C_M$ drops from `0.915` ($\sigma=0.25$) → `0.909` ($\sigma=0.45$) → `0.865` ($\sigma=0.70$) → `0.660` ($\sigma=1.00$), justifying $\sigma = 0.45$ for unstained transparent phase spheres vs. the 70–80% rule of thumb for absorbing specimens `[15]`.

## T2. Macroscopic-Defocus Model Attribution
- **Before:** Attributed the large-defocus Gaussian OTF to Stokseth (1969) and called the dilution factor `(R_cap^2 + a^2)/(R_coc^2 + a^2)` "flux-conserving".
- **After:** Accurately described the Gaussian OTF ($\sigma_{\text{blur}} = R_{\text{extra}}/2$) as a **variance-matched Gaussian approximation of a uniform geometric blur disk** (citing Stokseth `[8]` only for his empirical defocused-OTF work), and honestly labeled `(R_cap^2 + a^2)/(R_coc^2 + a^2)` as a **heuristic FOV-loss attenuation factor** (not flux-conserving). Added $\sigma_{\text{ext}}$ vs. $|z - z_0|$ over `[0, 5 cm]` in Fig. 7(b).

## T3. Ball-Lens Focus Comparison
- **Before:** Compared simulated peak only against thin-phase-screen $f_{\text{thin}} = 6.39\ \mu\text{m}$ and claimed it "matches real bright-field microscopy".
- **After:** Added `paraxial_ball_lens_efl_um` ($f_{\text{EFL}} = n_p R / (2(n_p - n_m)) = 7.64\ \mu\text{m}$) and `paraxial_ball_lens_bfl_um` ($f_{\text{BFL}} = f_{\text{EFL}} - R = 5.14\ \mu\text{m}$), compared all three against the simulated 550 nm peak (`+4.0 µm`, opaque disk `0.0 µm`) in Section 3.5 & Fig. 8, explained the discrepancy via thin-screen approximation + positive spherical aberration, and removed the unsupported claim.

## T4. Photopic Luminance & Extinction Efficiency
- **Before:** `luminance` used an unweighted 7-band mean; Fig. 4 legend (`11.83 µm²`) differed from Table 1 (`11.82 µm²`); Table 1 caption implied $\lambda_{\text{ref}} = 550\text{ nm}$ applied to all columns.
- **After:** Switched `luminance` to **Planck × CIE $\bar{y}(\lambda)$ photopic weights** (`photopic_luminance_weights`), added dimensionless extinction efficiency $Q = \sigma_{\text{ext}}/(\pi a^2)$ (at 40x, $n_p=1.59$: NA 0.25 `18.65 µm² [Q=0.950]`, NA 0.50 `11.76 µm² [Q=0.599]`, NA 1.00 `6.41 µm² [Q=0.327]`), matched Fig. 4 legend identically to Table 2 via `computed_results.json`, and fixed Table 2 caption.

## T5. Focus-Curve Quantification (FWHM vs. DOF)
- **Before:** Claimed $1/\text{NA}^2$ DOF scaling without measuring simulated FWHM or explaining kinks in Fig. 6(a).
- **After:** Measured focus-sharpness FWHM on a `1.0 µm` $\Delta z$ grid (`29.68, 10.02, 4.98 µm` for NA `0.25, 0.50, 1.00`), tabulated alongside paraxial DOF (`11.70, 2.93, 0.73 µm`) and non-paraxial DOF (`11.60, 2.82, 0.61 µm`), fitted empirical scaling $\text{FWHM} \propto \text{NA}^{-1.29}$, and documented the wave-to-geometric cap transition $\Delta z_{\text{cap}}$ (`43.26, 20.41, 7.26 µm`).

## T6. Contrast Dip Near $n_p = 1.50\text{–}1.53$
- **Before:** Asserted phase-interference cause without plotting extrema or central phase.
- **After:** Added Fig. 6(b) plotting $I_{\max}$, $I_{\min}$, and $I(0,0)$ vs. $n_p$ with a top axis showing central phase delay $\Delta\phi(0)/(2\pi) = 9.091(n_p - 1.33)$ waves at 550 nm, directly demonstrating the drop in $I_{\max}$ / $I(0,0)$ and rise in $I_{\min}$ near 1.5–1.8 waves.

## T7. Independent Validation (Bohren–Huffman Mie, Edge Spread, Airy Zero)
- **Before:** No external electromagnetic or analytical PSF benchmark.
- **After:** Added `microscopesim/mie.py` implementing exact Bohren–Huffman BHMIE `[4, 9]` and anomalous-diffraction $Q_{\text{ext}}^{\text{ADA}}(\rho)$ (at $n_p=1.59$: $x = 37.98$, $\rho = 14.85$, polychromatic $Q_{\text{ext}}^{\text{Mie}} = 1.986$, $Q_{\text{ext}}^{\text{ADA}} = 1.852$ vs. finite-NA simulator $Q = 0.950, 0.599, 0.327$, Fig. 9a); added 10%–90% edge-spread NA scaling test (`0.839, 0.419, 0.211 µm`, ratios `2.00x`); added coherent pinhole Airy first-zero test (`0.675 µm` vs. theoretical `0.671 µm`).

## T8. Numerical-Claims Audit (`complex128` & Convergence)
- **Before:** FFT path used `complex64` with default `rtol=1e-5` in `allclose`; Table 2 had only 1x→2x and 37→69 rows (`20x/NA 1.00` at `1.59%`).
- **After:** Restored full double precision (`complex128`) in `optics.py`; verified `C_4v` orbit equivalence with strict `rtol=0.0, atol=1e-12` (measured `max |ΔI| = 1.78e-15`); added `2x → 4x` grid refinement (`0.07%` on $C_M$, `0.10%` on $\sigma_{\text{ext}}$ at 40x NA 0.50) and `69 → 121` condenser points (`0.26%`) to Table 4, while honestly reporting `1.41%` for `20x/NA 1.00` (`1x → 2x`).

## T9. Dispersion & Color-Rendering Disclosure
- **After:** Explicitly disclosed in Section 2.1 and Table 5 that wavelength dispersion is neglected ($n_m = 1.33$, constant $n_p$), that `warm_tint_strength = 0.28` and `background_level = 0.88` are display rendering choices, and that real tungsten filaments are gray bodies often used with color-balancing filters.

## T10. Camera, Sampling & Snell Deflection Comparison
- **After:** Renamed `"scientific CMOS"` → `"CMOS camera"` (3.45 µm industrial CMOS pitch); added `Camera-limited` vs. `Optics-limited` regime column to Table 2; documented central-ROI embedding at 5x/20x, shot-noise assumption `12,000*(NA/0.5)^2`, and omitted read noise/QE/fill factor; put `snell_deflection_angle_rad` to active use in `cutoff_radius_comparison` and Fig. 9(b).

## T11–T13. Verified References, Unicode Typography, Single Source of Truth & QA
- Verified all 16 kept references live via Crossref/publisher pages and dropped 3 unverifiable entries (`references_verification.md`).
- Replaced ASCII pseudo-notation with full Unicode typography (`µm`, `λ`, `σ_ext`, `Δ`, `→`, `√`, `≤`, `Köhler`, `17 December 2026`), numbered all equations `(1)–(10)` and citations `[1]–[16]`, added Abstract, Whiteboard Traceability Table, Assumptions & Limitations Table, Code Availability, and AI-Tool Disclosure.
- Built single-source `report/make_report.py` (`computed_results.json` → figures → PDF) and automated `report/qa_check.py` (`qa_report.md`: 0 Turkish chars/words in PDF & source, 16/16 citation coverage, 0 missing computed numbers, 0 missing glyphs).
