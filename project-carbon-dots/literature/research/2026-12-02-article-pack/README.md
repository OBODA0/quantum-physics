# Article pack, 2026-12-02

A research subagent built this pack from Crossref, OpenAlex, Europe PMC, Semantic Scholar and
Unpaywall. `manifest.csv` lists all 24 sources with their route, reported numbers and the file that
was downloaded. `REPORT.md` is the narrative, `facts.md` the hard numbers with DOIs.

## One file per route

Paths are relative to this file; the files themselves are in [`../../pdfs/`](../../pdfs/).

Read these first; everything else in the folder supports them.

| Route | Read this | Why this one |
|---|---|---|
| Lemon juice, microwave, **no additive** | [`lemon/moziolu2022_Microwave-Based-Synthesis-of.pdf`](../../pdfs/lemon/moziolu2022_Microwave-Based-Synthesis-of.pdf) | the only additive-free one-step microwave recipe in the pack; QY 0.74 %, so it sets the floor |
| Lemon + onion + ammonia, microwave | [`lemon/montefilho2019_Synthesis-of-highly-fluoresc.xml`](../../pdfs/lemon/montefilho2019_Synthesis-of-highly-fluoresc.xml) (no PDF; read the `.txt`) | the published protocol: 1450 W, 6 min, 23.6 %, 6.15 nm |
| Lemon peel, furnace then microwave | [`lemon/kundu2023_Upcycling-Waste-Citrus-limon.xml`](../../pdfs/lemon/kundu2023_Upcycling-Waste-Citrus-limon.xml) | the highest number found, 49.5 %, and it shows why: a 200 C furnace first |
| Tea waste + urea, microwave | [`greentea/putri2025_Optimization-of-Nitrogen-Dop.pdf`](../../pdfs/greentea/putri2025_Optimization-of-Nitrogen-Dop.pdf) | the only tea *parameter* study: time 5-30 min x urea 0-2 g, optimum 10 min + 0.5 g |
| Tea leaves, microwave, **no additive** | [`greentea/rathee2025_Fluorescence-Based-Detection.pdf`](../../pdfs/greentea/rathee2025_Fluorescence-Based-Detection.pdf) | 700 W in five 1-min bursts, no dopant; QY not stated |
| Tea waste, autoclave | [`greentea/sharma2024_Green-hydrothermal-approach-.xml`](../../pdfs/greentea/sharma2024_Green-hydrothermal-approach-.xml) | 180 C for 9 h, QY 40.9 %, quinine sulfate standard |
| Green tea leaves, ~45 % microwave | **not here** | Kaur 2025 is unreachable, so no protocol exists for us |
| Mechanism (surface states, aggregation) | [`lemon/saeed2026_Aggregation-and-surface-stat.xml`](../../pdfs/lemon/saeed2026_Aggregation-and-surface-stat.xml) | the mechanism the discussion will lean on |
| Excitation dependence | [`greentea/zhang2024_Fluorescent-enhanced-endogen.pdf`](../../pdfs/greentea/zhang2024_Fluorescent-enhanced-endogen.pdf) | a full excitation series, 280-520 nm, six tea origins compared |

The `.txt` beside each file is the extracted text, so `grep "quantum yield" lemon/*.txt` works when you
do not want to open the PDF.


## Where the full texts are

**In the repository:** [`../../pdfs/`](../../pdfs/) holds 21 of them (30 MB), with the licence of each
in its README. The 22nd, `pham2019`, has no licence and is kept outside git on Alfred in
`quantum-physics-literature-excluded/`.

A working copy also lives on the outpost at `/home/oboda/work/qp-articles/` for the research agent.
`manifest.csv` names the file for each DOI. The two that could not be obtained:

| DOI | Why it is not here | Consequence |
|---|---|---|
| `10.1002/cnma.202500140` | green tea, ~45 % QY. Wiley is the only open location; it returns 403 Cloudflare to every programmatic client, `r.jina.ai` included (it returns the "Just a moment" page). Headless Chromium on Alfred gets an empty challenge page. | abstract only; **no protocol**, so the 45 % cannot be reproduced or cited for a method |
| `10.1155/2019/2852816` | lemon temperature/time/aging study (QY 14.9-24.9 %). Hindawi now redirects to Wiley (403). A Wayback snapshot exists but **archive.org blocks this egress**: the homepage itself answers 429, IPv4 only, for over an hour. Timetravel, Arquivo.pt, archive.ph and fatcat all failed or hold no copy. | its numbers survive only through the abstract |

Both are open access. They are download failures of this network, not paywalls: **a browser on a
different connection will get them in seconds**, and the two links are in the map's status comment.

## Opening them

```bash
cd "/home/oboda/Projects/Nano capsule/quantum-physics-literature"
pdftotext -layout lemon/montefilho2019*.pdf - | less     # or just open the PDF
python3 -c "import xml.etree.ElementTree as ET,sys; print(''.join(ET.parse(sys.argv[1]).itertext()))" lemon/kundu2023*.xml | less
```
