# Assignment 4: Atomic Force Microscopy (AFM) Simulator (`afmsim`)

Modular Python simulator for Atomic Force Microscopy (AFM) topography imaging, implementing all classroom whiteboard inputs and outputs:

- **Surface inputs:** random 2D rough surface generation with exact target average roughness $R_a$ (nm) and selectable **hard** (e.g., silicon/fused silica) or **soft** (e.g., polymer/PDMS/elastomer) mechanical properties.
- **Mode inputs:** **contact mode** (constant normal force $F$ with Hertzian elastic indentation + tip-sample dilation) and **non-contact mode** (constant attractive van der Waals force-gradient tracking at hover distance $d$ + long-range lateral averaging and tip clearance).
- **Tip inputs:** tip sharpness (apex radius $R_{\text{tip}}$ in nm and cone half-angle), normal force $F$ (nN, contact mode), and tip-surface separation distance $d$ (nm, non-contact mode).
- **Outputs:**
  1. Real input topography $z_{\text{real}}(x, y)$
  2. AFM-measured topography $z_{\text{meas}}(x, y)$
  3. Difference map $\Delta z(x, y) = z_{\text{meas}}(x, y) - z_{\text{real}}(x, y)$ (plus cross-section profile and error metrics)

## Quick Start

```bash
# Run from assignments/04-afm-simulator/
python -m afmsim --surface soft --roughness-nm 15 --mode contact --force-nn 20 --tip-radius-nm 15
python -m afmsim --surface soft --roughness-nm 15 --mode noncontact --distance-nm 6 --tip-radius-nm 15

# Launch the interactive Tkinter + Matplotlib GUI
python -m afmsim --gui

# Run verification tests
pytest -q
```
