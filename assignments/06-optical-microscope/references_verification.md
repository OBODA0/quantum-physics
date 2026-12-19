# Reference Verification Log (Assignment 6)

Every candidate reference (the 8 existing entries plus the 11 whitelist entries) was verified live on **19 December 2026** via the Crossref REST API (`https://api.crossref.org/works/<doi>`) or the publisher's canonical page. Entries that could not be verified directly against Crossref or an authoritative publisher record were **dropped** per Hard Rule R2.

| # | Citation Key | DOI / URL Checked | Match | Status | Verification Notes |
|---|---|---|---|---|---|
| 1 | Abbe (1873) | `https://api.crossref.org/works/10.1007/BF02956173` | Yes | Kept `[1]` | *Beiträge zur Theorie des Mikroskops und der mikroskopischen Wahrnehmung*, Arch. Mikrosk. Anat. 9(1), 413–468 (1873). |
| 2 | Rayleigh (1879) | `https://api.crossref.org/works/10.1080/14786447908639684` | Yes | Kept `[2]` | *Investigations in optics, with special reference to the spectroscope*, Phil. Mag. 8(49), 261–274 (1879). |
| 3 | Planck (1901) | `https://api.crossref.org/works/10.1002/andp.19013090310` | Yes | Added `[3]` | *Ueber das Gesetz der Energieverteilung im Normalspectrum*, Ann. Phys. 309(3), 553–563 (1901). |
| 4 | Mie (1908) | `https://api.crossref.org/works/10.1002/andp.19083300302` | Yes | Added `[4]` | *Beiträge zur Optik trüber Medien, speziell kolloidaler Metallösungen*, Ann. Phys. 330(3), 377–445 (1908). |
| 5 | Hopkins (1951) | `https://api.crossref.org/works/10.1098/rspa.1951.0158` | Yes | Added `[5]` | *The concept of partial coherence in optics*, Proc. R. Soc. Lond. A 208(1093), 263–277 (1951). |
| 6 | Hopkins (1953) | `https://api.crossref.org/works/10.1098/rspa.1953.0071` | Yes | Kept `[6]` | *On the diffraction theory of optical images*, Proc. R. Soc. Lond. A 217(1130), 408–432 (1953). |
| 7 | Malitson (1965) | `https://api.crossref.org/works/10.1364/JOSA.55.001205` | Yes | Added `[7]` | *Interspecimen Comparison of the Refractive Index of Fused Silica*, J. Opt. Soc. Am. 55(10), 1205–1209 (1965). |
| 8 | Stokseth (1969) | `https://api.crossref.org/works/10.1364/JOSA.59.001314` | Yes | Kept `[8]` | *Properties of a Defocused Optical System*, J. Opt. Soc. Am. 59(10), 1314–1321 (1969). |
| 9 | Bohren & Huffman (1983/1998) | `https://api.crossref.org/works/10.1002/9783527618156` | Yes | Added `[9]` | *Absorption and Scattering of Light by Small Particles*, Wiley-VCH (1998; orig. Wiley 1983). |
| 10 | Born & Wolf (1999) | `https://api.crossref.org/works/10.1017/CBO9781139644181` | Yes | Kept `[10]` | *Principles of Optics*, 7th ed., Cambridge University Press (1999). |
| 11 | IEC 61966-2-1:1999 | `https://webstore.iec.ch/en/publication/6169` | Yes | Added `[11]` | HTTP 200 on official IEC Webstore: *Multimedia systems and equipment — Colour measurement and management — Part 2-1: Colour management — Default RGB colour space — sRGB* (1999). |
| 12 | Ma et al. (2003) | `https://api.crossref.org/works/10.1088/0031-9155/48/24/013` | Yes | Added `[12]` | *Determination of complex refractive index of polystyrene microspheres from 370 to 1610 nm*, Phys. Med. Biol. 48(24), 4165–4172 (2003). |
| 13 | Chen, Taflove & Backman (2004) | `https://api.crossref.org/works/10.1364/OPEX.12.001214` | Yes | Added `[13]` | *Photonic nanojet enhancement of backscattering of light by nanoparticles*, Opt. Express 12(7), 1214–1220 (2004). |
| 14 | Daimon & Masumura (2007) | `https://api.crossref.org/works/10.1364/AO.46.003811` | Yes | Kept `[14]` | *Measurement of the refractive index of distilled water from the near-infrared region to the ultraviolet region*, Appl. Opt. 46(18), 3811–3820 (2007). |
| 15 | Murphy & Davidson (2012) | `https://api.crossref.org/works/10.1002/9781118382905` | Yes | Kept `[15]` | *Fundamentals of Light Microscopy and Electronic Imaging*, 2nd ed., Wiley-Blackwell (2012). |
| 16 | Wyman, Sloan & Shirley (2013) | `https://jcgt.org/published/0002/02/01/` | Yes | Kept `[16]` | HTTP 200 on official JCGT publisher page: *Simple Analytic Approximations to the CIE XYZ Color Matching Functions*, JCGT 2(2), 1–11 (2013). |
| — | Köhler (1893) | Crossref query (`Zeitschrift für wissenschaftliche Mikroskopie` 1893) | No | **Dropped** | No Crossref DOI exists for the 1893 journal volume; Köhler illumination is cited via Murphy & Davidson `[15]` and Born & Wolf `[10]`. |
| — | Goodman (2005) | Crossref query (`Introduction to Fourier Optics`, 3rd ed.) | No | **Dropped** | Print textbook without a Crossref DOI; Fourier-optics imaging theory is cited via Born & Wolf `[10]` and Hopkins `[5, 6]`. |
| — | van de Hulst (1957) | Crossref query (`Light Scattering by Small Particles`, 1957) | No | **Dropped** | Print monograph without a Crossref DOI; Mie theory and anomalous diffraction parameter $\rho = 2x(m-1)$ are cited via Bohren & Huffman `[9]`. |
