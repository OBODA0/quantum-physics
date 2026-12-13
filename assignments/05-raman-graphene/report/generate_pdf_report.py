"""Build the Assignment 5 PDF report for the Graphene Raman Spectroscopy Simulator."""

from __future__ import annotations

import math
import pathlib

import matplotlib
import reportlab.rl_config

reportlab.rl_config.invariant = 1

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ramansim import (
    SUPPORTED_LASERS_NM,
    RamanInputs,
    laser_energy_ev,
    simulate_raman,
    whiteboard_verification,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_5_Raman_Graphene_Report.pdf"

REPORT_TITLE = "Assignment 5: Graphene Raman Spectroscopy Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design — Graphene Raman Simulator"
NAVY = colors.HexColor("#1a2a40")
ACCENT = colors.HexColor("#1d4ed8")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 10 DOIs verified live via https://doi.org/api/handles/<doi> (responseCode == 1)
REFERENCES = [
    (
        "A. C. Ferrari, J. C. Meyer, V. Scardaci, C. Casiraghi, M. Lazzeri, F. Mauri, "
        "S. Piscanec, D. Jiang, K. S. Novoselov, S. Roth, and A. K. Geim, "
        "<i>Raman Spectrum of Graphene and Graphene Layers</i>, "
        "Physical Review Letters <b>97</b>(18), 187401 (2006). "
        "doi:10.1103/PhysRevLett.97.187401",
        "https://doi.org/10.1103/PhysRevLett.97.187401",
    ),
    (
        "D. Graf, F. Molitor, K. Ensslin, C. Stampfer, A. Jungen, C. Hierold, and "
        "L. Wirtz, <i>Spatially Resolved Raman Spectroscopy of Single- and Few-Layer "
        "Graphene</i>, Nano Letters <b>7</b>(2), 238-242 (2007). "
        "doi:10.1021/nl061702a",
        "https://doi.org/10.1021/nl061702a",
    ),
    (
        "Y. Y. Wang, Z. H. Ni, T. Yu, Z. X. Shen, H. M. Wang, Y. H. Wu, W. Chen, "
        "and A. T. Shen Wee, <i>Raman Studies of Monolayer Graphene: The Substrate "
        "Effect</i>, Journal of Physical Chemistry C <b>112</b>(29), 10637-10640 (2008). "
        "doi:10.1021/jp8008404",
        "https://doi.org/10.1021/jp8008404",
    ),
    (
        "L. M. Malard, M. A. Pimenta, G. Dresselhaus, and M. S. Dresselhaus, "
        "<i>Raman spectroscopy in graphene</i>, Physics Reports <b>473</b>(5-6), "
        "51-87 (2009). doi:10.1016/j.physrep.2009.02.003",
        "https://doi.org/10.1016/j.physrep.2009.02.003",
    ),
    (
        "M. M. Lucchese, F. Stavale, E. H. Martins Ferreira, C. Vilani, M. V. O. "
        "Moutinho, R. B. Capaz, C. A. Achete, and A. Jorio, <i>Quantifying ion-induced "
        "defects and Raman relaxation length in graphene</i>, Carbon <b>48</b>(5), "
        "1592-1597 (2010). doi:10.1016/j.carbon.2009.12.057",
        "https://doi.org/10.1016/j.carbon.2009.12.057",
    ),
    (
        "L. G. Cancado, A. Jorio, E. H. Martins Ferreira, F. Stavale, C. A. Achete, "
        "R. B. Capaz, M. V. O. Moutinho, A. Lombardo, T. S. Kulmala, and A. C. Ferrari, "
        "<i>Quantifying Defects in Graphene via Raman Spectroscopy at Different "
        "Excitation Energies</i>, Nano Letters <b>11</b>(8), 3190-3196 (2011). "
        "doi:10.1021/nl201432g",
        "https://doi.org/10.1021/nl201432g",
    ),
    (
        "A. Eckmann, A. Felten, A. Mishchenko, L. Britnell, R. Krupke, K. S. Novoselov, "
        "and C. Casiraghi, <i>Probing the Nature of Defects in Graphene by Raman "
        "Spectroscopy</i>, Nano Letters <b>12</b>(8), 3925-3930 (2012). "
        "doi:10.1021/nl300901a",
        "https://doi.org/10.1021/nl300901a",
    ),
    (
        "A. C. Ferrari and D. M. Basko, <i>Raman spectroscopy as a versatile tool for "
        "studying the properties of graphene</i>, Nature Nanotechnology <b>8</b>(4), "
        "235-246 (2013). doi:10.1038/nnano.2013.46",
        "https://doi.org/10.1038/nnano.2013.46",
    ),
    (
        "A. C. Ferrari and J. Robertson, <i>Interpretation of Raman spectra of disordered "
        "and amorphous carbon</i>, Physical Review B <b>61</b>(20), 14095-14107 (2000). "
        "doi:10.1103/PhysRevB.61.14095",
        "https://doi.org/10.1103/PhysRevB.61.14095",
    ),
    (
        "A. Das, S. Pisana, B. Chakraborty, S. Piscanec, S. K. Saha, U. V. Waghmare, "
        "K. S. Novoselov, H. R. Krishnamurthy, A. K. Geim, A. C. Ferrari, and A. K. Sood, "
        "<i>Monitoring dopants by Raman scattering in an electrochemically top-gated "
        "graphene transistor</i>, Nature Nanotechnology <b>3</b>(4), 210-215 (2008). "
        "doi:10.1038/nnano.2008.67",
        "https://doi.org/10.1038/nnano.2008.67",
    ),
]


def _register_fonts() -> None:
    ttf = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(ttf / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(ttf / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(
        TTFont("DejaVuSans-BoldOblique", str(ttf / "DejaVuSans-BoldOblique.ttf"))
    )
    pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(ttf / "DejaVuSansMono.ttf")))
    pdfmetrics.registerFontFamily(
        "DejaVuSans",
        normal="DejaVuSans",
        bold="DejaVuSans-Bold",
        italic="DejaVuSans-Oblique",
        boldItalic="DejaVuSans-BoldOblique",
    )


def build_styles() -> dict[str, ParagraphStyle]:
    _register_fonts()
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "DocTitle",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=17.5,
            leading=21.5,
            textColor=NAVY,
            spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=9.0,
            leading=12.5,
            textColor=colors.HexColor("#475569"),
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=12.5,
            leading=16.0,
            textColor=NAVY,
            spaceBefore=12,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=10.2,
            leading=13.5,
            textColor=colors.HexColor("#1e3a5f"),
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=9.0,
            leading=13.0,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=5.5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.8,
            leading=12.6,
            leftIndent=12,
            bulletIndent=4,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=3.5,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.2,
            leading=11.0,
            textColor=colors.HexColor("#475569"),
            alignment=1,
            spaceBefore=3,
            spaceAfter=8,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.0,
            leading=11.2,
            leftIndent=16,
            firstLineIndent=-16,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=4,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Normal"],
            fontName="DejaVuSansMono",
            fontSize=6.7,
            leading=8.3,
            textColor=colors.HexColor("#0f172a"),
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=7.8,
            leading=10.0,
            textColor=colors.white,
            alignment=1,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.7,
            leading=9.8,
            textColor=colors.HexColor("#0f172a"),
            alignment=1,
        ),
        "td_left": ParagraphStyle(
            "TDL",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.7,
            leading=9.8,
            textColor=colors.HexColor("#0f172a"),
            alignment=0,
        ),
    }


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    st: dict[str, ParagraphStyle],
    left_cols: set[int] | None = None,
) -> Table:
    left_cols = left_cols or set()
    data = [[Paragraph(h, st["th"]) for h in headers]]
    for row in rows:
        data.append(
            [
                Paragraph(val, st["td_left"] if idx in left_cols else st["td"])
                for idx, val in enumerate(row)
            ]
        )
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 4.0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4.0),
            ]
        )
    )
    return tbl


def _eq_block(latex: str, fontsize: float = 10.2) -> Table:
    path, w, h = mathrender.math_image(latex, fontsize=fontsize)
    max_w = 165 * mm
    if w > max_w:
        scale = max_w / w
        w *= scale
        h *= scale
    img = Image(str(path), width=w, height=h)
    tbl = Table([[img]], colWidths=[172 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def _figure_block(
    img_path: pathlib.Path,
    caption: str,
    width_mm: float,
    st: dict[str, ParagraphStyle],
    max_height_mm: float = 115.0,
) -> KeepTogether:
    from PIL import Image as PILImage

    with PILImage.open(img_path) as im:
        iw, ih = im.size
    w_pt = width_mm * mm
    h_pt = w_pt * (ih / iw)
    if h_pt > max_height_mm * mm:
        h_pt = max_height_mm * mm
        w_pt = h_pt * (iw / ih)
    img = Image(str(img_path), width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return KeepTogether([img, Paragraph(caption, st["caption"])])


def _on_page(canvas_obj, doc) -> None:
    canvas_obj.saveState()
    page_num = doc.page + 1  # cover is page 1
    w, h = letter
    canvas_obj.setStrokeColor(BORDER)
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(22 * mm, 14 * mm, w - 22 * mm, 14 * mm)
    canvas_obj.setFont("DejaVuSans", 7.8)
    canvas_obj.setFillColor(colors.HexColor("#64748b"))
    canvas_obj.drawString(22 * mm, 10 * mm, FOOTER_TITLE)
    canvas_obj.drawRightString(w - 22 * mm, 10 * mm, f"Page {page_num}")
    canvas_obj.restoreState()


def build_report() -> None:
    st = build_styles()
    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=18 * mm,
        bottomMargin=19 * mm,
        title=REPORT_TITLE,
    )
    story: list = []
    mi = mathrender.inline

    # Title block
    story.append(Paragraph(REPORT_TITLE, st["title"]))
    story.append(
        Paragraph(
            "EE4005 Nano- and Micro-Scale System Design | Fall 2026 | "
            "Mohamed Oboda (2111011090) &amp; Mert Solmaz (2311011039)",
            st["subtitle"],
        )
    )

    # 1. Executive Summary & Optical Chain
    story.append(Paragraph("1. Scope &amp; Optical Chain Specification", st["h1"]))
    wb = whiteboard_verification()
    r_1l = simulate_raman(RamanInputs(layers=1))
    r_10l = simulate_raman(RamanInputs(layers=10))
    story.append(
        Paragraph(
            "This report presents <b>ramansim</b>, an interactive Python simulator for "
            "Raman spectroscopy of AB-stacked (Bernal) graphene sheets spanning "
            "<b>1 to 10 layers</b> with independent <b>vacancy (0-10%)</b> and "
            "<b>large-impurity (0-10%)</b> defect concentrations. The instrument model "
            "follows the optical chain specified for Assignment 5: a monochromatic "
            f"excitation laser ({mi(r'\lambda_0, k_0 = 2\pi/\lambda_0')}) focuses through "
            "an objective onto the graphene sheet; scattered light is collected by a second "
            "objective, passes through a Rayleigh-blocking notch/edge filter that rejects "
            f"{mi(r'\lambda_0')}, and enters a spectrometer spanning the Raman shift window "
            f"{mi(r'\Delta\tilde{\nu} \in [200, 3500]\,\mathrm{cm}^{-1}')}.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "In Stokes Raman scattering, an incident photon of wavenumber "
            f"{mi(r'\tilde{\nu}_0 = 1/\lambda_0')} excites an optical phonon of energy "
            f"{mi(r'\Delta\tilde{\nu}')}, producing a redshifted scattered photon:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"k' = k_0 - \Delta k = 2\pi\!\left(\frac{1}{\lambda_0} - \Delta\tilde{\nu}\right)"
            r"\quad\Longrightarrow\quad "
            r"\lambda' = \left(\frac{1}{\lambda_0} - \Delta\tilde{\nu}\right)^{-1},"
            r"\qquad \Delta\lambda = \lambda' - \lambda_0"
        )
    )
    story.append(Spacer(1, 4))
    nu_p_img = mi(r"\tilde{\nu}' = 19000\,\mathrm{cm}^{-1}")
    lam_p_img = mi(r"\lambda' = 10^4/19\,\mathrm{nm}")
    story.append(
        Paragraph(
            "<b>Whiteboard Numerical Verification.</b> Evaluating the exact classroom "
            f"benchmark ({mi(r'\lambda_0 = 500\,\mathrm{nm}')}, "
            f"{mi(r'\Delta\tilde{\nu} = 1000\,\mathrm{cm}^{-1}')}) dynamically inside "
            f"<b>ramansim.optics</b> yields {mi(r'\tilde{\nu}_0 = 20000\,\mathrm{cm}^{-1}')}, "
            f"{nu_p_img}, {lam_p_img} = <b>{wb['lambda_prime_nm']:.6f} nm</b>, "
            f"and {mi(r'\Delta\lambda = 10^4/(20\times 19)\,\mathrm{nm}')} = "
            f"<b>{wb['delta_lambda_nm']:.6f} nm</b>, matching the analytical fractions to "
            "machine precision. Across the full 200-3500 cm<sup>-1</sup> window, the "
            "simulated Rayleigh filter suppresses elastic scatter at 0 cm<sup>-1</sup> below "
            "1% while transmitting &gt;99% above 200 cm<sup>-1</sup> (Figure 1).",
            st["body"],
        )
    )
    story.append(
        _figure_block(
            FIG / "fig1_optical_conversion.png",
            "Figure 1: Exact Stokes wavelength shift vs. Raman shift across four excitation "
            "lasers (marking the 500 nm, 1000 cm^-1 whiteboard benchmark at Delta_lambda = "
            f"{wb['delta_lambda_nm']:.2f} nm) and the Rayleigh-blocking edge/notch filter.",
            width_mm=168.0,
            st=st,
        )
    )

    # 2. Physical Model
    story.append(Paragraph("2. Physical Model of Graphene Raman Scattering", st["h1"]))
    story.append(Paragraph("2.1 Layer-Count Evolution (1-10 Bernal Layers)", st["h2"]))
    story.append(
        Paragraph(
            "Pristine graphene exhibits two dominant first- and second-order Raman features: "
            "the zone-center optical phonon <b>G band</b> (E<sub>2g</sub> mode) and the "
            "two-phonon intervalley double-resonance <b>2D band</b> [1, 4, 8]. In AB-stacked "
            "Bernal graphene, interlayer coupling alters both features systematically as "
            "layer count <i>N</i> increases from 1 to 10. Following the empirical substrate-"
            "supported graphene relation of Wang et al. [3], the pristine G-band frequency "
            "redshifts toward bulk graphite (~1581.6 cm<sup>-1</sup>):",
            st["body"],
        )
    )
    story.append(_eq_block(r"\omega_G(N) = 1581.6 + \frac{11.0}{1 + N^{1.6}}\;\mathrm{cm}^{-1}"))
    story.append(Spacer(1, 3))
    story.append(
        Paragraph(
            f"At 532 nm excitation, <b>ramansim</b> produces {mi(r'\omega_G')} = "
            f"<b>{r_1l.metrics.omega_g_cm1:.2f} cm<sup>-1</sup></b> for 1L graphene and "
            f"<b>{r_10l.metrics.omega_g_cm1:.2f} cm<sup>-1</sup></b> for 10L graphene. "
            "Simultaneously, electronic band splitting transforms the 2D band from a single "
            f"sharp symmetric Lorentzian in 1L (FWHM = <b>{r_1l.metrics.fwhm_2d_cm1:.1f} "
            f"cm<sup>-1</sup></b>, {mi(r'I_{2D}/I_G')} = <b>{r_1l.metrics.i_2d_i_g:.2f}</b>) "
            "into four distinct double-resonance sub-peaks in 2L [1, 4], and progressively "
            "into the blueshifted, asymmetric two-component graphite doublet by <i>N</i> = 5-10 "
            f"(10L: FWHM = <b>{r_10l.metrics.fwhm_2d_cm1:.1f} cm<sup>-1</sup></b>, "
            f"{mi(r'I_{2D}/I_G')} = <b>{r_10l.metrics.i_2d_i_g:.2f}</b>).",
            st["body"],
        )
    )

    story.append(Paragraph("2.2 Defect Physics: Vacancies vs. Large Impurities", st["h2"]))
    story.append(
        Paragraph(
            "Point defects relax momentum conservation and activate the intervalley "
            "<b>D band</b> (~1345 cm<sup>-1</sup> at 532 nm), the intravalley <b>D' band</b> "
            "(~1620 cm<sup>-1</sup>), and the combination <b>D+D' band</b> (~2940 cm<sup>-1</sup>) "
            "[4, 8]. From the graphene honeycomb unit cell (<i>a</i><sub>0</sub> = 2.46 A, "
            "two carbon atoms per cell), the carbon areal density is "
            "<i>n</i><sub>C</sub> = 3.818 x 10<sup>15</sup> cm<sup>-2</sup>. Given defect "
            "density <i>n</i><sub>D</sub> and mean inter-defect distance "
            f"{mi(r'L_D = n_D^{-1/2}')}, the D-to-G ratio follows the Lucchese et al. [5] "
            "two-region (structurally damaged radius <i>r</i><sub>S</sub> and Raman-activated "
            "radius <i>r</i><sub>A</sub>) Stage 1 to Stage 2 trajectory with Cancado et al. [6] "
            f"excitation scaling {mi(r'C_A(E_L) \propto E_L^{-4}')}:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\frac{I_D}{I_G} = C_A(E_L)\frac{r_A^2 - r_S^2}{r_A^2 - 2r_S^2}"
            r"\!\left(e^{-\pi r_S^2/L_D^2} - e^{-\pi(r_A^2 - r_S^2)/L_D^2}\right)"
            r"+ C_S\!\left(1 - e^{-\pi r_S^2/L_D^2}\right)"
        )
    )
    story.append(Spacer(1, 3))
    story.append(
        Paragraph(
            "Following Eckmann et al. [7], defect species are distinguished primarily by "
            + f"the ratio {mi(r'I_D / I_{D\prime}')} and the G-band trajectory: <b>vacancies</b> "
            + "exhibit strong intervalley scattering ("
            + f"{mi(r'I_D/I_{D\prime} \approx 7.0')} in Stage 1) and Stage-2 G-band softening "
            + "toward nanocrystalline carbon [9], whereas <b>large impurities</b> are modeled "
            + "as extended/boundary-like charged scatterers with a larger cluster footprint "
            + "(<i>m</i><sub>imp</sub> = 4 C-sites), lower "
            + f"{mi(r'I_D/I_{D\prime} \approx 3.5')} [7], stronger inhomogeneous pseudo-Voigt "
            "broadening, and charge-transfer/local-strain G-band stiffening [10].",
            st["body"],
        )
    )

    story.append(Paragraph("2.3 Transparent Parameter Classification", st["h2"]))
    param_rows = [
        ["Graphene lattice constant a_0", "2.46 A (n_C = 3.818e15 cm^-2)", "Physical constant [4]"],
        ["2D / D / D' laser dispersion", "100 / 50 / 10 cm^-1/eV", "Experimental literature [4, 8]"],
        ["Pristine G shift omega_G(N)", "1581.6 + 11/(1 + N^1.6) cm^-1", "Empirical literature [3]"],
        ["Lucchese vacancy radii (r_S, r_A)", "1.0 nm, 3.0 nm; C_A=4.2 (514.5 nm)", "Experimental model [5, 6]"],
        ["Defect-type ratio I_D / I_D'", "7.0 (vacancy), 3.5 (large impurity)", "Literature [7] / model assignment"],
        ["2D sub-peak weights (N = 3..10)", "Smooth interpolation to 2D1/2D2", "Phenomenological model parameter"],
        ["Impurity footprint m_imp, r_S, r_A", "4 C-sites, r_S=1.5 nm, r_A=3.4 nm", "Phenomenological model parameter"],
        ["G/2D defect shift & broadening", "Softening (vac) vs. stiffening (imp)", "Phenomenological model parameter"],
        ["2D damping & pseudo-Voigt eta", "Exp. core damping; eta in [0, 0.55]", "Phenomenological model parameter"],
    ]
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Parameter / Mechanism", "Value / Functional Form", "Classification"],
                    param_rows,
                    [56 * mm, 64 * mm, 52 * mm],
                    st,
                    left_cols={0, 1, 2},
                ),
                Paragraph(
                    "Table 1: Explicit separation of literature-grounded physical quantities and "
                    "phenomenological model parameters used in ramansim.",
                    st["caption"],
                ),
            ]
        )
    )

    # 3. Software Architecture & Live Interfaces
    story.append(PageBreak())
    story.append(Paragraph("3. Software Architecture &amp; Live Interfaces", st["h1"]))
    story.append(
        Paragraph(
            "The <b>ramansim</b> package is organized into seven focused modules: "
            "<b>optics.py</b> (exact Stokes conversions, photon energy, Rayleigh filter), "
            "<b>layers.py</b> (1-10L Bernal G and 2D sub-peak models), "
            "<b>defects.py</b> (Lucchese/Cancado/Eckmann vacancy and large-impurity physics), "
            "<b>spectrum.py</b> (pseudo-Voigt synthesis and exact FWHM/peak extraction), "
            "<b>plot.py</b> (dual-axis Raman/wavelength dashboard), "
            "<b>cli.py</b> (command-line runner with CSV/PNG export), and "
            "<b>gui.py</b> (interactive Tkinter + Matplotlib desktop interface). "
            "Figures 2 and 3 show authentic Windows captures taken via Win32 PrintWindow.",
            st["body"],
        )
    )
    story.append(
        _figure_block(
            FIG / "gui_screenshot.png",
            "Figure 2: Live Tkinter + Matplotlib GUI captured on Windows (1L Bernal graphene, "
            "0.20% vacancy, 532 nm), displaying interactive sliders, presets, live spectral "
            "readout, dual Raman-shift/Delta_lambda axis, and zoomed D/G/D' and 2D regions.",
            width_mm=150.0,
            st=st,
            max_height_mm=88.0,
        )
    )
    story.append(
        _figure_block(
            FIG / "cli_screenshot.png",
            "Figure 3: Live PowerShell CLI capture running the 500 nm whiteboard verification "
            "and 1L (0.20% vacancy) Raman summary via 'py -m ramansim'.",
            width_mm=142.0,
            st=st,
            max_height_mm=78.0,
        )
    )

    # 4. Parametric Simulation Results
    story.append(PageBreak())
    story.append(Paragraph("4. Parametric Simulation Results", st["h1"]))

    # 4.1 Layer sweep
    story.append(Paragraph("4.1 Layer-Count Sweep (1-10 Layers, Pristine, 532 nm)", st["h2"]))
    layer_rows = []
    for n in range(1, 11):
        res = simulate_raman(RamanInputs(layers=n, laser_nm=532.0))
        m = res.metrics
        layer_rows.append(
            [
                f"{n}L",
                f"{m.omega_g_cm1:.2f}",
                f"{m.fwhm_g_cm1:.2f}",
                f"{m.omega_2d_cm1:.1f}",
                f"{m.fwhm_2d_cm1:.1f}",
                f"{m.i_2d_i_g:.2f}",
                f"{m.delta_lambda_g_nm:.2f}",
                f"{m.delta_lambda_2d_nm:.2f}",
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    [
                        "Layers",
                        "w_G (cm^-1)",
                        "FWHM_G",
                        "w_2D (cm^-1)",
                        "FWHM_2D",
                        "I_2D/I_G",
                        "dLam_G (nm)",
                        "dLam_2D (nm)",
                    ],
                    layer_rows,
                    [16 * mm, 23 * mm, 19 * mm, 24 * mm, 20 * mm, 19 * mm, 25 * mm, 26 * mm],
                    st,
                ),
                Paragraph(
                    "Table 2: Dynamically computed spectral metrics for pristine AB-stacked "
                    "graphene from 1L to 10L at 532.0 nm excitation.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig2_layer_evolution.png",
            "Figure 4: Evolution of pristine Bernal graphene Raman spectra from 1L to 10L "
            "(532 nm), showing 2D band splitting/blueshift, monotonic I_2D/I_G decrease, "
            "and G-band redshift toward bulk graphite.",
            width_mm=168.0,
            st=st,
            max_height_mm=106.0,
        )
    )

    # 4.2 Vacancy sweep
    story.append(PageBreak())
    story.append(Paragraph("4.2 Vacancy Concentration Sweep &amp; Lucchese Turnover", st["h2"]))
    vac_rows = []
    for vp in (0.0, 0.05, 0.25, 1.0, 3.0, 10.0):
        res = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp, laser_nm=532.0))
        m = res.metrics
        ld_s = "inf" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.2f}"
        id_idp = "N/A" if m.i_d_i_dp <= 0.0 else f"{m.i_d_i_dp:.2f}"
        vac_rows.append(
            [
                f"{vp:.2f}%",
                ld_s,
                m.stage.replace(" (Low-disorder)", " (Low)").replace(" (High-disorder)", " (High)"),
                f"{m.i_d_i_g:.2f}",
                id_idp,
                f"{m.omega_g_cm1:.1f}",
                f"{m.fwhm_g_cm1:.1f}",
                f"{m.i_2d_i_g:.2f}",
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    [
                        "Vacancy",
                        "L_D (nm)",
                        "Disorder Regime",
                        "I_D/I_G",
                        "I_D/I_D'",
                        "w_G",
                        "FWHM_G",
                        "I_2D/I_G",
                    ],
                    vac_rows,
                    [18 * mm, 18 * mm, 42 * mm, 17 * mm, 18 * mm, 19 * mm, 20 * mm, 20 * mm],
                    st,
                    left_cols={2},
                ),
                Paragraph(
                    "Table 3: Monolayer graphene (532 nm) across 0-10% vacancy concentration, "
                    "capturing the Lucchese Stage 1 -> Stage 2 turnover near L_D ~ 3 nm.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig3_vacancy_lucchese.png",
            "Figure 5: Vacancy-induced evolution of 1L graphene spectra (left) and the "
            "Lucchese Stage 1 -> Stage 2 I_D/I_G turnover with Cancado E_L^-4 laser scaling.",
            width_mm=168.0,
            st=st,
            max_height_mm=80.0,
        )
    )

    # 4.3 Vacancy vs Large Impurity
    story.append(PageBreak())
    story.append(Paragraph("4.3 Vacancy vs. Large Impurity Discrimination", st["h2"]))
    cmp_cases = [
        ("Pristine 1L", 0.0, 0.0),
        ("0.25% Vacancy", 0.25, 0.0),
        ("0.25% Large Impurity", 0.0, 0.25),
        ("Mixed (0.25% + 0.25%)", 0.25, 0.25),
        ("3.00% Vacancy", 3.0, 0.0),
        ("3.00% Large Impurity", 0.0, 3.0),
    ]
    cmp_rows = []
    for label, vp, ip in cmp_cases:
        m = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp, impurity_pct=ip)).metrics
        id_idp = "N/A" if m.i_d_i_dp <= 0.0 else f"{m.i_d_i_dp:.2f}"
        cmp_rows.append(
            [
                label,
                f"{m.i_d_i_g:.2f}",
                f"{m.i_dp_i_g:.2f}",
                id_idp,
                f"{m.omega_g_cm1:.1f}",
                f"{m.fwhm_g_cm1:.1f}",
                f"{m.i_2d_i_g:.2f}",
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Case (1L, 532 nm)", "I_D/I_G", "I_D'/I_G", "I_D/I_D'", "w_G", "FWHM_G", "I_2D/I_G"],
                    cmp_rows,
                    [44 * mm, 20 * mm, 20 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm],
                    st,
                    left_cols={0},
                ),
                Paragraph(
                    "Table 4: Direct spectroscopic contrast between vacancy, large-impurity, "
                    "and mixed defects in monolayer graphene at 532 nm.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig4_vacancy_vs_impurity.png",
            "Figure 6: D/G/D' spectral contrast at 0.25% defect loading (left) and opposing "
            "G-band frequency trajectories across 0-10% vacancy vs. large-impurity loading.",
            width_mm=168.0,
            st=st,
            max_height_mm=80.0,
        )
    )

    # 4.4 Laser dispersion
    story.append(PageBreak())
    story.append(Paragraph("4.4 Laser Wavelength Dispersion (500 - 632.8 nm)", st["h2"]))
    laser_rows = []
    for lam in SUPPORTED_LASERS_NM:
        m = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, laser_nm=lam)).metrics
        laser_rows.append(
            [
                f"{lam:.1f} nm",
                f"{laser_energy_ev(lam):.3f} eV",
                f"{m.omega_d_cm1:.1f}",
                f"{m.omega_g_cm1:.1f}",
                f"{m.omega_2d_cm1:.1f}",
                f"{m.i_d_i_g:.2f}",
                f"{m.delta_lambda_2d_nm:.2f} nm",
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Laser", "E_L", "w_D (cm^-1)", "w_G (cm^-1)", "w_2D (cm^-1)", "I_D/I_G", "dLam_2D"],
                    laser_rows,
                    [23 * mm, 23 * mm, 25 * mm, 25 * mm, 26 * mm, 22 * mm, 28 * mm],
                    st,
                ),
                Paragraph(
                    "Table 5: Excitation-energy dispersion of D and 2D bands, G-band invariance, "
                    "and Cancado E_L^-4 intensity scaling for 1L graphene with 0.20% vacancy.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig5_laser_dispersion.png",
            "Figure 7: Laser-dependent dispersion of D and 2D bands in Raman shift (left) "
            "and the corresponding Stokes wavelength shift Delta_lambda (right).",
            width_mm=168.0,
            st=st,
            max_height_mm=78.0,
        )
    )

    # 5. Automated Verification
    story.append(Paragraph("5. Automated Verification Suite", st["h1"]))
    pytest_txt = PYTEST_OUT.read_text(encoding="utf-8").strip()
    story.append(
        Paragraph(
            "All physical laws, optical conversions (including the 500 nm whiteboard check), "
            "layer-count trends, Lucchese Stage 1 -> Stage 2 turnover, Eckmann defect-type "
            "discrimination, input bounds, CLI export, and source line-length constraints "
            "are verified by 21 automated pytest checks:",
            st["body"],
        )
    )
    story.append(Preformatted(pytest_txt, st["code"], maxLineLength=94))

    # 6. Limitations & Scope
    story.append(Paragraph("6. Limitations &amp; Scope", st["h1"]))
    limitations = [
        "<b>Stacking order:</b> The layer model assumes Bernal (AB) stacking across 1-10 "
        "layers; turbostratic or twisted bilayer graphene (which retains a monolayer-like "
        "single-Lorentzian 2D peak) is outside the current scope.",
        "<b>Substrate and temperature:</b> Spectra represent room-temperature graphene "
        "on SiO2/Si with an effective optical-interference G scaling curve; substrate "
        "silicon peaks (520 / 960 cm^-1) and temperature-dependent anharmonic shifts are omitted.",
        "<b>High-disorder extrapolation:</b> Above ~2% point-defect concentration "
        "(L_D < 1.2 nm), graphene transitions toward nanocrystalline/amorphous sp^2 carbon. "
        "The Lucchese analytical form and pseudo-Voigt broadening capture the qualitative "
        "Stage 2 decay, but exact lineshapes in amorphous carbon depend on sample history.",
        "<b>Large-impurity phenomenology:</b> Real impurities vary widely in charge transfer, "
        "mass, and bonding (e.g., sp^3 adsorbates vs. substitutional dopants). Here, large "
        "impurities are represented as an effective extended-defect class (m_imp = 4 C-sites, "
        "I_D/I_D' ~ 3.5, positive G stiffening) to provide a clear physical contrast against "
        "point vacancies.",
    ]
    for item in limitations:
        story.append(Paragraph(f"&bull; {item}", st["bullet"]))

    # 7. References
    story.append(Paragraph("7. References", st["h1"]))
    for idx, (ref_html, url) in enumerate(REFERENCES, 1):
        linked = f"[{idx}] {ref_html} <a href='{url}' color='{LINK_COLOR}'>[Link]</a>"
        story.append(Paragraph(linked, st["ref"]))

    # Appendix A: Complete Source Code
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete Simulator Source Code (ramansim)", st["h1"]))
    story.append(
        Paragraph(
            "Every module below adheres to a 94-character maximum line width so code can "
            "be copied cleanly without wrapped lines.",
            st["body"],
        )
    )
    pkg_dir = ASSIGNMENT_DIR / "ramansim"
    source_order = [
        "__init__.py",
        "__main__.py",
        "optics.py",
        "layers.py",
        "defects.py",
        "spectrum.py",
        "plot.py",
        "cli.py",
        "gui.py",
    ]
    for fname in source_order:
        fpath = pkg_dir / fname
        story.append(Paragraph(f"ramansim/{fname}", st["h2"]))
        code_text = fpath.read_text(encoding="utf-8")
        story.append(Preformatted(code_text, st["code"]))

    doc.build(story, onFirstPage=_on_page, onLaterPages=_on_page)

    # Merge cover.pdf + body PDF into final report
    writer = PdfWriter()
    for pdf_in in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_in))
        for page in reader.pages:
            writer.add_page(page)
    with FINAL_PDF.open("wb") as out_fh:
        writer.write(out_fh)
    BODY_PDF.unlink(missing_ok=True)
    print(f"Built final PDF report ({len(writer.pages)} pages): {FINAL_PDF}")


if __name__ == "__main__":
    build_report()
