**TABLE I.** Parameters and sweep conditions for the oxidation and diffusion studies.

| Parameter | Value |
|:---|:---|
| Oxidation: Temperature sweep | 900 to 1200 °C in 25 °C steps |
| Oxidation: Ambient | dry O₂, wet H₂O |
| Oxidation: Orientation | (100), (111) |
| Oxidation: Time | 1.0 h |
| Oxidation: Dry target | 100 nm |
| Oxidation: Wet target | 500 nm |
| Oxidation: Rate models | Arrhenius sweep; D04 s13 table rows |
| Diffusion: Species | B, P, As |
| Diffusion: Background C_B | 1e14 to 1e17 cm⁻³, 10 log-spaced values |
| Diffusion: Predep T | B 900, P 900, As 1100 °C |
| Diffusion: Predep time | 600 s |
| Diffusion: Predep C_s | B 1.20e20, P 7.00e20, As 2.00e21 cm⁻³ |
| Diffusion: Drive-in T | B 1100, P 1100, As 1200 °C |
| Diffusion: Drive-in time | 3600 s |
| Diffusion: Depth grid | 1 to 1e4 nm in 241 log-spaced points |
| Diffusion: Deck 05 C_B | 1e16 cm⁻³ |
| Diffusion: Deck 05 C_s | 1.3e20 cm⁻³ |

Table note. Built by `project-fabrication-sim/report/tables/make_report_tables.py` from `project-fabrication-sim/figures/oxidation_sweep.csv` for the oxidation rows and `project-fabrication-sim/figures/diffusion_sweep.csv` for the diffusion rows, except the depth grid from `project-fabrication-sim/figures/diffusion_profiles.csv`. The CSV files are written by `project-fabrication-sim/figures/make_oxidation.py` and `project-fabrication-sim/figures/make_diffusion.py`. Symbols: T is temperature, t is time, C_B is background concentration, C_s is surface concentration, and the depth grid is x. The Arrhenius sweep uses the D04 s13 table rows at 920, 1000, 1100, 1200 °C. Values are quoted to the significant figures of the study inputs: temperatures to the nearest 1 °C, times in hours for oxidation and seconds for diffusion steps, and C_s follows the study precision (three significant figures for the sweep recipes and two for the Deck 05 input). The oxidation time is the 1 h column `thickness_after_1h_nm` in the oxidation sweep file.
