# Number audit: every number in the report and where it came from

State on 2026-12-20 against `origin/main` at `215f8fb` (post-#76). Source file:
`project-fabrication-sim/report/manuscript.md`. This file is in the report's build tree and is
not part of the graded .docx.

Method: a tokenizer extracted every numeric token from the manuscript (front matter, abstract,
§a-§f prose, tables, captions and table notes, and references). It found 857 occurrences
(265 audited rows after grouping a value that appears in the same role). Every
occurrence is assigned to exactly one row; the coverage check is in
`project-fabrication-sim/verification/p2-report-audit.md`. Paths in the Producer column are
relative to `project-fabrication-sim/` unless they name `project-fabrication-sim/` or a branch.
`constants.md` is the constants table on branch `research/p2-constants` (at `2de7091`).

Kinds: **model output** (a script in this repo evaluates the kernel), **input constant** (a sweep
or recipe value set by a script), **literature constant** (a cited source), **derived** (a shown
hand calculation, closed-form check, difference, tolerance or formula constant), **inferred**
(an estimate not read or computed directly), and **locator** (non-quantitative slide, table, figure,
section, ticket, citation, DOI, page, year or identifier token). The Audit status column is `ok`
when the value matches its producer; otherwise it names the finding in
`verification/p2-report-audit.md`.

Rows: 265; numeric token occurrences covered: 857; rows with a finding: 12.

| # | Value | Unit | Where it appears | Producer | Kind | Audit status |
|---:|:---|:---|:---|:---|:---|:---|
| 1 | 2111011090 | student id | front L3 | Front matter author ID (Mohamed Oboda), plan.md/Canvas brief | locator | ok |
| 2 | 2311011039 | student id | front L3 | Front matter author ID (Mert Solmaz), plan.md/Canvas brief | locator | ok |
| 3 | 2026 | year | front L4 | Affiliation Fall 2026-2027; reference issue dates | locator | ok |
| 4 | 2027 | year | front L4; refs L136, L138, L140 | Affiliation Fall 2026-2027 | locator | ok |
| 5 | 900 | degC | front L5; §b L23, L25; §c L37, L39; §d L45; §e L61, L70, L83, L85, L87, L91, L95, L109, L110, L112, L118; §f L124, L126, L128 | sweep T_START figures/make_oxidation.py / predep recipes figures/make_diffusion.py / D05 s23 / constants.md (branch research/p2-constants) §4.10 | input constant (cited source) | ok |
| 6 | 1200 | degC | front L5; §a L13; §b L21; §c L33, L37, L39; §d L45, L47; §e L61, L73, L79, L83, L85, L87, L91, L93; §f L124 | sweep T_STOP figures/make_oxidation.py / D04 s13 / figures/make_diffusion.py As drive-in / constants.md (branch research/p2-constants) §4.10 | input constant (cited source) | ok |
| 7 | 38.7 | nm | front L5; §e L83, L85; §f L124 | figures/oxidation_sweep.csv row (1000,dry,100,arrhenius) col thickness_after_1h_nm 38.6925 rounded; figures/make_oxidation.py | model output | ok |
| 8 | 389.5 | nm | front L5; §e L83; §f L124 | figures/oxidation_sweep.csv row (1000,wet,100,arrhenius) col thickness_after_1h_nm 389.518 rounded; figures/make_oxidation.py | model output | ok |
| 9 | 1 / 1.0 | h | front L5; §e L64, L79, L83, L85; §f L124 | figures/make_oxidation.py OXIDE_TIME_H=1.0 / report/tables/table_parameters.md row 'Oxidation: Time' / figures/oxidation_sweep.csv 1 h column | input constant | ok |
| 10 | 1000 | degC | front L5; §c L33, L35; §d L45, L51; §e L79, L83, L85, L87, L107; §f L124, L128 | sweep temperature figures/make_oxidation.py / D04 s13 Table 2 row / constants.md (branch research/p2-constants) §4.1-4.2 | input constant (cited source) | ok |
| 11 | 100 | orientation | front L5; §b L27; §c L31, L35, L41; §d L45, L51; §e L55, L63, L83, L85, L87, L107, L108; §f L124 | fabsim/cli.py --orientation 100 default / D04 s16 (100) factor / figures/oxidation_sweep.csv and figures/diffusion_sweep.csv col orientation | input constant / literature constant | ok |
| 12 | 178.8 | nm | front L5; §e L83; §f L124 | figures/oxidation_sweep.csv row (1200,dry,100,arrhenius) col thickness_after_1h_nm 178.794 rounded; figures/make_oxidation.py | model output | ok |
| 13 | 868.1 | nm | front L5; §e L83; §f L124 | figures/oxidation_sweep.csv row (1200,wet,100,arrhenius) col thickness_after_1h_nm 868.113 rounded; figures/make_oxidation.py | model output | ok |
| 14 | 1e14 | cm^-3 | front L5; §d L45; §e L69, L93, L97; §f L124 | figures/make_diffusion.py SWEEP_C_B_CM3 lower bound; figures/diffusion_sweep.csv col background_C_B_cm3 | input constant | ok |
| 15 | 1e17 | cm^-3 | front L5; §d L45; §e L69, L93, L95, L97; §f L124 | figures/make_diffusion.py SWEEP_C_B_CM3 upper bound; DIFC col background_C_B_cm3 | input constant | ok |
| 16 | 1.45 | um | front L5 | figures/diffusion_sweep.csv row (sweep,B,1e+14) col drivein_xj_um 1.44899 rounded; abstract | model output | ok |
| 17 | 0.817 | um | front L5 | figures/diffusion_sweep.csv row (sweep,B,1e+17) col drivein_xj_um 0.81721 rounded; abstract | model output | ok |
| 18 | 2.07 | um | front L5 | figures/diffusion_sweep.csv row (sweep,As,1e+14) col drivein_xj_um 2.06714 rounded; abstract | model output | ok |
| 19 | 1.49 | um | front L5 | figures/diffusion_sweep.csv row (sweep,As,1e+17) col drivein_xj_um 1.48720 rounded; abstract | model output | ok |
| 20 | 0 | — | front L5; §a L15; §c L41; §d L45; §e L91 | function notation C(0,t) / C0; not a measured quantity | notation | ok |
| 21 | 0.84 | % | front L5; §e L118 | figures/diffusion_results.md Table 1 largest relative offset (2.71708e18 vs 2.74e18 expected) | derived (relative difference) | ok |
| 22 | 1 | — | §a L11, L13; §b L21; §c L31, L33; §d L47; refs L132 | References list entry [1]; citation marker sits where the source does the work (first-appearance order checked) | locator | ok |
| 23 | 2 | formula coefficient | §a L11, L13, L15; §b L25; §c L31, L33, L37, L39, L41; §d L47, L49; §e L85, L87, L91, L93, L97, L116; §f L122, L128; refs L134 | erfc/Gaussian expressions C(x,t)=..., Q=2C_s sqrt(Dt/pi), 2sqrt(Dt) width, (2C01/pi) prefactor; D05 s11-s15; P §7.2.7-7.2.8; constants.md (branch research/p2-constants) §2.2 | derived (formula) | ok |
| 24 | 3 | — | §a L11, L13; §b L21, L27; §c L31, L33, L35, L41; §d L45, L47, L51; §e L83, L85; §f L122, L124; refs L136 | References list entry [3]; citation marker sits where the source does the work (first-appearance order checked) | locator | ok |
| 25 | 0.44 | fraction | §a L11; §c L35 | D04 s6 silicon consumed below original interface; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 26 | 0.56 | fraction | §a L11; §c L35 | D04 s6 oxide above original interface; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 27 | 1 | atm | §a L13; §c L31; §e L87 | D04 s16 / Plummer Table 6.2: 1 atm total pressure; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 28 | 111 | orientation | §a L13; §b L21, L27; §c L31, L33, L41; §d L45, L51; §e L55, L63, L83, L87; §f L124 | D04 s13 Table 1-2 / s16 qualification (111); constants.md (branch research/p2-constants) §1.2-1.3 | literature constant / input constant | ok |
| 29 | 700 | degC | §a L13; §b L21; §c L31, L33; §d L47 | D04 s16 Table 6.2 validity range lower bound / D04 s13 Table 2 row; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 30 | 1.68 | factor | §a L13; §c L31; §d L51; §e L83; §f L124 | D04 s16/P Table 6.2 note (B/A)111 = 1.68 (B/A)100; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 31 | 1.45 | factor | §a L13; §c L31 | D04 s16 (B/A)110 = 1.45 (B/A)100; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 32 | 4 | — | §a L15, L17; §b L25, L27; §c L31, L37, L39, L41; §d L45, L47, L49; §e L91, L93; §f L122, L128; refs L138 | References list entry [4]; citation marker sits where the source does the work (first-appearance order checked) | locator | ok |
| 33 | 1 | exponent | §a L17 | reciprocal 1/T in Arrhenius exponent; D05 s20/s22; constants.md (branch research/p2-constants) §1.3/§2.2 | derived (formula) | ok |
| 34 | 3.9 | — | §b L21 | D04 s9 SiO2 relative permittivity; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 35 | 1 | 10^7 V/cm | §b L21 | D04 s9 breakdown field lower bound 1 to 1.5e7 V/cm; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 36 | 1.5 × 10⁷ | V/cm | §b L21 | D04 s9 breakdown field 1 to 1.5e7 V/cm; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 37 | 1.46 | — | §b L21 | D04 s9 refractive index at 633 nm; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 38 | 633 | nm | §b L21 | D04 s9 refractive-index wavelength; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 39 | 2.25 | g/cm^3 | §b L21 | D04 s18 dry oxide density; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 40 | 2.15 | g/cm^3 | §b L21 | D04 s18 wet oxide density; constants.md (branch research/p2-constants) §1.4 | literature constant | ok |
| 41 | 22 | mm | §b L21 | Deal and Grove [1] 22-mm (111) silicon slices (PDF p. 3773) | literature constant | ok |
| 42 | 1.45 × 10¹⁶ | cm^-3 | §b L21 | Deal and Grove [1] §3 C_B = 1.45e16 cm^-3 (PDF p. 3773) | literature constant | ok |
| 43 | 95 | degC | §b L21; §c L31 | Deal and Grove [1] 95 C H2O bubbler / D04 s16 wet O2 row; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 44 | 4 | — | §b L23; §d L47, L49 | References [5] ICW #4 brief | locator | ok |
| 45 | 5 | — | §b L23; §d L47, L49; refs L140 | References list entry [5]; citation marker sits where the source does the work (first-appearance order checked) | locator | ok |
| 46 | 2 × 10¹⁴ | cm^-3 | §b L23 | ICW #4 brief C_B = 2e14 cm^-3; reference [5] ICW4.docx | literature constant | ok |
| 47 | 1 × 10¹⁵ / 1e15 | cm^-2 | §b L23; §e L95 | ICW #4 brief predep dose Q = 1e15 cm^-2; reference [5] ICW4.docx | literature constant | ok |
| 48 | 1175 | degC | §b L23 | ICW #4 brief T_max; reference [5] ICW4.docx | literature constant | ok |
| 49 | 2000 | nm | §b L23; refs L134 | ICW #4 brief target x_j,di = 2000 nm; reference [5] ICW4.docx | literature constant | ok |
| 50 | 7.00 × 10²⁰ / 7.00e20 | cm^-3 | §b L23; §c L39; §e L72, L91 | Plummer Fig. 7.4 (p. 340)/D05 s6 P at 900 C; constants.md (branch research/p2-constants) §1.3; figures/make_diffusion.py SWEEP_RECIPES P | literature constant / input constant | ok |
| 51 | 7.38 × 10⁻¹⁶ | cm^2/s | §b L23 | D_P(900 C) ICW #4 design; constants.md (branch research/p2-constants) §4.10 (from D0=4.70, E_A=3.68) | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 52 | 2172 | s | §b L23 | ICW #4 design predep time solved from Q=2C_s sqrt(Dt/pi); constants.md (branch research/p2-constants) §4.10 | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 53 | 36.2 | min | §b L23 | 2172 s / 60; constants.md (branch research/p2-constants) §4.10 | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 54 | 91.9 | nm | §b L23 | x_j,pre = 3.629 x 25.32 nm; constants.md (branch research/p2-constants) §4.10 | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 55 | 1150 | degC | §b L23 | ICW #4 design drive-in temperature; constants.md (branch research/p2-constants) §4.10 | derived (design) | unsourced in report sentence (cites [5] only); see Findings |
| 56 | 4.41 × 10⁻¹³ | cm^2/s | §b L23 | D_P(1150 C)=4.70 exp(-3.68/(8.62e-5*1423.15)); constants.md (branch research/p2-constants) §4.10 | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 57 | 1979 | s | §b L23 | ICW #4 design drive-in numerical solution t2=1979 s; constants.md (branch research/p2-constants) §4.10 | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 58 | 33.0 | min | §b L23 | 1979 s / 60; constants.md (branch research/p2-constants) §4.10 drive-in numerical solution | derived (hand calculation) | unsourced in report sentence (cites [5] only); see Findings |
| 59 | 05 | — | §b L25, L27; §c L37, L39; §d L45, L47; §e L76, L77, L79, L91, L93, L95, L97; §f L128 | References [4] D. Hah, 5. Dopant introduction, deck 05 | locator | ok |
| 60 | 23 | — | §b L25; §c L37, L39 | course deck slide locator (D05 s23) | locator | ok |
| 61 | 24 | — | §b L25; §c L37 | course deck slide locator (D05 s24) | locator | ok |
| 62 | 1 × 10¹⁶ / 1e16 | cm^-3 | §b L25; §d L45; §e L76, L91, L93, L95, L97, L109, L111 | figures/diffusion_sweep.csv deck05_handcheck background_C_B_cm3 / SWEEP_C_B_CM3; D05 s23 | input constant | ok |
| 63 | 1.3 × 10²⁰ / 1.3e20 | cm^-3 | §b L25; §c L39; §e L77, L91, L93, L95, L97, L110; §f L128 | D05 s23 quoted C0=1.3e20 cm^-3; constants.md (branch research/p2-constants) §4.7; figures/make_diffusion.py DECK05_C_S_CM3 | literature constant / input constant | ok |
| 64 | 10 | min | §b L25 | D05 s23-24 predep time 10 min = 600 s; constants.md (branch research/p2-constants) §4.7 | literature constant | ok |
| 65 | 41.8 | nm | §b L25; §c L39; §d L47; §e L109, L116, L118 | constants.md (branch research/p2-constants) §4.7 hand value 41.8 nm (D05 s23-24); analytic row report/tables/table_handcheck.md | derived (closed-form check) | ok |
| 66 | 1.1 × 10¹⁴ / 1.1e14 | cm^-2 | §b L25; §c L39; §d L47; §e L110, L116, L118; §f L126 | constants.md (branch research/p2-constants) §4.7 hand value 1.1e14 cm^-2 (D05 s23-24); analytic row report/tables/table_handcheck.md | derived (closed-form check) | ok |
| 67 | 1100 | degC | §b L25; §c L33, L37, L39; §d L45, L47, L51; §e L70, L73, L79, L85, L87, L91, L93, L95, L108, L118; §f L128 | sweep/drive-in temperature figures/make_oxidation.py and figures/make_diffusion.py / D04 s13 / D05 s24 / constants.md (branch research/p2-constants) §4.2,§4.8 | input constant (cited source) | ok |
| 68 | 60 | min | §b L25 | D05 s23-24 drive-in time 60 min = 3600 s; constants.md (branch research/p2-constants) §4.8 | literature constant | ok |
| 69 | 1.076 | um | §b L25; §d L47; §e L111, L116, L118 | constants.md (branch research/p2-constants) §4.8 hand value/D05 s24 recorded 1.076 um; analytic row report/tables/table_handcheck.md | derived (closed-form check) | ok |
| 70 | 6 | — | §b L25 | course deck slide locator (D05 s6) | locator | ok |
| 71 | 7.4 | — | §b L25; §c L39; §d L47; §e L93; §f L128 | figure locator (Plummer Fig. 7.4, p. 340; D05 s6) | locator | ok |
| 72 | 1.20 × 10²⁰ / 1.20e20 | cm^-3 | §b L25; §c L39; §e L72, L91, L93; §f L128 | Plummer Fig. 7.4 (p. 340)/D05 s6 B at 900 C; constants.md (branch research/p2-constants) §1.3; figures/make_diffusion.py SWEEP_RECIPES B | literature constant / input constant | ok |
| 73 | 1 | constant | §c L31 | quadratic closed-form algebra x0=(A/2)[sqrt(1+4B(t+tau)/A^2)-1]; D04 s11; constants.md (branch research/p2-constants) §2.1 | derived (algebra) | ok |
| 74 | 4 | coefficient | §c L31 | quadratic solution of x0^2/B + x0/(B/A) = t+tau (rationalized 2B(t+tau)/[A(1+sqrt(1+4B(t+tau)/A^2))]); D04 s11; constants.md (branch research/p2-constants) §2.1 | derived (algebra) | ok |
| 75 | 8.62 × 10⁻⁵ | eV/K | §c L31, L37; §d L47 | D05 s20 table / ICW4 header Boltzmann k; constants.md (branch research/p2-constants) §1.1 | literature constant | ok |
| 76 | 273.15 | K | §c L31, L37; §d L47 | T0 = 273.15 K, ICW4 header; constants.md (branch research/p2-constants) §1.1 | literature constant | ok |
| 77 | 7.72 × 10² | um^2/h | §c L31 | D04 s16 Table 6.2 dry O2 C1; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 78 | 1.23 | eV | §c L31, L33 | D04 s16 Table 6.2 dry O2 E1; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 79 | 6.23 × 10⁶ | um/h | §c L31 | D04 s16 Table 6.2 dry O2 C2; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 80 | 2.0 | eV | §c L31 | D04 s16 Table 6.2 dry O2 E2; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 81 | 3.86 × 10² | um^2/h | §c L31 | D04 s16 Table 6.2 wet H2O C1; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 82 | 0.78 | eV | §c L31 | D04 s16 Table 6.2 wet H2O E1; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 83 | 1.63 × 10⁸ | um/h | §c L31 | D04 s16 Table 6.2 wet H2O C2; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 84 | 2.05 | eV | §c L31, L33 | D04 s16 Table 6.2 wet H2O E2; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 85 | 1200 | degC | §c L31 | D04 s16 Table 6.2 validity range 700-1200 C; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 86 | 3.708 × 10⁶ | um/h | §c L31 | 6.23e6 / 1.68 (dry C2 for (100)); constants.md (branch research/p2-constants) §1.2 | derived (hand calculation) | ok |
| 87 | 9.702 × 10⁷ | um/h | §c L31 | 1.63e8 / 1.68 (wet C2 for (100)); constants.md (branch research/p2-constants) §1.2 | derived (hand calculation) | ok |
| 88 | 110 | orientation | §c L31 | D04 s16 (B/A)110 orientation label; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 89 | 13 | — | §c L33; §d L45, L47 | course deck slide locator (D04 s13) | locator | ok |
| 90 | 16 | — | §c L33; §d L45, L47 | course deck slide locator (D04 s16) | locator | ok |
| 91 | 13 | count | §c L33; §d L45; §e L118; §f L126 | count of cross-check rows/constants-table values: figures/diffusion_results.md Table 1 (13 rows) / figures/make_diffusion.py checks 13 values | derived (count) | ok |
| 92 | 920 | degC | §c L33; §d L47; §e L79, L85, L87 | D04 s13 Table 1-2 rows; figures/make_oxidation.py TABLE_TEMPERATURES_C; figures/oxidation_sweep.csv | literature constant / input constant | ok |
| 93 | 800 | degC | §c L33, L39 | D04 s13 Table 2 row / constants.md (branch research/p2-constants) §1.3 C_s span start | literature constant | ok |
| 94 | 5 | % | §c L33; §d L47; §e L85; §f L128 | constants.md (branch research/p2-constants) §5.3 table-vs-Arrhenius spread (approx. 5-15 %) | inferred (range) | inferred, not written as inferred; see Findings |
| 95 | 15 | % | §c L33; §e L85; §f L128 | constants.md (branch research/p2-constants) §5.3 table-vs-Arrhenius spread (approx. 5-15 %) | inferred (range) | inferred, not written as inferred; see Findings |
| 96 | 2.85 | h | §c L33; §d L45, L51; §e L85, L107, L116; §f L128 | constants.md (branch research/p2-constants) §4.1 hand value 2.8539 h rounded 2.85 h; analytic row report/tables/table_handcheck.md | derived (closed-form check) | ok |
| 97 | 0.67 | h | §c L33; §d L45, L51; §e L108, L116 | constants.md (branch research/p2-constants) §4.2 hand value (0.6714 h rounded to 0.67 h) | derived (closed-form check) | ok |
| 98 | 15 | slide | §c L33 | D04 slide 15 Arrhenius plot labels; reference [3] | locator | ok |
| 99 | 1.24 | eV | §c L33 | D04 s15 dry E1 plot label (discrepancy vs Table 6.2 1.23 eV); constants.md (branch research/p2-constants) §5.4 | literature constant | ok |
| 100 | 1.96 | eV | §c L33 | D04 s15 wet E2 plot label (discrepancy vs Table 6.2 2.05 eV); constants.md (branch research/p2-constants) §5.4 | literature constant | ok |
| 101 | 6.2 | — | §c L33; §d L47; §e L87 | table locator (D04 s16 / Plummer Table 6.2) | locator | ok |
| 102 | 0.067 | h | §c L33; §d L47 | D04 s13 Table 2 dry 1100 C row, tau col; constants.md (branch research/p2-constants) §1.2; discrepancy vs DG65 Table II recorded in constants.md (branch research/p2-constants) §5 | literature constant | ok |
| 103 | 1100 | degC | §c L33; §e L111, L112 | D05 s24 drive-in 1100 C / D04 s13 dry 1100 C row; constants.md (branch research/p2-constants) §1.2/§4.8 | literature constant | ok |
| 104 | 0.076 | h | §c L33; §d L47 | Deal and Grove [1] Table II dry 1100 C, tau col (PDF p. 3775) | literature constant | ok |
| 105 | 20 | nm | §c L35 | x_i=20 nm example for tau=(x_i^2+A x_i)/B; constants.md (branch research/p2-constants) §4.4 | input example / derived | ok |
| 106 | 0.508 | h | §c L35 | tau = (x_i^2 + A x_i)/B at 1000 C dry (100), x_i=20 nm; constants.md (branch research/p2-constants) §4.4 | derived (hand calculation) | ok |
| 107 | 0.37 | h | §c L35; §d L51; §e L85; §f L128 | D04 s13 Table 2 dry 1000 C row, tau col; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 108 | 15 | nm | §c L35 | inferred from tabulated tau=0.37 h via tau=(x_i^2+Ax_i)/B; constants.md (branch research/p2-constants) §4.4 | inferred | inferred, not written as inferred; see Findings |
| 109 | 100 | nm | §c L35; §d L45, L51; §e L65, L83, L85, L87; §f L128 | figures/make_oxidation.py TARGET_NM['dry']=100 nm / constants.md (branch research/p2-constants) §4.1 hand check / §4.5 consumption example | input constant / derived (closed-form check) | ok |
| 110 | 44 | nm | §c L35 | 0.44 x 100 nm; constants.md (branch research/p2-constants) §4.5 | derived (hand calculation) | ok |
| 111 | 56 | nm | §c L35 | 0.56 x 100 nm; constants.md (branch research/p2-constants) §4.5 | derived (hand calculation) | ok |
| 112 | 500 | nm | §c L35; §d L51; §e L66, L83, L85, L87, L108 | figures/make_oxidation.py TARGET_NM['wet']=500 nm / constants.md (branch research/p2-constants) §4.2 hand check / §4.5 consumption example | input constant / derived (closed-form check) | ok |
| 113 | 220 | nm | §c L35 | 0.44 x 500 nm; constants.md (branch research/p2-constants) §4.5 | derived (hand calculation) | ok |
| 114 | 280 | nm | §c L35 | 0.56 x 500 nm; constants.md (branch research/p2-constants) §4.5 | derived (hand calculation) | ok |
| 115 | 1.0 | cm^2/s | §c L37 | D0(B)=1.0 cm^2/s, P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 116 | 3.5 | eV | §c L37 | E_A(B) P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 117 | 4.70 | cm^2/s | §c L37 | D0(P) P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 118 | 3.68 | eV | §c L37 | E_A(P) P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 119 | 9.17 | cm^2/s | §c L37 | D0(As) P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 120 | 3.99 | eV | §c L37 | E_A(As) P Table 7.3/D05 s20; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 121 | 7.3 | — | §c L37 | table locator (D04 s16 / Plummer Table 7.3) | locator | ok |
| 122 | 20 | — | §c L37 | course deck slide locator (D05 s20) | locator | ok |
| 123 | 6 | — | §c L37; refs L142 | References list entry [6]; citation marker sits where the source does the work (first-appearance order checked) | locator | ok |
| 124 | 9.31 × 10⁻¹⁶ | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table B 900 C (from D0=1.0, E_A=3.5) | derived (computed from literature) | ok |
| 125 | 1.07 × 10⁻¹² | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table B 1200 C | derived (computed from literature) | ok |
| 126 | 7.38 × 10⁻¹⁶ | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table P 900 C (from D0=4.70, E_A=3.68) | derived (computed from literature) | ok |
| 127 | 1.22 × 10⁻¹² | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table P 1200 C | derived (computed from literature) | ok |
| 128 | 6.71 × 10⁻¹⁷ | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table As 900 C | derived (computed from literature) | ok |
| 129 | 2.07 × 10⁻¹³ | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table As 1200 C | derived (computed from literature) | ok |
| 130 | 9.3 × 10⁻¹⁶ / 9.3e-16 | cm^2/s | §c L37; §e L118; §f L126 | D05 s23-24 quoted rounded D (B,900 C); constants.md (branch research/p2-constants) §4.7 quoted | literature constant / rounded hand input | ok |
| 131 | 1.43 × 10⁻¹³ / 1.43e-13 | cm^2/s | §c L37; §e L118 | D05 s24 quoted rounded D (B,1100 C); constants.md (branch research/p2-constants) §4.8 quoted | literature constant / rounded hand input | ok |
| 132 | 1.44 × 10⁻¹³ | cm^2/s | §c L37 | constants.md (branch research/p2-constants) §1.3 computed D(T) table B 1100 C | derived (computed from literature) | ok |
| 133 | 2.00 × 10²¹ / 2.00e21 | cm^-3 | §c L39; §e L72, L91 | Plummer Fig. 7.4 (p. 340)/D05 s6 As at 1100 C; constants.md (branch research/p2-constants) §1.3; figures/make_diffusion.py SWEEP_RECIPES As | literature constant / input constant | ok |
| 134 | 41.6 | nm | §c L39 | constants.md (branch research/p2-constants) §5.2 Fig. 7.4 C_s=1.20e20 calculation (u=2.782) | derived (closed-form check) | ok |
| 135 | 1.01 × 10¹⁴ | cm^-2 | §c L39 | constants.md (branch research/p2-constants) §5.2 alternative C_s=1.20e20 Q=1.01e14 cm^-2 | derived (hand calculation) | ok |
| 136 | 2.8 / 2.80 | root | §c L39; §d L47; §e L85; §f L128 | D05 s23 deck uses u=2.8; constants.md (branch research/p2-constants) §4.7 | literature constant | ok |
| 137 | 7.7 × 10⁻⁵ | — | §c L39 | D05 s23 deck writes erfc(2.8)=7.7e-5; constants.md (branch research/p2-constants) §5.5 | literature constant | ok |
| 138 | 7.50 × 10⁻⁵ | — | §c L39 | exact erfc(2.8)=7.50e-5; constants.md (branch research/p2-constants) §5.5 | derived (hand calculation) | ok |
| 139 | 7.692 × 10⁻⁵ | — | §c L39 | C_B/C_s = 1e16/1.3e20 = 7.692e-5; constants.md (branch research/p2-constants) §4.7 | derived (hand calculation) | ok |
| 140 | 2.796 | root | §c L39 | exact erfc^-1(7.692e-5); constants.md (branch research/p2-constants) §5.5 | derived (hand calculation) | ok |
| 141 | 0.0329 | ratio | §c L41 | constants.md (branch research/p2-constants) §4.8 validity check (7.47e-7 / 2.269e-5); D05 s24 | derived (hand calculation) | ok |
| 142 | 500 / 500.0 | nm | §d L45, L51 | figures/make_oxidation.py TARGET_NM['wet']=500 and hand check; constants.md (branch research/p2-constants) §4.2; CLI output Thickness 500.0 nm in VERIFICATION.md | input constant / model output | ok |
| 143 | 0.6714 | h | §d L45, L51; §e L85, L108, L116 | figures/oxidation_sweep.csv row (1100,wet,100,table) col time_to_target_h (0.671373); constants.md (branch research/p2-constants) §4.2; CLI verified in VERIFICATION.md | model output / closed-form check | ok |
| 144 | 25 | degC | §d L45; §e L61, L83, L87 | figures/make_oxidation.py T_STEP_C=25; figures/oxidation_sweep.csv | input constant | ok |
| 145 | 6 | count | §d L45 | figures/make_sensitivity.py six parameter families (line 16) | structural count | ok |
| 146 | 15 | — | §d L47 | course deck slide locator (D04 s15) | locator | ok |
| 147 | 600 | degC | §d L47 | D05 s20/Plummer Table 7.3 diffusivity fit range 600-1200 C; constants.md (branch research/p2-constants) §1.3 | literature constant | ok |
| 148 | 0.00026 | um/h | §d L47 | D04 s13 Table 2 dry 700 C row, B/A col; constants.md (branch research/p2-constants) §3.2 | literature constant | ok |
| 149 | 81.0 | h | §d L47 | D04 s13 Table 2 dry 700 C row, tau col; constants.md (branch research/p2-constants) §1.2 | literature constant | ok |
| 150 | 0.0117 | um^2/h | §d L51 | D04 s13 Table 2 dry 1000 C row, B col; constants.md (branch research/p2-constants) §3.2 | literature constant | ok |
| 151 | 0.165 | um | §d L51 | D04 s13 Table 2 dry 1000 C row, A111 col; constants.md (branch research/p2-constants) §3.2 | literature constant | ok |
| 152 | 0.2772 | um | §d L51 | 1.68 x 0.165 um (D04 s13 Table 2 dry 1000 C A111, (100) factor 1.68); constants.md (branch research/p2-constants) §4.1 | derived (hand calculation) | ok |
| 153 | 1.90 | h | §d L51 | D04 s13 Table 2 dry 1000 C (111) hand value 1.895 h; constants.md (branch research/p2-constants) §4.1 | derived (closed-form check) | ok |
| 154 | 0.510 | um^2/h | §d L51 | D04 s13 Table 1 wet 1100 C row, B col; constants.md (branch research/p2-constants) §3.2 | literature constant | ok |
| 155 | 0.11 | um | §d L51 | D04 s13 Table 1 wet 1100 C row, A111 col; constants.md (branch research/p2-constants) §3.2 | literature constant | ok |
| 156 | 0.1848 | um | §d L51 | 1.68 x 0.11 um (D04 s13 Table 1 wet 1100 C A111, (100) factor 1.68); constants.md (branch research/p2-constants) §4.2 | derived (hand calculation) | ok |
| 157 | 0 | h | §d L51; §e L85, L87, L116 | tabulated tau=0 (D04 s13 wet rows; Arrhenius model default tau=0 in fabsim/oxidation.py); constants.md (branch research/p2-constants) §1.2/§3 | input constant | ok |
| 158 | 10 | count | §e L55, L97 | figures/make_diffusion.py SWEEP_C_B_CM3 has 10 log-spaced C_B values; figures/diffusion_sweep.csv | input constant | ok |
| 159 | 10 | count | §e L69 | C_B sweep has 10 log-spaced values; figures/make_diffusion.py SWEEP_C_B_CM3 / report/tables/table_parameters.md | input constant | ok |
| 160 | 600 | s | §e L71, L91, L95, L109, L110, L112 | figures/make_diffusion.py SWEEP_RECIPES predep t=600 s / DECK05_PREDEP_TIME_S=600; D05 s23 10 min | input constant | ok |
| 161 | 3600 | s | §e L74, L91, L95, L111, L112 | figures/make_diffusion.py SWEEP_RECIPES drive-in t=3600 s / DECK05_DRIVEIN_TIME_S; D05 s24 60 min | input constant | ok |
| 162 | 1 | nm | §e L75, L85 | figures/make_diffusion.py PROFILE_X_NM lower bound 1 nm; figures/diffusion_profiles.csv depth grid | input constant | ok |
| 163 | 1e4 | nm | §e L75 | figures/make_diffusion.py PROFILE_X_NM upper bound 1e4 nm; figures/diffusion_profiles.csv depth grid | input constant | ok |
| 164 | 241 | count | §e L75 | figures/make_diffusion.py PROFILE_X_NM has 241 log-spaced points; figures/diffusion_profiles.csv | input constant | ok |
| 165 | 1 | precision | §e L79 | report/tables/table_parameters.md table note: temperatures to nearest 1 C | derived (reporting convention) | ok |
| 166 | 1 | — | §e L83, L85 | figure locator (report figure 1) | locator | ok |
| 167 | 136.0 | nm | §e L83 | figures/oxidation_sweep.csv row (900,wet,100,arrhenius) col thickness_after_1h_nm 136.035 rounded; figures/make_oxidation.py | model output | ok |
| 168 | 9.3 | nm | §e L83 | figures/oxidation_sweep.csv row (900,dry,100,arrhenius) col thickness_after_1h_nm 9.34229 rounded; figures/make_oxidation.py | model output | ok |
| 169 | 1 | — | §e L83, L87, L91, L118; §f L126 | table locator (report/study Table 1) | locator | ok |
| 170 | 54.4 | nm | §e L83; §f L124 | figures/oxidation_sweep.csv row (1000,dry,111,arrhenius) col thickness_after_1h_nm; figures/make_oxidation.py | model output | ok |
| 171 | 450.5 | nm | §e L83; §f L124 | figures/oxidation_sweep.csv row (1000,wet,111,arrhenius) col thickness_after_1h_nm; figures/make_oxidation.py | model output | ok |
| 172 | 194.0 | nm | §e L83 | figures/oxidation_sweep.csv row (1200,dry,111,arrhenius) col thickness_after_1h_nm; figures/make_oxidation.py | model output | ok |
| 173 | 12.9539 | h | §e L85 | figures/oxidation_sweep.csv row (900,dry,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 174 | 3.16975 | h | §e L85 | figures/oxidation_sweep.csv row (1000,dry,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 175 | 0.395047 | h | §e L85 | figures/oxidation_sweep.csv row (1200,dry,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 176 | 4.7305 | h | §e L85 | figures/oxidation_sweep.csv row (900,wet,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 177 | 1.45836 | h | §e L85 | figures/oxidation_sweep.csv row (1000,wet,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 178 | 0.354148 | h | §e L85 | figures/oxidation_sweep.csv row (1200,wet,100,arrhenius) col time_to_target_h; figures/make_oxidation.py | model output | ok |
| 179 | 3.1698 | h | §e L85 | figures/oxidation_sweep.csv row (1000,dry,100,arrhenius) col time_to_target_h 3.16975 rounded; figures/oxidation_results.md Table 2 | model output | ok |
| 180 | 49.1 | nm | §e L85 | figures/oxidation_sweep.csv row (1000,dry,100,table) col thickness_after_1h_nm 49.1204 rounded; figures/make_oxidation.py | model output | ok |
| 181 | 2.8539 | h | §e L85, L116 | figures/oxidation_sweep.csv row (1000,dry,100,table) col time_to_target_h 2.85393; figures/oxidation_results.md Table 2; constants.md (branch research/p2-constants) §4.1 | model output / closed-form check | ok |
| 182 | 1.7 | % | §e L85 | derived from 2.80 h vs 2.85 h: 1.754 % (1.80 % vs exact 2.85393 h); 1.896 % using unrounded 2.79975 h; rounds to 1.8-1.9 %, not 1.7 % | derived (relative difference) | mismatch: manuscript prints 1.7 %; see Findings |
| 183 | 4.1 | section | §e L85, L101 | constants.md (branch research/p2-constants) section 4.1 | locator | ok |
| 184 | 0.6425 | h | §e L85 | figures/oxidation_sweep.csv row (1100,wet,100,arrhenius) col time_to_target_h (0.642538); figures/oxidation_results.md Table 2 | model output | ok |
| 185 | 9.30836e-16 | cm^2/s | §e L91, L118; §f L126 | figures/diffusion_sweep.csv row deck05_handcheck col predep_D_cm2_per_s; fabsim.diffusion.diffusivity(B,900 C) | model output | ok |
| 186 | 1.09625e14 | cm^-2 | §e L91, L118; §f L126 | figures/diffusion_sweep.csv row deck05_handcheck col predep_Q_cm2; fabsim.diffusion.predeposition | model output | ok |
| 187 | 41.79 | nm | §e L91, L93, L109 | verification/p2-diffusion-proof.md #179 tool value 41.786949 nm rounded 4 sig figs; report/tables/table_handcheck.md | model output | ok |
| 188 | 2.71708e18 | cm^-3 | §e L91, L118 | figures/diffusion_sweep.csv row deck05_handcheck col drivein_C0_cm3; fabsim.drivein.drivein | model output | ok |
| 189 | 1.078 | um | §e L91, L93, L111 | verification/p2-diffusion-proof.md #179 tool value 1.077806 um rounded 4 sig figs; report/tables/table_handcheck.md | model output | ok |
| 190 | 3 | — | §e L91, L93 | figure locator (report figure 3) | locator | ok |
| 191 | 1.01193e14 | cm^-2 | §e L91 | figures/diffusion_sweep.csv rows sweep, species=B, col predep_Q_cm2 | model output | ok |
| 192 | 5.25532e14 | cm^-2 | §e L91 | figures/diffusion_sweep.csv rows sweep, species=P, col predep_Q_cm2 | model output | ok |
| 193 | 8.01492e15 | cm^-2 | §e L91 | figures/diffusion_sweep.csv rows sweep, species=As, col predep_Q_cm2 | model output | ok |
| 194 | 52.077 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,B,1e+14) col predep_xj_nm; figures/diffusion_results.md Table 3 | model output | ok |
| 195 | 35.316 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,B,1e+17) col predep_xj_nm; figures/diffusion_results.md Table 3 | model output | ok |
| 196 | 1.44899 | um | §e L93; §f L124 | figures/diffusion_sweep.csv row (sweep,B,1e+14) col drivein_xj_um | model output | ok |
| 197 | 0.81721 | um | §e L93; §f L124 | figures/diffusion_sweep.csv row (sweep,B,1e+17) col drivein_xj_um; figures/diffusion_results.md Table 3 | model output | ok |
| 198 | 49.508 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+14) col predep_xj_nm; figures/diffusion_results.md Table 3 | model output | ok |
| 199 | 35.785 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+17) col predep_xj_nm; figures/diffusion_results.md Table 3 | model output | ok |
| 200 | 1.58259 | um | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+14) col drivein_xj_um; figures/diffusion_results.md Table 3 | model output | ok |
| 201 | 1.01680 | um | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+17) col drivein_xj_um; figures/diffusion_results.md Table 3 | model output | ok |
| 202 | 273.798 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,As,1e+14) col predep_xj_nm; figures/diffusion_results.md Table 3 | model output | ok |
| 203 | 203.698 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,As,1e+17) col predep_xj_nm | model output | ok |
| 204 | 2.06714 | um | §e L93; §f L124 | figures/diffusion_sweep.csv row (sweep,As,1e+14) col drivein_xj_um; figures/diffusion_results.md Table 3 | model output | ok |
| 205 | 1.48720 | um | §e L93; §f L124 | figures/diffusion_sweep.csv row (sweep,As,1e+17) col drivein_xj_um (1.4872); figures/diffusion_results.md Table 3 | model output | ok |
| 206 | 3 | — | §e L93 | table locator (report/study Table 3) | locator | ok |
| 207 | 41.584 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,B,1e+16) col predep_xj_nm | model output | ok |
| 208 | 1.07008 | um | §e L93 | figures/diffusion_sweep.csv row (sweep,B,1e+16) col drivein_xj_um (1.07008) | model output | ok |
| 209 | 40.831 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+16) col predep_xj_nm | model output | ok |
| 210 | 1.23455 | um | §e L93 | figures/diffusion_sweep.csv row (sweep,P,1e+16) col drivein_xj_um | model output | ok |
| 211 | 229.271 | nm | §e L93 | figures/diffusion_sweep.csv row (sweep,As,1e+16) col predep_xj_nm | model output | ok |
| 212 | 1.70260 | um | §e L93 | figures/diffusion_sweep.csv row (sweep,As,1e+16) col drivein_xj_um (1.7026) | model output | ok |
| 213 | 5 | section | §e L93 | constants.md (branch research/p2-constants) section 5 item 2/5 | locator | ok |
| 214 | 2 | section | §e L93 | constants.md (branch research/p2-constants) §5 item 2 | locator | ok |
| 215 | 0.03283 | ratio | §e L93; §f L128 | figures/diffusion_sweep.csv rows sweep, species=B, col validity_ratio (0.032831); figures/diffusion_results.md Table 2 | model output | ok |
| 216 | 0.02884 | ratio | §e L93; §f L128 | figures/diffusion_sweep.csv rows sweep, species=P, col validity_ratio (0.028839); fabsim.drivein/thermal budget inputs | model output | ok |
| 217 | 0.130029 | ratio | §e L93 | figures/diffusion_sweep.csv rows sweep, species=As, col validity_ratio; figures/diffusion_results.md Table 2 | model output | ok |
| 218 | 4.2 | section | §e L101 | constants.md (branch research/p2-constants) section 4.2 | locator | ok |
| 219 | 4.7 | section | §e L101, L118 | constants.md (branch research/p2-constants) section 4.7 | locator | ok |
| 220 | 4.9 | section | §e L101 | constants.md (branch research/p2-constants) section 4.9 | locator | ok |
| 221 | 2.854 | h | §e L107 | VERIFICATION.md #178 tool value 2.8539 h rounded 4 sig figs; report/tables/table_handcheck.md | model output | ok |
| 222 | 0.0039 | h | §e L107, L116 | VERIFICATION.md #178 difference col (2.8539 - 2.85 h) | derived (closed-form check) | ok |
| 223 | 0.005 | h / um | §e L107, L108, L111, L116, L118 | VERIFICATION.md #178 and verification/p2-diffusion-proof.md #179 tolerance cols (half last quoted digit) | derived (tolerance) | ok |
| 224 | 0.0014 | h | §e L108, L116 | verification/p2-diffusion-proof.md #179 difference col (0.671373 - 0.67 h) | derived (closed-form check) | ok |
| 225 | 0.013 | nm | §e L109, L116 | verification/p2-diffusion-proof.md #179 difference col (-0.013051 nm) | derived (closed-form check) | ok |
| 226 | 0.05 | nm / cm^-2 | §e L109, L116, L118 | verification/p2-diffusion-proof.md #179 tolerance col (±0.05 nm for 41.8 nm, ±5e12 for 1.1e14) | derived (tolerance) | ok |
| 227 | 1.096e14 | cm^-2 | §e L110 | verification/p2-diffusion-proof.md #179 tool value 1.096252e14 cm^-2 rounded 4 sig figs; report/tables/table_handcheck.md | model output | ok |
| 228 | 3.7e11 | cm^-2 | §e L110, L116 | verification/p2-diffusion-proof.md #179 difference col (-3.748e11 rounded -3.7e11 cm^-2) | derived (closed-form check) | ok |
| 229 | 5e12 | cm^-2 | §e L110, L116, L118 | verification/p2-diffusion-proof.md #179 tolerance col +/-5e12 cm^-2 | derived (tolerance) | ok |
| 230 | 0.0018 | um | §e L111, L116 | verification/p2-diffusion-proof.md #179 difference col (+0.001806 um) | derived (closed-form check) | ok |
| 231 | 227 | nm | §e L112, L116, L118 | constants.md (branch research/p2-constants) §4.9 hand value 227 nm (D05 s22); analytic row report/tables/table_handcheck.md | derived (closed-form check) | ok |
| 232 | 227.8 | nm | §e L112 | verification/p2-diffusion-proof.md #179 tool value 227.754693 nm rounded 4 sig figs; report/tables/table_handcheck.md | model output | ok |
| 233 | 0.75 | nm | §e L112, L116 | verification/p2-diffusion-proof.md #179 difference col (+0.754693 nm) | derived (closed-form check) | ok |
| 234 | 1 | nm | §e L112, L116, L118 | verification/p2-diffusion-proof.md #179 tolerance col (+/-1 nm for 227 nm) | derived (tolerance) | ok |
| 235 | 178 | — | §e L114 | verification ticket #178 (VERIFICATION.md hand-check proof oxidation) | locator | ok |
| 236 | 179 | — | §e L114 | verification ticket #179 (verification/p2-diffusion-proof.md) | locator | ok |
| 237 | 3.17 | h | §e L116 | figures/oxidation_results.md Table 2 arrhenius tau=0 row 3.1698 expected 3.17; figures/make_oxidation.py | model output (rounded) | ok |
| 238 | 0.643 | h | §e L116 | figures/oxidation_results.md Table 2 arrhenius wet row 0.6425 rounded; figures/make_oxidation.py | model output (rounded) | ok |
| 239 | 1.43934e-13 | cm^2/s | §e L118 | figures/diffusion_sweep.csv row deck05_handcheck col drivein_D_cm2_per_s; fabsim.diffusion.diffusivity(B,1100 C) | model output | ok |
| 240 | 4.8 | section | §e L118 | constants.md (branch research/p2-constants) section 4.8 | locator | ok |
| 241 | 2.74e18 | cm^-3 | §e L118 | constants.md (branch research/p2-constants) §4.8 hand C(0,t) = 2.74e18 cm^-3; figures/diffusion_results.md Table 1 expected | derived (hand calculation) | ok |
| 242 | 1 | % | §e L118 | figures/diffusion_results.md Table 1 relative-difference tolerance 1 % | derived (tolerance) | ok |
| 243 | 1 | dimension | §f L128 | model scope: one-dimensional planar; §c/§d scope sentence | structural scope | ok |
| 244 | 0.130 | ratio | §f L128 | rounded from figures/diffusion_sweep.csv As validity_ratio 0.130029 | model output | ok |
| 245 | 36 | — | refs L132 | References [1] vol. 36; Crossref metadata | locator | ok |
| 246 | 12 | — | refs L132 | References [1] no. 12; Crossref metadata | locator | ok |
| 247 | 3770 | — | refs L132 | References [1] first page 3770; Crossref metadata | locator | ok |
| 248 | 3778 | — | refs L132 | References [1] last page 3778; Crossref metadata | locator | ok |
| 249 | 1965 | — | refs L132 | References [1] year 1965; Crossref metadata | locator | ok |
| 250 | 1.1713945 / 10.1063 | DOI | refs L132 | References [1] DOI; Crossref REST API + doi.org handle (2026-12-20) | locator | ok |
| 251 | 4 | — | refs L136 | References [3] D. Hah deck 04 metadata (28 slides, 2026) | locator | ok |
| 252 | 2026 | — | refs L136 | References [3] D. Hah deck 04 metadata (28 slides, 2026) | locator | ok |
| 253 | 04 | — | refs L136 | References [3] D. Hah deck 04 metadata (28 slides, 2026) | locator | ok |
| 254 | 28 | — | refs L136 | References [3] D. Hah deck 04 metadata (28 slides, 2026) | locator | ok |
| 255 | 5 | — | refs L138 | References [4] D. Hah deck 05 metadata (64 slides, 2026) | locator | ok |
| 256 | 2026 | — | refs L138 | References [4] D. Hah deck 05 metadata (64 slides, 2026) | locator | ok |
| 257 | 05 | — | refs L138 | References [4] D. Hah deck 05 metadata (64 slides, 2026) | locator | ok |
| 258 | 64 | — | refs L138 | References [4] D. Hah deck 05 metadata (64 slides, 2026) | locator | ok |
| 259 | 4 | — | refs L140 | References [5] ICW #4 brief metadata (issued Nov. 30, 2026; #4 is the brief number) | locator | ok |
| 260 | 2026 | — | refs L140 | References [5] ICW #4 brief metadata (issued Nov. 30, 2026; #4 is the brief number) | locator | ok |
| 261 | 30 | — | refs L140 | References [5] ICW #4 brief metadata (issued Nov. 30, 2026; #4 is the brief number) | locator | ok |
| 262 | 1981 | — | refs L142 | References [6] Fair chapter metadata (pp. 315-442, 1981; Crossref) | locator | ok |
| 263 | 315 | — | refs L142 | References [6] Fair chapter metadata (pp. 315-442, 1981; Crossref) | locator | ok |
| 264 | 442 | — | refs L142 | References [6] Fair chapter metadata (pp. 315-442, 1981; Crossref) | locator | ok |
| 265 | 0 / 10.1016 / 4 / 444 / 8.50012 / 86095 | DOI | refs L142 | References [6] DOI; Crossref REST API + doi.org handle (2026-12-20) | locator | ok |

The audit has two classes of finding outside this table: reference read depth for [2] and [6], and
the reference-resolution rows; all are listed in `verification/p2-report-audit.md` under
`## Findings`.
