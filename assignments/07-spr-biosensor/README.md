# Assignment 7 — Kretschmer-Geometry SPR Biosensor Simulator (`sprsim`)

Interactive Python simulator, CLI, Tkinter GUI, automated test suite, and technical PDF report for a **Surface Plasmon Resonance (SPR) Biosensor** in the **Kretschmer configuration** detecting **Anti-Human IgG** binding to **Human IgG** immobilized on a 50 nm gold film.

## Whiteboard Specification
- **Geometry:** Kretschmer prism coupling (Schott SF10 prism, 50 nm gold film, 11-MUA SAM + immobilized Human IgG antigen, Anti-Human IgG binding adlayer, aqueous PBS buffer).
- **Inputs:**
  - Light wavelength $\lambda$ (550--850 nm, default 633 nm He-Ne laser)
  - Incident angle range $[\theta_{\min}, \theta_{\max}]$ (default $45^\circ$--$75^\circ$)
  - Antibody concentration range $[C_{\min}, C_{\max}]$ (default 0--500 nM)
- **Output:** p-polarized reflectance vs. incident angle ($R_p(\theta)$) plot with SPR valley metrics ($\theta_{\text{SP}}$, $\Delta\theta_{\text{SP}}$, $R_{\min}$, FWHM, surface coverage $\theta_{\text{cov}}$, evanescent decay length $\delta_d$).
- **Analysis:** Quantitative sweeps of wavelength effects (dispersion, damping, FWHM, coupling depth, angular sensitivity, and figure of merit) and antibody concentration effects (Langmuir binding curve, linear regime, and saturation).

## Quick Start
```powershell
cd assignments/07-spr-biosensor
py -m sprsim --wavelength-nm 633 --angle-min 48 --angle-max 68 --conc-min 0 --conc-max 500 --conc-steps 6
py -m sprsim --gui
py -m pytest -v
```
