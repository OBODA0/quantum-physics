# Assignment 5 — Task Specification (Whiteboard)

**Topic:** Raman Spectroscopy Simulator of Graphene Sheets

## Optical Setup & Equations on Whiteboard
- Laser ($\lambda_0, k_0 = 2\pi/\lambda_0$) $\to$ Objective $\to$ Graphene sample $\to$ Objective $\to$ Notch/Edge filter (blocks $\lambda_0$) $\to$ Spectrometer ($I$ vs $\Delta\lambda = \lambda' - \lambda_0$ or Raman shift $\Delta\tilde{\nu} \in [200, 3500]\text{ cm}^{-1}$).
- Whiteboard numerical check ($\lambda_0 = 500\text{ nm}$, $\Delta\tilde{\nu} = 1000\text{ cm}^{-1}$):
  - $k_0 = 2\pi \cdot 20000\text{ cm}^{-1}$
  - $k' = 2\pi \cdot 19000\text{ cm}^{-1} \implies \lambda' = 10^4 / 19\text{ nm} \approx 526.32\text{ nm}$
  - $\Delta\lambda = 10^4 / (20 \times 19)\text{ nm} \approx 26.32\text{ nm}$

## Required Inputs
1. Number of graphene layers: `1 – 10`
2. Defect percentage:
   - Vacancy: `0 – 10%`
   - Large impurity: `0 – 10%`

## Required Output
- Raman shifts of graphene layers modified by layer count, vacancy percentage, and large impurity percentage (`D`, `G`, `D'`, `2D`, `D+D'` bands).
