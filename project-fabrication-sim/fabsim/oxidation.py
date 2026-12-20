"""Deal-Grove thermal oxidation kernel.

Closed form (Deal & Grove 1965, Eq. 12; constants.md section 2.1; D04 s11):

    x0**2 / B + x0 / (B/A) = t + tau

with solution for the thickness after time t (D04 s12):

    x0 = (A/2) * (sqrt(1 + 4 B (t + tau) / A**2) - 1)

and for the time to reach a target thickness x0:

    t = x0**2 / B + x0 / (B/A) - tau = (x0**2 + A x0) / B - tau

The time shift tau encodes a pre-existing oxide x_i (constants.md section 2.1
and section 4.4; D04 s13):

    tau = (x_i**2 + A x_i) / B

Asymptotes named in this module (D04 s12; constants.md section 2.1):

    linear (thin, reaction-limited):      x0 << A,  x0 ~ (B/A) (t + tau)
    parabolic (thick, diffusion-limited): x0 >> A,  x0 ~ sqrt(B (t + tau))

The two terms of the Deal-Grove relation are equal at x0 = A, so the branch
criterion is the ratio x0/A: `regime_for_thickness` returns `linear` for
x0/A <= 1 and `parabolic` for x0/A > 1. In time form the same branch is
(t + tau) <= 2 A**2 / B (`regime_for_time`); both criteria are exported as
named constants below.

Rate constants come from two sources that the constants table keeps apart
(constants.md section 3 and section 5 item 3):

- `rate_model="table"`: the D04 s13 Table 1 (wet H2O) and Table 2 (dry O2)
  rows for (111) silicon at 1 atm, including their tabulated tau. This is the
  path the deck worked examples use, so 100 nm dry at 1000 C on (100) gives
  2.8539 h and 500 nm wet at 1100 C on (100) gives 0.6714 h.
- `rate_model="arrhenius"`: B = C1 exp(-E1/kT) and B/A = C2 exp(-E2/kT)
  with the (111) D04 s16 Table 6.2 fits and k = 8.62e-5 eV/K (D05 s20). The
  fits have no tabulated tau, so tau defaults to 0; the same two cases then
  give 3.17 h dry and 0.6426 h wet. Adding the s13 0.37 h dry tau to the fit
  gives the 2.80 h of constants.md section 4.1; section 4.2 records 0.6426 h
  for the wet fit.

Orientation correction (D04 s16 note to Table 6.2; D04 s17; constants.md
section 1.2): (B/A)_111/(B/A)_100 = 1.68 with B and tau unchanged, so
A_100 = 1.68 * A_111 and (B/A)_100 = (B/A)_111 / 1.68.

Multi-step recipes chain the previous thickness into the next leg as the
initial oxide of that leg (constants.md section 2.1; D04 s19-s20): each leg
uses tau_leg = (x_prev**2 + A_leg x_prev)/B_leg and then adds the leg time (or
solves for the leg time from a target thickness). The D04 s19-s20 wet-dry
cycle (wet 920 C for 1 h, then dry 1000 C for 1 h, bare (100) wafer) grows
196 nm and then 213 nm, 17 nm in the second leg.

Sources: Deal & Grove (1965), Eq. 12; D04 s11-s13 and s16 Table 1, Table 2
and Table 6.2; D05 s20 for k; constants.md sections 1.1, 1.2, 2.1, 3 and 4.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Sequence
from dataclasses import dataclass

# Boltzmann constant in eV/K: constants.md section 1.1; D05 s20 table.
K_B_EV_PER_K = 8.62e-5

# Celsius to kelvin offset: T[K] = T[C] + 273.15: constants.md section 1.1
# (ICW4 header).
KELVIN_OFFSET = 273.15

# (B/A)_111 / (B/A)_100 = A_100 / A_111: constants.md section 1.2; D04 s16
# note to Table 6.2; D04 s17. With B unchanged, A_100 = 1.68 * A_111.
ORIENTATION_FACTOR_100 = 1.68

# Unit identity: 1 um = 1000 nm (used only to convert CLI/report units).
NM_PER_UM = 1000.0

# Branch criterion and labels for the Deal-Grove regime (constants.md
# section 2.1; D04 s12). Linear and parabolic time terms are equal at x = A,
# where (t + tau) = 2 A**2 / B.
LINEAR_REGIME = "linear"
PARABOLIC_REGIME = "parabolic"
REGIME_TRANSITION_X_OVER_A = 1.0
REGIME_TRANSITION_DIMENSIONLESS_TIME = 2.0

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
class ArrheniusRow:
    """Arrhenius fit for (111) silicon at 1 atm from D04 s16 Table 6.2."""

    # B = C1 exp(-E1/kT) and B/A = C2 exp(-E2/kT), constants.md section 2.1
    # and section 1.2; C1, E1, C2, E2 are the D04 s16 Table 6.2 row values.
    C1_um2_per_h: float
    E1_ev: float
    C2_um_per_h: float
    E2_ev: float
    t_min_c: float
    t_max_c: float
    source: str


ARRHENIUS_TABLE: dict[str, ArrheniusRow] = {
    # D04 s16 Table 6.2, dry O2 row: C1, E1, C2, E2; validity 700-1200 C
    # (constants.md section 1.2). D04 s15 plot label E1 = 1.24 eV; the table
    # value 1.23 eV is used (constants.md section 5 item 4).
    "dry": ArrheniusRow(
        7.72e2,
        1.23,
        6.23e6,
        2.0,
        700.0,
        1200.0,
        "D04 s16 Table 6.2 (dry O2, (111), 1 atm)",
    ),
    # D04 s16 Table 6.2, H2O row: C1, E1, C2, E2; validity 700-1200 C
    # (constants.md section 1.2). The table value E2 = 2.05 eV is used; the
    # s15 plot label reads 1.96 eV (constants.md section 5 item 4).
    "wet": ArrheniusRow(
        3.86e2,
        0.78,
        1.63e8,
        2.05,
        700.0,
        1200.0,
        "D04 s16 Table 6.2 (wet H2O, (111), 1 atm)",
    ),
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
    rate_model: str = "table"


def lookup_constants(
    ambient: str,
    temperature_c: float,
    orientation: str = "100",
    *,
    rate_model: str = "table",
) -> OxidationConstants:
    """Return Deal-Grove constants for one oxidation condition.

    `rate_model="table"` reads the D04 s13 Table 1 (wet) or Table 2 (dry)
    rows for (111) silicon at 1 atm; only the printed temperatures are
    available and tau is the tabulated time shift. `rate_model="arrhenius"`
    evaluates B = C1 exp(-E1/kT) and B/A = C2 exp(-E2/kT) from D04 s16
    Table 6.2 over its 700-1200 C validity range, with k = 8.62e-5 eV/K
    (D05 s20) and tau = 0 because the fit has no tabulated tau.

    For orientation "100", A_100 = 1.68 * A_111 and B, tau are unchanged
    (D04 s16 note to Table 6.2; D04 s17). Unknown rows, incomplete rows,
    unknown orientations, unknown rate models and out-of-range temperatures
    raise ValueError.
    """
    if ambient not in {"dry", "wet"}:
        raise ValueError(f"ambient must be 'dry' or 'wet'; got {ambient!r}")
    if orientation not in {"100", "111"}:
        raise ValueError(f"orientation must be '100' or '111'; got {orientation!r}")
    if rate_model not in {"table", "arrhenius"}:
        raise ValueError(
            f"rate_model must be 'table' or 'arrhenius'; got {rate_model!r}"
        )
    if not math.isfinite(temperature_c):
        raise ValueError(f"temperature_c must be finite; got {temperature_c!r}")

    if rate_model == "arrhenius":
        row = ARRHENIUS_TABLE[ambient]
        if not row.t_min_c <= temperature_c <= row.t_max_c:
            raise ValueError(
                f"{ambient} Arrhenius fit is valid from {row.t_min_c:g} to "
                f"{row.t_max_c:g} C ({row.source}); got {temperature_c:g} C"
            )
        temperature_k = temperature_c + KELVIN_OFFSET
        kt_ev = K_B_EV_PER_K * temperature_k
        B_um2_per_h = row.C1_um2_per_h * math.exp(-row.E1_ev / kt_ev)
        BA111_um_per_h = row.C2_um_per_h * math.exp(-row.E2_ev / kt_ev)
        if orientation == "100":
            # D04 s16 note to Table 6.2; D04 s17: (B/A)_100 = (B/A)_111 / 1.68.
            A_um = ORIENTATION_FACTOR_100 * B_um2_per_h / BA111_um_per_h
            source = (
                f"{row.source}; k = {K_B_EV_PER_K:g} eV/K (D05 s20); "
                f"(100): A_100 = {ORIENTATION_FACTOR_100:g} * A_111, "
                "D04 s16/s17"
            )
        else:
            A_um = B_um2_per_h / BA111_um_per_h
            source = (
                f"{row.source}; k = {K_B_EV_PER_K:g} eV/K (D05 s20); "
                "orientation unchanged"
            )
        return OxidationConstants(
            ambient=ambient,
            temperature_c=float(temperature_c),
            orientation=orientation,
            A_um=A_um,
            B_um2_per_h=B_um2_per_h,
            tau_h=0.0,
            source=source,
            rate_model=rate_model,
        )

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
        rate_model=rate_model,
    )


def _require_positive(name: str, value: float) -> None:
    if not isinstance(value, numbers.Real) or not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")


def _require_nonnegative(name: str, value: float) -> None:
    if not isinstance(value, numbers.Real) or not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")


def tau_from_initial_oxide_h(
    x_i_um: float,
    *,
    A_um: float,
    B_um2_per_h: float,
) -> float:
    """Return the Deal-Grove time shift tau for an initial oxide x_i.

    Expression (constants.md section 2.1 and section 4.4; D04 s13):

        tau = (x_i**2 + A * x_i) / B

    The shift makes the master equation read
    x**2/B + x/(B/A) = t + tau, so at t = 0 the oxide is x_i. A nonnegative
    x_i, positive A and positive B are required (x_i = 0 gives tau = 0).
    """
    _require_nonnegative("x_i_um", x_i_um)
    _require_positive("A_um", A_um)
    _require_positive("B_um2_per_h", B_um2_per_h)
    return (x_i_um * x_i_um + A_um * x_i_um) / B_um2_per_h


def regime_for_thickness(x_um: float, *, A_um: float) -> str:
    """Return the Deal-Grove growth regime at oxide thickness x_um.

    Branch criterion (constants.md section 2.1; D04 s12): the parabolic term
    x**2/B and the linear term x/(B/A) have ratio x/A, so the transition is
    x/A = REGIME_TRANSITION_X_OVER_A (x = A).

    - x/A <= 1: LINEAR_REGIME, the thin reaction-limited linear asymptote
      x ~ (B/A)(t + tau).
    - x/A > 1: PARABOLIC_REGIME, the thick diffusion-limited parabolic
      asymptote x ~ sqrt(B(t + tau)).
    """
    _require_nonnegative("x_um", x_um)
    _require_positive("A_um", A_um)
    if x_um / A_um <= REGIME_TRANSITION_X_OVER_A:
        return LINEAR_REGIME
    return PARABOLIC_REGIME


def regime_for_time(
    t_h: float,
    *,
    A_um: float,
    B_um2_per_h: float,
    tau_h: float,
) -> str:
    """Return the Deal-Grove growth regime after oxidation time t_h.

    Branch criterion in time form (constants.md section 2.1; D04 s12): at
    x = A the closed form gives (t + tau) = 2 A**2 / B, so the transition is
    (t + tau) / (A**2 / B) = REGIME_TRANSITION_DIMENSIONLESS_TIME.

    - t + tau <= 2 A**2 / B: LINEAR_REGIME (thin, reaction-limited).
    - t + tau > 2 A**2 / B: PARABOLIC_REGIME (thick, diffusion-limited).
    """
    _require_nonnegative("t_h", t_h)
    _require_positive("A_um", A_um)
    _require_positive("B_um2_per_h", B_um2_per_h)
    _require_nonnegative("tau_h", tau_h)
    transition_time_h = (
        REGIME_TRANSITION_DIMENSIONLESS_TIME * A_um * A_um / B_um2_per_h
    )
    if t_h + tau_h <= transition_time_h:
        return LINEAR_REGIME
    return PARABOLIC_REGIME


def thickness_after_time_h(
    t_h: float,
    *,
    A_um: float,
    B_um2_per_h: float,
    tau_h: float,
) -> float:
    """Return oxide thickness x0 in um after time t_h.

    Solves the Deal-Grove relation (Deal & Grove 1965 Eq. 12; constants.md
    section 2.1; D04 s11-s12):

        x0**2/B + x0/(B/A) = t + tau

    Algebraically x0 = (A/2) * (sqrt(1 + 4B(t+tau)/A**2) - 1); the stabilised
    form below avoids cancellation when t + tau is small. The time shift tau
    from `tau_from_initial_oxide_h` gives the initial oxide at t = 0.

    Branch regimes (D04 s12; constants.md section 2.1): `regime_for_time`
    returns LINEAR_REGIME when t + tau <= 2A**2/B (x0 <= A, thin
    reaction-limited) and PARABOLIC_REGIME above it (x0 > A, thick
    diffusion-limited); both asymptotes meet at x0 = A.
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

    Inverts the Deal-Grove relation (Deal & Grove 1965 Eq. 12; constants.md
    section 2.1; D04 s11):

        t = x0**2/B + x0/(B/A) - tau = (x0**2 + A x0)/B - tau

    A target below the initial oxide implied by tau has no nonnegative
    solution and raises ValueError. Branch regimes (D04 s12): `regime_for_time`
    returns LINEAR_REGIME when t + tau <= 2A**2/B (x0 <= A, thin
    reaction-limited) and PARABOLIC_REGIME above it (x0 > A, thick
    diffusion-limited).
    """
    _require_positive("x_um", x_um)
    _require_positive("A_um", A_um)
    _require_positive("B_um2_per_h", B_um2_per_h)
    _require_nonnegative("tau_h", tau_h)

    t_h = tau_from_initial_oxide_h(x_um, A_um=A_um, B_um2_per_h=B_um2_per_h) - tau_h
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


@dataclass(frozen=True)
class OxidationStep:
    """One leg of an oxidation recipe.

    Exactly one of `duration_h` or `target_thickness_um` is set. The remaining
    fields select the ambient, temperature, orientation and rate-constant
    source for that leg.
    """

    ambient: str
    temperature_c: float
    duration_h: float | None = None
    target_thickness_um: float | None = None
    orientation: str = "100"
    rate_model: str = "table"


@dataclass(frozen=True)
class StepResult:
    """Result of one oxidation leg."""

    step: OxidationStep
    constants: OxidationConstants
    tau_h: float
    start_thickness_um: float
    end_thickness_um: float
    elapsed_h: float
    regime: str


@dataclass(frozen=True)
class SequenceResult:
    """Result of a multi-step oxidation recipe."""

    steps: tuple[StepResult, ...]
    final_thickness_um: float
    total_time_h: float
    regime: str


def oxidize_step(
    *,
    ambient: str,
    temperature_c: float,
    duration_h: float | None = None,
    target_thickness_um: float | None = None,
    orientation: str = "100",
    rate_model: str = "table",
    initial_thickness_um: float | None = None,
    tau_h: float | None = None,
) -> StepResult:
    """Run one Deal-Grove oxidation leg and return its result.

    Takes temperature, ambient, orientation, an optional initial oxide or
    time shift, and exactly one of a duration or a target thickness
    (constants.md section 2.1; D04 s11-s13).

    Initial-oxide handling:

    - `initial_thickness_um` given: tau = (x_i**2 + A x_i)/B
      (`tau_from_initial_oxide_h`; constants.md section 4.4) replaces any
      tabulated tau.
    - `tau_h` given: used directly as the time shift, and the starting oxide
      is the thickness at t = 0 for that shift.
    - neither given: the tabulated tau from `lookup_constants` is used
      (zero for the Arrhenius model, which has no tabulated tau).

    For `rate_model="table"` the result reproduces the D04 s13 worked cases
    (2.8539 h for 100 nm dry at 1000 C on (100); 0.6714 h for 500 nm wet at
    1100 C on (100)). For `rate_model="arrhenius"` the D04 s16 fits give
    3.17 h dry (tau = 0; 2.80 h with the tabulated 0.37 h tau) and 0.6426 h
    wet (constants.md section 4.1 and section 4.2).
    """
    if (duration_h is None) == (target_thickness_um is None):
        raise ValueError("specify exactly one of duration_h or target_thickness_um")
    if initial_thickness_um is not None and tau_h is not None:
        raise ValueError("specify either initial_thickness_um or tau_h, not both")
    if initial_thickness_um is not None:
        _require_nonnegative("initial_thickness_um", initial_thickness_um)
    if tau_h is not None:
        _require_nonnegative("tau_h", tau_h)

    consts = lookup_constants(
        ambient,
        temperature_c,
        orientation,
        rate_model=rate_model,
    )

    if initial_thickness_um is not None:
        tau = tau_from_initial_oxide_h(
            initial_thickness_um,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
        )
        start_thickness_um = float(initial_thickness_um)
    elif tau_h is not None:
        tau = float(tau_h)
        start_thickness_um = thickness_after_time_h(
            0.0,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau,
        )
    else:
        tau = consts.tau_h
        start_thickness_um = thickness_after_time_h(
            0.0,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau,
        )

    if duration_h is not None:
        _require_nonnegative("duration_h", duration_h)
        elapsed_h = float(duration_h)
        end_thickness_um = thickness_after_time_h(
            elapsed_h,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau,
        )
    else:
        assert target_thickness_um is not None
        elapsed_h = time_to_thickness_h(
            target_thickness_um,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau,
        )
        end_thickness_um = float(target_thickness_um)

    step = OxidationStep(
        ambient=ambient,
        temperature_c=temperature_c,
        duration_h=duration_h,
        target_thickness_um=target_thickness_um,
        orientation=orientation,
        rate_model=rate_model,
    )
    return StepResult(
        step=step,
        constants=consts,
        tau_h=tau,
        start_thickness_um=start_thickness_um,
        end_thickness_um=end_thickness_um,
        elapsed_h=elapsed_h,
        regime=regime_for_thickness(end_thickness_um, A_um=consts.A_um),
    )


def run_oxidation_sequence(
    steps: Sequence[OxidationStep],
    *,
    initial_thickness_um: float | None = None,
    initial_tau_h: float | None = None,
) -> SequenceResult:
    """Run a multi-step oxidation recipe, chaining each leg's thickness.

    The previous leg's final thickness is the next leg's initial oxide
    (constants.md section 2.1; D04 s19-s20): tau_leg =
    (x_prev**2 + A_leg x_prev)/B_leg, and the leg duration or target is then
    applied with that leg's constants. A table-model first leg with no
    explicit initial oxide uses the tabulated tau; `initial_thickness_um` or
    `initial_tau_h` overrides it for the first leg only. Later legs use the
    chained thickness, so the tabulated tau cancels exactly as in the deck
    recipe.

    D04 s19-s20 worked wet-dry cycle: wet H2O 920 C on (100) for 1 h reaches
    0.196 um, then dry O2 1000 C on (100) for 1 h reaches 0.213 um (17 nm
    additional oxide).
    """
    steps_tuple = tuple(steps)
    if not steps_tuple:
        raise ValueError("steps must contain at least one OxidationStep")

    results: list[StepResult] = []
    for index, step in enumerate(steps_tuple):
        if index == 0:
            result = oxidize_step(
                ambient=step.ambient,
                temperature_c=step.temperature_c,
                duration_h=step.duration_h,
                target_thickness_um=step.target_thickness_um,
                orientation=step.orientation,
                rate_model=step.rate_model,
                initial_thickness_um=initial_thickness_um,
                tau_h=initial_tau_h,
            )
        else:
            result = oxidize_step(
                ambient=step.ambient,
                temperature_c=step.temperature_c,
                duration_h=step.duration_h,
                target_thickness_um=step.target_thickness_um,
                orientation=step.orientation,
                rate_model=step.rate_model,
                initial_thickness_um=results[-1].end_thickness_um,
            )
        results.append(result)

    return SequenceResult(
        steps=tuple(results),
        final_thickness_um=results[-1].end_thickness_um,
        total_time_h=sum(result.elapsed_h for result in results),
        regime=regime_for_thickness(
            results[-1].end_thickness_um,
            A_um=results[-1].constants.A_um,
        ),
    )
