# Assignment 5 — Graphene Raman Spectroscopy Simulator (`ramansim`)

Interactive Python simulator, CLI, Tkinter GUI, and verification report for **Raman Spectroscopy of Graphene Sheets (1–10 layers)** with **vacancy** and **large-impurity** defects.

## Whiteboard Specification
- **Raman shift range:** `200 – 3500 cm^-1` (plus exact Stokes wavelength conversion $\lambda' = (1/\lambda_0 - \Delta\tilde{\nu})^{-1}$ and $\Delta\lambda = \lambda' - \lambda_0$).
- **Inputs:**
  1. Number of graphene layers: `1 – 10 layers` (AB-stacked Bernal graphene)
  2. Defect percentage:
     - Vacancy defects: `0 – 10%`
     - Large impurity defects: `0 – 10%`
  *(Optional optical input: excitation laser wavelength $\lambda_0$, default `532 nm`; also supports `500 nm` whiteboard example, `514.5 nm`, and `632.8 nm`.)*
- **Output:**
  - Raman shift spectra of graphene layers (`D`, `G`, `D'`, `2D`, `D+D'` bands) modified by layer count and defect concentrations, displayed in both Raman shift ($\text{cm}^{-1}$) and shifted wavelength ($\Delta\lambda$ in nm), with peak metrics ($I_{2D}/I_G$, $I_D/I_G$, $I_D/I_{D'}$, $\omega_G$, $\omega_{2D}$, $\text{FWHM}_{2D}$).

## Quick Start
```powershell
cd assignments/05-raman-graphene
py -m ramansim --layers 1 --vacancy-pct 0.2 --impurity-pct 0.0 --laser-nm 532
py -m ramansim --gui
py -m pytest -v
```
