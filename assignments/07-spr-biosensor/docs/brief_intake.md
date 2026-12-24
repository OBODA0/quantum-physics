# Assignment 7 — Brief Intake (Surface Plasmon Resonance Biosensor Simulator)

## Status of Canvas Brief
- **Recorded date:** 2026-12-24 (Europe/Istanbul, UTC+3)
- **Canvas course 741 status:** Working specification taken directly from the in-class lecture whiteboard photographs (`whiteboard_spr_theory.jpg`, `whiteboard_spr_biosensor.jpg`, `whiteboard_assignment7.jpg`). No separate Canvas description was provided at intake; reconcile if a Canvas note is posted later.

## Verbatim Transcription of Whiteboard (`whiteboard_assignment7.jpg`)
> **Simulator Design**
> - Use Kretschmer geometry
> - Pick an antigen-antibody pair attached to gold film
>
> **Input**
> - wavelength of the light
> - range of incident angle of light
> - concentration range of the antibody
>
> **Output**
> - reflection vs. angle plot
>
> **Analyze**
> - How does the wavelength effect the reflection valley?
> - How does the concentration of antibodies affect the reflection valley?

## Lecture Context (`whiteboard_spr_theory.jpg`, `whiteboard_spr_biosensor.jpg`)
- Propagating surface plasmons excited in Kretschmer prism-coupling geometry ($n_{\text{glass}}$ prism, thin gold film, evanescent wave decaying into the sensing medium).
- Momentum matching occurs only at specific incident angles $\theta_{\text{SP}}$ where the parallel wavenumber of the evanescent wave matches the surface plasmon polariton (SPP) propagation constant ($|\vec{k}| = 2\pi / \lambda$).
- Reflection vs. angle curve exhibits a sharp reflectance valley at $\theta_{\text{SP}}$ whose angular position shifts as a function of the adjacent medium refractive index $n$.
- Protein detection mechanism: antigen-antibody binding at the gold surface alters the local refractive index within the evanescent field, shifting $\theta_{\text{SP}}$ to larger angles.

## Inference & Design Decisions Index
1. **Prism glass:** Schott SF10 high-index flint glass (exact Sellmeier dispersion, $n_{\text{SF10}}(633\,\text{nm}) = 1.7231$) so aqueous SPR remains cleanly below grazing incidence across the entire 550--850 nm wavelength analysis sweep.
2. **Gold film:** $d_{\text{Au}} = 50\,\text{nm}$ (standard optimal Kretschmer coupling thickness), complex permittivity interpolated from Johnson & Christy (1972) experimental $(n, k)$ data.
3. **Antigen-antibody pair:** Human IgG (antigen, immobilized on a 1.5 nm 11-MUA alkanethiol SAM on gold) binding Anti-Human IgG (antibody, flowed in PBS buffer, $K_D = 25\,\text{nM}$, adlayer thickness $d_{\text{ab}} = 10\,\text{nm}$, saturated hydrated protein index $n_{\max} = 1.45$).
4. **Optical solver:** Exact Abeles $2 \times 2$ transfer-matrix method (TMM) for p-polarized (TM) plane waves across the five-layer stratified stack (SF10 prism / Au film / 11-MUA + Human IgG immobilization layer / Anti-Human IgG binding layer / aqueous PBS buffer).
