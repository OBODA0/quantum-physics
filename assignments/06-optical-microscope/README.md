# Assignment 6 — Basic Optical Microscope Simulator (`microscopesim`)

Interactive Python simulator, CLI, Tkinter GUI, and verification report for a **Basic Bright-Field Optical Microscope** imaging a **5 μm dielectric microparticle suspended in water** under **focused Köhler halogen white-light illumination**.

## Whiteboard Specification
- **Light source:** Halogen lamp as white light source (Planck blackbody spectrum at $T = 3200\text{ K}$, CIE 1931 color matching to sRGB).
- **Condenser:** Assumed already focused (Köhler bright-field illumination, partially coherent Abbe source integration).
- **Objective magnifications:** `5x`, `20x`, `40x`
- **Objective numerical apertures (NA):** `0.25`, `0.50`, `1.00`
- **Objective-to-sample distance slider:** `[0, 5 cm]` (simulates focusing around the objective working distance $z_0$, with smooth alias-free transition from wave-optical defocus near $z_0$ to geometric circle-of-confusion blur at macroscopic defocus).
- **Sample:** `5 μm` dielectric spherical microparticle suspended in water ($n_{\text{water}} = 1.33$).
  - **Refractive index slider:** `[1.33, 2.00]`
- **Output:** Microscope image on the camera (RGB bright-field image with scale bar, horizontal intensity profile, and optical resolution/contrast metrics).

## Quick Start
```powershell
cd assignments/06-optical-microscope
py -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 --refractive-index 1.59
py -m microscopesim --gui
py -m pytest -v
```
