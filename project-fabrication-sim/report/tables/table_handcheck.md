**TABLE II.** Hand-check comparison of the closed-form kernels against the analytic values.

| Model | Case | Analytic | Tool | Difference | Tolerance |
|:---|:---|---:|---:|---:|---:|
| Oxidation | 100 nm dry at 1000 °C, (100) | 2.85 h | 2.854 h | +0.0039 h | ±0.005 h |
| Oxidation | 500 nm wet at 1100 °C, (100) | 0.67 h | 0.6714 h | +0.0014 h | ±0.005 h |
| Diffusion | Predep x_j, C_B = 1e16, 900 °C / 600 s | 41.8 nm | 41.79 nm | -0.013 nm | ±0.05 nm |
| Diffusion | Predep Q, 900 °C / 600 s, C_s = 1.3e20 | 1.1e14 cm⁻² | 1.096e14 cm⁻² | -3.7e11 cm⁻² | ±5e12 cm⁻² |
| Diffusion | Drive-in x_j, C_B = 1e16, 1100 °C / 3600 s | 1.076 µm | 1.078 µm | +0.0018 µm | ±0.005 µm |
| Diffusion | Thermal budget √((Dt)_eff), 900 °C / 600 s + 1100 °C / 3600 s | 227 nm | 227.8 nm | +0.75 nm | ±1 nm |

Table note. Built by `project-fabrication-sim/report/tables/make_report_tables.py` from the comparison table in `project-fabrication-sim/VERIFICATION.md` (#178 oxidation) and `project-fabrication-sim/verification/p2-diffusion-proof.md` (#179 diffusion). Analytic values and tolerances are copied from those tables, which justify each tolerance from the quoted significant figures. Tool values are rounded to four significant figures and differences to two significant figures; the difference is tool minus analytic. Units use µm, cm⁻², and cm⁻³.
