# Assignment 4 - AFM Simulator (Design Assignment Spec)

Course: EE4005 Nano- and Micro-Scale System Design (Fall 2026).
Brief source: In-class whiteboard design assignment (2026-12-03).
Graded brief of record: Canvas 3126, "Assignment 4: AFM", due 2026-12-09 23:59 +03 — quoted
verbatim, with the record and the submission state, in
[`docs/brief_intake.md`](docs/brief_intake.md).

## Whiteboard Requirements

### Inputs

1. **Surface (`surface`)**
   - Surface stiffness type: **hard surface** or **soft surface**
   - Surface topography is **created randomly** (reproducible via seed)
   - **Average surface roughness** ($R_a$, in nm)
2. **Imaging Mode (`mode`)**
   - **Contact mode**
   - **Non-contact mode**
3. **Tip & Operating Settings (`tip`)**
   - **Distance**: tip's distance from the surface (for **non-contact mode**, in nm)
   - **Force**: normal force acting on the tip (for **contact mode**, in nN)
   - **Tip sharpness**: sharpness of the AFM tip (apex radius of curvature $R_{\text{tip}}$ in nm, plus half-cone angle)

### Outputs

1. **Topography (real, input)**: true randomly generated 2D nanoscale surface height map $z_{\text{real}}(x, y)$.
2. **Topography as measured by AFM based on your settings**: simulated 2D AFM height map $z_{\text{meas}}(x, y)$ capturing tip-sample convolution, contact-mode elastic deformation, or non-contact long-range van der Waals smoothing.
3. **Map of the difference between these two**: 2D error/artifact map $\Delta z(x, y) = z_{\text{meas}}(x, y) - z_{\text{real}}(x, y)$ showing broadening (positive) and indentation/compression (negative) artifacts.

## Status

| Item | State |
| --- | --- |
| Folder scaffold & GitHub visibility | done |
| Physics engine (`afmsim/`, 10 modules) | done |
| CLI & interactive GUI (`python -m afmsim`) | done |
| Unit & physics verification tests (8 tests in `tests/test_afmsim.py`) | done |
| Report pipeline (`report/Assignment_4_AFM_Simulator_Report.pdf`) | done |
