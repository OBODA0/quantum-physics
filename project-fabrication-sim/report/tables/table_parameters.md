**TABLE I.** Parameters and sweep conditions for the oxidation and diffusion studies.

| Study | Parameter | Symbol | Value | Unit | Source |
|:---|:---|:---:|---:|:---:|:---|
| Oxidation | Temperature sweep | T | 900 to 1200 in 25 °C steps | °C | oxidation_sweep.csv |
| Oxidation | Ambient |  | dry O₂, wet H₂O |  | oxidation_sweep.csv |
| Oxidation | Orientation |  | (100), (111) |  | oxidation_sweep.csv |
| Oxidation | Oxidation time | t | 1.0 | h | oxidation_sweep.csv |
| Oxidation | Target thickness, dry | x_ox | 100 | nm | oxidation_sweep.csv |
| Oxidation | Target thickness, wet | x_ox | 500 | nm | oxidation_sweep.csv |
| Oxidation | Rate models |  | Arrhenius sweep; D04 s13 table rows at 920, 1000, 1100, 1200 |  | oxidation_sweep.csv |
| Diffusion | Species |  | B, P, As |  | diffusion_sweep.csv |
| Diffusion | Background concentration | C_B | 1e14 to 1e17 in 10 log-spaced values | cm⁻³ | diffusion_sweep.csv |
| Diffusion | Predeposition temperature | T | B 900, P 900, As 1100 | °C | diffusion_sweep.csv |
| Diffusion | Predeposition time | t | 600 | s | diffusion_sweep.csv |
| Diffusion | Predeposition surface concentration | C_s | B 1.20e20, P 7.00e20, As 2.00e21 | cm⁻³ | diffusion_sweep.csv |
| Diffusion | Drive-in temperature | T | B 1100, P 1100, As 1200 | °C | diffusion_sweep.csv |
| Diffusion | Drive-in time | t | 3600 | s | diffusion_sweep.csv |
| Diffusion | Profile depth grid | x | 1 to 1e4 in 241 log-spaced points | nm | diffusion_profiles.csv |
| Diffusion | Deck 05 hand-check background | C_B | 1e16 | cm⁻³ | diffusion_sweep.csv |
| Diffusion | Deck 05 hand-check surface concentration | C_s | 1.3e20 | cm⁻³ | diffusion_sweep.csv |

Table note. Built by `project-fabrication-sim/report/tables/make_report_tables.py` from `project-fabrication-sim/figures/oxidation_sweep.csv`, `project-fabrication-sim/figures/diffusion_sweep.csv`, and `project-fabrication-sim/figures/diffusion_profiles.csv`. The CSV files are written by `project-fabrication-sim/figures/make_oxidation.py` and `project-fabrication-sim/figures/make_diffusion.py`. Values are quoted to the significant figures of the study inputs: temperatures to the nearest 1 °C, times in seconds, and C_s to three significant figures. The oxidation time is the 1 h column `thickness_after_1h_nm` in the oxidation sweep file.
