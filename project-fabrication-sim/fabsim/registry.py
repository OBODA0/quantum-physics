"""Model and constant registry for the `fabsim` thermal-budget simulator.

Every model and constant the simulator uses is described by one entry that
carries a name, units, validity range, assumptions and a source citation key.
The numerical values come from the kernel tables in `fabsim.oxidation`,
`fabsim.diffusion` and `fabsim.drivein`, or from `project-fabrication-sim/
constants.md`, so the registry view cannot drift from the kernel values.

The module also exposes a minimal plugin seam. Entry points in the group
`fabsim.models` are called with a `Registry` instance and may register
additional models, constants and citations:

    [project.entry-points."fabsim.models"]
    my_model = my_package.plugin:register

where `register(registry)` calls `registry.register_model(...)`,
`registry.register_constant(...)` or `registry.register_citation(...)`.
The built-in kernels and CLI flags do not change; plugins extend the registry
and the `fabsim models` / `fabsim constants` views.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
import importlib.metadata

from .diffusion import (
    DIFFUSIVITY_TABLE,
    VALID_TEMPERATURE_MAX_C,
    VALID_TEMPERATURE_MIN_C,
)
from .oxidation import (
    ARRHENIUS_TABLE,
    KELVIN_OFFSET,
    K_B_EV_PER_K,
    ORIENTATION_FACTOR_100,
    RATE_TABLE,
)

SCHEMA_VERSION = 1
ENTRY_POINT_GROUP = "fabsim.models"


@dataclass(frozen=True)
class Citation:
    """One source citation key from `project-fabrication-sim/references.md`."""

    key: str
    citation: str
    doi_or_url: str
    checked: str
    notes: str = ""


CITATIONS: dict[str, Citation] = {
    "PLUMMER": Citation(
        "PLUMMER",
        "J. D. Plummer, M. D. Deal, and P. B. Griffin, Silicon VLSI Technology: "
        "Fundamentals, Practice and Modeling, Prentice Hall, 2000.",
        "https://plummergriffinbook.stanford.edu/previous_book",
        "2026-12-20",
        "Ch. 6 Table 6.2; Ch. 7 sections 7.2.5-7.2.9, Table 7.3 p. 349, "
        "Fig. 7.4 p. 340. Book PDF not opened (reCAPTCHA); chapter slide sets "
        "and TOC read instead.",
    ),
    "DG65": Citation(
        "DG65",
        "B. E. Deal and A. S. Grove, General Relationship for the Thermal "
        "Oxidation of Silicon, Journal of Applied Physics 36(12), 3770-3778, "
        "1965.",
        "https://doi.org/10.1063/1.1713945",
        "2026-12-20",
        "Eq. (12) x0^2 + A x0 = B(t + tau); (111) only; the 1.68 (100) factor "
        "is not in this paper.",
    ),
    "DECK04": Citation(
        "DECK04",
        "D. Hah, 4. Oxidation, EE4005 Nano- and Micro-Scale System Design, "
        "Fall 2026-2027, deck 04 (28 slides), AGU.",
        "Local vault file: Fab/Notes/2026 EE4005 04 Oxidation.pdf",
        "2026-12-20",
        "s6 0.44/0.56 split; s11-s13 Deal-Grove equation and Tables 1-2; "
        "s14-s16 Arrhenius fits and orientation factors; s19-s20 worked "
        "example.",
    ),
    "DECK05": Citation(
        "DECK05",
        "D. Hah, 5. Dopant introduction, EE4005 Nano- and Micro-Scale System "
        "Design, Fall 2026-2027, deck 05 (64 slides), AGU.",
        "Local vault file: Fab/Notes/2026 EE4005 05 Dopant Introduction.pdf",
        "2026-12-20",
        "s6 solid solubility; s11-s15 erfc and Gaussian solutions; s19-s20 "
        "combined predep and drive-in and D0/Ea table; s22 thermal budget; "
        "s23-s24 worked example.",
    ),
    "ICW4": Citation(
        "ICW4",
        "EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027, In-class "
        "work #4: predeposition and drive-in design, AGU, issued 2026-11-30.",
        "Local vault file: Fab/ICW/ICW4.docx",
        "2026-12-20",
        "Design brief only; no answer key in the vault. Header carries "
        "k = 8.62e-5 eV/K and T[K] = T[C] + 273.15.",
    ),
    "FAIR81": Citation(
        "FAIR81",
        "R. B. Fair, Concentration Profiles of Diffused Dopants in Silicon, in "
        "Impurity Doping Processes in Silicon, F. F. Y. Wang, Ed., "
        "North-Holland, 1981, pp. 315-442.",
        "https://doi.org/10.1016/B978-0-444-86095-8.50012-4",
        "2026-12-20",
        "Provenance only; paywalled, not read to the table. D0/Ea values are "
        "verified against Plummer Table 7.3 and Deck 05 s20.",
    ),
    "SI_DEF": Citation(
        "SI_DEF",
        "SI defining constant: Boltzmann constant k_B = 1.380649e-23 J/K "
        "(exact).",
        "https://www.bipm.org/en/measurement-units/si-defining-constants",
        "2026-12-29",
        "Not a report reference; source for the SI form of k_B, which is not "
        "used directly by the kernel.",
    ),
}


@dataclass(frozen=True)
class ConstantEntry:
    """One named constant with units, validity range, assumptions and source."""

    name: str
    value: float | str | None
    units: str
    validity: str
    assumptions: tuple[str, ...]
    source: str
    citation_keys: tuple[str, ...]
    implemented: bool = True

    @property
    def citation_key(self) -> str:
        """Return the primary source citation key."""
        return self.citation_keys[0]


@dataclass(frozen=True)
class ModelEntry:
    """One model with equation, units, validity range, assumptions and source."""

    name: str
    title: str
    equation: str
    units: dict[str, str]
    validity: str
    assumptions: tuple[str, ...]
    source: str
    citation_keys: tuple[str, ...]
    constants: tuple[str, ...]
    implemented: bool = True

    @property
    def citation_key(self) -> str:
        """Return the primary source citation key."""
        return self.citation_keys[0]


def _constant(
    name: str,
    value: float | str | None,
    units: str,
    validity: str,
    assumptions: Iterable[str],
    source: str,
    citation_keys: Iterable[str],
    *,
    implemented: bool = True,
) -> ConstantEntry:
    return ConstantEntry(
        name=name,
        value=value,
        units=units,
        validity=validity,
        assumptions=tuple(assumptions),
        source=source,
        citation_keys=tuple(citation_keys),
        implemented=implemented,
    )


def _model(
    name: str,
    title: str,
    equation: str,
    units: dict[str, str],
    validity: str,
    assumptions: Iterable[str],
    source: str,
    citation_keys: Iterable[str],
    constants: Iterable[str],
    *,
    implemented: bool = True,
) -> ModelEntry:
    return ModelEntry(
        name=name,
        title=title,
        equation=equation,
        units=units,
        validity=validity,
        assumptions=tuple(assumptions),
        source=source,
        citation_keys=tuple(citation_keys),
        constants=tuple(constants),
        implemented=implemented,
    )


def _builtin_constants() -> list[ConstantEntry]:
    entries: list[ConstantEntry] = []

    # Universal constants: constants.md section 1.1.
    entries.extend(
        [
            _constant(
                "boltzmann_ev_per_k",
                K_B_EV_PER_K,
                "eV/K",
                "all temperatures",
                ("Course eV form used by every Arrhenius evaluation.",),
                "D05 s20 table; ICW4 header; constants.md section 1.1",
                ("DECK05", "ICW4"),
            ),
            _constant(
                "kelvin_offset",
                KELVIN_OFFSET,
                "K",
                "T[K] = T[C] + 273.15",
                ("Add to a Celsius temperature to obtain kelvin.",),
                "ICW4 header; constants.md section 1.1",
                ("ICW4",),
            ),
            _constant(
                "boltzmann_si",
                1.380649e-23,
                "J/K",
                "all temperatures",
                ("Exact SI defining value; not used directly by the kernel.",),
                "SI definition; constants.md section 1.1",
                ("SI_DEF",),
                implemented=False,
            ),
        ]
    )

    # Deal-Grove Arrhenius rows: D04 s16 Table 6.2 via constants.md 1.2.
    for ambient, row in sorted(ARRHENIUS_TABLE.items()):
        ambient_label = "dry O2" if ambient == "dry" else "wet H2O"
        validity = (
            f"{row.t_min_c:g}-{row.t_max_c:g} C, 1 atm, (111) silicon; "
            f"{ambient_label} row"
        )
        assumptions = [
            "D04 s16 Table 6.2 fit is for (111) silicon at 1 atm.",
            "For (100): C2 is divided by 1.68 with B and tau unchanged.",
            "Arrhenius model has no tabulated tau; default tau is 0 h.",
        ]
        if ambient == "dry":
            assumptions.append(
                "D04 s15 plot label E1 = 1.24 eV; table value 1.23 eV used."
            )
        else:
            assumptions.append(
                "D04 s15 plot label E2 = 1.96 eV; table value 2.05 eV used."
            )
        entries.extend(
            [
                _constant(
                    f"oxidation_arrhenius_{ambient}_C1",
                    row.C1_um2_per_h,
                    "um^2/h",
                    validity,
                    assumptions,
                    row.source,
                    ("DECK04", "PLUMMER"),
                ),
                _constant(
                    f"oxidation_arrhenius_{ambient}_E1",
                    row.E1_ev,
                    "eV",
                    validity,
                    assumptions,
                    row.source,
                    ("DECK04", "PLUMMER"),
                ),
                _constant(
                    f"oxidation_arrhenius_{ambient}_C2",
                    row.C2_um_per_h,
                    "um/h",
                    validity,
                    assumptions,
                    row.source,
                    ("DECK04", "PLUMMER"),
                ),
                _constant(
                    f"oxidation_arrhenius_{ambient}_E2",
                    row.E2_ev,
                    "eV",
                    validity,
                    assumptions,
                    row.source,
                    ("DECK04", "PLUMMER"),
                ),
            ]
        )

    # Wet O2 (95 C bubbler) alternative ambient: constants.md section 1.2.
    wet_o2_validity = "1 atm, (111) silicon; wet O2 95 C bubbler alternative"
    wet_o2_assumptions = (
        "D04 s16 Table 6.2 Wet O2 row; not the default wet ambient.",
        "Not implemented by lookup_constants; ambient 'wet' uses the wet H2O row.",
        "D04 s15 plot label E2 = 1.96 eV; table value 2.05 eV used.",
    )
    for suffix, value, units in (
        ("C1", 2.14e2, "um^2/h"),
        ("E1", 0.71, "eV"),
        ("C2", 8.95e7, "um/h"),
        ("E2", 2.05, "eV"),
    ):
        entries.append(
            _constant(
                f"oxidation_arrhenius_wet_o2_{suffix}",
                value,
                units,
                wet_o2_validity,
                wet_o2_assumptions,
                "D04 s16 Table 6.2 (Wet O2 row)",
                ("DECK04",),
                implemented=False,
            )
        )

    # Tabulated Deal-Grove rows: D04 s13 Tables 1-2 via constants.md 3.2.
    for (ambient, temperature_c), row in sorted(RATE_TABLE.items()):
        temperature = f"{temperature_c:g}"
        prefix = f"oxidation_table_{ambient}_{temperature}C"
        validity = f"{temperature} C, 1 atm, (111) silicon"
        base_assumptions = [
            "D04 s13 table row is for (111) silicon at 1 atm.",
            "For (100): A_100 = 1.68 * A_111 with B and tau unchanged.",
            "Tabulated row used by rate_model='table'.",
        ]
        if row.A111_um is not None:
            name = f"{prefix}_A111"
            entries.append(
                _constant(
                    name,
                    row.A111_um,
                    "um",
                    validity,
                    base_assumptions,
                    row.source,
                    ("DECK04",),
                )
            )
        if row.B_um2_per_h is not None:
            name = f"{prefix}_B"
            entries.append(
                _constant(
                    name,
                    row.B_um2_per_h,
                    "um^2/h",
                    validity,
                    base_assumptions,
                    row.source,
                    ("DECK04",),
                )
            )
        name = f"{prefix}_tau"
        entries.append(
            _constant(
                name,
                row.tau_h,
                "h",
                validity,
                base_assumptions
                + [
                    "tau is the empirical initial-oxide time shift; orientation "
                    "independent."
                ],
                row.source,
                ("DECK04",),
            )
        )

    # Orientation factors: D04 s16-s17 via constants.md section 1.2.
    entries.extend(
        [
            _constant(
                "orientation_factor_111_100",
                ORIENTATION_FACTOR_100,
                "dimensionless",
                "(111) vs (100), 1 atm",
                (
                    "(B/A)_111 / (B/A)_100 = A_100 / A_111 with B and tau unchanged.",
                    "Implemented by lookup_constants for orientation '100'.",
                ),
                "D04 s16 note to Table 6.2; D04 s17",
                ("DECK04", "PLUMMER"),
            ),
            _constant(
                "orientation_factor_110_100",
                1.45,
                "dimensionless",
                "(110) vs (100), 1 atm",
                (
                    "Tabulated background only; not implemented by lookup_constants, "
                    "which accepts only orientations '100' and '111'.",
                ),
                "D04 s16 equation below Table 6.2",
                ("DECK04",),
                implemented=False,
            ),
            _constant(
                "orientation_ratio_A100_A111",
                ORIENTATION_FACTOR_100,
                "dimensionless",
                "(100) vs (111), 1 atm",
                (
                    "Follows from (B/A)_111 = 1.68 (B/A)_100 with B fixed.",
                    "Implemented as A_100 = 1.68 * A_111.",
                ),
                "D04 s16; D04 s19-s20 worked example",
                ("DECK04",),
            ),
            _constant(
                "silicon_consumed_fraction",
                0.44,
                "fraction of x_ox",
                "thermal SiO2, all temperatures",
                ("Fraction of oxide thickness consumed below the original interface.",),
                "D04 s6",
                ("DECK04",),
            ),
            _constant(
                "oxide_above_interface_fraction",
                0.56,
                "fraction of x_ox",
                "thermal SiO2, all temperatures",
                ("Fraction of oxide thickness above the original interface.",),
                "D04 s6",
                ("DECK04",),
            ),
        ]
    )

    # Intrinsic diffusivity rows: D05 s20 and Plummer Table 7.3.
    diffusivity_names: list[str] = []
    for species, row in sorted(DIFFUSIVITY_TABLE.items()):
        validity = (
            f"{VALID_TEMPERATURE_MIN_C:g}-{VALID_TEMPERATURE_MAX_C:g} C, "
            f"intrinsic silicon (C < n_i), species {species}"
        )
        assumptions = (
            "Intrinsic diffusivity fit; extrinsic, field-enhanced and "
            "polysilicon grain-boundary diffusion are outside the kernel.",
            "D(T) = D0 exp(-Ea/(k T)); k = 8.62e-5 eV/K; T[K] = T[C] + 273.15.",
        )
        for suffix, value, units in (
            ("D0", row.D0_cm2_per_s, "cm^2/s"),
            ("Ea", row.Ea_eV, "eV"),
        ):
            name = f"diffusion_{species}_{suffix}"
            diffusivity_names.append(name)
            entries.append(
                _constant(
                    name,
                    value,
                    units,
                    validity,
                    assumptions,
                    row.source,
                    ("DECK05", "PLUMMER"),
                )
            )

    entries.append(
        _constant(
            "diffusion_intrinsic_carrier_reference",
            None,
            "cm^-3",
            "C < n_i for the intrinsic diffusivity fit",
            (
                "Reference only; no numeric n_i value is sourced in constants.md "
                "or references.md.",
                "Extrinsic diffusion at C >= n_i is outside the kernel.",
            ),
            "D05 s20; Plummer Ch. 7 section 7.2.8; constants.md section 1.3",
            ("DECK05", "PLUMMER"),
            implemented=False,
        )
    )

    # Solid solubility C_s table: Plummer Fig. 7.4 via constants.md 1.3.
    cs_rows = {
        "B": {
            800: 7.00e19,
            900: 1.20e20,
            1000: 2.00e20,
            1100: 2.70e20,
            1200: 2.70e20,
        },
        "P": {
            900: 7.00e20,
            1000: 1.20e21,
            1100: 1.30e21,
            1200: 1.50e21,
        },
        "As": {
            1100: 2.00e21,
            1200: 2.00e21,
        },
    }
    for species, points in cs_rows.items():
        for temperature_c, value in points.items():
            entries.append(
                _constant(
                    f"diffusion_Cs_{species}_{temperature_c}C",
                    value,
                    "atoms/cm^3",
                    f"{temperature_c} C, 1 atm, silicon; equilibrium chemical "
                    "solubility",
                    (
                        "Maximum equilibrium chemical solubility; electrically "
                        "active concentration can be lower.",
                        "Plummer Fig. 7.4 curve tabulated on Tuttle EE 432/532 "
                        "slide 14; blank curve points are unavailable, not "
                        "extrapolated.",
                    ),
                    "Plummer Fig. 7.4 p. 340 (D05 s6; Tuttle handout slide 14); "
                    "constants.md section 1.3",
                    ("PLUMMER", "DECK05"),
                )
            )

    # Oxide properties for report prose only: constants.md section 1.4.
    prose_assumption = ("Report prose only; not used by the thermal-budget kernel.",)
    entries.extend(
        [
            _constant(
                "oxide_relative_permittivity",
                3.9,
                "dimensionless",
                "SiO2, all temperatures",
                prose_assumption,
                "D04 s9",
                ("DECK04",),
                implemented=False,
            ),
            _constant(
                "oxide_breakdown_field",
                "1-1.5e7",
                "V/cm",
                "SiO2, typical range",
                prose_assumption,
                "D04 s9",
                ("DECK04",),
                implemented=False,
            ),
            _constant(
                "oxide_refractive_index",
                1.46,
                "dimensionless",
                "SiO2 at 633 nm",
                prose_assumption,
                "D04 s9",
                ("DECK04",),
                implemented=False,
            ),
            _constant(
                "oxide_density_dry",
                2.25,
                "g/cm^3",
                "dry thermal SiO2",
                prose_assumption,
                "D04 s18",
                ("DECK04",),
                implemented=False,
            ),
            _constant(
                "oxide_density_wet",
                2.15,
                "g/cm^3",
                "wet thermal SiO2",
                prose_assumption,
                "D04 s18",
                ("DECK04",),
                implemented=False,
            ),
        ]
    )

    return entries


def _builtin_models() -> list[ModelEntry]:
    table_names = tuple(
        name
        for name in (
            *(f"oxidation_table_{ambient}_{temperature:g}C_{part}"
              for (ambient, temperature), row in sorted(RATE_TABLE.items())
              for part in ("A111", "B", "tau")
              if not (part == "A111" and row.A111_um is None)
              and not (part == "B" and row.B_um2_per_h is None)),
        )
    )
    arrhenius_names = tuple(
        f"oxidation_arrhenius_{ambient}_{part}"
        for ambient in ("dry", "wet")
        for part in ("C1", "E1", "C2", "E2")
    )
    diffusivity_names = tuple(
        f"diffusion_{species}_{part}"
        for species in ("As", "B", "P")
        for part in ("D0", "Ea")
    )
    cs_names = tuple(
        f"diffusion_Cs_{species}_{temperature}C"
        for species, temperatures in (
            ("B", (800, 900, 1000, 1100, 1200)),
            ("P", (900, 1000, 1100, 1200)),
            ("As", (1100, 1200)),
        )
        for temperature in temperatures
    )

    return [
        _model(
            "deal_grove_table",
            "Deal-Grove thermal oxidation with tabulated D04 s13 rate constants",
            "x0**2 / B + x0 / (B/A) = t + tau; "
            "x0 = (A/2) * (sqrt(1 + 4 B (t + tau) / A**2) - 1)",
            {
                "x0": "um",
                "t": "h",
                "B": "um^2/h",
                "B/A": "um/h",
                "A": "um",
                "tau": "h",
                "temperature": "degC",
            },
            "Tabulated temperatures: dry 800-1200 C (700 C dry has no A or B); "
            "wet 920-1200 C; 1 atm; (100) and (111) silicon",
            (
                "Deal-Grove linear-parabolic model; D04 s13 Table 1 (wet H2O) "
                "and Table 2 (dry O2) rows are for (111) silicon at 1 atm.",
                "For (100): A_100 = 1.68 * A_111 and (B/A)_100 = (B/A)_111 / "
                "1.68 with B and tau unchanged.",
                "(110) orientation is tabulated as (B/A)_110 = 1.45 "
                "(B/A)_100 but is not implemented; lookup accepts only 100 and 111.",
                "Tabulated tau is the (111) time shift and is orientation "
                "independent; an explicit initial oxide uses "
                "tau = (x_i**2 + A x_i)/B.",
                "Multi-step recipes chain the previous thickness as the next "
                "leg's initial oxide; no pressure dependence is modelled.",
            ),
            "D04 s11-s13, s16-s17, s19-s20; Deal & Grove (1965) Eq. 12; "
            "constants.md sections 1.2, 2.1, 3.2",
            ("DECK04", "DG65", "PLUMMER"),
            table_names
            + (
                "orientation_factor_111_100",
                "orientation_factor_110_100",
                "orientation_ratio_A100_A111",
                "silicon_consumed_fraction",
                "oxide_above_interface_fraction",
            ),
        ),
        _model(
            "deal_grove_arrhenius",
            "Deal-Grove thermal oxidation with D04 s16 Arrhenius rate fits",
            "B = C1 exp(-E1/kT); B/A = C2 exp(-E2/kT); "
            "k = 8.62e-5 eV/K; T[K] = T[C] + 273.15",
            {
                "B": "um^2/h",
                "B/A": "um/h",
                "C1": "um^2/h",
                "E1": "eV",
                "C2": "um/h",
                "E2": "eV",
                "temperature": "degC",
            },
            "700-1200 C, 1 atm, (100) and (111) silicon; dry O2 and wet H2O rows",
            (
                "D04 s16 Table 6.2 fits are for (111) silicon at 1 atm.",
                "For (100): C2_100 = C2_111 / 1.68 with B unchanged; C2_111 = "
                "6.23e6 (dry) and 1.63e8 (wet) um/h.",
                "Arrhenius model has no tabulated tau; lookup returns tau = 0 "
                "unless an initial oxide or tau override is supplied.",
                "Wet O2 (95 C bubbler) constants are tabulated but not "
                "implemented; ambient 'wet' uses the wet H2O row.",
                "(110) orientation is tabulated as (B/A)_110 = 1.45 "
                "(B/A)_100 but is not implemented.",
                "D04 s15 plot labels (dry E1 1.24 eV, wet E2 1.96 eV) differ "
                "from the s16 table values used here (1.23 and 2.05 eV).",
            ),
            "D04 s14-s16 Table 6.2; D05 s20 for k; Plummer Table 6.2; "
            "constants.md sections 1.1, 1.2, 2.1, 5",
            ("DECK04", "PLUMMER", "DECK05"),
            arrhenius_names
            + (
                "oxidation_arrhenius_wet_o2_C1",
                "oxidation_arrhenius_wet_o2_E1",
                "oxidation_arrhenius_wet_o2_C2",
                "oxidation_arrhenius_wet_o2_E2",
                "orientation_factor_111_100",
                "orientation_factor_110_100",
                "boltzmann_ev_per_k",
                "kelvin_offset",
            ),
        ),
        _model(
            "diffusivity_arrhenius",
            "Intrinsic dopant diffusivity Arrhenius fit (B, P, As)",
            "D(T) = D0 exp(-Ea / (k T))",
            {
                "D": "cm^2/s",
                "D0": "cm^2/s",
                "Ea": "eV",
                "temperature": "degC",
            },
            "600-1200 C, intrinsic silicon (C < n_i), species B, P, As",
            (
                "Intrinsic diffusivity fit; high-concentration extrinsic "
                "diffusion, field-enhanced diffusion and polysilicon "
                "grain-boundary diffusion are outside this kernel.",
                "k = 8.62e-5 eV/K; T[K] = T[C] + 273.15.",
                "n_i is referenced as the intrinsic carrier concentration bound "
                "but no numeric n_i value is sourced in constants.md.",
                "Species Si, In and Sb rows on D05 s20 are not implemented.",
            ),
            "D05 s20 table; Plummer Table 7.3 p. 349; constants.md sections "
            "1.1, 1.3, 2.2",
            ("DECK05", "PLUMMER", "FAIR81"),
            diffusivity_names
            + (
                "boltzmann_ev_per_k",
                "kelvin_offset",
                "diffusion_intrinsic_carrier_reference",
            ),
        ),
        _model(
            "predeposition_erfc",
            "Constant-source erfc predeposition",
            "C(x,t) = C_s erfc(x / (2 sqrt(D t))); "
            "Q = 2 C_s sqrt(D t / pi); "
            "x_j = 2 sqrt(D t) erfc_inverse(C_B / C_s)",
            {
                "C": "cm^-3",
                "C_s": "cm^-3",
                "C_B": "cm^-3",
                "D": "cm^2/s",
                "t": "s",
                "x": "cm",
                "Q": "cm^-2",
            },
            "Constant-source predeposition; semi-infinite wafer; sqrt(D t) much "
            "smaller than wafer thickness; 600-1200 C intrinsic D",
            (
                "Surface held at C_s (unlimited source).",
                "D constant and intrinsic.",
                "No dopant lost through the surface.",
                "Junction exists only for 0 < C_B < C_s.",
                "Limited-source Gaussian drive-in is a separate model.",
            ),
            "D05 s11-s12, s23-s24; Plummer Ch. 7 sections 7.2.5-7.2.9; "
            "constants.md sections 2.2 Case I, 4.7",
            ("DECK05", "PLUMMER"),
            diffusivity_names
            + (
                "boltzmann_ev_per_k",
                "kelvin_offset",
                "diffusion_intrinsic_carrier_reference",
            ),
        ),
        _model(
            "drivein_gaussian",
            "Limited-source Gaussian drive-in",
            "C(x,t) = Q / sqrt(pi D t) exp(-x**2 / (4 D t)); "
            "C(0,t) = Q / sqrt(pi D t); "
            "x_j = 2 sqrt(D t) sqrt(ln(C(0,t) / C_B))",
            {
                "C": "cm^-3",
                "C(0,t)": "cm^-3",
                "C_B": "cm^-3",
                "D": "cm^2/s",
                "t": "s",
                "x": "cm",
                "Q": "cm^-2",
            },
            "Limited-source drive-in; fixed dose Q; semi-infinite wafer; "
            "intrinsic constant D; 600-1200 C",
            (
                "Total dose Q fixed; no dopant leaves through the surface.",
                "Initial profile shallow enough to treat as a surface delta "
                "function; for a two-step process sqrt(D1 t1) much smaller than "
                "sqrt(D2 t2).",
                "D constant and intrinsic.",
                "Junction exists only for 0 < C_B < C(0,t).",
            ),
            "D05 s15, s19-s20, s23-s24; Plummer Ch. 7 sections 7.2.5-7.2.9; "
            "constants.md sections 2.2 Case II, 4.8",
            ("DECK05", "PLUMMER"),
            diffusivity_names
            + (
                "boltzmann_ev_per_k",
                "kelvin_offset",
                "diffusion_intrinsic_carrier_reference",
            ),
        ),
        _model(
            "thermal_budget",
            "Multi-step thermal budget (Dt)_eff",
            "(Dt)_eff = sum_i D_i t_i; sqrt((Dt)_eff) = sqrt(sum_i D_i t_i)",
            {
                "Dt": "cm^2",
                "sqrt_Dt": "cm",
                "D": "cm^2/s",
                "t": "s",
            },
            "Series of isothermal steps in the 600-1200 C intrinsic range for "
            "one species at a time",
            (
                "D(T) comes from diffusivity_arrhenius.",
                "At constant T, (Dt)_eff = D(T) * sum_i t_i.",
                "The highest-temperature step dominates because D(T) is "
                "exponential in 1/T.",
                "Mixed-species sequences are not summed.",
            ),
            "D05 s22; constants.md sections 2.2 and 4.9",
            ("DECK05", "PLUMMER"),
            diffusivity_names
            + (
                "boltzmann_ev_per_k",
                "kelvin_offset",
                "diffusion_intrinsic_carrier_reference",
            ),
        ),
        _model(
            "solid_solubility_reference",
            "Solid solubility C_s table reference",
            "C_s(T) tabulated from Plummer Fig. 7.4",
            {"C_s": "atoms/cm^3", "temperature": "degC"},
            "Tabulated points only: B 800-1200 C, P 900-1200 C, As 1100-1200 C",
            (
                "Maximum equilibrium chemical solubility; electrically active "
                "concentration can be lower.",
                "Blank curve points are unavailable and are not extrapolated; "
                "As below 1100 C has no sourced C_s.",
                "No solid-solubility lookup function exists in fabsim; the "
                "registry exposes the table values as constants.",
            ),
            "Plummer Fig. 7.4 p. 340 (D05 s6; Tuttle handout slide 14); "
            "constants.md section 1.3",
            ("PLUMMER", "DECK05"),
            cs_names,
            implemented=False,
        ),
    ]


class Registry:
    """Mutable collection of model and constant entries plus citations."""

    def __init__(self, *, load_entry_points: bool = False) -> None:
        self.citations: dict[str, Citation] = dict(CITATIONS)
        self.models: dict[str, ModelEntry] = {}
        self.constants: dict[str, ConstantEntry] = {}
        self.plugins: list[str] = []
        for entry in _builtin_constants():
            self.register_constant(entry)
        for entry in _builtin_models():
            self.register_model(entry)
        if load_entry_points:
            self.plugins = list(load_plugins(self))

    def register_citation(self, citation: Citation) -> None:
        """Add a citation key for a plugin entry, rejecting duplicates."""
        if not citation.key or not citation.citation or not citation.doi_or_url:
            raise ValueError("citation needs key, citation and doi_or_url")
        if citation.key in self.citations:
            existing = self.citations[citation.key]
            if existing == citation:
                return
            raise ValueError(f"citation {citation.key!r} is already registered")
        self.citations[citation.key] = citation

    def _check_citations(self, keys: tuple[str, ...], kind: str, name: str) -> None:
        if not keys:
            raise ValueError(f"{kind} {name!r} needs at least one citation key")
        unknown = [key for key in keys if key not in self.citations]
        if unknown:
            raise ValueError(
                f"{kind} {name!r} cites unknown citation key(s) {unknown}"
            )

    def register_constant(self, entry: ConstantEntry) -> None:
        """Add one constant entry, rejecting duplicate names and missing fields."""
        if not entry.name:
            raise ValueError("constant name must be non-empty")
        if not entry.units or not entry.validity or not entry.source:
            raise ValueError(
                f"constant {entry.name!r} needs units, validity and source"
            )
        if not entry.assumptions:
            raise ValueError(f"constant {entry.name!r} needs at least one assumption")
        self._check_citations(entry.citation_keys, "constant", entry.name)
        if entry.name in self.constants:
            raise ValueError(f"constant {entry.name!r} is already registered")
        self.constants[entry.name] = entry

    def register_model(self, entry: ModelEntry) -> None:
        """Add one model entry, rejecting duplicate names and missing fields."""
        if not entry.name:
            raise ValueError("model name must be non-empty")
        if not entry.title or not entry.equation or not entry.units:
            raise ValueError(f"model {entry.name!r} needs title, equation and units")
        if not entry.validity or not entry.source:
            raise ValueError(f"model {entry.name!r} needs validity and source")
        if not entry.assumptions:
            raise ValueError(f"model {entry.name!r} needs at least one assumption")
        self._check_citations(entry.citation_keys, "model", entry.name)
        unknown_constants = [
            name for name in entry.constants if name not in self.constants
        ]
        if unknown_constants:
            raise ValueError(
                f"model {entry.name!r} references unknown constant(s) "
                f"{unknown_constants}"
            )
        if entry.name in self.models:
            raise ValueError(f"model {entry.name!r} is already registered")
        self.models[entry.name] = entry

    def get_model(self, name: str) -> ModelEntry:
        """Return one model entry by name or raise ValueError."""
        try:
            return self.models[name]
        except KeyError:
            available = ", ".join(sorted(self.models))
            raise ValueError(
                f"unknown model {name!r}; available models: {available}"
            ) from None

    def get_constant(self, name: str) -> ConstantEntry:
        """Return one constant entry by name or raise ValueError."""
        try:
            return self.constants[name]
        except KeyError:
            available = ", ".join(sorted(self.constants))
            raise ValueError(
                f"unknown constant {name!r}; available constants: {available}"
            ) from None

    def list_models(self) -> tuple[ModelEntry, ...]:
        """Return all model entries sorted by name."""
        return tuple(self.models[name] for name in sorted(self.models))

    def list_constants(self) -> tuple[ConstantEntry, ...]:
        """Return all constant entries sorted by name."""
        return tuple(self.constants[name] for name in sorted(self.constants))

    def to_dict(self) -> dict:
        """Return a JSON-ready dictionary view of the registry."""
        return {
            "schema_version": SCHEMA_VERSION,
            "entry_point_group": ENTRY_POINT_GROUP,
            "plugins": list(self.plugins),
            "models": [asdict(entry) for entry in self.list_models()],
            "constants": [asdict(entry) for entry in self.list_constants()],
            "citations": {
                key: asdict(citation)
                for key, citation in sorted(self.citations.items())
            },
        }


def load_plugins(
    registry: Registry,
    *,
    group: str = ENTRY_POINT_GROUP,
) -> tuple[str, ...]:
    """Load entry points in `group` and call each plugin's register function.

    Each entry point target may be a callable `register(registry)` or an object
    or module with a callable `register` attribute. Returns the loaded entry
    point names in sorted order.
    """
    loaded: list[str] = []
    entry_points = importlib.metadata.entry_points(group=group)
    for entry_point in sorted(entry_points, key=lambda item: item.name):
        target = entry_point.load()
        register = getattr(target, "register", None)
        if not callable(register):
            if callable(target):
                register = target
            else:
                raise TypeError(
                    f"plugin entry point {entry_point.name!r} in group {group!r} "
                    "must resolve to a callable register(registry) or an object "
                    "with a register method"
                )
        register(registry)
        loaded.append(entry_point.name)
    return tuple(loaded)


def build_registry(*, load_entry_points: bool = True) -> Registry:
    """Build a registry with the built-in entries and optional plugins."""
    return Registry(load_entry_points=load_entry_points)


def list_models(*, include_plugins: bool = True) -> tuple[ModelEntry, ...]:
    """Return model entries, including installed `fabsim.models` plugins."""
    return build_registry(load_entry_points=include_plugins).list_models()


def get_model(name: str, *, include_plugins: bool = True) -> ModelEntry:
    """Return one model entry by name, including installed plugins."""
    return build_registry(load_entry_points=include_plugins).get_model(name)


def list_constants(*, include_plugins: bool = True) -> tuple[ConstantEntry, ...]:
    """Return constant entries, including installed `fabsim.models` plugins."""
    return build_registry(load_entry_points=include_plugins).list_constants()


def get_constant(name: str, *, include_plugins: bool = True) -> ConstantEntry:
    """Return one constant entry by name, including installed plugins."""
    return build_registry(load_entry_points=include_plugins).get_constant(name)


def registry_to_dict(*, include_plugins: bool = True) -> dict:
    """Return the JSON-ready registry view, including installed plugins."""
    return build_registry(load_entry_points=include_plugins).to_dict()


__all__ = [
    "CITATIONS",
    "ConstantEntry",
    "Citation",
    "ENTRY_POINT_GROUP",
    "ModelEntry",
    "Registry",
    "SCHEMA_VERSION",
    "build_registry",
    "get_constant",
    "get_model",
    "list_constants",
    "list_models",
    "load_plugins",
    "registry_to_dict",
]
