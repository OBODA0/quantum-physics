---
effort: p2-fabrication
issue: 145
status: inventory
created: 2026-12-12
---

# Project II — long list of simulation topics

The brief's only constraint is relevance to the capsule (syllabus: "a simulation tool related to the course
materials"). This file is an **inventory, not a shortlist**: nothing here is ranked or recommended, and a
topic is listed even when it is later ruled out, with the reason recorded.

Columns are the ones issue #145 set. `Data we hold` names the source that supplies the constants, or
`none`. `Plummer` means Plummer, Deal & Griffin, *Silicon VLSI Technology* (Prentice Hall, 2000), free from
the authors at `plummergriffinbook.stanford.edu/previous_book` — the instructor's own reference for this
half; a section number is written only where it has been checked, otherwise `§TBC`.

## A. Fabrication — process physics

| # | Topic | Tool computes | Model | Data we hold | Build | Hand check | Params | Risk |
|---|---|---|---|---|---|---|---|---|
| A1 | Thermal oxidation, single step | oxide thickness x₀ after (T, t, ambient); µm | Deal–Grove `x₀²/B + x₀/(B/A) = t+τ` | Deck 04 s13/s16 tables; Digest 04; Plummer §TBC | S | strong | 5 (T, t, dry/wet, orientation, τ) | tables are (111); the ×1.68 orientation factor must be applied or every number is wrong |
| A2 | Dry/wet/dry oxidation cycle | thickness after a 3-leg recipe; µm | Deal–Grove applied leg-wise | same as A1 | S | strong | 4 (3 legs + T) | none material |
| A3 | Oxidation with the Si-consumption split | consumed Si and final surface position; nm | 0.44 x₀ / 0.56 x₀ geometry | Deck 04 s6; Digest 04 | S | strong | 3 | trivial physics, so the report needs A1 alongside it |
| A4 | Pressure-enhanced oxidation | x₀ vs pressure at fixed T | Deal–Grove with P dependence in B and B/A | `none` — deck gives 1 atm only | M | weak | 3 | the pressure coefficients are not in any source we hold |
| A5 | Predeposition (constant source) | surface concentration, dose Q, junction depth; cm⁻³, cm⁻², nm | `erfc(x/2√Dt)`, `Q = 2C₀√(Dt)/√π` | Deck 05 s11–s13; Digest 05 (D₀/E_A, erfc table) | S | strong | 4 (T, t, C_s, C_B) | solid-solubility limit C_s must be right at each T |
| A6 | Drive-in (limited source) | concentration profile, Q remaining, x_j; cm⁻³, nm | Gaussian `C = Q/√(πDt)·exp(−x²/4Dt)` | Deck 05 s15–s19; Digest 05 | S | strong | 4 (T, t, Q, C_B) | junction needs the log-scale crossing of C_B |
| A7 | Two-step predep + drive-in | final x_j and surface concentration; nm, cm⁻³ | combined solution (deck 05 s19) | Deck 05 s19; ICW #4 (100/100) | S | strong | 5 | the drive-in must inherit Q, not re-specify C_s |
| A8 | Implant profile (Gaussian) | R_p, ΔR_p, C(x), x_j; nm, cm⁻³ | Gaussian with moments; `C_p = 0.4Q/ΔR_p` | Deck 05 s44–s52; Plummer §TBC | M | strong | 5 (energy, dose, ion, C_B, anneal) | moment tables per ion/energy are the whole data risk |
| A9 | Implant through a masking layer | transmitted profile after a poly or oxide layer | energy loss + Gaussian truncation | `none` — deck 05 s53–s54 has one worked case only | M | weak | 4 | needs stopping-power data we do not hold |
| A10 | Channeling vs tilt angle | profile tail depth vs tilt; nm | parametric tail (requires a channeling model) | `none` | L | none | 3 | no source in the vault; would be invented physics |
| A11 | Thermal budget accumulation over a flow | final x_j after N thermal steps; nm | successive `√(Dt)` accumulation | Deck 01 s11; Deck 05 | M | strong | 4 (step list, T, t, D model) | each step's D must use the same model or the accumulation is apples/oranges |
| A12 | Dopant dose loss to a growing oxide | dose removed vs oxidation time | segregation coefficient at the interface | `none` | L | none | 3 | segregation data absent |
| A13 | Masked oxidation / LOCOS bird's beak | 2-D oxide profile, beak length; nm | needs 2-D diffusion-reaction (FEM) | Deck 01 s8 gives the intent, no model | L | none | 3 | no closed form; a solver is a different project |
| A14 | Resist contrast and dose-to-clear | remaining resist thickness vs dose; nm | parametric dissolution-rate model, γ | Deck 03 s26 (γ), s25 (sensitivity) | M | weak | 4 | γ is given as 2–3 with no curve; the model would be invented |
| A15 | Resolution and depth of focus tradeoff | R and DOF vs λ, NA, k₁, k₂; nm, µm | `R = k₁λ/NA`, `DOF = ±k₂λ/NA²` | Digest 03; Deck 03 s17–s22 | S | strong | 5 | too thin alone; needs A16 beside it |
| A16 | Aerial image and printed CD | intensity profile, CD vs defocus and dose; nm | scalar diffraction + threshold resist | Deck 03 s19/s23 (MTF), Plummer §TBC | M | strong | 6 (λ, NA, pitch, defocus, dose, PSM) | resist threshold constants are not in the deck |
| A17 | PSM / immersion / wavelength comparison | usable k₁ and best R per option; nm | `d_PSM = λ/2(n−1)`, NA with n_water = 1.44 | Deck 03 s33–s36 | S | strong | 4 | mostly algebra; needs A16 for the picture |
| A18 | ALD saturation and cycle count | thickness vs cycles, growth per cycle; nm | linear GPC with a saturation knee | `none` — deck 06 has the concept, no numbers | M | strong | 3 | GPC values must be sourced or the plot is fiction |
| A19 | CVD step coverage over a trench | film thickness profile vs aspect ratio | sticking-coefficient / mean-free-path transport | Deck 06 (no digest yet) | L | weak | 4 | no closed form; needs a 2-D transport model |
| A20 | Sputter thickness uniformity | thickness map across a wafer; nm | geometry of target–substrate solid angle | `none` | M | weak | 3 | geometry-only, thin physics |
| A21 | Oxidation-induced stress and wafer bow | stress and bow vs oxide thickness; MPa, µm | Stoney equation | Deck 04 has ε_r only; Plummer §TBC | S | strong | 4 | needs E and ν of Si, sourced |
| A22 | Wet vs dry etch profile | undercut and sidewall angle vs anisotropy | parametric isotropic/anisotropic rate model | `none` — etching deck not posted (week 8) | M | weak | 4 | no deck, no data |
| A23 | Etch selectivity and over-etch budget | remaining mask and layer thickness vs time; nm | rate ratios, endpoint margin | `none` | M | strong | 4 | rates must be sourced |
| A24 | CMP removal and dishing | removed thickness vs pressure and speed; nm | Preston equation | `none` | M | weak | 3 | Preston constants unavailable |
| A25 | Process cost vs mask count | cost and cycle time vs number of lithography steps | linear cost model | Deck 03 s4 (cost scales with steps); Deck 01 (15 masks) | S | strong | 3 | engineering-economics, not physics; weak as a physics project |
| A26 | Crystal orientation and surface atom density | atoms/cm² per plane, channel direction | Miller-index geometry | Deck 02; Digest 02 | S | strong | 3 | geometry only; better as a limb of another topic |
| A27 | Silicide sheet resistance | R_s vs silicide thickness and linewidth; Ω/□ | parallel-resistor model | `none` | S | strong | 3 | data on ρ per phase needed |
| A28 | Interconnect RC delay vs scaling | delay and cross-talk vs node; ps | R = ρL/A, C from geometry | Deck 00 scaling numbers; Plummer §TBC | S | strong | 4 | needs ρ and k per technology generation |
| A29 | Defect density and yield vs die area | yield vs area and D₀; % | Poisson and negative-binomial yield models | `none` | S | strong | 3 | statistics, not device physics; may not fit "simulation tool" |
| A30 | MOSFET threshold roll-off (charge sharing) | V_th vs L and oxide thickness; V | charge-sharing analytic model | Deck 00/01; Plummer §TBC | M | strong | 4 | the analytic form varies by textbook; must pick one and say why |
| A31 | Subthreshold swing vs oxide thickness and T | S vs t_ox, T; mV/dec | `S = (kT/q)ln10(1 + C_d/C_ox)` | Plummer §TBC; lecture decks give the concept | S | strong | 4 | C_d model must be stated |
| A32 | Scaling: constant field vs constant voltage | delay, power, energy-delay vs node; ps, mW, fJ | scaling tables + RC + CV | Deck 00; Dennard 1974 (in `Fab/References/`) | S | strong | 4 | the 1974 paper's assumptions must be quoted, not paraphrased |
| A33 | Thermal oxidation uniformity in a furnace | thickness spread across a load | gas-depletion 1-D model | `none` | L | none | 3 | no data |

## B. Devices and structures

| # | Topic | Tool computes | Model | Data we hold | Build | Hand check | Params | Risk |
|---|---|---|---|---|---|---|---|---|
| B1 | Cantilever resonance and mass sensing | f₀ vs geometry and added mass; kHz | `f₀ = (1/2π)√(k/m)`, `k = 3EI/L³` | Deck 09 not posted; standard beam theory | S | strong | 5 (L, w, t, E, Δm) | MEMS deck is future material; need E, ρ per material |
| B2 | Capillary stiction of a released cantilever | detachment length vs humidity and gap; µm | capillary force vs elastic restoring force | `none` | M | strong | 4 | surface-tension numbers must be sourced |
| B3 | Piezoresistive cantilever sensitivity | ΔR/R vs stress and doping; — | gauge factor × stress | `none` | M | weak | 4 | gauge factors per orientation absent |
| B4 | Microhotplate thermal profile | temperature vs position and power; °C, mW | 1-D fin/beam conduction | `none` | M | strong | 4 | needs k and convection coefficient |
| B5 | Bulk micromachining etch profile | cavity shape vs mask and time; µm | KOH anisotropic rate ratios | `none` | M | weak | 3 | rates absent |
| B6 | Thin-film transistor transfer curve | I_D vs V_G; A | gradual-channel square-law | `none` | M | strong | 5 | mobility/threshold data per material absent |
| B7 | Single-diode solar cell | J–V, V_oc, J_sc, FF vs E_g and illumination | Shockley diode + photocurrent | `none` (W11–12 material only) | M | strong | 5 | J₀ per material must be sourced |
| B8 | LED efficiency vs current | external efficiency vs J; % | ABC recombination model | `none` | M | weak | 4 | A, B, C coefficients absent |
| B9 | FinFET vs planar electrostatic control | subthreshold swing and DIBL vs fin width; mV/dec, mV/V | 1-D Poisson in the fin | `none` — beyond the deck | L | weak | 4 | beyond the course; heavy to justify |

## C. Quantum and nanoscale

| # | Topic | Tool computes | Model | Data we hold | Build | Hand check | Params | Risk |
|---|---|---|---|---|---|---|---|---|
| C1 | Quantum well density of states | E_n, DOS vs energy; eV, states/eV·cm³ | infinite and finite well + 2-D DOS | Quantum index `00 Quantum index`, W3/W4 sheets | S | strong | 4 (L, m*, depth, T) | finite-well solutions need a numerical root; keep the infinite case as the hand check |
| C2 | Quantum dot band gap vs radius | E_g(R) and PL peak; eV, nm | Brus equation (effective-mass) | Quantum index; Plummer free; **overlaps Project I's carbon dots** | S | strong | 4 (R, m*, ε, E_g,bulk) | adjacency to Project I: same material class, different question — must be declared, not hidden |
| C3 | Rectangular barrier tunnelling | transmission T vs E and barrier width; — | closed-form T(E) for a rectangular barrier | W4 sheet; standard | S | strong | 4 (V₀, a, E, m*) | none |
| C4 | WKB tunnelling, arbitrary barrier | T vs shape and field | WKB integral | `none` | M | weak | 3 | the integral needs a stated shape; only triangular is textbook-clean |
| C5 | Resonant tunnelling diode | I–V with negative differential resistance | transmission through a double barrier | `none` | L | weak | 3 | self-consistent charge is a different project |
| C6 | Nanowire band structure and DOS | subbands and 1-D DOS; eV | cylindrical well | Quantum index (W6) | M | strong | 4 | Bessel roots for a hard wall, or infinite-well approximation |
| C7 | Phonon dispersion, diatomic chain | ω(k), acoustic and optical branches; THz | mass-spring chain, Born–von Kármán | W7 sheet | S | strong | 4 (m₁, m₂, K, a) | none |
| C8 | Debye heat capacity vs temperature | C_v(T); J/mol·K | Debye integral with Θ_D | W7 sheet | S | strong | 3 (Θ_D, T range, atoms) | Θ_D per material must be sourced |
| C9 | van der Waals / Hamaker force between surfaces | force vs separation; nN | Hamaker with combining rule | Assignment 4's physics — **avoid duplication** | S | strong | 4 | overlaps the AFM assignment; list only as a limb |
| C10 | Nanoparticle plasmon resonance | extinction vs wavelength and size; — | Mie (full) or Drude (quasi-static) | `none` | M | strong | 5 (R, n_medium, ε_∞, λ_p, γ) | Mie needs `scipy.special`; Drude alone is a crude but honest version |
| C11 | Bragg mirror / 1-D photonic crystal | reflectance vs period and index contrast; — | transfer-matrix method | `none` | S | strong | 4 (n₁, n₂, d, N) | none material |
| C12 | Waveguide mode confinement | effective index and confinement vs core size; — | slab waveguide eigenvalue equation | `none` | M | strong | 4 (n_core, n_clad, t, λ) | transcendental root-finding; must show convergence |
| C13 | FRET efficiency vs distance | E vs r; — | `E = R₀⁶/(R₀⁶+r⁶)` | `none` | S | strong | 3 | trivial algebra; thin as a project |
| C14 | Blackbody and photoelectric threshold | spectral radiance, stopping potential; W/m²/nm, V | Planck + Einstein | W1/W2 sheets | S | strong | 4 | classical/quantum survey material, may read as too basic |
| C15 | Quantum dot PL with size dispersion | ensemble spectrum vs σ; nm | Brus + log-normal ensemble average | overlap with Project I; `none` for constants | M | strong | 4 | same overlap risk as C2 |

## D. Integration topics (a whole flow, not one step)

| # | Topic | Tool computes | Model | Data we hold | Build | Hand check | Params | Risk |
|---|---|---|---|---|---|---|---|---|
| D1 | Thermal-budget simulator across a CMOS flow | oxide thicknesses and junction depths after a 15-mask flow | A1 + A5/A6 + A11 chained | Decks 01/04/05, digests, ICW #4 | M | strong | 6+ | scope creep: each step must stay closed-form or the build blows up |
| D2 | Lithography-limited node projector | minimum feature and DOF per technology generation | A15/A17 chained over the wavelength table | Deck 03 wavelength table; Digest 03 | S | strong | 5 | largely a table walk |
| D3 | Process-window / yield tradeoff | usable focus-exposure window vs k₁ | A16 + a simple yield criterion | Deck 03 | M | weak | 4 | the yield criterion would be invented |
| D4 | Cost-of-ownership model | cost per wafer vs steps, throughput, uptime | parametric cost model | `none` | S | strong | 4 | economics, not physics |

## E. Ruled out, with the reason

| Row | Why it is not a Project II topic |
|---|---|
| A4, A10, A12, A19, A22, A23, A24, B2–B5, B8 | no source we hold supplies the constants; the tool would be inventing physics |
| A13, C5, B9 | need a 2-D or self-consistent solver — a different project, and a week is not enough |
| A25, A29, D4 | engineering economics or statistics, not device physics; the "physical model" section would be thin |
| C2, C15 | adjacent to Project I's carbon dots; legal, but the two efforts would share material and the paper has priority |
| PL spectrometer, XRD diffractometer, DLS sizer, AFM topography | **excluded — assignments 1–4**: separately graded, already built |

## What this list does not do

It does not rank. Picking is issue #66, and the ranking needs one thing this inventory cannot supply: which
topic the two of you can defend in a week-13 interview without notes. That judgement belongs to the session
that picks.
