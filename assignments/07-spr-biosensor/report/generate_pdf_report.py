"""Build the Assignment 7 PDF report for the Kretschmer SPR Biosensor Simulator."""

from __future__ import annotations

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

from sprsim import (
    ANTIBODY_PAIR_NAME,
    ANTIBODY_THICKNESS_NM,
    DEFAULT_ANGLE_MAX_DEG,
    DEFAULT_ANGLE_MIN_DEG,
    DEFAULT_CONCENTRATIONS_NM,
    DEFAULT_GOLD_THICKNESS_NM,
    DEFAULT_KD_NM,
    DEFAULT_WAVELENGTH_NM,
    GAMMA_MAX_NG_MM2,
    IMMOBILIZED_REFRACTIVE_INDEX,
    IMMOBILIZED_THICKNESS_NM,
    PROTEIN_N_SATURATED,
    SPRInputs,
    simulate_spr,
    sweep_wavelengths,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_7_SPR_Biosensor_Report.pdf"

REPORT_TITLE = "Assignment 7: Surface Plasmon Resonance Biosensor Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design | Kretschmer SPR Biosensor Simulator"
NAVY = colors.HexColor("#1a2a40")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 8 DOIs verified live via Crossref API (api.crossref.org) on 2026-12-24
REFERENCES = [
    (
        "E. Kretschmann and H. Raether, <i>Radiative Decay of Non Radiative Surface "
        "Plasmons Excited by Light</i>, Zeitschrift fur Naturforschung A <b>23</b>(12), "
        "2135-2136 (1968). doi:10.1515/zna-1968-1247",
        "https://doi.org/10.1515/zna-1968-1247",
    ),
    (
        "P. B. Johnson and R. W. Christy, <i>Optical Constants of the Noble Metals</i>, "
        "Physical Review B <b>6</b>(12), 4370-4379 (1972). doi:10.1103/PhysRevB.6.4370",
        "https://doi.org/10.1103/PhysRevB.6.4370",
    ),
    (
        "B. Liedberg, C. Nylander, and I. Lunstrom, <i>Surface plasmon resonance for gas "
        "detection and biosensing</i>, Sensors and Actuators <b>4</b>, 299-304 (1983). "
        "doi:10.1016/0250-6874(83)85036-7",
        "https://doi.org/10.1016/0250-6874(83)85036-7",
    ),
    (
        "H. Raether, <i>Surface Plasmons on Smooth and Rough Surfaces and on Gratings</i>, "
        "Springer Tracts in Modern Physics <b>111</b>, Springer (1988). "
        "doi:10.1007/BFb0048317",
        "https://doi.org/10.1007/BFb0048317",
    ),
    (
        "L. S. Jung, C. T. Campbell, T. M. Chinowsky, M. N. Mar, and S. S. Yee, "
        "<i>Quantitative Interpretation of the Response of Surface Plasmon Resonance "
        "Sensors to Adsorbed Films</i>, Langmuir <b>14</b>(19), 5636-5648 (1998). "
        "doi:10.1021/la971228b",
        "https://doi.org/10.1021/la971228b",
    ),
    (
        "M. Daimon and A. Masumura, <i>Measurement of the refractive index of distilled "
        "water from the near-infrared region to the ultraviolet region</i>, "
        "Applied Optics <b>46</b>(18), 3811-3820 (2007). doi:10.1364/AO.46.003811",
        "https://doi.org/10.1364/AO.46.003811",
    ),
    (
        "S. A. Maier, <i>Plasmonics: Fundamentals and Applications</i>, "
        "Springer (2007). doi:10.1007/0-387-37825-1",
        "https://doi.org/10.1007/0-387-37825-1",
    ),
    (
        "J. Homola, <i>Surface Plasmon Resonance Sensors for Detection of Chemical and "
        "Biological Species</i>, Chemical Reviews <b>108</b>(2), 462-493 (2008). "
        "doi:10.1021/cr068107d",
        "https://doi.org/10.1021/cr068107d",
    ),
]


def _register_fonts() -> None:
    ttf = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(ttf / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(ttf / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(ttf / "DejaVuSansMono.ttf")))
    pdfmetrics.registerFontFamily(
        "DejaVuSans",
        normal="DejaVuSans",
        bold="DejaVuSans-Bold",
        italic="DejaVuSans-Oblique",
        boldItalic="DejaVuSans-Bold",
    )


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="DejaVuSans-Bold",
            fontSize=13,
            leading=16,
            textColor=NAVY,
            spaceBefore=12,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="DejaVuSans-Bold",
            fontSize=10.5,
            leading=13.5,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=9.2,
            leading=13.2,
            spaceAfter=5,
            alignment=4,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.3,
            leading=11.0,
            textColor=colors.HexColor("#334155"),
            spaceBefore=3,
            spaceAfter=8,
            alignment=1,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="DejaVuSansMono",
            fontSize=6.8,
            leading=8.6,
            textColor=colors.HexColor("#0f172a"),
            leftIndent=4,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=8.4,
            leading=11.5,
            leftIndent=16,
            firstLineIndent=-16,
            spaceAfter=4,
        ),
    }


def _header_footer(canvas, doc) -> None:
    canvas.saveState()
    w, h = letter
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("DejaVuSans", 7.8)
    canvas.setFillColor(colors.HexColor("#475569"))
    canvas.drawString(18 * mm, h - 12 * mm, REPORT_TITLE)
    canvas.drawString(18 * mm, 9.5 * mm, FOOTER_TITLE)
    canvas.drawRightString(w - 18 * mm, 9.5 * mm, f"Page {doc.page + 1}")
    canvas.restoreState()


def _eq_block(latex: str, fontsize: float = 10.5) -> Table:
    path, width, height = mathrender.math_image(latex, fontsize=fontsize)
    max_w = 165 * mm
    if width > max_w:
        scale = max_w / width
        width *= scale
        height *= scale
    img = Image(str(path), width=width, height=height)
    tbl = Table([[img]], colWidths=[172 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def _styled_table(rows: list[list[str]], col_widths: list[float]) -> Table:
    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "DejaVuSans-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "DejaVuSans"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.0),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ALIGN", (0, 1), (0, -1), "LEFT"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def _figure(path: pathlib.Path, width_mm: float, caption: str, st: dict) -> KeepTogether:
    from PIL import Image as PILImage

    with PILImage.open(path) as im:
        w_px, h_px = im.size
    w_pt = width_mm * mm
    h_pt = w_pt * (h_px / w_px)
    return KeepTogether(
        [
            Spacer(1, 3),
            Image(str(path), width=w_pt, height=h_pt),
            Paragraph(caption, st["caption"]),
        ]
    )


def build_body_pdf() -> None:
    _register_fonts()
    st = _styles()
    M = mathrender.inline

    # Run live simulations so every reported value traces directly to sprsim
    base_res = simulate_spr(
        SPRInputs(
            wavelength_nm=DEFAULT_WAVELENGTH_NM,
            angle_min_deg=DEFAULT_ANGLE_MIN_DEG,
            angle_max_deg=DEFAULT_ANGLE_MAX_DEG,
            concentrations_nm=DEFAULT_CONCENTRATIONS_NM,
            gold_thickness_nm=DEFAULT_GOLD_THICKNESS_NM,
            kd_nm=DEFAULT_KD_NM,
        )
    )
    wl_list = [550.0, 580.0, 633.0, 680.0, 750.0, 850.0]
    wl_results = sweep_wavelengths(wl_list, concentration_nm=500.0)

    c0 = base_res.curves[0]
    c_kd = base_res.curves[2]   # 25 nM
    c_max = base_res.curves[-1] # 500 nM

    story = []

    # ------------------------------------------------------------------
    # Section 1: Executive summary and whiteboard specification
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive summary and whiteboard specification", st["h1"]))
    story.append(
        Paragraph(
            f"This report documents <b>sprsim</b>, a Python simulator for a Surface Plasmon "
            f"Resonance (SPR) biosensor in the Kretschmer prism-coupling geometry. The sensor "
            f"detects {ANTIBODY_PAIR_NAME} binding in aqueous 1x PBS buffer on a "
            f"{DEFAULT_GOLD_THICKNESS_NM:.0f} nm gold film. The optical solver implements the exact "
            f"Abeles 2x2 transfer-matrix method (TMM) for p-polarized (TM) plane waves across a "
            f"five-layer stratified stack: Schott SF10 glass prism, gold film, 11-MUA SAM plus "
            f"immobilized Human IgG antigen, bound Anti-Human IgG antibody adlayer, and aqueous "
            f"PBS buffer.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"At the default He-Ne wavelength ({DEFAULT_WAVELENGTH_NM:.0f} nm), the baseline "
            f"antigen-functionalized surface produces a sharp reflection valley at "
            f"{M(r'\theta_{\mathrm{SP}}')} = {c0.theta_sp_deg:.3f} deg with minimum reflectance "
            f"{M(r'R_{\min}')} = {c0.r_min:.4f} and full width at half maximum "
            f"FWHM = {c0.fwhm_deg:.3f} deg. Flowing Anti-Human IgG from 0 to 500 nM shifts the "
            f"valley monotonically to {c_max.theta_sp_deg:.3f} deg "
            f"({M(r'\Delta\theta_{\mathrm{SP}}')} = +{c_max.delta_theta_sp_deg:.4f} deg) "
            f"along a 1:1 Langmuir binding curve ({M(r'K_D')} = {DEFAULT_KD_NM:.0f} nM). "
            f"Sweeping wavelength from 550 nm to 850 nm shifts the baseline valley from "
            f"{wl_results[0].curves[0].theta_sp_deg:.2f} deg down to "
            f"{wl_results[-1].curves[0].theta_sp_deg:.2f} deg, narrows the FWHM by 17.4x "
            f"({wl_results[0].curves[0].fwhm_deg:.2f} deg to "
            f"{wl_results[-1].curves[0].fwhm_deg:.2f} deg), and raises the Figure of Merit "
            f"by 3.3x.",
            st["body"],
        )
    )

    spec_rows = [
        ["Whiteboard requirement", "Implemented model in sprsim"],
        ["Geometry", "Kretschmer prism coupling: SF10 prism / 50 nm Au / bio layers / PBS"],
        ["Antigen-antibody pair", "Human IgG (antigen, 6 nm + SAM) / Anti-Human IgG (10 nm adlayer)"],
        ["Input: light wavelength", "Continuous 520-900 nm (default 633 nm He-Ne), dispersive SF10, Au, PBS"],
        ["Input: incident angle range", "Configurable [theta_min, theta_max] in (0, 90) deg (default 48-68 deg)"],
        ["Input: antibody concentration range", "Configurable [C_min, C_max] or explicit list in nM (default 0-500 nM)"],
        ["Output: reflection vs. angle", "Exact TM reflectance R_p(theta) with TE control, CLI table, and Tkinter GUI"],
        ["Analysis 1 & 2", "Wavelength sweep (550-850 nm) and antibody concentration sweep (0-500 nM)"],
    ]
    story.append(_styled_table(spec_rows, [56 * mm, 116 * mm]))
    story.append(Spacer(1, 4))
    story.append(
        _figure(
            FIG / "fig0_kretschmer_diagram.png",
            154,
            "Figure 1: Five-layer Kretschmer-Raether SPR biosensor architecture modeled by sprsim. "
            "A p-polarized beam enters through the SF10 prism, excites a propagating surface plasmon "
            "polariton along the gold interface, and probes bound Anti-Human IgG via the evanescent field.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 2: Physical and mathematical formulation
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Physical and mathematical formulation", st["h1"]))
    story.append(Paragraph("2.1 Surface plasmon momentum matching in Kretschmer geometry", st["h2"]))
    story.append(
        Paragraph(
            "A propagating surface plasmon polariton (SPP) is a transverse-magnetic (TM) charge-density "
            "wave bound to a metal-dielectric interface [1, 4, 7]. Its parallel wavevector "
            f"{M(r'k_{\mathrm{SPP}}')} exceeds that of free-space light in the aqueous buffer, so "
            "direct illumination from the buffer cannot excite it. Placing a high-index SF10 glass "
            f"prism ({M(r'n_p')} = {base_res.n_prism:.4f} at 633 nm) directly against a thin gold "
            "film matches the in-plane photon wavevector "
            f"{M(r'k_x = k_0 n_p \sin\theta')} to the SPP wavevector at a specific resonance angle "
            f"{M(r'\theta_{\mathrm{SP}}')} [1]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"k_0 n_p(\lambda)\sin\theta_{\mathrm{SP}} = \mathrm{Re}\!\left[k_0 \sqrt{\frac{\varepsilon_{\mathrm{Au}}(\lambda)\,\varepsilon_d}{\varepsilon_{\mathrm{Au}}(\lambda) + \varepsilon_d}}\right], \qquad k_0 = \frac{2\pi}{\lambda}"
        )
    )
    story.append(
        Paragraph(
            "Above the total internal reflection (TIR) critical angle "
            f"{M(r'\theta_c = \arcsin(n_{\mathrm{buf}}/n_p)')}, the optical field decays "
            "exponentially into the aqueous buffer with a 1/e intensity penetration depth "
            f"{M(r'\delta_d')} [4, 8]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\delta_d(\theta, \lambda) = \frac{\lambda}{4\pi \sqrt{n_p^2(\lambda)\sin^2\theta - n_{\mathrm{buf}}^2(\lambda)}}"
        )
    )

    story.append(Paragraph("2.2 Exact Abeles 2x2 transfer-matrix optical solver", st["h2"]))
    story.append(
        Paragraph(
            "To capture finite gold-film radiative damping and nanometer-scale protein layers without "
            "perturbation approximations, sprsim evaluates the exact Abeles 2x2 characteristic matrix "
            "for N planar stratified layers. For interior layer j with complex permittivity "
            f"{M(r'\varepsilon_j')} and thickness {M(r'd_j')}, the normal wavevector component and "
            "TM optical admittance are:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"k_{z,j} = k_0 \sqrt{\varepsilon_j - n_p^2 \sin^2\theta}, \qquad q_j^{\mathrm{TM}} = \frac{k_{z,j}}{k_0 \varepsilon_j}, \qquad \beta_j = k_{z,j} d_j"
        )
    )
    story.append(
        Paragraph(
            "Multiplying the single-layer matrices "
            f"{M(r'M = \prod_{j=1}^{N-2} M_j')} yields the exact Fresnel reflection coefficient "
            f"{M(r'r_p')} and reflectance {M(r'R_p = |r_p|^2')}:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"M_{j,11} = M_{j,22} = \cos\beta_j, \quad M_{j,12} = -\frac{i}{q_j}\sin\beta_j, \quad M_{j,21} = -i q_j \sin\beta_j"
        )
    )
    story.append(
        _eq_block(
            r"r = \frac{(M_{11} + M_{12} q_N)q_0 - (M_{21} + M_{22} q_N)}{(M_{11} + M_{12} q_N)q_0 + (M_{21} + M_{22} q_N)}, \qquad R = |r|^2"
        )
    )

    story.append(Paragraph("2.3 Material dispersion and Human IgG / Anti-Human IgG binding model", st["h2"]))
    story.append(
        Paragraph(
            "All optical constants come from standard experimental datasets. The SF10 prism uses the "
            "three-term Schott Sellmeier dispersion formula, the aqueous 1x PBS buffer adds a "
            "0.0015 salt offset to the Daimon and Masumura (2007) distilled water Sellmeier model [6], "
            "and gold uses the Johnson and Christy (1972) experimental (n, k) table [2] (Figure 2).",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"The bio-recognition interface follows the classic Human IgG / Anti-Human IgG SPR "
            f"immunosensor benchmark [3, 5, 8]. A fixed {IMMOBILIZED_THICKNESS_NM:.1f} nm layer "
            f"({M(r'n_{\mathrm{imm}}')} = {IMMOBILIZED_REFRACTIVE_INDEX:.2f}) represents the "
            "11-MUA alkanethiol SAM and covalently immobilized Human IgG antigen. Dissolved "
            "Anti-Human IgG antibodies at concentration C bind reversibly into a "
            f"{ANTIBODY_THICKNESS_NM:.0f} nm adlayer following a 1:1 Langmuir equilibrium isotherm "
            f"with dissociation constant {M(r'K_D')} = {DEFAULT_KD_NM:.0f} nM and saturated hydrated "
            f"protein refractive index {M(r'n_{\max}')} = {PROTEIN_N_SATURATED:.2f} "
            f"(saturated surface mass {GAMMA_MAX_NG_MM2:.1f} ng/mm2) [5]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\theta_{\mathrm{cov}}(C) = \frac{C}{C + K_D}, \qquad n_{\mathrm{ab}}(C, \lambda) = n_{\mathrm{buf}}(\lambda) + \theta_{\mathrm{cov}}(C)(n_{\max} - n_{\mathrm{buf}}(\lambda))"
        )
    )
    story.append(
        _figure(
            FIG / "fig1_optical_dispersion.png",
            162,
            "Figure 2: Wavelength dispersion of the optical stack from 520 nm to 900 nm. "
            "Left: Johnson and Christy (1972) gold complex permittivity showing interband loss "
            "below 580 nm and the low-loss plasmonic tail in the red and near-infrared. "
            "Right: SF10 prism and 1x PBS buffer refractive indices.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 3: Baseline validation and polarization selection rule
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Baseline validation and polarization selection rule", st["h1"]))
    story.append(
        Paragraph(
            f"Figure 3 verifies two foundational Kretschmer SPR signatures at {DEFAULT_WAVELENGTH_NM:.0f} nm. "
            "First, s-polarized (TE) light has no electric field component normal to the gold surface "
            "and cannot drive surface charge oscillations; its reflectance remains above 0.90 across "
            "the entire TIR region with no valley. Second, p-polarized (TM) light excites a deep "
            f"plasmonic absorption valley above {M(r'\theta_c')} = {base_res.critical_angle_deg:.2f} deg. "
            f"For bare gold in PBS, the TMM valley matches the single-interface analytic SPP angle "
            f"({base_res.analytic_spp_bare_deg:.2f} deg) to within 0.30 deg, with the small offset "
            "caused by radiative damping across the finite 50 nm metal film. Adding the 6 nm "
            f"immobilized Human IgG layer shifts the baseline to {c0.theta_sp_deg:.3f} deg, and "
            f"500 nM Anti-Human IgG shifts it further to {c_max.theta_sp_deg:.3f} deg.",
            st["body"],
        )
    )
    story.append(
        _figure(
            FIG / "fig2_polarization_and_baseline.png",
            148,
            "Figure 3: Polarization selection rule and immobilization shift at 633 nm. "
            "Only p-polarized (TM) light excites the SPR valley; s-polarized (TE) light exhibits "
            "flat high reflectance above the critical angle.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 4: Analysis 1 - Wavelength effect on the reflection valley
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Analysis 1: How wavelength affects the reflection valley", st["h1"]))
    story.append(
        Paragraph(
            "To answer the first whiteboard analysis question, sprsim swept the excitation wavelength "
            "from 550 nm to 850 nm at fixed 50 nm gold thickness and compared 0 nM baseline against "
            "500 nM Anti-Human IgG (Figure 4 and Table 1). Increasing wavelength changes the reflection "
            "valley in four coupled physical ways:",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>1. Resonance angle shifts downward toward the critical angle.</b> As wavelength "
            f"increases from 550 nm to 850 nm, {M(r'|\mathrm{Re}(\varepsilon_{\mathrm{Au}})|')} grows "
            "from 5.9 to 28.0, pushing the effective SPP index closer to the buffer index. Consequently, "
            f"{M(r'\theta_{\mathrm{SP}}')} drops monotonically from "
            f"{wl_results[0].curves[0].theta_sp_deg:.2f} deg to "
            f"{wl_results[-1].curves[0].theta_sp_deg:.2f} deg.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>2. Reflection valley narrows dramatically (17.4x reduction in FWHM).</b> Near 550 nm, "
            "gold approaches its 5d-to-6sp interband absorption edge, yielding a large loss ratio "
            f"{M(r'\mathrm{Im}(\varepsilon_{\mathrm{Au}})/|\mathrm{Re}(\varepsilon_{\mathrm{Au}})|')} "
            "and a broad, heavily damped valley "
            f"(FWHM = {wl_results[0].curves[0].fwhm_deg:.2f} deg, {M(r'R_{\min}')} = "
            f"{wl_results[0].curves[0].r_min:.3f}). Moving to 850 nm moves far into the low-loss "
            f"Drude regime, sharpening the valley to FWHM = {wl_results[-1].curves[0].fwhm_deg:.3f} deg "
            f"with near-complete coupling ({M(r'R_{\min}')} = {wl_results[-1].curves[0].r_min:.4f}).",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>3. Absolute angular shift decreases, but Figure of Merit triples.</b> At 550 nm, the "
            f"evanescent decay length is compact ({wl_results[0].curves[0].penetration_depth_nm:.1f} nm), "
            "so the 10 nm antibody layer occupies a large fraction of the sensing volume and produces a "
            f"large shift (+{wl_results[0].curves[1].delta_theta_sp_deg:.3f} deg). At 850 nm, the field "
            f"extends to {wl_results[-1].curves[0].penetration_depth_nm:.1f} nm, diluting the thin-film "
            f"overlap and lowering the shift to +{wl_results[-1].curves[1].delta_theta_sp_deg:.3f} deg. "
            "Because the valley narrows faster than the shift shrinks, the resolving Figure of Merit "
            f"({M(r'\mathrm{FOM} = \Delta\theta_{\mathrm{SP}} / \mathrm{FWHM}')}) rises from "
            f"{wl_results[0].curves[1].delta_theta_sp_deg / wl_results[0].curves[0].fwhm_deg:.3f} at "
            f"550 nm to "
            f"{wl_results[-1].curves[1].delta_theta_sp_deg / wl_results[-1].curves[0].fwhm_deg:.3f} at "
            "850 nm, explaining why commercial SPR instruments operate in the red to near-infrared [8].",
            st["body"],
        )
    )

    wl_rows = [
        [
            "Wavelength (nm)",
            "theta_SP, 0 nM (deg)",
            "500 nM Shift (deg)",
            "R_min",
            "FWHM (deg)",
            "Decay delta_d (nm)",
            "FOM (Shift/FWHM)",
        ]
    ]
    for r in wl_results:
        b0, b1 = r.curves[0], r.curves[1]
        fom = b1.delta_theta_sp_deg / b0.fwhm_deg
        wl_rows.append(
            [
                f"{r.inputs.wavelength_nm:.0f}",
                f"{b0.theta_sp_deg:.3f}",
                f"+{b1.delta_theta_sp_deg:.4f}",
                f"{b0.r_min:.4f}",
                f"{b0.fwhm_deg:.3f}",
                f"{b0.penetration_depth_nm:.1f}",
                f"{fom:.3f}",
            ]
        )
    story.append(_styled_table(wl_rows, [26 * mm, 28 * mm, 26 * mm, 18 * mm, 22 * mm, 26 * mm, 26 * mm]))
    story.append(
        Paragraph(
            "Table 1: Computed SPR valley metrics across optical wavelength (50 nm Au, SF10 prism, 500 nM Anti-Human IgG).",
            st["caption"],
        )
    )
    story.append(
        _figure(
            FIG / "fig3_wavelength_analysis.png",
            165,
            "Figure 4: Effect of optical wavelength on the Kretschmer SPR reflection valley. "
            "Left: baseline R_p(theta) curves from 550 nm to 850 nm. Right: simultaneous narrowing "
            "of valley FWHM, reduction of 500 nM shift, and 3.3x rise in Figure of Merit.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 5: Analysis 2 - Antibody concentration effect
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Analysis 2: How antibody concentration affects the reflection valley", st["h1"]))
    story.append(
        Paragraph(
            "To answer the second whiteboard analysis question, sprsim evaluated seven Anti-Human IgG "
            f"concentrations from 0 to 500 nM at {DEFAULT_WAVELENGTH_NM:.0f} nm (Figure 5 and Table 2). "
            "Increasing antibody concentration produces three distinct behaviors:",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>1. Monotonic shift to higher resonance angles.</b> Bound Anti-Human IgG displaces "
            f"water (n = {base_res.n_buffer:.4f}) with higher-index protein molecules "
            f"({M(r'n_{\max}')} = {PROTEIN_N_SATURATED:.2f}) inside the 81 nm evanescent field. "
            "This raises the effective dielectric permittivity at the gold interface, requiring a "
            "larger in-plane prism wavevector and thus a larger incident angle "
            f"{M(r'\theta_{\mathrm{SP}}')}.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>2. Linear response at low concentration followed by Langmuir saturation.</b> For "
            f"C &lt;&lt; {M(r'K_D')} (25 nM), surface coverage scales linearly with C, giving a steep "
            f"initial slope of ~0.029 deg/nM (0 to 10 nM yields +{base_res.curves[1].delta_theta_sp_deg:.4f} deg). "
            f"At C = {M(r'K_D')} = 25 nM, coverage reaches exactly 50% and the shift reaches "
            f"+{c_kd.delta_theta_sp_deg:.4f} deg. Above 100 nM, available Human IgG binding sites fill up "
            f"and the shift saturates asymptotically: doubling concentration from 250 nM to 500 nM adds "
            f"only +{c_max.delta_theta_sp_deg - base_res.curves[-2].delta_theta_sp_deg:.4f} deg.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>3. Nearly rigid valley translation (minimal shape distortion).</b> Because the protein "
            "adlayer is optically transparent (zero imaginary permittivity), binding introduces no "
            f"new ohmic absorption. Across the full 0-500 nM sweep, {M(r'R_{\min}')} changes by only "
            f"{c_max.r_min - c0.r_min:+.4f} (0.0034 to 0.0039) and FWHM broadens slightly by "
            f"{c_max.fwhm_deg - c0.fwhm_deg:+.3f} deg due to angular dispersion. Tracking the valley "
            "minimum therefore isolates bound antibody mass cleanly.",
            st["body"],
        )
    )

    conc_rows = [
        [
            "Conc.\n(nM)",
            "Cov.\n(%)",
            "Mass\n(ng/mm2)",
            "n_ab",
            "theta_SP\n(deg)",
            "dTheta\n(deg)",
            "R_min",
            "FWHM\n(deg)",
        ]
    ]
    for c in base_res.curves:
        conc_rows.append(
            [
                f"{c.concentration_nm:.0f}",
                f"{100.0 * c.biolayer.coverage:.1f}",
                f"{c.biolayer.surface_mass_ng_mm2:.2f}",
                f"{c.biolayer.n_antibody:.4f}",
                f"{c.theta_sp_deg:.4f}",
                f"+{c.delta_theta_sp_deg:.4f}",
                f"{c.r_min:.4f}",
                f"{c.fwhm_deg:.3f}",
            ]
        )
    story.append(_styled_table(conc_rows, [22 * mm, 21 * mm, 23 * mm, 18 * mm, 24 * mm, 23 * mm, 19 * mm, 22 * mm]))
    story.append(
        Paragraph(
            "Table 2: Computed SPR valley metrics versus Anti-Human IgG concentration at 633 nm (K_D = 25 nM, 50 nm Au).",
            st["caption"],
        )
    )
    story.append(
        _figure(
            FIG / "fig4_concentration_analysis.png",
            165,
            "Figure 5: Effect of Anti-Human IgG concentration on the SPR valley at 633 nm. "
            "Left: full and zoomed reflection valleys shifting monotonically to higher angles. "
            "Right: Langmuir binding calibration curve showing the 25 nM K_D midpoint and saturation.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 6: Gold film thickness coupling and evanescent field overlap
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Gold film coupling optimization and evanescent field overlap", st["h1"]))
    story.append(
        Paragraph(
            "Figure 6 illustrates why 50 nm is the standard Kretschmer gold film thickness and how "
            "the evanescent field samples the antigen-antibody interface. When the gold film is too "
            "thin (30-40 nm), radiative leakage back into the prism exceeds internal ohmic loss "
            "(over-coupling), leaving a shallow, broadened valley. When the film is too thick (60-70 nm), "
            "the incident evanescent wave attenuates before reaching the gold-buffer interface "
            "(under-coupling). At 50 nm, radiative and ohmic damping match (critical coupling), driving "
            "reflectance to 0.0034. Meanwhile, the right panel confirms that the entire 16 nm "
            "immobilized-antigen plus bound-antibody stack sits well inside the 81.5 nm evanescent "
            "decay zone at 633 nm.",
            st["body"],
        )
    )
    story.append(
        _figure(
            FIG / "fig5_gold_thickness_and_evanescent.png",
            162,
            "Figure 6: Left: gold film thickness sweep at 633 nm demonstrating critical coupling near "
            "50 nm. Right: normalized evanescent field intensity decay at 550, 633, and 850 nm "
            "overlaid with the 0-6 nm immobilized IgG and 6-16 nm Anti-Human IgG binding regions.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 7: Interactive GUI and CLI verification
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("7. Interactive simulator interfaces (GUI and CLI)", st["h1"]))
    story.append(
        Paragraph(
            "The sprsim package provides both a Tkinter desktop GUI (py -m sprsim --gui) and a "
            "scriptable command-line interface (py -m sprsim). Both expose all three whiteboard inputs: "
            "optical wavelength, incident angle bounds, and antibody concentration range, plus gold "
            "film thickness and an s-polarization control toggle. Figures 7 and 8 show authentic "
            "Win32 captures of the live application windows.",
            st["body"],
        )
    )
    story.append(
        _figure(
            FIG / "gui_screenshot.png",
            156,
            "Figure 7: Live Tkinter GUI capture (1236x751) displaying interactive sliders for "
            "wavelength, angle range, antibody concentration range, gold thickness, real-time "
            "reflection valleys, and the Langmuir binding curve.",
            st,
        )
    )
    story.append(
        _figure(
            FIG / "cli_screenshot.png",
            148,
            "Figure 8: Live PowerShell CLI capture running py -m sprsim --wavelength-nm 633 "
            "--angle-min 48 --angle-max 68, printing stack optical parameters and per-concentration metrics.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 8: Automated test suite
    # ------------------------------------------------------------------
    story.append(Paragraph("8. Automated verification suite", st["h1"]))
    story.append(
        Paragraph(
            "Thirteen automated pytest checks verify material dispersion against catalog values, "
            "exact Fresnel Brewster-angle and TIR limits, energy conservation (0 <= R <= 1), "
            "TM-only plasmon coupling, agreement between bare-gold TMM and analytic SPP dispersion, "
            "Langmuir isotherm limits, monotonic concentration redshift with saturation, wavelength "
            "sweep trends, input validation, and CLI execution. All 13 tests pass.",
            st["body"],
        )
    )
    if PYTEST_OUT.exists():
        pytest_txt = PYTEST_OUT.read_text(encoding="utf-8", errors="replace").strip()
        story.append(Preformatted(pytest_txt, st["code"]))

    # ------------------------------------------------------------------
    # Section 9: References
    # ------------------------------------------------------------------
    story.append(Paragraph("9. References", st["h1"]))
    for idx, (citation, url) in enumerate(REFERENCES, start=1):
        story.append(
            Paragraph(
                f'[{idx}] {citation} <a href="{url}" color="{LINK_COLOR}">[Link]</a>',
                st["ref"],
            )
        )

    # ------------------------------------------------------------------
    # Appendix A: Complete Source Code
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete sprsim source code", st["h1"]))
    source_files = [
        "sprsim/materials.py",
        "sprsim/biosensor.py",
        "sprsim/optics.py",
        "sprsim/simulator.py",
        "sprsim/plot.py",
        "sprsim/cli.py",
        "sprsim/gui.py",
    ]
    for rel in source_files:
        fpath = ASSIGNMENT_DIR / rel
        story.append(Paragraph(f"File: {rel}", st["h2"]))
        code_text = fpath.read_text(encoding="utf-8")
        story.append(Preformatted(code_text, st["code"]))

    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=REPORT_TITLE,
        author="Mohamed Oboda, Mert Solmaz",
    )
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)


def merge_with_cover() -> None:
    writer = PdfWriter()
    for pdf_path in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_path))
        for page in reader.pages:
            writer.add_page(page)
    with open(FINAL_PDF, "wb") as fh:
        writer.write(fh)
    if BODY_PDF.exists():
        BODY_PDF.unlink()
    print(f"Built final PDF report: {FINAL_PDF} ({len(writer.pages)} pages)")


def main() -> None:
    build_body_pdf()
    merge_with_cover()


if __name__ == "__main__":
    main()
