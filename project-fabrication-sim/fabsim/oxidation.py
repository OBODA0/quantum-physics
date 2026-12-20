"""Deal-Grove single-step thermal oxidation closed form.

Expression (constants.md section 2.1; D04 s11):

    x0**2 / B + x0 / (B/A) = t + tau

The tabulated rate constants below are the (111) values from D04 s13. The
orientation correction for (100) is A_100 = 1.68 * A_111 with B and tau
unchanged (D04 s16 note to Table 6.2; D04 s17). This module is the minimal
oxidation kernel required by ticket #70; the rest of the kernel follows in
ticket #93.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# D04 s16 note to Table 6.2; D04 s17: (B/A)_111 / (B/A)_100 = 1.68.
# With B unchanged, A_100 = 1.68 * A_111.
ORIENTATION_FACTOR_100 = 1.68

# Tabulated Deal-Grove constants, D04 s13 Table 1 (wet H2O) and Table 2
# (dry O2), both for (111) silicon at 1 atm. D04 is
# "2026 EE4005 04 Oxidation.pdf"; slide numbers are the printed deck numbers
# (constants.md section 0 and section 3.2).
#
# A row with A111_um or B_um2_per_h set to None is a documented gap in the
# deck table; the lookup refuses it rather than extrapolating.


@dataclass(frozen=True)
class RateRow:
    """One tabulated Deal-Grove row for (111) silicon at 1 atm."""

    A111_um: float | None
    B_um2_per_h: float | None
    tau_h: float
    source: str


RATE_TABLE: dict[tuple[str, float], RateRow] = {
    # D04 s13 Table 2 ((111), dry O2): A111, B, tau.
    ("dry", 1200.0): RateRow(0.040, 0.045, 0.027, "D04 s13 Table 2"),
    ("dry", 1100.0): RateRow(0.090, 0.027, 0.067, "D04 s13 Table 2"),
    ("dry", 1000.0): RateRow(0.165, 0.0117, 0.37, "D04 s13 Table 2"),
    ("dry", 920.0): RateRow(0.235, 0.0049, 1.40, "D04 s13 Table 2"),
    ("dry", 800.0): RateRow(0.370, 0.0011, 9.0, "D04 s13 Table 2"),
    # D04 s13 Table 2 prints only B/A = 0.00026 um/h and tau = 81.0 h at 700 C.
    ("dry", 700.0): RateRow(
        None,
        None,
        81.0,
        "D04 s13 Table 2 ((111); A and B not printed at 700 C)",
    ),
    # D04 s13 Table 1 ((111), wet H2O): A111, B, tau.
    ("wet", 1200.0): RateRow(0.05, 0.720, 0.0, "D04 s13 Table 1"),
    ("wet", 1100.0): RateRow(0.11, 0.510, 0.0, "D04 s13 Table 1"),
    ("wet", 1000.0): RateRow(0.226, 0.287, 0.0, "D04 s13 Table 1"),
    ("wet", 920.0): RateRow(0.50, 0.203, 0.0, "D04 s13 Table 1"),
}


@dataclass(frozen=True)
class OxidationConstants:
    """Deal-Grove constants for one ambient, temperature and orientation."""

    ambient: str
    temperature_c: float
    orientation: str
    A_um: float
    B_um2_per_h: float
    tau_h: float
    source: str


def lookup_constants(
    ambient: str,
    temperature_c: float,
    orientation: str = "100",
) -> OxidationConstants:
    """Return the tabulated constants for one oxidation condition.

    Only temperatures printed in D04 s13 Table 1 or Table 2 are available.
    Unknown rows, incomplete rows and unknown orientations raise ValueError.
    """
    if ambient not in {"dry", "wet"}:
        raise ValueError(f"ambient must be 'dry' or 'wet'; got {ambient!r}")
    if orientation not in {"100", "111"}:
        raise ValueError(f"orientation must be '100' or '111'; got {orientation!r}")
    if not math.isfinite(temperature_c):
        raise ValueError(f"temperature_c must be finite; got {temperature_c!r}")

    key = (ambient, float(temperature_c))
    row = RATE_TABLE.get(key)
    if row is None:
        complete = sorted(
            temp
            for (table_ambient, temp), candidate in RATE_TABLE.items()
            if table_ambient == ambient
            and candidate.A111_um is not None
            and candidate.B_um2_per_h is not None
        )
        available = ", ".join(f"{temp:g}" for temp in complete)
        table = "Table 1" if ambient == "wet" else "Table 2"
        raise ValueError(
            f"{ambient} at {temperature_c:g} C is not tabulated in D04 s13 "
            f"{table} ((111)); available temperatures: {available} C"
        )
    if row.A111_um is None or row.B_um2_per_h is None:
        raise ValueError(
            f"{ambient} at {temperature_c:g} C: D04 s13 does not print A and B "
            f"for this row ({row.source}); the row is unavailable"
        )

    if orientation == "100":
        # D04 s16 note to Table 6.2; D04 s17: (B/A)_100 = (B/A)_111 / 1.68.
        # With B unchanged, A_100 = 1.68 * A_111.
        A_um = ORIENTATION_FACTOR_100 * row.A111_um
        source = (
            f"{row.source} ((111) row; "
            f"A_100 = {ORIENTATION_FACTOR_100:g} * A_111, D04 s16/s17)"
        )
    else:
        A_um = row.A111_um
        source = f"{row.source} ((111) row; orientation unchanged)"

    return OxidationConstants(
        ambient=ambient,
        temperature_c=float(temperature_c),
        orientation=orientation,
        A_um=A_um,
        B_um2_per_h=row.B_um2_per_h,
        tau_h=row.tau_h,
        source=source,
    )


def _require_positive(name: str, value: float) -> None:
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")


def _require_nonnegative(name: str, value: float) -> None:
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")


def thickness_after_time_h(
    t_h: float,
    *,
    A_um: float,
    B_um2_per_h: float,
    tau_h: float,
) -> float:
    """Return oxide thickness x0 in um after time t_h.

    Solves x0**2/B + x0/(B/A) = t + tau for x0 (constants.md section 2.1;
    D04 s11). Algebraically this is the standard
    (A/2) * (sqrt(1 + 4B(t+tau)/A**2) - 1). The stabilised form below avoids
    cancellation when t + tau is small.
    """
    _require_nonnegative("t_h", t_h)
    _require_positive("A_um", A_um)
    _require_positive("B_um2_per_h", B_um2_per_h)
    _require_nonnegative("tau_h", tau_h)

    effective_t = t_h + tau_h
    radicand = 1.0 + 4.0 * B_um2_per_h * effective_t / (A_um * A_um)
    return 2.0 * B_um2_per_h * effective_t / (A_um * (1.0 + math.sqrt(radicand)))


def time_to_thickness_h(
    x_um: float,
    *,
    A_um: float,
    B_um2_per_h: float,
    tau_h: float,
) -> float:
    """Return time in hours to grow oxide thickness x_um.

    Inverts the Deal-Grove relation: t = x0**2/B + A x0/B - tau
    (constants.md section 2.1; D04 s11). A target below the initial oxide
    implied by tau has no nonnegative solution and raises ValueError.
    """
    _require_positive("x_um", x_um)
    _require_positive("A_um", A_um)
    _require_positive("B_um2_per_h", B_um2_per_h)
    _require_nonnegative("tau_h", tau_h)

    t_h = x_um * x_um / B_um2_per_h + A_um * x_um / B_um2_per_h - tau_h
    if t_h < 0.0:
        x_initial = thickness_after_time_h(
            0.0,
            A_um=A_um,
            B_um2_per_h=B_um2_per_h,
            tau_h=tau_h,
        )
        raise ValueError(
            f"target thickness {x_um:g} um is below the initial oxide "
            f"{x_initial:g} um implied by tau; no nonnegative time reaches it"
        )
    return t_h
