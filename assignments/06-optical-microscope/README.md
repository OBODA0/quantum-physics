# Assignment 6 — Basic Optical Microscope Simulator (`microscopesim`)

Interactive Python simulator, CLI, Tkinter GUI, and verification report for a **Basic Bright-Field Optical Microscope** imaging a **5 μm dielectric microparticle suspended in water** under **focused Köhler halogen white-light illumination**.

## Whiteboard Specification
- **Light source:** Halogen lamp as white light source (Planck blackbody spectrum at $T = 3200\text{ K}$, 7 visible bands mapped via CIE 1931 color matching to sRGB).
- **Condenser:** Assumed already focused (37-point uniform Köhler condenser disk, $\text{NA}_c = 0.45\,\text{NA}_o$, with exact $C_{4v}$ symmetry acceleration and LRU caching).
- **Objective magnifications:** `5x`, `20x`, `40x`
- **Objective numerical apertures (NA):** `0.25`, `0.50`, `1.00` (water-immersion medium $n_m = 1.33$ for $\text{NA} = 1.00$)
- **Objective-to-sample distance slider:** `[0, 5 cm]` (simulates focusing around the equatorial geometric plane $z_0$, transitioning smoothly to an analytical Gaussian OTF roll-off at macroscopic defocus).
- **Sample:** `5 μm` dielectric spherical microparticle suspended in water ($n_{\text{water}} = 1.33$).
  - **Refractive index slider:** `[1.33, 2.00]`
- **Output:** Microscope image on the 256×256 CMOS camera (3.45 μm pixel pitch), computed on an oversampled padded grid ($\Delta x_{\text{sim}} \le \lambda_{\min}/(6\,\text{NA}) < \lambda_{\min}/(4\,\text{NA})$) and area-integrated onto the camera pixels.

## Installation & Quick Start
```powershell
cd assignments/06-optical-microscope
pip install -e .[dev]
py -m microscopesim --gui
py -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 --refractive-index 1.59
py -m pytest -v
```
