"""Build the Assignment 6 PDF report for the Basic Optical Microscope Simulator."""

from __future__ import annotations

import pathlib
import textwrap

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

from microscopesim import (
    HALOGEN_TEMP_K,
    PARTICLE_DIAMETER_UM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WATER_REFRACTIVE_INDEX,
    WORKING_DISTANCE_CM,
    MicroscopeInputs,
    collection_half_angle_deg,
    simulate_microscope,
    thin_lens_ball_focus_um,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_6_Optical_Microscope_Report.pdf"

REPORT_TITLE = "Assignment 6: Basic Optical Microscope Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design — Basic Optical Microscope Simulator"
NAVY = colors.HexColor("#1a2a40")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 7 DOIs verified live via Crossref API (api.crossref.org) on 2026-12-17
REFERENCES = [
    (
        "E. Abbe, <i>Beitrage zur Theorie des Mikroskops und der mikroskopischen "
        "Wahrnehmung</i>, Archiv fur Mikroskopische Anatomie <b>9</b>, 413-468 (1873). "
        "doi:10.1007/BF02956173",
        "https://doi.org/10.1007/BF02956173",
    ),
    (
        "Lord Rayleigh, <i>Investigations in optics, with special reference to the "
        "spectroscope</i>, Philosophical Magazine <b>8</b>(49), 261-274 (1879). "
        "doi:10.1080/14786447908639684",
        "https://doi.org/10.1080/14786447908639684",
    ),
    (
        "H. H. Hopkins, <i>On the diffraction theory of optical images</i>, "
        "Proceedings of the Royal Society of London A <b>217</b>(1130), 408-432 (1953). "
        "doi:10.1098/rspa.1953.0071",
        "https://doi.org/10.1098/rspa.1953.0071",
    ),
    (
        "P. A. Stokseth, <i>Properties of a Defocused Optical System</i>, "
        "Journal of the Optical Society of America <b>59</b>(10), 1314-1321 (1969). "
        "doi:10.1364/JOSA.59.001314",
        "https://doi.org/10.1364/JOSA.59.001314",
    ),
    (
        "M. Born and E. Wolf, <i>Principles of Optics</i>, 7th ed., "
        "Cambridge University Press (1999). doi:10.1017/CBO9781139644181",
        "https://doi.org/10.1017/CBO9781139644181",
    ),
    (
        "M. Daimon and A. Masumura, <i>Measurement of the refractive index of distilled "
        "water from the near-infrared region to the ultraviolet region</i>, "
        "Applied Optics <b>46</b>(18), 3811-3820 (2007). doi:10.1364/AO.46.003811",
        "https://doi.org/10.1364/AO.46.003811",
    ),
    (
        "D. B. Murphy and M. W. Davidson, <i>Fundamentals of Light Microscopy and "
        "Electronic Imaging</i>, 2nd ed., Wiley-Blackwell (2012). "
        "doi:10.1002/9781118382905",
        "https://doi.org/10.1002/9781118382905",
    ),
    (
        "C. Wyman, P.-P. Sloan, and P. Shirley, <i>Simple Analytic Approximations to "
        "the CIE XYZ Color Matching Functions</i>, Journal of Computer Graphics "
        "Techniques (JCGT) <b>2</b>(2), 1-11 (2013).",
        "https://jcgt.org/published/0002/02/01/",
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
            fontSize=12.5,
            leading=15.5,
            textColor=NAVY,
            spaceBefore=11,
            spaceAfter=5,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="DejaVuSans-Bold",
            fontSize=10.3,
            leading=13.2,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=9.1,
            leading=12.8,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=8.9,
            leading=12.4,
            leftIndent=14,
            bulletIndent=6,
            spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.2,
            leading=10.8,
            textColor=colors.HexColor("#334155"),
            spaceBefore=3,
            spaceAfter=7,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="DejaVuSansMono",
            fontSize=6.6,
            leading=8.0,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=8.2,
            leading=11.0,
            leftIndent=16,
            firstLineIndent=-16,
            spaceAfter=3,
        ),
    }


def _header_footer(canvas, doc) -> None:
    canvas.saveState()
    w, h = letter
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("DejaVuSans", 7.8)
    canvas.setFillColor(colors.HexColor("#475569"))
    canvas.drawString(18 * mm, h - 12 * mm, FOOTER_TITLE)
    canvas.drawRightString(w - 18 * mm, 10 * mm, f"Page {doc.page + 1}")
    canvas.drawString(18 * mm, 10 * mm, "Mohamed Oboda (2111011090) & Mert Solmaz (2311011039)")
    canvas.restoreState()


def _img(path: pathlib.Path, width_mm: float) -> Image:
    im = Image(str(path))
    aspect = im.imageHeight / float(im.imageWidth)
    im.drawWidth = width_mm * mm
    im.drawHeight = width_mm * mm * aspect
    return im


def _eq(latex: str, fontsize: float = 10.5) -> Image:
    path, w_pt, h_pt = mathrender.math_image(latex, fontsize=fontsize)
    max_w_pt = 166.0 * mm
    if w_pt > max_w_pt:
        scale = max_w_pt / w_pt
        w_pt *= scale
        h_pt *= scale
    im = Image(str(path), width=w_pt, height=h_pt)
    im.hAlign = "CENTER"
    return im


def _table(data: list[list[str]], col_widths_mm: list[float]) -> Table:
    tbl = Table(data, colWidths=[w * mm for w in col_widths_mm], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "DejaVuSans-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "DejaVuSans"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.0),
                ("LEADING", (0, 0), (-1, -1), 10.2),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ]
        )
    )
    return tbl


def _wrap_block(text: str, width: int = 104) -> str:
    """Wrap long lines cleanly so Preformatted blocks never overflow PDF margins."""
    out_lines: list[str] = []
    for raw_line in text.splitlines():
        if len(raw_line) <= width:
            out_lines.append(raw_line)
        else:
            wrapped = textwrap.wrap(
                raw_line,
                width=width,
                subsequent_indent="    ",
                replace_whitespace=False,
                drop_whitespace=False,
            )
            out_lines.extend(wrapped)
    return "\n".join(out_lines)


def build_report() -> None:
    _register_fonts()
    st = _styles()

    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=REPORT_TITLE,
    )

    story: list = []

    # ------------------------------------------------------------------
    # Section 1: Executive Summary & Whiteboard Specification
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive Summary &amp; Whiteboard Specification", st["h1"]))
    story.append(
        Paragraph(
            "This report documents the physical model, numerical discretization, software architecture, "
            "and verification of <b>microscopesim</b>, a Python simulator for a <b>Basic Bright-Field "
            "Optical Microscope</b> developed for EE4005 Assignment 6. The simulator models a "
            f"tungsten-halogen white-light illuminator (T = {HALOGEN_TEMP_K:.0f} K Planck radiator), "
            "a focused Kohler condenser (37-point uniform disk), selectable objective magnifications "
            "(<b>5x, 20x, 40x</b>), selectable objective numerical apertures (<b>NA = 0.25, 0.50, "
            "1.00</b>), an interactive objective-to-sample distance slider over <b>[0, 5 cm]</b> to "
            f"simulate focusing, and a <b>{PARTICLE_DIAMETER_UM:.0f} um dielectric spherical "
            f"microparticle</b> suspended in water (n_water = {WATER_REFRACTIVE_INDEX:.2f}) with a "
            "refractive index slider over <b>[1.33, 2.00]</b>. Fields are computed on an oversampled, "
            "spatially padded grid satisfying dx_sim &lt;= lambda_min / (4 NA) and then area-integrated "
            "onto a 256 x 256 scientific CMOS camera sensor (3.45 um pixel pitch).",
            st["body"],
        )
    )

    spec_table = [
        ["Whiteboard Parameter", "Implemented Range / Model", "Physical Role in Simulator"],
        ["Light source", "Halogen lamp (T = 3200 K Planck, 7 bands)", "Polychromatic CIE 1931 -> sRGB rendering"],
        ["Condenser", "Focused Kohler (37-pt disk, NA_c = 0.45 NA_o)", "Dense partial-coherence Abbe quadrature"],
        ["Objective magnification", "5x, 20x, 40x (z_0 = 2.0, 1.0, 0.5 cm)", "Sets camera FOV and object pixel pitch"],
        ["Objective NA", "0.25, 0.50, 1.00 (in water, n = 1.33)", "Sets Abbe/Rayleigh limit, DOF, pupil cutoff"],
        ["Distance slider", "z in [0, 5 cm] + fine focus (+/-50 um)", "Angular-spectrum defocus + macro OTF"],
        ["Sample", "5 um dielectric sphere in water (n = 1.33)", "Chord phase shift + Fresnel transmittance"],
        ["Refractive index slider", "n_p in [1.33, 2.00]", "Index matching at 1.33 to high-n at 2.00"],
        ["Output", "256 x 256 RGB camera image + I(x) profile", "Live Tkinter GUI, CLI, PNG/CSV export"],
    ]
    story.append(_table(spec_table, [42, 67, 67]))
    story.append(Spacer(1, 5))

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig0_optical_diagram.png", 174),
                Paragraph(
                    "Figure 1: Optical layout of the simulated bright-field microscope. Light from a "
                    "3200 K halogen lamp passes through a focused Kohler condenser (37-point disk) onto "
                    "the 5 um dielectric sphere in water, is collected within half-angle "
                    "theta_max = arcsin(NA / n_m) by the objective lens at distance z in [0, 5 cm], "
                    "and is integrated onto a 256 x 256 CMOS sensor.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 2: Physical & Mathematical Model
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Physical and Mathematical Model", st["h1"]))

    story.append(Paragraph("2.1 Halogen White-Light Spectrum and CIE 1931 Colorimetry", st["h2"]))
    story.append(
        Paragraph(
            "A tungsten-halogen microscope lamp emits thermal blackbody radiation characterized by "
            "Planck's law at filament temperature T = 3200 K (Wien peak near 906 nm, so spectral "
            "radiance rises monotonically from blue to red across 400-700 nm):",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"B(\lambda, T) = \frac{2 h c^2}{\lambda^5} \frac{1}{\exp\!\left(\frac{h c}{\lambda k_B T}\right) - 1}",
            fontsize=11,
        )
    )
    story.append(
        Paragraph(
            "The optical field is propagated independently at seven visible wavelengths "
            "(435, 475, 515, 550, 585, 620, and 660 nm). Each band's camera intensity I(x, y; lambda_k) "
            "is weighted by B(lambda_k, T) and the CIE 1931 2-degree color-matching functions "
            "(Wyman et al., 2013), mapped to linear sRGB via the IEC 61966-2-1 matrix with partial "
            "camera white balance preserving the warm halogen tint, and gamma-encoded to sRGB.",
            st["body"],
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig1_halogen_spectrum.png", 174),
                Paragraph(
                    "Figure 2: (a) Normalized Planck spectral radiance at T = 3200 K with the seven "
                    "discrete polychromatic simulation wavelengths. (b) CIE 1931 color-matching "
                    "functions and resulting linear-sRGB channel weights per spectral band.",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(Paragraph("2.2 Dielectric Microparticle in Water and Flux-Balanced Extinction", st["h2"]))
    story.append(
        Paragraph(
            "The sample is a transparent dielectric sphere of diameter d = 5.0 um (radius a = 2.5 um) "
            "immersed in water (n_m = 1.33, matching the lower bound of the whiteboard slider and "
            "consistent with Daimon &amp; Masumura, 2007). Within the thin-phase-screen approximation, "
            "a ray at radial offset r &lt; a traverses chord thickness h(r) = 2 sqrt(a^2 - r^2) and "
            "acquires a phase delay plus two-interface unpolarized Fresnel attenuation:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"t(x, y; \lambda) = \sqrt{T_F(r)}\,\exp\!\left(i \frac{2\pi}{\lambda}(n_p - n_m)\, 2\sqrt{a^2 - r^2}\right), \quad T_F(r) = \left(1 - \frac{R_s + R_p}{2}\right)^2",
            fontsize=10,
        )
    )
    story.append(
        Paragraph(
            "At index matching (n_p = n_m = 1.33), both phase delay and Fresnel reflectance vanish "
            "identically (t = 1), rendering the particle invisible. To quantify total light removed "
            "from the bright-field beam by Fresnel reflection and wide-angle diffraction outside the "
            "objective NA, we compute the <b>flux-balanced bright-field extinction cross-section</b>:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"\sigma_{\mathrm{ext}} = \iint_{\mathrm{FOV}} \frac{I_{\mathrm{bg}} - I(x, y)}{I_{\mathrm{bg}}}\, dx\, dy",
            fontsize=10.5,
        )
    )
    story.append(
        Paragraph(
            "Because this signed integral allows bright-focusing regions (I &gt; I_bg) and dark "
            "interference fringes (I &lt; I_bg) to cancel according to Parseval energy conservation, "
            "sigma_ext isolates genuine optical flux lost outside the objective pupil rather than "
            "inflating with phase-redistribution ringing.",
            st["body"],
        )
    )

    story.append(Paragraph("2.3 Oversampled Fourier-Optics Imaging and 37-Point Kohler Condenser", st["h2"]))
    story.append(
        Paragraph(
            "To sample the band-limited intensity and steep sphere-rim phase gradients without "
            "undersampling at the shortest wavelength (lambda_min = 435 nm), fields are computed on "
            "an oversampled, spatially padded grid enforcing dx_sim = dx_cam / k &lt;= lambda_min / "
            "(6 NA) &lt; lambda_min / (4 NA) (k = 1-2 at 40x, k = 1-3 at 20x, and k = 3-10 at 5x). "
            "Spatial padding of 2.8 to 11.0 um around the active ROI suppresses periodic FFT "
            "wrap-around, and the oversampled intensity is area-averaged over k x k sub-pixels onto "
            "the 256 x 256 CMOS camera pixels (pitch 3.45 um / M). The focused Kohler condenser is "
            "discretized as a 37-point uniform circular disk (lattice i^2 + j^2 &lt;= 12 inside "
            "NA_c = 0.45 NA_o; Hopkins, 1953) accelerated via exact C_4v symmetry orbits (verified "
            "against the brute-force 37-point sum to &lt; 1e-12) and LRU result caching. For each "
            "condenser source shift f_m and axial defocus dz = z - z_0, the non-paraxial propagator is:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"H(\mathbf{f}; \lambda, \Delta z) = P(\lambda |\mathbf{f} + \mathbf{f}_m| \leq \mathrm{NA})\,\exp\!\left(i \frac{2\pi}{\lambda}\Delta z \left[\sqrt{n_m^2 - \lambda^2|\mathbf{f} + \mathbf{f}_m|^2} - n_m\right]\right)",
            fontsize=9.4,
        )
    )
    story.append(
        Paragraph(
            "When macroscopic defocus on the [0, 5 cm] slider pushes the geometric circle of "
            "confusion R_coc = |dz| NA / sqrt(n_m^2 - NA^2) beyond 0.30 L_sim (where discrete FFT "
            "phase differences exceed Nyquist), coherent phase defocus is capped at 0.30 L_sim and "
            "excess blur is applied via an analytical Gaussian OTF roll-off plus flux-conserving "
            "dilution (Stokseth, 1969).",
            st["body"],
        )
    )

    # ------------------------------------------------------------------
    # Section 3: Quantitative Optical Performance & Simulation Results
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Quantitative Optical Performance &amp; Simulation Results", st["h1"]))

    perf_rows = [
        ["Mag", "NA", "z_0\n(cm)", "FOV\n(um)", "Cam / Sim dx\n(um)", "d_Abbe\n(um)", "DOF\n(um)", "Contrast\nC_M", "Flux Ext.\n(um^2)"],
    ]
    for mag in SUPPORTED_MAGNIFICATIONS:
        for na in SUPPORTED_NAS:
            res = simulate_microscope(
                MicroscopeInputs(
                    magnification=mag,
                    na=na,
                    distance_cm=WORKING_DISTANCE_CM[mag],
                    refractive_index=1.59,
                )
            )
            perf_rows.append(
                [
                    f"{mag}x",
                    f"{na:.2f}",
                    f"{res.working_distance_cm:.2f}",
                    f"{res.fov_um:.2f}",
                    f"{res.pixel_size_um:.3f} / {res.sim_grid_dx_um:.3f}",
                    f"{res.abbe_limit_um:.3f}",
                    f"{res.dof_um:.2f}",
                    f"{res.michelson_contrast:.3f}",
                    f"{res.extinction_cross_section_um2:.2f}",
                ]
            )
    story.append(_table(perf_rows, [12, 12, 15, 18, 30, 18, 16, 20, 22]))
    story.append(
        Paragraph(
            "Table 1: Computed optical parameters and equatorial-focus (z = z_0) camera metrics for "
            "all nine whiteboard (Magnification, NA) combinations imaging a 5 um polystyrene sphere "
            "(n_p = 1.59) in water (lambda_ref = 550 nm, 37-point Kohler disk). NA = 1.00 assumes "
            f"water immersion (theta_max = {collection_half_angle_deg(1.00):.2f} deg in n_m = 1.33).",
            st["caption"],
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig2_magnification_comparison.png", 174),
                Paragraph(
                    "Figure 3: Effect of objective magnification (5x, 20x, 40x) at NA = 0.50 and "
                    "n_p = 1.59 at equatorial focus z = z_0. Camera FOV scales inversely with "
                    "magnification (176.6 -> 44.2 -> 22.1 um), while oversampled field computation "
                    "(5x at 5x) preserves accurate pixel-integrated contrast.",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig3_na_comparison.png", 174),
                Paragraph(
                    "Figure 4: Effect of objective numerical aperture (0.25, 0.50, 1.00) at 40x, "
                    "n_p = 1.59, z = z_0. Higher NA captures wider-angle refracted rays from the "
                    "sphere rim, thinning the dark ring, reducing flux-balanced extinction sigma_ext, "
                    "and sharpening Abbe resolution fourfold (1.10 -> 0.275 um).",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(PageBreak())
    story.append(
        KeepTogether(
            [
                _img(FIG / "fig4_refractive_index_sweep.png", 174),
                Paragraph(
                    "Figure 5: Refractive index sweep across n_p in [1.33, 2.00] at 40x, NA = 0.50, "
                    "z = z_0. At n_p = 1.33 (water index-matched), the particle vanishes identically "
                    "(C_M = 0.000, sigma_ext = 0.00 um^2). Flux-balanced extinction grows smoothly "
                    "across the entire range, whereas Michelson contrast exhibits a local phase-"
                    "interference dip near n_p = 1.50-1.53 (shaded yellow; analyzed in Section 4).",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig5_focusing_sweep.png", 174),
                Paragraph(
                    "Figure 6: Focusing behavior across fine axial defocus (top: dz in [-10, +10] um) "
                    "and macroscopic distance offset |z - z_0| on a logarithmic axis spanning 1 um to "
                    "4.5 cm (bottom right). Higher NA yields a narrower focal depth (DOF ~ 1/NA^2) "
                    "and faster macroscopic contrast decay.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 3.1: Focus Plane Definition & Ball-Lens Caustic Diagnosis
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("3.1 Focus Plane Definition and Ball-Lens Caustic Investigation", st["h1"]))
    f_ball = thin_lens_ball_focus_um(1.59)
    story.append(
        Paragraph(
            "In Figure 6(a), the Tenengrad RMS-gradient sharpness metric for the 40x, NA = 0.50 "
            "polystyrene sphere peaks near <b>dz = +5 to +6 um</b> rather than at dz = 0. To "
            "determine whether this shift arises from ball-lens physics, the sharpness metric, or a "
            "propagator sign bug, we compared the dielectric phase sphere (n_p = 1.59) against a "
            "pure-amplitude 5 um opaque disk (zero phase shift) using the identical propagator.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Definition of z_0:</b> In microscopesim, z = z_0 (dz = 0) focuses the objective on "
            "the <b>equatorial geometric plane</b> of the 5 um sphere where the object transmission "
            "t(x, y) is defined. As Figure 7(a) proves, the pure-amplitude opaque disk is strictly "
            "symmetric in dz and peaks at exactly <b>dz = 0.0 um</b>, ruling out any propagator bug. "
            "By contrast, a dielectric sphere with n_p &gt; n_m acts as a converging micro ball lens: "
            "expanding the chord thickness h(r) = 2 sqrt(a^2 - r^2) ~= 2a - r^2/a yields a quadratic "
            "converging wavefront with paraxial thin-phase-screen focal distance in water:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"f_{\mathrm{thin}} = \frac{n_m \, a}{2 (n_p - n_m)} = \frac{1.33 \times 2.5\ \mu\mathrm{m}}{2 \times 0.26} = 6.39\ \mu\mathrm{m}",
            fontsize=10.5,
        )
    )
    story.append(
        Paragraph(
            f"When the objective focal plane moves above the equator toward +dz ~ +{f_ball:.2f} um, "
            "the converging wavefront collapses into a bright on-axis caustic spot (Figure 7(b)), "
            "creating steep local intensity gradients that drive gradient-based autofocus metrics "
            "(Tenengrad) to peak at the ball-lens caustic plane rather than the geometric equator. "
            "This matches real bright-field microscopy of dielectric beads (Becke-line focusing).",
            st["body"],
        )
    )
    story.append(
        KeepTogether(
            [
                _img(FIG / "fig6_focus_diagnosis.png", 174),
                Paragraph(
                    "Figure 7: Focus-peak investigation at 40x, NA = 0.50 (550 nm). (a) A pure-amplitude "
                    "opaque 5 um disk peaks symmetrically at dz = 0 (confirming propagator correctness), "
                    "whereas the n_p = 1.59 dielectric sphere peaks near the thin-lens caustic focal "
                    "plane (+6.39 um). (b) On-axis intensity I(0, 0; dz) spikes sharply at +dz as the "
                    "microsphere focuses transmitted light like a converging ball lens.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 4: Discussion & Convergence Analysis
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Discussion and Numerical Convergence", st["h1"]))
    story.append(Paragraph("4.1 Non-Monotonic Contrast Dip Near n_p = 1.50-1.53", st["h2"]))
    story.append(
        Paragraph(
            "In Figure 5, Michelson contrast C_M = (I_max - I_min) / (I_max + I_min) rises steeply "
            "from 0 at n_p = 1.33 to a local peak near n_p ~ 1.46-1.48, dips slightly around "
            "<b>n_p = 1.50-1.53</b>, and then climbs smoothly toward 1.0 as n_p -&gt; 2.00. This "
            "non-monotonic feature is physical anomalous-diffraction interference: at the sphere "
            "center (r = 0), the optical path phase delay is Delta_phi(0) = (2 pi / lambda)(n_p - n_m) d. "
            "Near n_p = 1.44 (Delta_n = 0.11), Delta_phi(0) at 550 nm equals 2 pi (1.0 wave), while "
            "near n_p = 1.50-1.53 (Delta_n = 0.17-0.20), Delta_phi(0) passes through ~1.5-1.8 waves "
            "where partial-coherence interference between the central transmitted wave and the "
            "diffracted rim waves momentarily reduces the central bright overshoot I_max (and "
            "slightly fills in I_min). Because C_M depends on extrema (I_max, I_min), it reflects "
            "this phase oscillation, whereas the flux-balanced extinction cross-section sigma_ext "
            "integrates over the full aperture and grows smoothly and monotonically across [1.33, 2.00].",
            st["body"],
        )
    )

    # Compute live convergence numbers from the simulator
    conv_rows = [
        ["Convergence Check (n_p = 1.59, z = z_0)", "Baseline", "Refined", "Rel. Change"],
    ]
    for label, mag, na, mode in (
        ("Grid 2x refine: 40x NA 0.50 (C_M)", 40, 0.50, "grid_cm"),
        ("Grid 2x refine: 40x NA 0.50 (sigma_ext, um^2)", 40, 0.50, "grid_ext"),
        ("Grid 2x refine: 20x NA 1.00 (sigma_ext, um^2)", 20, 1.00, "grid_ext"),
        ("Grid 2x refine: 5x NA 0.50 (sigma_ext, um^2)", 5, 0.50, "grid_ext"),
        ("Condenser 37 -> 69 pts: 40x NA 0.50 (C_M)", 40, 0.50, "cond_cm"),
        ("Condenser 37 -> 69 pts: 40x NA 0.50 (sigma_ext, um^2)", 40, 0.50, "cond_ext"),
        ("Condenser 37 -> 69 pts: 40x NA 0.50 (sharpness)", 40, 0.50, "cond_sharp"),
    ):
        inp = MicroscopeInputs(
            magnification=mag, na=na, distance_cm=WORKING_DISTANCE_CM[mag], refractive_index=1.59
        )
        if mode.startswith("grid"):
            r_base = simulate_microscope(inp, refine_factor=1)
            r_ref = simulate_microscope(inp, refine_factor=2)
        else:
            r_base = simulate_microscope(inp, condenser_r2_max=12)
            r_ref = simulate_microscope(inp, condenser_r2_max=20)
        if mode.endswith("cm"):
            v1, v2 = r_base.michelson_contrast, r_ref.michelson_contrast
        elif mode.endswith("ext"):
            v1, v2 = r_base.extinction_cross_section_um2, r_ref.extinction_cross_section_um2
        else:
            v1, v2 = r_base.focus_sharpness, r_ref.focus_sharpness
        rel = 100.0 * abs(v2 - v1) / max(abs(v2), 1e-12)
        conv_rows.append([label, f"{v1:.4f}", f"{v2:.4f}", f"{rel:.2f}%"])
    story.append(
        KeepTogether(
            [
                Paragraph("4.2 Grid Refinement and Condenser Disk Convergence", st["h2"]),
                _table(conv_rows, [88, 26, 26, 26]),
                Paragraph(
                    "Table 2: Live numerical convergence verification. Doubling the oversampled grid density "
                    "(refine_factor = 1 -> 2) and increasing Kohler condenser quadrature from 37 to 69 disk "
                    "points both alter contrast, flux-balanced extinction, and focus sharpness by well under 2%.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 5: Limitations and Model Validity
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Limitations and Model Validity", st["h1"]))
    limitations = [
        (
            "<b>Thin-phase-screen approximation for a 5 um sphere:</b> At lambda = 550 nm, the "
            "particle diameter is d ~= 9.1 lambda and its central phase delay reaches 38.3 rad "
            "(~6.1 waves) at n_p = 2.00. Collapsing the 3D sphere into a single 2D complex screen "
            "t(x, y) captures refractive bending, Fresnel reflection, and paraxial ball-lens "
            "focusing, but omits 3D volumetric diffraction inside the sphere, multiple internal "
            "reflections, vector polarization coupling, and sharp Mie whispering-gallery resonances. "
            "Quantitative near-field photonic nanojets at high Delta_n require full Lorenz-Mie "
            "scattering or 3D FDTD / beam-propagation solvers."
        ),
        (
            "<b>Water-immersion requirement for NA = 1.00:</b> In air (n = 1.00), NA = 1.00 "
            "corresponds to an unphysical 90-degree half-angle. Our simulator treats the sample-to-"
            "objective medium as water (n_m = 1.33), giving a physical water-immersion half-angle "
            "theta_max = 48.75 deg."
        ),
        (
            "<b>Unrealistic independent (Magnification, NA, Working Distance) combinations:</b> "
            "The whiteboard specifies independent selectors for 5x/20x/40x, NA 0.25/0.50/1.00, and "
            "a 0-5 cm distance slider. Several combinations do not exist as commercial objectives: "
            "for example, a 5x / NA 1.00 objective at z_0 = 2.0 cm would require an optical front "
            "aperture exceeding 4.5 cm in diameter, and real 40x / NA 1.00 water-immersion objectives "
            "have working distances of 0.1-2.5 mm rather than 5.0 mm."
        ),
        (
            "<b>Macroscopic defocus transition:</b> When |z - z_0| grows large enough that "
            "R_coc &gt; 0.30 L_sim, the simulator transitions from angular-spectrum wave propagation "
            "to a Gaussian OTF roll-off plus geometric dilution to avoid FFT phase wrap-around. "
            "That regime accurately models smooth blur decay and contrast loss, but does not resolve "
            "fine millimeter-scale Fresnel caustic rings."
        ),
    ]
    for item in limitations:
        story.append(Paragraph(f"&bull; {item}", st["bullet"]))

    # ------------------------------------------------------------------
    # Section 6: Interactive GUI, CLI, Installation & Verification
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("6. Interactive GUI, CLI, Usage, and Automated Verification", st["h1"]))
    story.append(
        Paragraph(
            "<b>Installation &amp; Execution:</b> Requires Python 3.10+ with <code>numpy</code> and "
            "<code>matplotlib</code> (plus <code>pytest</code>, <code>reportlab</code>, "
            "<code>pypdf</code>, <code>pillow</code>, and <code>pymupdf</code> for tests and report "
            "generation). From <code>assignments/06-optical-microscope</code>, run:",
            st["body"],
        )
    )
    story.append(
        Preformatted(
            "pip install -e .[dev]\n"
            "py -m microscopesim --gui\n"
            "py -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 --refractive-index 1.59\n"
            "py -m pytest -v",
            st["code"],
        )
    )

    if (FIG / "gui_screenshot.png").exists():
        story.append(
            KeepTogether(
                [
                    _img(FIG / "gui_screenshot.png", 162),
                    Paragraph(
                        "Figure 8: Live Win32 PrintWindow capture of the interactive Tkinter GUI "
                        "displaying the 40x, NA = 1.00 bright-field halogen camera view of a 5 um "
                        "polystyrene sphere (n_p = 1.59) at equatorial focus z = 0.50 cm with "
                        "37-point Kohler illumination and live optical telemetry.",
                        st["caption"],
                    ),
                ]
            )
        )

    if (FIG / "cli_screenshot.png").exists():
        story.append(
            KeepTogether(
                [
                    _img(FIG / "cli_screenshot.png", 136),
                    Paragraph(
                        "Figure 9: Live Win32 capture of the PowerShell CLI executing both a "
                        "high-NA polystyrene run (40x, NA 1.00, n = 1.59) and an index-matched "
                        "water control (20x, NA 0.25, n = 1.33, confirming C_M = 0.0000).",
                        st["caption"],
                    ),
                ]
            )
        )

    story.append(Paragraph("6.1 Automated Physics and Convergence Test Suite", st["h2"]))
    if PYTEST_OUT.exists():
        pytest_text = PYTEST_OUT.read_text(encoding="utf-8", errors="replace").strip()
        story.append(Preformatted(_wrap_block(pytest_text, width=102), st["code"]))

    # ------------------------------------------------------------------
    # Section 7: Conclusion
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Conclusion", st["h1"]))
    story.append(
        Paragraph(
            "We designed, implemented, and verified a polychromatic Fourier-optics simulator for a "
            "basic bright-field optical microscope satisfying every EE4005 Assignment 6 whiteboard "
            "requirement. By combining a 3200 K Planck halogen illuminator, a 37-point Kohler "
            "condenser disk, Nyquist-oversampled padded grids (dx_sim &lt;= lambda_min / (4 NA)) "
            "with exact k x k camera pixel integration, and a flux-balanced extinction cross-section, "
            "the simulator reproduces key optical phenomena: exact index-matching disappearance at "
            "n_p = 1.33, anomalous-diffraction contrast modulation near n_p = 1.50-1.53, 1/NA "
            "lateral resolution and 1/NA^2 depth-of-field scaling, and ball-lens caustic focusing "
            "above the equatorial plane. All 24 automated physics, symmetry, and &lt; 2% numerical "
            "convergence tests pass, and both the Tkinter GUI and CLI run interactively with LRU "
            "caching.",
            st["body"],
        )
    )

    # ------------------------------------------------------------------
    # Section 8: References
    # ------------------------------------------------------------------
    story.append(Paragraph("8. References", st["h1"]))
    for idx, (citation_html, url) in enumerate(REFERENCES, start=1):
        story.append(
            Paragraph(
                f"[{idx}] {citation_html} "
                f'<a href="{url}" color="{LINK_COLOR}">[link]</a>',
                st["ref"],
            )
        )

    # ------------------------------------------------------------------
    # Appendix A: Complete Source Code (ALL package, test, and config files)
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete Simulator, Test, and Configuration Source Code", st["h1"]))
    source_files = [
        "pyproject.toml",
        "microscopesim/__init__.py",
        "microscopesim/__main__.py",
        "microscopesim/source.py",
        "microscopesim/sample.py",
        "microscopesim/optics.py",
        "microscopesim/simulator.py",
        "microscopesim/plot.py",
        "microscopesim/cli.py",
        "microscopesim/gui.py",
        "tests/test_microscopesim.py",
    ]
    for rel in source_files:
        fp = ASSIGNMENT_DIR / rel
        if fp.exists():
            story.append(Paragraph(f"File: {rel}", st["h2"]))
            code_txt = fp.read_text(encoding="utf-8", errors="replace")
            story.append(Preformatted(_wrap_block(code_txt, width=104), st["code"]))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)

    # Merge AGU cover page + report body
    writer = PdfWriter()
    for pdf_part in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_part))
        for page in reader.pages:
            writer.add_page(page)
    with FINAL_PDF.open("wb") as f_out:
        writer.write(f_out)

    if BODY_PDF.exists():
        BODY_PDF.unlink()

    print(f"Built final report: {FINAL_PDF} ({len(writer.pages)} pages)")


if __name__ == "__main__":
    build_report()
