---
title: Fixture manuscript. Thermal oxidation and two-step diffusion in silicon
authors: Fixture Author
affiliation: Layout test fixture for Project II, not the report
abstract: This fixture exercises the report build chain. It carries a title block, six IEEE-style sections, a numbered citation [1], a display equation, a small table, and a reference list. The text describes the Deal-Grove oxidation relation and the two-step diffusion kernel used by the fabrication simulator.
keywords: thermal oxidation, Deal-Grove model, dopant diffusion, fixture
---

## A. Theory

Thermal oxidation grows a silicon dioxide film by moving oxidant through the growing
oxide to the silicon interface. Deal and Grove derive a relation between oxide thickness
and oxidation time from diffusion and interface reaction limits [1]. The relation gives
the thickness that the simulator compares against closed-form hand checks.

$$x_{ox}^{2} + A x_{ox} = B\left(t + \tau\right)$$

In equation (1), $x_{ox}$ is the oxide thickness, A and B are the linear and parabolic rate
constants, t is the oxidation time, and τ is the initial oxide offset. The linear and
parabolic rate constants follow Arrhenius laws with temperature. The orientation factor
is 1.68 for (111) silicon, and 0.44 of the oxide thickness is consumed from the silicon
substrate.

## B. Application

Gate oxides in metal-oxide-semiconductor transistors need controlled thickness and low
interface charge. Wet oxidation grows thick field oxides at a useful rate, while dry
oxidation gives thinner and denser films for active devices. Each thermal step also
spends a thermal budget that diffuses existing dopants. The simulator tracks both effects
on one wafer stack so process engineers can compare step sequences before a furnace run.
The fabrication text of Plummer, Deal and Griffin gives the process context and model
definitions [2].

## C. Model

The oxidation kernel solves the Deal-Grove equation for time or thickness in the thin
and thick regimes. A dry ambient uses O2 constants, and a wet ambient uses H2O constants.
The diffusion kernel treats a two-step process: erfc predeposition sets the surface
concentration, and a Gaussian drive-in moves the profile deeper. The junction depth is
the position where the profile falls to the background concentration $C_B$. Both kernels
use a shared thermal budget sum over temperature and time.

## D. Methods

The package exposes a command line interface that accepts ambient, temperature,
orientation and thickness. Dry oxidation at 1000 °C on (100) silicon reaches 100 nm in
2.85 h. Wet oxidation at 1100 °C on (100) silicon reaches 500 nm in 0.67 h. Table I lists
those worked cases. The simulator prints the matching time from thickness or the matching
thickness from time, so a test can check both directions of the closed form.

**TABLE I.** Worked oxidation cases for the fixture.

| Ambient | Temperature (C) | Orientation | Thickness (nm) | Time (h) |
|:---|---:|:---:|---:|---:|
| Dry | 1000 | (100) | 100 | 2.85 |
| Wet | 1100 | (100) | 500 | 0.67 |

## E. Results

The closed-form values match the constants table checks recorded for the simulator. The
dry case and the wet case span the linear and parabolic limits, so the fixture table
shows a usable number range for layout. The diffusion path reports a junction depth for
the two-step sequence. These values are fixture values taken from the existing simulator
verification, not results from a new run.

## F. References

[1] B. E. Deal and A. S. Grove, "General relationship for the thermal oxidation of silicon," Journal of Applied Physics, vol. 36, no. 12, pp. 3770-3778, Dec. 1965.

[2] J. D. Plummer, M. D. Deal, and P. B. Griffin, Silicon VLSI Technology: Fundamentals, Practice and Modeling. Upper Saddle River, NJ, USA: Prentice Hall, 2000.
