# Full texts

The papers behind Project I, so the paper can be read and checked without leaving the repository.
`manifest.csv` in `../research/2026-12-02-article-pack/` maps every DOI to its file here and records
the route and the reported numbers.

Naming: `<author><year>_<short-slug>.<ext>`. `.pdf` is the publisher or repository PDF; `.xml` is
full-text JATS from Europe PMC; `.txt` is the extracted text, so `grep` works.


## One file per route

Read these first; everything else in the folder supports them.

| Route | Read this | Why this one |
|---|---|---|
| Lemon juice, microwave, **no additive** | `lemon/moziolu2022_Microwave-Based-Synthesis-of.pdf` | the only additive-free one-step microwave recipe in the pack; QY 0.74 %, so it sets the floor |
| Lemon + onion + ammonia, microwave | `lemon/montefilho2019_Synthesis-of-highly-fluoresc.xml` (no PDF; read the `.txt`) | the published protocol: 1450 W, 6 min, 23.6 %, 6.15 nm |
| Lemon peel, furnace then microwave | `lemon/kundu2023_Upcycling-Waste-Citrus-limon.xml` | the highest number found, 49.5 %, and it shows why: a 200 C furnace first |
| Tea waste + urea, microwave | `greentea/putri2025_Optimization-of-Nitrogen-Dop.pdf` | the only tea *parameter* study: time 5-30 min x urea 0-2 g, optimum 10 min + 0.5 g |
| Tea leaves, microwave, **no additive** | `greentea/rathee2025_Fluorescence-Based-Detection.pdf` | 700 W in five 1-min bursts, no dopant; QY not stated |
| Tea waste, autoclave | `greentea/sharma2024_Green-hydrothermal-approach-.xml` | 180 C for 9 h, QY 40.9 %, quinine sulfate standard |
| Green tea leaves, ~45 % microwave | **not here** | Kaur 2025 is unreachable, so no protocol exists for us |
| Mechanism (surface states, aggregation) | `lemon/saeed2026_Aggregation-and-surface-stat.xml` | the mechanism the discussion will lean on |
| Excitation dependence | `greentea/zhang2024_Fluorescent-enhanced-endogen.pdf` | a full excitation series, 280-520 nm, six tea origins compared |

The `.txt` beside each file is the extracted text, so `grep "quantum yield" lemon/*.txt` works when you
do not want to open the PDF.

## Licences

Every file is open access. The licence below is what Unpaywall reports for the DOI, and it is the
reason each one may or may not sit in a public repository.

| key | DOI | licence | here |
|---|---|---|---|
| kundu2023 | `10.1021/acsomega.3c05424` | cc-by-nc-nd | committed |
| moziolu2022 | `10.47495/okufbed.1024008` | cc-by | committed |
| he2018 | `10.1186/s11671-018-2581-7` | cc-by | committed |
| tadesse2020 | `10.1021/acsomega.9b03175` | other-oa | committed |
| crdenasalcaide2023 | `10.37819/nanofab.008.299` | cc-by-nd | committed |
| montefilho2019 | `10.1016/j.jpha.2019.02.003` | cc-by-nc-nd | committed |
| pham2019 | `10.25073/2588-1124/vnumap.4317` | none | **excluded from git** (no licence); kept on Alfred in `quantum-physics-literature-excluded/` |
| venugopal2026 | `10.1186/s11671-026-04524-7` | cc-by | committed |
| cal2021 | `10.3390/chemosensors9080202` | cc-by | committed |
| saeed2026 | `10.1039/d6ra03360a` | cc-by-nc | committed |
| malavika2025 | `10.3390/micro5040050` | cc-by | committed |
| ge2022 | `10.3390/nano12060986` | cc-by | committed |
| murru2020 | `10.3390/antiox9111147` | cc-by | committed |
| sharma2024 | `10.1016/j.fochx.2024.102043` | cc-by-nc-nd | committed |
| sinha2024 | `10.1021/acsomega.4c04449` | cc-by-nc-nd | committed |
| qurtulen2023 | `10.1007/s11356-023-30735-x` | cc-by | committed |
| zhang2024 | `10.3389/fsufs.2024.1431792` | cc-by | committed |
| mutiah2026 | `10.48048/tis.2026.13254` | cc-by-nc-nd | committed |
| putri2025 | `10.14421/chemsuka.6140` | cc-by-nc-nd | committed |
| rathee2025 | `10.36948/ijfmr.2025.v07i03.45829` | cc-by-sa | committed |
| yang2022 | `10.3390/molecules27238627` | cc-by | committed |
| song2019 | `10.1039/c9ra07030c` | cc-by-nc | committed |

CC-BY-NC-ND and CC-BY-NC permit redistribution of the unmodified article for non-commercial use, with
attribution; this repository keeps the files unmodified and names the DOI in the manifest.

## Not here

Two sources could not be downloaded from this network, and both are open access:

| DOI | source | why |
|---|---|---|
| `10.1155/2019/2852816` | Hoan 2019, lemon temperature/time/aging | Hindawi redirects to Wiley (403); the Wayback snapshot exists but archive.org answers 429 to this whole egress |
| `10.1002/cnma.202500140` | Kaur 2025, green tea ~45 % QY | Wiley only, Cloudflare 403 to every programmatic client |

A browser on another connection gets both in seconds; drop them here and update the manifest.
