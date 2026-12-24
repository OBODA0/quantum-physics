# Assignment 7 — Kretschmer-Geometry SPR Biosensor Simulator (`sprsim`)

Interactive Python simulator, CLI, Tkinter GUI, automated test suite, and technical PDF report for a **Surface Plasmon Resonance (SPR) Biosensor** in the **Kretschmer configuration** detecting **Anti-Human IgG** binding to **Human IgG** immobilized on a 50 nm gold film.

## Whiteboard Specification
- **Geometry:** Kretschmer prism coupling (Schott SF10 prism, 50 nm gold film, 11-MUA SAM + immobilized Human IgG antigen, Anti-Human IgG binding adlayer, aqueous PBS buffer).
- **Inputs:**
  - Light wavelength $\lambda$ (validated 550--900 nm, default 633 nm He-Ne laser)
  - Incident angle range $[\theta_{\min}, \theta_{\max}]$ (default $48^\circ$--$68^\circ$)
  - Antibody concentration range $[C_{\min}, C_{\max}]$ (default 0--500 nM)
- **Output:** p-polarized reflectance vs. incident angle ($R_p(\theta)$) plot with window-independent SPR metrics ($\theta_{\text{SP}}$, $\Delta\theta_{\text{SP}}$, $R_{\min}$, FWHM, bulk sensitivity $S$, $\text{FOM} = S/\text{FWHM}$, $\text{LOD}_{\text{RI}}$, $\text{LOD}_C$, de Feijter surface mass, evanescent decay length $\delta_d$).
- **Analysis:** Wavelength sweeps (both fixed 50 nm Au and re-optimized $d_{\text{Au}}^*(\lambda)$) and antibody concentration sweeps (Langmuir binding curve, linear regime, and saturation).

## Quick Start
```powershell
cd assignments/07-spr-biosensor
pip install -e .
py -m sprsim --wavelength-nm 633 --angle-min 48 --angle-max 68
py -m sprsim --gui
py -m pytest -v
py -m report.make_figures
py -m report.generate_pdf_report
```
