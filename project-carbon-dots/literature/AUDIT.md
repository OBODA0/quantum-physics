# Reference audit

Every entry in `paper/references.bib` gets a row here before it is cited. The gate
(`tools/check_paper.py`) fails when a bib key has no row.

What "resolves" means here: `https://doi.org/<doi>` returns a redirect to the publisher record.
Publisher landing pages are behind bot walls on this network, so existence and metadata were
confirmed against the Crossref record for the same DOI, and the abstract was read from the
publisher-supplied abstract in OpenAlex. Nothing was read beyond the abstract, and the rows say so.

| bib key | resolves | read | supports | checked |
|---|---|---|---|---|
| he2018lemon | 10.1186/s11671-018-2581-7, doi.org 200 to link.springer.com | abstract | lemon juice gives luminescent particles; emission attributed to oxygen-containing surface groups | 2026-12-02, doi.org + Crossref + OpenAlex |
| montefilho2019lemon | 10.1016/j.jpha.2019.02.003, doi.org 200 to linkinghub.elsevier.com | abstract | one-step microwave carbonization of lemon juice; QY 23.6 %, mean size 6.15 nm | 2026-12-02, doi.org + Crossref + OpenAlex |
| gu2019tailoring | 10.1039/c9nr05422g, doi.org 403 at pubs.rsc.org (bot wall) | abstract | emission depends on excitation wavelength; synthesis conditions set it | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| dhenadhayalan2016states | 10.1021/acs.jpcc.5b08516, doi.org 403 at pubs.acs.org (bot wall) | abstract | distinct core and surface emissive states explain excitation dependence | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| ding2020surface | 10.1063/1.5143819, doi.org 403 at pubs.aip.org (bot wall) | abstract | surface states dominate carbon-dot luminescence | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| vandam2017single | 10.1002/smll.201702098, doi.org 403 at onlinelibrary.wiley.com (bot wall) | abstract | single dots already show excitation-dependent emission | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| ren2020citric | 10.3390/c7010002, doi.org 403 at mdpi.com (bot wall) | abstract | temperature, time and solvent control the optical properties | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| nazar2024coffee | 10.1021/acsomega.4c02254, doi.org 403 at pubs.acs.org (bot wall) | abstract | microwave times of 5-10 min; 455 nm emission; DLS 10.12 nm; QY 6.01 % | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| gurel2026fluorophores | 10.1016/j.cartre.2025.100588, doi.org 200 to linkinghub.elsevier.com | abstract | molecular fluorophores form alongside the particles | 2026-12-02, doi.org + Crossref + OpenAlex |
| cui2021carbon | 10.3390/nano11123419, doi.org 403 at mdpi.com (bot wall) | abstract | review of routes and optical properties | 2026-12-02, doi.org redirect + Crossref + OpenAlex |
| feryforgues1999quantum | 10.1021/ed076p1260, doi.org 403 at pubs.acs.org (bot wall) | abstract | relative quantum yield method with standards | 2026-12-02, doi.org redirect + Crossref + OpenAlex |

Re-check before submission: a DOI that resolved in December must still resolve in the week the paper
is submitted, and a row that says "abstract" must not be quoted for a number that lives in the body.
