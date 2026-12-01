# Article pack, 2026-12-02

A research subagent built this pack from Crossref, OpenAlex, Europe PMC, Semantic Scholar and
Unpaywall. `manifest.csv` lists all 24 sources with their route, reported numbers and the file that
was downloaded. `REPORT.md` is the narrative, `facts.md` the hard numbers with DOIs.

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
