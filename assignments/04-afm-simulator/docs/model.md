# The model, and the assumptions it declares

`afmsim` is a forward model: a rough surface, a tip and a mode go in; a measured surface comes
out. It is not fitted to any measurement and carries no calibration data, so every result is a
consequence of the equations and the approximations below. Each entry names the assumption, the
code path that implements it, and the number it moves. The numbers are recomputed from the
committed code by `tests/test_model_doc.py`; a change to the physics that moves one of them fails
that test until this file is corrected.

From `assignments/04-afm-simulator`:

```bash
python -m pytest tests/test_model_doc.py -q   # every number below, against the code
python tests/test_model_doc.py                # the same strings, for editing this file
```

Unless stated otherwise, every number below is the shipped configuration: seed 42, `Ra` 10 nm,
256 px over 500 nm (`dx` 1.9608 nm), `R_tip` 15 nm, `sigma_y` 12 MPa for LDPE, `F` 2.5 nN in
contact mode, `d` 4 nm in non-contact mode.

## Summary

| # | Assumption | What it costs a result |
|---|---|---|
| 1 | Contact is purely elastic: no adhesion, no plasticity, no viscoelasticity | p0 = 35.7 MPa at F = 2.5 nN, 1.86 x the 19.2 MPa threshold at 1.6 sigma_y; the elastic envelope closes at F = 0.388 nN, and 12 nN is reported past it |
| 2 | The curvature coupling is Hertz's geometric sum, one pass, per pixel | moves Ra by 0.10 nm at 2.5 nN and 0.55 nm at 12 nN; peak indentation 19.530 nm instead of 6.340 nm |
| 3 | The curvature ratio is clipped to [0.25, 2.5]/R_tip | 1731 of 65536 pixels would have a negative 1/R_eff, where the Hertz depth is NaN; 3000 of 65536 sit on the low guard and 136 of 65536 on the high |
| 4 | The non-contact footprint is fitted at c = 0.5; `d_eq` is derived | 6.586 nm wide against the 10.010 nm geometric chord, 34.2% narrower, worth 0.55 nm of Ra |
| 5 | The tip is a single axisymmetric sphere-cone apex, untilted and unworn | dilation alone moves Ra from 10.000 nm to 9.030 nm and sets the largest single-pixel error, 31.12 nm |
| 6 | There are no feedback dynamics: the image is quasi-static | the result depends on `d` alone (Ra 8.770, 8.488, 7.617, 5.878 nm at 2, 4, 10, 25 nm), never on scan speed, amplitude or time |
| 7 | The van der Waals law is floored at a 0.3 nm separation | at the floor the force is 2.68 nN and the gradient 17.9 N/m, so no pixel sits on the singularity |

## Where the model lives

| What | File | Function |
|---|---|---|
| Rough surface, normalised to an exact `Ra` | `afmsim/surface.py:42` | `generate_random_surface` |
| `Ra`, `Rq`, `Rt` | `afmsim/surface.py:32` | `compute_roughness_metrics` |
| Tip profile and Villarrubia dilation | `afmsim/tip.py:16`, `:47`, `:74` | `tip_profile_nm`, `build_tip_kernel`, `dilate_surface_with_tip` |
| Material constants, `E*`, `A_12` | `afmsim/materials.py:58`, `:94`, `:109` | `SURFACES`, `reduced_modulus_pa`, `effective_hamaker_j` |
| Hertz and Sneddon indentation | `afmsim/physics.py:80`, `:123` | `hertz_sneddon_indentation_nm`, `hertz_indentation_nm` |
| Peak pressure and the yield flag | `afmsim/physics.py:151`, `:213-219` | `hertz_peak_pressure_mpa`, in `simulate_contact_mode` |
| Contact mode | `afmsim/physics.py:187` | `simulate_contact_mode` |
| Non-contact mode | `afmsim/physics.py:293` | `simulate_noncontact_mode` |
| Pipeline and error statistics | `afmsim/simulator.py:104` | `simulate_afm` |

## 1. Contact is purely elastic: no adhesion, no plasticity, no viscoelasticity

**Assumption.** Below the cone transition (`F_t` = 37.5689 nN for soft LDPE at 15 nm) the contact
is Hertzian, `delta = a^2 / R`; above it a value-continuous Sneddon cone. The material is linear
elastic throughout: there is no JKR or DMT adhesion term, no pull-off force, no plastic flow and
no creep. There is no unloading path either: one loading value is computed per pixel, and a
second call gives the same number. `force_nn < 0` is rejected (`afmsim/physics.py:203`), so the
model has no tensile branch at all.

**Code path.** `afmsim/physics.py:80-120` (`hertz_sneddon_indentation_nm`), `:187-276`
(`simulate_contact_mode`); the yield test is one line, `p0 > 1.6 * sigma_y` at `:216`.

**What it changes.** `E* = 145.58 MPa for LDPE` (`afmsim/materials.py:94`). Peak pressure against
the 19.2 MPa (1.6 sigma_y) yield threshold:

| Force | p0 and depth | Against the threshold | `exceeds_yield` |
|---|---|---|---|
| 2.5 nN (code default) | p0 = 35.7 MPa at F = 2.5 nN, depth 2.228 nm | 1.86 x the 19.2 MPa | True |
| 12 nN (report Table 3) | p0 = 60.3 MPa at F = 12 nN, depth 6.34 nm at F = 12 nN | 3.14 x the 19.2 MPa | True |
| 0.388 nN (the envelope) | 19.2 MPa, depth 0.644 nm | 1.00 x | boundary |

The elastic envelope closes at F = 0.388 nN (depth 0.644 nm). Past it the reported depth is the
elastic solution and nothing else: a polymer that yields carries the same load on a larger contact
area at a capped pressure, so the real indentation is deeper than the 6.34 nm at F = 12 nN and the
model's depth is a lower bound. The flag is the result, not a defect: it says which loads the
elastic answer is good for. The hard preset is far from its own threshold: p0 = 1785.5 MPa against
11200 MPa (1.6 sigma_y), peak indentation 0.0605 nm, flag clear.

**What it cannot say.** No pull-off, no adhesion hysteresis, no plasticity, no pile-up, no
time-dependent modulus. A measured height on LDPE at 12 nN cannot be corrected with this model.

## 2. The curvature coupling is Hertz's geometric sum, applied once per pixel

**Assumption.** Two elastic bodies in contact add curvatures: `1/R_eff = 1/R_tip + kappa`, where
`kappa = -0.5 * laplacian(z)` is the mean curvature with the sign that makes a convex bump add
curvature. Over the shipped grid, kappa runs -0.132 to +0.149 nm^-1, and `1/R_eff` is evaluated
at every pixel of the undeformed surface. That sum is derived, not fitted: it is the same
geometric statement that gives Hertz's `1/R = 1/R1 + 1/R2`. What is a modelling choice is
everything around it: one global force `F` is used for all pixels although each pixel then has its
own `R_eff`; the curvature is taken from the undeformed surface in a single pass, with no
iteration between indentation and topography; and the surface is pre-smoothed with a Gaussian of
`sigma = 3.83 px` (7.51 nm, `max(0.8, 0.5 * R_tip / dx)`, `afmsim/physics.py:222`) before the
second derivative is taken.

**Code path.** `afmsim/physics.py:221-235`; `R_eff` then feeds the Hertz and Sneddon expressions
at `:242-249`.

**What it changes.** Measured `Ra` with the term on and off, same surface, same force:

| Force | Curvature on | Curvature off | Difference | Peak indentation, on / off |
|---|---|---|---|---|
| 2.5 nN | Ra 8.934 nm | Ra 9.030 nm | moves Ra by 0.10 nm | 3.024 nm / 2.228 nm |
| 12 nN | Ra 8.480 nm | Ra 9.030 nm | moves Ra by 0.55 nm | 19.530 nm / 6.340 nm |

The pre-smooth is what keeps the second derivative usable: at the floor `sigma = 0.8` px the
curvature reaches -0.1798 nm^-1 and 3434 of 65536 pixels would get a negative `1/R_eff`, against
1731 of 65536 at 3.83 px. The smoothing halves the work the clip has to do; it is not a physical
claim about the surface.

**What it cannot say.** The sum is exact for two spheres, not for a sphere on a random surface:
the curvature of the surface under the tip is not a single radius, and the model applies the
local value as if it were. The pre-smooth sets the smallest feature the curvature can see.

## 3. The curvature ratio is clipped to [0.25, 2.5]/R_tip, and that is a numerical guard

**Assumption.** `1/R_eff` is clipped to the interval [`0.25/R_tip`, `2.5/R_tip`]
(`afmsim/physics.py:232`). Unclipped, a valley can present a negative radius of curvature, and
`delta`, which scales with `R_eff^(-1/3)`, is then negative or NaN. The clip is a guard on the
arithmetic, not a measurement of the surface.

**What it changes.** On the shipped surface, before the clip:

| Quantity | Value |
|---|---|
| Smallest `1/R_eff` | -0.0657 nm^-1 |
| Equivalent radius | -15.2 nm |
| Pixels with a negative `1/R_eff` | 1731 of 65536 |
| Pixels on the low guard (`0.25/R_tip`) | 3000 of 65536 |
| Pixels on the high guard (`2.5/R_tip`) | 136 of 65536 |

3136 of 65536 pixels (4.8%) are therefore not the unclipped geometric sum. The upper guard also
stops a narrow spike from presenting a radius below 0.4 `R_tip`, which is sharper than the
physical tip. With the term on, the peak indentation at 12 nN is 19.530 nm against 6.340 nm for a
flat plane: the clip still permits nearly three times the flat depth on the sharpest pixel.

**What it cannot say.** Whether the clipped pixel is physically sharp or an artefact of the
1.96 nm grid. The clip makes the number finite; the surface generator makes the pixel.

## 4. The non-contact footprint is fitted at c = 0.5; `d_eq` is not

**Assumption.** A constant force-gradient setpoint `k_set = A_12 R / (3 d^3)` fixes the equilibrium
separation, `d_eq = d (A_12 / A_12,ref)^(1/3)`. That follows exactly from the van der Waals
gradient and is not fitted. The lateral footprint `d_eff = sqrt(d_eq^2 + c R_tip d_eq)` is a
one-parameter model, and `c = 0.5` is a fitted constant with no derivation behind it: it puts the
footprint at 65.8% of the geometric chord, between the point footprint (`c = 0`) and the chord
itself (`c = 1.489`).

**Code path.** `afmsim/physics.py:316-332`; the kernel is `afmsim/physics.py:279`
(`_vdw_lateral_kernel`), the clearance dilation `afmsim/physics.py:323-328`.

**What it changes.** For soft LDPE against the silicon tip: A_12 soft = 9.657e-20 J against
A_12 reference = 1.101e-19 J, so the separation scales by 0.9572 and d_eq = 3.829 nm at the 4 nm
default (23.93 nm at 25 nm). The geometric chord, the footprint a rigid sphere of radius `R_tip`
would straddle at that separation, is `sqrt(2 R d_eq - d_eq^2)` = 10.010 nm; matching it needs
c = 1.489. At c = 0.5 the footprint is 6.586 nm, which is 34.2% narrower, and that is worth
0.55 nm of Ra: Ra 8.488 nm at c = 0.5 against Ra 7.937 nm at the chord. Table 7 of the report
prints the c = 0.3 / 0.5 / 1.0 sweep, so the choice is visible in the result.

**What it cannot say.** The true lateral resolution of an attractive-mode measurement. `c` has no
derivation and no calibration against a measured image; the chord comparison only says it is 34.2%
narrower than one defensible alternative, not that either is right. The chord itself stops being
meaningful when `d` approaches `R_tip` (at 25 nm it needs a negative `c`).

## 5. The tip is a single axisymmetric sphere-cone apex, untilted and unworn

**Assumption.** `t(r)` is one spherical apex of radius `R_tip` tangent at `R_tip cos(theta_c)` to a
cone of half-angle 18 degrees (`afmsim/tip.py:16`), and the measured surface is the exact
morphological dilation of the deformed surface by that profile (`afmsim/tip.py:74`). There is one
single apex, on the axis: no second asperity, no tilt, no wear, no radius that changes with load.

**Code path.** `afmsim/tip.py:16-95`; the kernel is built over the surface's height span, which
for the shipped surface is a 47 x 47 px kernel reaching 45.1 nm from the apex.

**What it changes.** Dilation alone (zero force, so no indentation) moves Ra from 10.000 nm to
Ra 9.030 nm, a loss of 0.97 nm: the tip cannot enter the valleys and the measured surface is the
envelope of the tip, not the surface. The same geometric limit sets the largest error in an image:
max error from dilation 31.12 nm, mean error from dilation 4.075 nm on the shipped surface.

**What it cannot say.** A worn, broken or double tip. A broken tip is a different `R_tip`, or a
profile the model cannot express; the only way to ask what it would do is to re-run the same model
at another radius.

## 6. There are no feedback dynamics: the image is quasi-static

**Assumption.** Each pixel is computed once, at one force (contact) or one force-gradient setpoint
(non-contact). There is no cantilever: no resonance, amplitude, quality factor, drive frequency or
time axis, and no z-feedback loop that moves the tip in response to the previous pixel. In contact
mode the pixel value is the indentation at a fixed `F`. In non-contact mode it is the clearance
height convolved with the gradient's lateral kernel at a fixed `d_eq`. The result is deterministic:
the same inputs give bitwise identical arrays, and there is no noise, drift, creep, hysteresis or
scan-direction dependence.

**Code path.** `afmsim/physics.py:293-344` (one averaging kernel pass, `afmsim/physics.py:332`);
`afmsim/simulator.py:104-177` calls one of the two modes once and computes the difference map.

**What it changes.** The image is a function of the setpoint alone, not of the scan. In non-contact
mode the gradient falls as `d^-3` and the roughness follows it: Ra 8.770 nm at 2 nm, 8.488 nm at
4 nm, 7.617 nm at 10 nm, 5.878 nm at 25 nm, while the gradient goes 0.0688 N/m at 4 nm to
3.52e-05 N/m at 25 nm and the footprint grows from 4.245 nm at 2 nm to 27.425 nm at 25 nm. A real
measurement at the same setpoint would also carry the loop's bandwidth and the cantilever's noise;
neither is in any error budget here.

**What it cannot say.** Anything about scan speed, feedback gain, amplitude, or artefacts such as
streaks and ringing. The difference map is model error only.

## 7. The van der Waals law is floored at a 0.3 nm separation

**Assumption.** `d` is replaced by `max(d, 0.3 nm)` in both the force and the gradient
(`afmsim/physics.py:171`, `:183`). The sphere-plane law diverges as `d^-2`, so a pixel whose
clearance closed would otherwise produce an unbounded force.

**What it changes.** At 0.3 nm the force is 2.68 nN and the gradient 17.9 N/m, against 0.0165 nN
and 0.0086 N/m at a 4 nm setpoint: three orders of magnitude. In the shipped configuration the
floor is never reached, because the law is evaluated at `d_eq` = 3.829 nm and nowhere else; the
first pixel to close its clearance inside a future feedback model would sit on it.

**What it cannot say.** Whether a real tip would jump to contact there. The model has no snap-in
and no adhesion, so the floor is a numerical stop, not a physical barrier.

## What is not in the model

Named so a user does not read more into a result than it holds:

- no adhesion, plasticity, viscoelasticity, creep or unloading hysteresis (section 1);
- no cantilever dynamics, amplitude, frequency, quality factor or z-feedback (section 6);
- no noise, drift, creep, hysteresis or scan artefacts (section 6);
- one tip apex, no tilt, wear, double tip or tip change during a scan (section 5);
- no fluid, no contamination layer, no electrostatic or capillary force;
- no calibration: nothing here was fitted to a measured image, so no number in the report is a
  measurement of a real sample.
