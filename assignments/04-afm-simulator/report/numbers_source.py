"""The numbers the report prints as text, recomputed once from the committed code.

The PDF builder computes its values as it draws. This module recomputes them the same
way, from ``afmsim`` and ``report/tables.py``, and returns them as the exact strings
the builder prints. ``report/check_numbers.py`` looks for every one of them in the
built PDF's text layer and fails when one is missing, so a PDF left over from an older
model cannot pass the gate.

What this cannot recompute is what the code does not decide: the literature constants
enter through ``afmsim/materials.py``, so they are registered as the strings that module
produces, not as independent measurements.

What this cannot reach at all is what the text layer cannot carry: a number typeset as
LaTeX math is rendered to a PNG (``report/mathrender.py``) and embedded as an image, so
``$R_a = 10.0$ nm`` leaves no characters behind. ``VERIFICATION.md`` names that gap and
the numbers that fall on the far side of it.
"""

from __future__ import annotations

import functools
import pathlib
import re

from afmsim.materials import SILICON_TIP, SURFACES, effective_hamaker_j, reduced_modulus_pa
from afmsim.physics import hertz_transition_force_nn
from afmsim.simulator import AFMInputs, AFMOutputs, simulate_afm

from .tables import (
    table_force_sweep_soft,
    table_independent_validation_and_convergence,
    table_material_properties,
    table_multiseed_benchmark,
    table_noncontact_distance_and_sensitivity,
    table_roughness_sweep,
    table_tip_sharpness_sweep,
)

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent

# The benchmark every figure and the first five table captions share. These are the
# inputs ``generate_pdf_report.build()`` passes to ``simulate_afm``; if the two lists
# disagree the gate fails on the PDF, which is the point.
BENCHMARK = dict(roughness_ra_nm=10.0, tip_radius_nm=15.0, grid_n=256, seed=42)

# One entry per run the report prints numbers from, in the order the report uses them.
CASES: dict[str, dict] = {
    "soft_contact": dict(surface="soft", mode="contact", force_nn=2.5, distance_nm=4.0),
    "soft_noncontact": dict(surface="soft", mode="noncontact", force_nn=2.5, distance_nm=4.0),
    "hard_contact": dict(surface="hard", mode="contact", force_nn=2.5, distance_nm=4.0),
    "noncontact_2nm": dict(surface="soft", mode="noncontact", distance_nm=2.0),
    "noncontact_25nm": dict(surface="soft", mode="noncontact", distance_nm=25.0),
}

MC_SEEDS = 25


@functools.lru_cache(maxsize=1)
def cases() -> dict[str, AFMOutputs]:
    """The five runs behind Figures 1-5 and the sweeps' reference rows."""
    return {name: simulate_afm(AFMInputs(**BENCHMARK, **overrides))
            for name, overrides in CASES.items()}


def contact(name: str):
    """The contact diagnostics of a case, refusing one that has none."""
    diag = cases()[name].contact_diag
    if diag is None:
        raise ValueError(f"{name} is not a contact-mode case")
    return diag


def noncontact(name: str):
    """The non-contact diagnostics of a case, refusing one that has none."""
    diag = cases()[name].noncontact_diag
    if diag is None:
        raise ValueError(f"{name} is not a non-contact case")
    return diag


@functools.lru_cache(maxsize=1)
def transition_force_nn() -> float:
    """F_t where the spherical Hertz branch meets the cone, on soft LDPE.

    The builder passes ``reduced_modulus_pa`` of the soft surface with the silicon tip
    included, not the surface modulus alone: the tip is half the contact.
    """
    return hertz_transition_force_nn(
        BENCHMARK["tip_radius_nm"], reduced_modulus_pa(SURFACES["soft"], SILICON_TIP)
    )


def _table_defaults() -> list[tuple[str, list[list[str]]]]:
    """The seven tables, computed once, in the order the report prints them."""
    return [
        ("t1", table_material_properties()),
        ("t2", table_independent_validation_and_convergence()),
        ("t3", table_multiseed_benchmark(MC_SEEDS)),
        ("t4", table_tip_sharpness_sweep()),
        ("t5", table_force_sweep_soft()),
        ("t6", table_roughness_sweep()),
        ("t7", table_noncontact_distance_and_sensitivity()),
    ]


@functools.lru_cache(maxsize=1)
def _tables() -> tuple[tuple[str, list[list[str]]], ...]:
    return tuple(_table_defaults())


SYMBOLS = {
    "E*": "e_star", "Aᵢᵢ": "a_ii", "A₁₂": "a_12", "10⁻²⁰": "1e20", "σ_y": "sigma_y",
    "ν": "nu", "Rₐ": "ra", "R_tip": "r_tip", "δ₀": "delta0", "δ": "delta",
    "κ": "kappa", "Δx": "dx", "×": "x", "±": "pm", "—": " ", "−": "-", "₀": "0",
    "≠": "ne", "=": "eq", "≤": "le", "≈": "approx", "|Err|": "abs_err",
    "∂F/∂z": "df_dz", "°": "deg",
}


def _slug(text: str, limit: int = 28) -> str:
    """A short readable key from a cell label: 'Hard — Non-Contact' -> 'hard_non_contact'."""
    for symbol, word in SYMBOLS.items():
        text = text.replace(symbol, word)
    text = re.sub(r"[^0-9A-Za-z.]+", "_", text).strip("_.").lower()
    return text[:limit].rstrip("_.") or "cell"


def table_numbers() -> dict[str, str]:
    """Every table cell that carries a number, as the string the table prints.

    The header row is included: 'Case (Rₐ = 10 nm, R_tip = 15 nm)' is a claim like any
    other. A cell without a numeral ('—') is not a number and is left to
    ``check_pdf.py``, which already checks the headings exist.
    """
    numbers: dict[str, str] = {}
    for table_key, rows in _tables():
        header = [_slug(cell) for cell in rows[0]]
        seen_rows: dict[str, int] = {}
        for row_index, row in enumerate(rows):
            row_key = "header" if row_index == 0 else _slug(row[0]) or f"r{row_index}"
            seen_rows[row_key] = seen_rows.get(row_key, 0) + 1
            if seen_rows[row_key] > 1:
                row_key = f"{row_key}{seen_rows[row_key]}"
            for column_index, cell in enumerate(row):
                if not re.search(r"\d", cell):
                    continue
                key = f"{table_key}_{row_key}_{header[column_index]}"
                if key in numbers and numbers[key] != cell:
                    key = f"{key}_{column_index}"
                numbers[key] = cell
    return numbers


def _table_cell(table_key: str, row_key: str, column: int) -> str:
    """One cell by row label and column index, for the rows the prose quotes."""
    rows = dict(_tables())[table_key]
    for row in rows[1:]:
        if _slug(row[0]) == row_key:
            return row[column]
    raise KeyError(f"{table_key} has no row starting {row_key!r}")


def _pair(table_key: str, row_key: str, column: int) -> tuple[str, str]:
    """The two numbers of a table cell printed as 'a / b unit'."""
    cell = _table_cell(table_key, row_key, column)
    halves = [half.strip().split(" ")[0] for half in cell.split("/")]
    if len(halves) != 2:
        raise ValueError(f"{table_key} row {row_key!r} cell {column} is not a pair: {cell!r}")
    return halves[0], halves[1]


def quoted_numbers() -> dict[str, str]:
    """Every number the report prints as text outside its tables.

    Keys name the sentence the number belongs to; values are the exact strings the
    builder prints, so the gate compares like with like.
    """
    soft, soft_nc, hard = cases()["soft_contact"], cases()["soft_noncontact"], cases()["hard_contact"]
    near, far = cases()["noncontact_2nm"], cases()["noncontact_25nm"]
    numbers = {
        # ---- section 2.3 and the Figure 6/7 captions: the cone transition
        "transition_force_nn": f"{transition_force_nn():.1f}",
        # ---- section 3 and the Figure 1 caption: the soft small-strain benchmark
        "soft_contact_a_over_r": f"{contact('soft_contact').a_over_r_ratio:.3f}",
        "soft_contact_peak_pressure_mpa": f"{contact('soft_contact').peak_pressure_mpa:.1f}",
        "soft_contact_rmse_nm": f"{soft.errors.rmse_nm:.2f}",
        "soft_contact_leveled_rmse_nm": f"{soft.errors.leveled_rmse_nm:.2f}",
        # ---- section 4: the three output maps
        "soft_contact_mean_indent_nm": f"{contact('soft_contact').mean_indentation_nm:.2f}",
        "soft_contact_bias_nm": f"{soft.errors.mean_bias_nm:+.2f}",
        "hard_contact_mean_indent_nm": f"{contact('hard_contact').mean_indentation_nm:.2f}",
        "hard_contact_bias_nm": f"{hard.errors.mean_bias_nm:+.2f}",
        "hard_contact_rmse_nm": f"{hard.errors.rmse_nm:.2f}",
        "hard_contact_leveled_rmse_nm": f"{hard.errors.leveled_rmse_nm:.2f}",
        "soft_noncontact_bias_nm": f"{soft_nc.errors.mean_bias_nm:+.2f}",
        "soft_noncontact_rmse_nm": f"{soft_nc.errors.rmse_nm:.2f}",
        "soft_noncontact_leveled_rmse_nm": f"{soft_nc.errors.leveled_rmse_nm:.2f}",
        # ---- section 5: the 25-seed claim the text puts in words
        "mc_hard_contact_roughness_ratio": _table_cell("t3", "hard_contact", 5),
        # Table 5's last column prints 'a / b nm': the heuristic and the uniform-Hertz pair
        # that the text contrasts at 12 nN.
        "force_sweep_12n_levelled_kappa": _pair("t5", "12.0", 5)[0],
        "force_sweep_12n_levelled_uniform": _pair("t5", "12.0", 5)[1],
        # ---- section 5: the non-contact roughness recovery the text quotes in prose
        "noncontact_2nm_roughness_ratio": f"{near.errors.roughness_ratio:.3f}",
        "noncontact_25nm_roughness_ratio": f"{far.errors.roughness_ratio:.3f}",
        # ---- the constants the text states in words, checked against the code
        "benchmark_seed": f"seed {BENCHMARK['seed']}",
        "monte_carlo_seeds": f"{MC_SEEDS} seeds",
        "monte_carlo_seed_range": f"seeds 0–{MC_SEEDS - 1}",
        "automated_tests": automated_tests(),
        # ---- Table 2's caption: the exact strided master spacing
        "table2_stride_spacing": table2_stride_spacing(),
    }
    numbers["combined_hamaker_soft_1e20"] = f"{effective_hamaker_j(SURFACES['soft'], SILICON_TIP) * 1e20:.2f}"
    numbers["combined_hamaker_hard_1e20"] = f"{effective_hamaker_j(SURFACES['hard'], SILICON_TIP) * 1e20:.2f}"
    return numbers


def table2_stride_spacing(scan_nm: float = 500.0, master_n: int = 512) -> str:
    """'500/511': the 500 nm domain split by the 512-sample master's intervals."""
    return f"{scan_nm:.0f}/{master_n - 1}"


def automated_tests(path: pathlib.Path | None = None) -> str:
    """'8 automated tests', counted from the suite the appendix prints."""
    suite = path or REPO_ROOT / "tests" / "test_afmsim.py"
    count = len(re.findall(r"(?m)^def test_", suite.read_text(encoding="utf-8")))
    if count == 0:
        raise ValueError(f"{suite} holds no test functions")
    return f"{count} automated tests"


def all_numbers() -> dict[str, str]:
    """Every registered value: the tables' cells and the text's own numbers."""
    numbers = dict(quoted_numbers())
    for key, value in table_numbers().items():
        if key in numbers:
            raise KeyError(f"duplicate registration {key!r}")
        numbers[key] = value
    return numbers


if __name__ == "__main__":
    for name, value in all_numbers().items():
        print(f"{name:52s} {value}")
