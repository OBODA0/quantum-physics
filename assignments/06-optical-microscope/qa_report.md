# Automated QA Report (Assignment 6)

- **PDF inspected:** `Assignment_6_Optical_Microscope_Report.pdf` (51 pages, 3484.9 KB)
- **Overall status:** **PASS**

## 1. Turkish Character & Word Scan (Hard Rule R3)
- Allowed proper names / verified German terms: Abdullah Gül University, AGÜ, Köhler, Beiträge, für, trüber, Metallösungen, Über
- PDF hits outside allowed terms: `[]`
- Source-file hits outside allowed terms: `[]`

## 2. Citation Coverage Check (Task T11)
- Listed references: `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]` (16 entries)
- Cited in report body: `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]`
- Uncited listed references: `[]`
- Dangling / unresolved citations: `[]`

## 3. Single-Source-of-Truth Numeric Consistency (Task T13)
- Missing/mismatched computed numbers in PDF text: `[]`

## 4. Glyph, Encoding, LaTeX, and Placeholder Audit (Task T12)
- Garbled / missing glyph hits (`U+FFFD` / NUL): `[]`
- Raw LaTeX hits in report body: `[]`
- Placeholder hits (`TODO`/`TBD`/`FIXME`): `[]`

## 5. Items Not Completed / Known Limitations
- Köhler (1893), Goodman (2005), and van de Hulst (1957) were dropped because no Crossref DOI could be verified live (logged in `references_verification.md`).
- Wavelength dispersion of water and particle refractive index is neglected (`n_water = 1.33`, constant `n_p`), disclosed explicitly in the report.
- Thin-phase-screen approximation omits 3D volumetric diffraction, multiple internal reflections, and vector polarization coupling.
