# Article pack, 2026-12-02

A research subagent built this pack from Crossref, OpenAlex, Europe PMC, Semantic Scholar and
Unpaywall. `manifest.csv` lists all 24 sources with their route, reported numbers and the file that
was downloaded. `REPORT.md` is the narrative, `facts.md` the hard numbers with DOIs.

## Where the full texts are

Not in git (31 MB of publisher PDFs and JATS XML, and they are not ours to republish).

| Machine | Path |
|---|---|
| Blackwall outpost | `/home/oboda/work/qp-articles/` |
| Alfred | `/home/oboda/Projects/Nano capsule/quantum-physics-literature/` |

22 of 24 sources are there: 10 PDF and 12 XML, verified readable on Alfred (XML parses, `pdftotext`
extracts 3-6 k words per paper). `manifest.csv` names the local file for each DOI. The two that could
not be obtained:

| DOI | Why | Consequence |
|---|---|---|
| `10.1002/cnma.202500140` | green tea, ~45 % QY: Wiley is the only open location and returns 403. 35 routes tried (`wiley-hunt/ATTEMPTS.md` on the outpost) | abstract only; **no protocol**, so the 45 % cannot be reproduced or cited for a method |
| `10.1155/2019/2852816` | lemon temperature/time/aging study (QY 14.9-24.9 %): Hindawi now redirects to Wiley, 403 | its numbers survive only through the abstract |

## Opening them

```bash
cd "/home/oboda/Projects/Nano capsule/quantum-physics-literature"
pdftotext -layout lemon/montefilho2019*.pdf - | less     # or just open the PDF
python3 -c "import xml.etree.ElementTree as ET,sys; print(''.join(ET.parse(sys.argv[1]).itertext()))" lemon/kundu2023*.xml | less
```
