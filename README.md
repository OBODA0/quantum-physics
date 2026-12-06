# Quantum physics - nano capsule assignments

Work for the quantum physics section of the nano capsule class (EE4005, Nanotechnology & Quantum
Physics), plus Project I.

**Agents start at [`AGENTS.md`](AGENTS.md).** It carries the rules, the deadlines and the gate. The
procedures live in [`skills/`](skills/README.md).

## Project I: carbon dots (in progress)

Synthesis of carbon dots from household materials with one or more parameters varied, characterised
and written up as a three-page RSC paper. Everything is in [`project-carbon-dots/`](project-carbon-dots/).

| Step | Due | Weight |
|---|---|---|
| Literature survey and experiment design, discussed with the instructor | week of Nov 30 | 3/20 |
| Synthesis and characterisation with the TA, at most two sessions | week of Dec 7 | 7/20 |
| Paper, RSC template, max 3 pages plus supporting information | end of week of Dec 21 | 10/20 |

## Assignments 1-4 (simulators)

Each assignment is self-contained: its own Python package, tests, data pack and report generator.
The report builders are reportlab; the PDF is the graded artefact.

| # | assignment | simulator | report |
| --- | --- | --- | --- |
| 1 | PL spectrometer | `plsim` - xenon lamp, two monochromators, dye database, photodiode | [markdown](assignments/01-pl-spectrometer/README.md) - [PDF](assignments/01-pl-spectrometer/report/Assignment_1_PL_Spectroscopy_Simulation_Report.pdf) |
| 2 | XRD diffractometer | `xrdsim` - Bragg-Brentano scan, structure factors, K-alpha doublet, Scherrer | [markdown](assignments/02-xrd-diffractometer/README.md) - [PDF](assignments/02-xrd-diffractometer/report/Assignment_2_XRD_Diffractometer_Report.pdf) |
| 3 | DLS nanoparticle sizer | `dlssim` - Brownian motion, Siegert autocorrelation, cumulant PDI, NNLS inversion, aggregation | [markdown](assignments/03-dls-simulator/README.md) - [PDF](assignments/03-dls-simulator/report/Assignment_3_DLS_Simulator_Report.pdf) |
| 4 | AFM topography simulator | `afmsim` - random hard/soft surface, contact Hertzian indentation, non-contact vdW imaging, tip sharpness convolution | [markdown](assignments/04-afm-simulator/README.md) - [PDF](assignments/04-afm-simulator/report/Assignment_4_AFM_Simulator_Report.pdf) |

## Layout

```
AGENTS.md                    the rules every agent reads first
skills/                      the team's procedures
claims/                      one file per open write lock
project-carbon-dots/         Project I: experiment, data, paper
assignments/
  01-pl-spectrometer/        assignment 1: package, tests, data pack, report
  02-xrd-diffractometer/     assignment 2: XRD diffractometer simulator
  03-dls-simulator/          assignment 3: DLS nanoparticle sizer
  04-afm-simulator/          assignment 4: AFM topography simulator
```

## Running an assignment

Each assignment has its own environment. From the assignment folder:

```
uv sync
uv run pytest
```

Each assignment has a command line interface:

```
uv run python -m plsim --help
uv run python -m plsim --sample cy5 --lambda-exc 649 --range 600 780
```

```
uv run python -m xrdsim --list-phases
```

```
uv run python -m dlssim --help
uv run python -m dlssim --solvent water --size-nm 100 --sigma 1.1 --temp-c 25
```
