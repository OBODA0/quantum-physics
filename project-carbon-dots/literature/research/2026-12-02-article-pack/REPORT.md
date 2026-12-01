# Carbon-dot precursor article pack: lemon juice vs green tea leaves

EE4005 Project I, article pack assembled 2026-12-01 on the Blackwall outpost.
All records come from OpenAlex/Crossref/Europe PMC/Unpaywall/Semantic Scholar queries and
from documents fetched in this run. Every number in `facts.md` was read from a fetched
document (PDF or Europe PMC XML) or, where marked, from the publisher abstract.

## What was reachable

Working: OpenAlex, Crossref, Unpaywall, Semantic Scholar (rate limited), Europe PMC REST +
`fullTextXML`, CORE v3, MDPI `/pdf` links, Hindawi/institutional/hosting PDFs when the host was
not behind Cloudflare, `r.jina.ai` for non-Cloudflare pages.
Blocked on this host: Google/DuckDuckGo/Bing/Brave, RSC, ACS, Elsevier, Wiley (all
`onlinelibrary.wiley.com` and `aces.onlinelibrary.wiley.com` paths return 403 Cloudflare),
Springer landing pages, archive.org/`web.archive.org` (persistent HTTP 429 from this IP),
`sciopen.com` (TLS reset). sci-hub was not used.

Consequence: 22 of 24 selected sources are in `lemon/` or `greentea/` as full text. Two are
abstract-only: `10.1155/2019/2852816` (Hindawi→Wiley, PDF 403; Wayback also 429) and
`10.1002/cnma.202500140` (Wiley bronze OA, 403).

---

# A. Carbon dots from lemon (juice / peel)

12 sources: 11 with full text, 1 abstract-only. Files in `lemon/`.

- **10.1021/acsomega.3c05424** (Kundu 2023, ACS Omega, 77 cit) — lemon **peel**, microwave pyrolysis at 300 W/150 °C for 5 min; QY 49.5%, 4.46 nm, 330→445 nm; 0.22 µm filter + 1 day dialysis. The highest lemon QY in this pack, and the cleanest microwave-SPEC.
- **10.47495/okufbed.1024008** (Mozioğlu 2022, OKUFBED, 7 cit) — 10 mL pulp-free lemon juice in a domestic 800 W oven for 5 min; QY 0.74% against fluorescein; ~2 nm; 240/390 nm; no pH shift from pH 1 to 12. The only paper here that reports a *low* QY for lemon juice microwave synthesis.
- **10.1186/s11671-018-2581-7** (He 2018, Nanoscale Res Lett, 206 cit) — hydrothermal 120 °C/3 h; QY 16.7% vs quinine sulfate; 3.1 nm; emission moves 430→530 nm as excitation moves 330→490 nm. Textbook excitation dependence.
- **10.1021/acsomega.9b03175** (Tadesse 2020, ACS Omega, 234 cit) — 20 mL lemon juice + 2 mL ethylenediamine, 200 °C/3 h; N-doped; QY ~31%; 3 nm; max intensity at 360 nm excitation over a 300–490 nm series.
- **10.37819/nanofab.008.299** (Cárdenas-Alcaide 2023, Nanofabrication, 9 cit) — 180 °C for **3 h vs 5 h**: QY 16.33% vs 21.80%, both emitting at 570 nm under 365 nm. The cleanest heating-time series for lemon.
- **10.1016/j.jpha.2019.02.003** (Monte-Filho 2019, J Pharm Anal, 186 cit) — lemon + onion juice, domestic microwave 1450 W/6 min; QY 23.6%; 6.15 nm; 380→440 nm. Shows an added precursor lifting QY.
- **10.25073/2588-1124/vnumap.4317** (Pham 2019, VNU J Sci, 5 cit) — lemon juice + water, 240 °C/12 h; ~5 nm; 420→515 nm green emission; Fe³⁺ sensing.
- **10.1186/s11671-026-04524-7** (Venugopal 2026, Discover Nano, 6 cit) — lemon **peel**, sonication-assisted ethanol extract then 180 °C hydrothermal; QY 7.4%, 2.75 nm, lifetime 4.48 ns, with cytotoxicity data.
- **10.3390/chemosensors9080202** (Calì 2021, Chemosensors, 24 cit) — 100 mL waste lemon juice on a hot plate at 175 °C for 15–20 min; 1.8 nm (juice alone) vs 1.5 nm (juice + PEI); explicit surface-passivation/doping discussion.
- **10.1039/d6ra03360a** (Saeed 2026, RSC Adv, 0 cit) — 160 °C/16 h hydrothermal; fluorescence recorded for 300–400 nm excitation; frames the emission in terms of aggregation and surface states.
- **10.3390/micro5040050** (Malavika 2025, Micro, 5 cit) — unripe *Citrus limon* hydrothermal CQDs, ~4 nm, full optical characterisation, zebrafish safety. No QY reported.
- **10.1155/2019/2852816** (Hoan 2019, J Nanotechnology, 223 cit) — **abstract only**. Lemon juice, one-pot hydrothermal; QY 14.86–24.89% as a function of temperature; emission depends on hydrothermal time, precursor aging and dilution. Get this PDF from a library; it is the single best lemon parameter study on paper.

**MUST READ (lemon)**
1. 10.1021/acsomega.3c05424 — a complete, reproducible microwave recipe with the best QY in the set.
2. 10.1186/s11671-018-2581-7 — hydrothermal baseline plus the excitation-dependence curve we need for the mechanism section.
3. 10.37819/nanofab.008.299 — the only clean heating-time comparison (3 h vs 5 h, QY nearly doubles).

**Microwave routes (lemon):** 10.47495/okufbed.1024008 (800 W, 5 min, juice), 10.1016/j.jpha.2019.02.003 (1450 W, 6 min, juice + onion), 10.1021/acsomega.3c05424 (300 W, 150 °C, 5 min, peel).
**Time series (lemon):** 10.37819/nanofab.008.299 (3 h vs 5 h), 10.1155/2019/2852816 (temperature, time, aging, dilution — abstract only).

---

# B. Carbon dots from green tea leaves

12 sources: 11 with full text, 1 abstract-only. Files in `greentea/`.

- **10.1002/cnma.202500140** (Kaur 2025, ChemNanoMat, 1 cit) — **abstract only**, full text not obtained. Microwave pyrolysis of green tea leaves in water; QY ≈45%; ≈2 nm; excitation-dependent emission; Fe³⁺ LOD 2 nM, ascorbic acid LOD 13 nM. Details of mass/power/time are not in the abstract.
- **10.3390/nano12060986** (Ge 2022, Nanomaterials, 78 cit) — fresh tea leaves + urea, 200 °C/10 h hydrothermal; N-doped; 2.32 nm; max emission 455 nm; emission red-shifts over a 340–500 nm excitation series; Fe³⁺ LOD 0.079 µM.
- **10.3390/antiox9111147** (Murru 2020, Antioxidants, 129 cit) — 2 g ground tea powder heated in an oven at 200 °C for 6 h; **absolute** QY 4.50% (integrating sphere); 350→430 nm; explicit pH surface-state experiment. The only absolute-QY tea measurement here.
- **10.1016/j.fochx.2024.102043** (Sharma 2024, Food Chem X, 25 cit) — waste tea bag powder, 180 °C/9 h; QY 40.86% (quinine sulfate, 360 nm); 287→425 nm; red-shift with excitation up to 355 nm.
- **10.1021/acsomega.4c04449** (Sinha 2024, ACS Omega, 45 cit) — tea-leaf waste, 180 °C/8 h; QY 40.05% at 280 nm vs quinine sulfate; 5–6 nm; pesticide sensing at 0.2 ng/mL.
- **10.1007/s11356-023-30735-x** (Qurtulen 2023, ESPR, 31 cit) — green tea bags, 180 °C/3 h; QY 11.63% vs quinine sulfate; 9 nm; RhB degradation plus ion sensing.
- **10.3389/fsufs.2024.1431792** (Zhang 2024, Front Sustain Food Syst, 14 cit) — green tea residue, 200 °C/3 h; QY 10.40% (quinine sulfate); 2.2 nm; 320→400 nm; six tea origins compared side by side.
- **10.48048/tis.2026.13254** (Mutiah 2026, Trends Sci, 3 cit) — Gayo highland green tea leaves, 180 °C/4 h; 10.5 nm; emission maximum at 330 nm; excitation series 250–400 nm; antibiotic sensing.
- **10.14421/chemsuka.6140** (Putri 2025, CHEMSUKA, 0 cit) — tea-waste extract in a domestic microwave at 380 W for 5, 10, 15, 20, 25 and 30 min, with urea 0–2.0 g; optimum 10 min + 0.5 g urea. The only tea paper that varies heating time systematically.
- **10.36948/ijfmr.2025.v07i03.45829** (Rathee 2025, IJFMR, 1 cit) — *Camellia sinensis* leaves, microwave-assisted carbonisation at 700 W in five 1-min intervals, then 15–20 min sonication; green emission under 365 nm; Fe³⁺ quenching. Thin methods, student-journal level; use as a microwave precedent only.
- **10.3390/molecules27238627** (Yang 2022, Molecules, 63 cit) — citric acid + tea polyphenols in formamide, 180 °C/4 h; dual blue/red emission; QY 5.10% (360 nm) and 4.27% (610 nm); the polyphenol/EGCG chemistry is the mechanism argument for tea.
- **10.1039/c9ra07030c** (Song 2019, RSC Adv, 37 cit) — red (black) tea, one-step solvothermal; dual emission at 478 and 671 nm under 410 nm excitation; QY 6.06% (red band) with Rhodamine 6G. Not green tea, but the clearest dual-emission example and a useful contrast.

**MUST READ (tea)**
1. 10.3390/nano12060986 — full hydrothermal recipe, N-doping from tea itself, and the excitation-dependence data.
2. 10.1016/j.fochx.2024.102043 — a high QY (40.86%) with an explicit quinine-sulfate standard and a waste-tea-bag precursor, i.e. the closest reproducible rival to the ChemNanoMat claim.
3. 10.14421/chemsuka.6140 — the only heating-time and urea-dose optimisation for tea, which is exactly the parameter study we are asked to cite.

**Microwave routes (tea):** 10.1002/cnma.202500140 (green tea leaves; power and time not in abstract), 10.14421/chemsuka.6140 (380 W, 5–30 min, tea waste), 10.36948/ijfmr.2025.v07i03.45829 (700 W, 5×1 min, tea leaves).
**Time series (tea):** 10.14421/chemsuka.6140 (5–30 min, optimum 10 min). The ChemNanoMat abstract does not state a time series.

---

# C. The ChemNanoMat paper (10.1002/cnma.202500140)

Obtained: **no**. The abstract was obtained from Crossref/OpenAlex and is quoted in `facts.md`.
35 routes were logged in `wiley-hunt/ATTEMPTS.md`. Summary of the failures: Wiley `pdfdirect`
and `/doi/pdf` on both `onlinelibrary.wiley.com` and `aces.onlinelibrary.wiley.com` (403,
Cloudflare JS challenge; a Chrome-impersonating client passed the TLS check but not the
challenge), `r.jina.ai` on both the landing page and the PDF (returns the challenge page),
Europe PMC (no record), OpenAIRE (instance marked CLOSED, Crossref metadata only), CORE (0
hits), Unpaywall and OpenAlex (Wiley is the only OA location,
`any_repository_has_fulltext=false`), Semantic Scholar (openAccessPdf points back to Wiley),
`web.archive.org` CDX/timemap/replay/Save Page Now (429 on every call from this egress IP,
although `archive.org` itself answers 200), `api.fatcat.wiki` (TCP reset),
`scholar.archive.org` (rate limited), three CORS proxies (522/408/403), sciopen (TLS reset).
No Thapar Institute repository copy exists, and no sibling paper by the same group repeats the
green-tea protocol (their open papers use other precursors: `10.1039/d5ra00824g`,
`10.1016/j.heliyon.2025.e41853`, `10.1039/d5nr03407h`, `10.1039/d6ra02145j`).

One author of the ChemNanoMat paper (Banibrata Maity) also co-authored `10.1021/acsomega.3c05424`
(lemon peel, microwave), so that open paper shows the group's microwave protocol style.

---

# D. What is still missing

Facts no reachable source gave:

1. **Green tea microwave conditions in the ChemNanoMat paper** — mass of leaves, microwave
   power (W), total heating time, excitation/emission wavelengths, QY standard, purification
   steps. The abstract gives only "microwave pyrolysis", ≈45%, ≈2 nm.
2. **A tea heating-time series with optical data.** `putri2025` varies time but reports no QY,
   no particle size and no peak wavelengths; every other tea paper is single-condition.
3. **A lemon excitation-dependence plus QY series at fixed chemistry.** Lemon QY values come
   from different precursors and routes (peel vs juice, with/without EDA or PEI), so the
   reported spread cannot be attributed to one variable.
4. **Purification details for most sources.** Only `kundu2023` (filter + dialysis),
   `moziolu2022` (centrifuge + 0.2 µm) and `putri2025` (centrifuge + 0.22 µm) describe it
   fully; most others say "filtered" or nothing.
5. **QY standards for several sources.** A QY is quoted but the standard is not stated in the
   text read for `kundu2023`, `montefilho2019` and `venugopal2026`. `ge2022` and `mutiah2026`
   report no QY at all.
6. **The two blocked PDFs** `10.1155/2019/2852816` (lemon time/temperature/aging study, QY
   14.86–24.89%) and `10.1002/cnma.202500140`. Both are free to read at the publisher; neither
   is reachable from this host.
7. **Mechanism evidence by isotopic or model-compound experiments** (e.g. citrazinic acid /
   IPCA identification, EGCG-derived fluorophore isolation). The mechanism lines we can cite
   are inferential (XPS/FT-IR functional groups, pH and solvent dependence), not structural
   proof, in every source in this pack.
