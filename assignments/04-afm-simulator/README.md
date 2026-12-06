# Assignment 4: Atomic Force Microscopy (AFM) Simulator (`afmsim`)

Modular Python simulator for Atomic Force Microscopy (AFM) topography imaging, implementing all classroom whiteboard inputs and outputs:

- **Surface inputs:** random 2D rough surface synthesis (`256 × 256` default grid, $\Delta x = 1.96\text{ nm}$ on $500\text{ nm}$ scan) normalized to exact target average roughness $R_a$ (nm), with selectable **hard** (fused silica, $E_s = 72\text{ GPa}$) or **soft** (soft thermoplastic polymer / LDPE, $E_s = 120\text{ MPa}$) presets.
- **Mode inputs:** **contact mode** (Hertz spherical indentation with automatic Sneddon conical transition above $F_t$ + Villarrubia morphological tip dilation) and **non-contact mode** (zero-indentation attractive van der Waals force-gradient imaging with Israelachvili Hamaker combining rule $A_{12} = \sqrt{A_{\text{tip}} A_{\text{surf}}}$ and phenomenological lateral footprint $d_{\text{eff}}$).
- **Tip inputs:** tip sharpness (apex radius $R_{\text{tip}}$ in nm and $18^\circ$ conical shank), normal force $F$ (nN, contact mode), and tip-surface separation distance $d$ (nm, non-contact mode).
- **Outputs:**
  1. Real input topography $z_{\text{real}}(x, y)$
  2. AFM-measured topography $z_{\text{meas}}(x, y)$
  3. Difference map $\Delta z(x, y) = z_{\text{meas}}(x, y) - z_{\text{real}}(x, y)$ (plus midline cross-section and error statistics)

## Quick Start

```bash
# Run from assignments/04-afm-simulator/
python -m afmsim --surface soft --roughness-nm 10 --mode contact --force-nn 12 --tip-radius-nm 15 --seed 42
python -m afmsim --surface soft --roughness-nm 10 --mode noncontact --distance-nm 4 --tip-radius-nm 15 --seed 42

# Launch the interactive Tkinter + Matplotlib GUI
python -m afmsim --gui

# Run independent analytical & physics verification tests
pytest -v
```
