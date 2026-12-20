"""Build the report tables as markdown for report/build.py.

Inputs:

    ../figures/oxidation_sweep.csv
    ../figures/diffusion_profiles.csv
    ../figures/diffusion_sweep.csv
    ../VERIFICATION.md (hand-check comparison for oxidation, #178)
    ../verification/p2-diffusion-proof.md (hand-check comparison for diffusion, #179)

Outputs, written into this directory:

    table_parameters.md
    table_handcheck.md

Run from project-fabrication-sim/:

    uv run python report/tables/make_report_tables.py

Each table uses the build.py table markup: a bold TABLE caption line directly
above a markdown pipe table, followed by a source note.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent

OXIDATION_CSV = PROJECT / "figures" / "oxidation_sweep.csv"
PROFILES_CSV = PROJECT / "figures" / "diffusion_profiles.csv"
SWEEP_CSV = PROJECT / "figures" / "diffusion_sweep.csv"
VERIFICATION_MD = PROJECT / "VERIFICATION.md"
DIFFUSION_PROOF_MD = PROJECT / "verification" / "p2-diffusion-proof.md"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def normalise_unit(unit: str) -> str:
    unit = unit.strip()
    unit = unit.replace("cm^-2", "cm⁻²").replace("cm^-3", "cm⁻³")
    unit = unit.replace("um^2", "µm²").replace("μm", "µm").replace("um", "µm")
    return unit


def clean_number_text(text: str) -> str:
    return text.strip().replace("e+", "e")


def split_number_unit(text: str) -> tuple[str, str]:
    match = re.match(
        r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*(.*)$",
        text.strip(),
    )
    if not match:
        raise SystemExit(f"cannot parse number and unit from {text!r}")
    return match.group(1), normalise_unit(match.group(2))


def format_g(value_text: str, spec: str) -> str:
    value = float(value_text)
    return clean_number_text(format(value, spec))


def format_sci(value: float, digits: int) -> str:
    mantissa, exponent = f"{value:.{digits}e}".split("e")
    return f"{mantissa}e{int(exponent)}"


def table_rows_from_markdown(
    path: Path, heading_text: str, columns: int
) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(
        (i for i, line in enumerate(lines) if heading_text in line),
        None,
    )
    if start is None:
        raise SystemExit(f"heading {heading_text!r} not found in {path}")
    rows: list[list[str]] = []
    seen_header = False
    in_table = False
    for line in lines[start + 1 :]:
        stripped = line.strip()
        if not stripped.startswith("|"):
            if in_table:
                break
            if stripped.startswith("#"):
                break
            continue
        in_table = True
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) != columns:
            raise SystemExit(
                f"expected {columns} cells in {path} table, got {len(cells)}: {line}"
            )
        if all(re.fullmatch(r":?-{2,}:?", cell.replace(" ", "")) for cell in cells):
            continue
        if not seen_header:
            seen_header = True
            continue
        rows.append(cells)
    if not seen_header:
        raise SystemExit(f"no table found under {heading_text!r} in {path}")
    return rows


def clean_case(text: str) -> str:
    text = text.replace("`", "")
    text = text.replace("sqrt(", "√(")
    text = re.sub(r"(?<=\d) C\b", " °C", text)
    text = text.replace("Predep junction depth", "Predep x_j")
    text = text.replace("Drive-in junction depth", "Drive-in x_j")
    text = text.replace("Predep dose", "Predep")
    text = text.replace(" at C_B", ", C_B")
    text = text.replace(" / ", " / ")
    text = text.replace(" plus ", " + ")
    return text


def build_parameters_table() -> str:
    oxidation_rows = read_csv(OXIDATION_CSV)
    sweep_rows = read_csv(SWEEP_CSV)
    profile_rows = read_csv(PROFILES_CSV)

    arrhenius = [row for row in oxidation_rows if row["rate_model"] == "arrhenius"]
    temperatures = sorted({float(row["temperature_c"]) for row in arrhenius})
    steps = sorted(
        {round(b - a, 6) for a, b in zip(temperatures, temperatures[1:])}
    )
    if len(steps) != 1:
        raise SystemExit(f"expected one temperature step, found {steps}")
    t_low = format(temperatures[0], "g")
    t_high = format(temperatures[-1], "g")
    t_step = format(steps[0], "g")

    ambients = sorted({row["ambient"] for row in arrhenius})
    ambient_text = ", ".join(
        "dry O₂" if value == "dry" else "wet H₂O" for value in ambients
    )
    orientations = sorted({row["orientation"] for row in arrhenius})
    orientation_text = ", ".join(f"({value})" for value in orientations)

    targets = {}
    for row in arrhenius:
        targets[row["ambient"]] = float(row["target_nm"])
    dry_target = format(targets["dry"], "g")
    wet_target = format(targets["wet"], "g")
    table_temps = sorted(
        {
            float(row["temperature_c"])
            for row in oxidation_rows
            if row["rate_model"] == "table"
        }
    )
    table_text = ", ".join(format(value, "g") for value in table_temps)

    sweep_only = [row for row in sweep_rows if row["case"] == "sweep"]
    deck = next(row for row in sweep_rows if row["case"] == "deck05_handcheck")
    species_order: list[str] = []
    for row in sweep_only:
        if row["species"] not in species_order:
            species_order.append(row["species"])

    recipes: dict[str, dict[str, str]] = {}
    for species in species_order:
        recipe_rows = [row for row in sweep_only if row["species"] == species]
        first = recipe_rows[0]
        for field in (
            "predep_T_c",
            "predep_t_s",
            "predep_C_s_cm3",
            "drivein_T_c",
            "drivein_t_s",
        ):
            if any(row[field] != first[field] for row in recipe_rows):
                raise SystemExit(f"{field} is not constant within species {species}")
        recipes[species] = first
    c_b_values = sorted({float(row["background_C_B_cm3"]) for row in sweep_only})
    c_b_low = format_sci(c_b_values[0], 0)
    c_b_high = format_sci(c_b_values[-1], 0)
    c_b_count = len(c_b_values)

    def by_species(field: str, spec: str) -> str:
        return ", ".join(
            f"{species} {format_g(recipes[species][field], spec)}"
            for species in species_order
        )

    predep_t = by_species("predep_T_c", "g")
    predep_time = recipes[species_order[0]]["predep_t_s"]
    predep_c_s = by_species("predep_C_s_cm3", ".2e")
    drivein_t = by_species("drivein_T_c", "g")
    drivein_time = recipes[species_order[0]]["drivein_t_s"]
    if any(
        recipes[species]["predep_t_s"] != predep_time
        or recipes[species]["drivein_t_s"] != drivein_time
        for species in species_order
    ):
        raise SystemExit("predep or drive-in time is not constant across species")

    profile_x = sorted({float(row["x_nm"]) for row in profile_rows})
    x_low = format(profile_x[0], "g")
    x_high = format_sci(profile_x[-1], 0)

    rows = [
        [
            "Oxidation",
            "Temperature sweep",
            "T",
            f"{t_low} to {t_high} in {t_step} °C steps",
            "°C",
            "oxidation_sweep.csv",
        ],
        ["Oxidation", "Ambient", "", ambient_text, "", "oxidation_sweep.csv"],
        ["Oxidation", "Orientation", "", orientation_text, "", "oxidation_sweep.csv"],
        ["Oxidation", "Oxidation time", "t", "1.0", "h", "oxidation_sweep.csv"],
        ["Oxidation", "Target thickness, dry", "x_ox", dry_target, "nm", "oxidation_sweep.csv"],
        ["Oxidation", "Target thickness, wet", "x_ox", wet_target, "nm", "oxidation_sweep.csv"],
        [
            "Oxidation",
            "Rate models",
            "",
            f"Arrhenius sweep; D04 s13 table rows at {table_text}",
            "",
            "oxidation_sweep.csv",
        ],
        [
            "Diffusion",
            "Species",
            "",
            ", ".join(species_order),
            "",
            "diffusion_sweep.csv",
        ],
        [
            "Diffusion",
            "Background concentration",
            "C_B",
            f"{c_b_low} to {c_b_high} in {c_b_count} log-spaced values",
            "cm⁻³",
            "diffusion_sweep.csv",
        ],
        ["Diffusion", "Predeposition temperature", "T", predep_t, "°C", "diffusion_sweep.csv"],
        [
            "Diffusion",
            "Predeposition time",
            "t",
            format_g(predep_time, "g"),
            "s",
            "diffusion_sweep.csv",
        ],
        [
            "Diffusion",
            "Predeposition surface concentration",
            "C_s",
            predep_c_s,
            "cm⁻³",
            "diffusion_sweep.csv",
        ],
        ["Diffusion", "Drive-in temperature", "T", drivein_t, "°C", "diffusion_sweep.csv"],
        [
            "Diffusion",
            "Drive-in time",
            "t",
            format_g(drivein_time, "g"),
            "s",
            "diffusion_sweep.csv",
        ],
        [
            "Diffusion",
            "Profile depth grid",
            "x",
            f"{x_low} to {x_high} in {len(profile_x)} log-spaced points",
            "nm",
            "diffusion_profiles.csv",
        ],
        [
            "Diffusion",
            "Deck 05 hand-check background",
            "C_B",
            format_sci(float(deck["background_C_B_cm3"]), 0),
            "cm⁻³",
            "diffusion_sweep.csv",
        ],
        [
            "Diffusion",
            "Deck 05 hand-check surface concentration",
            "C_s",
            format_g(deck["predep_C_s_cm3"], ".2g"),
            "cm⁻³",
            "diffusion_sweep.csv",
        ],
    ]

    lines = [
        "**TABLE I.** Parameters and sweep conditions for the oxidation and diffusion studies.",
        "",
        "| Study | Parameter | Symbol | Value | Unit | Source |",
        "|:---|:---|:---:|---:|:---:|:---|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "Table note. Built by `project-fabrication-sim/report/tables/make_report_tables.py` "
        "from `project-fabrication-sim/figures/oxidation_sweep.csv`, "
        "`project-fabrication-sim/figures/diffusion_sweep.csv`, and "
        "`project-fabrication-sim/figures/diffusion_profiles.csv`. The CSV files are written "
        "by `project-fabrication-sim/figures/make_oxidation.py` and "
        "`project-fabrication-sim/figures/make_diffusion.py`. Values are quoted to the "
        "significant figures of the study inputs: temperatures to the nearest 1 °C, times in "
        "seconds, and C_s to three significant figures. The oxidation time is the 1 h column "
        "`thickness_after_1h_nm` in the oxidation sweep file.",
    ]
    return "\n".join(lines) + "\n"


def build_handcheck_table() -> str:
    oxidation_rows = table_rows_from_markdown(
        VERIFICATION_MD, "Hand-check proof for oxidation closed-form cases (#178)", 5
    )
    diffusion_rows = table_rows_from_markdown(
        DIFFUSION_PROOF_MD, "## Cases and tolerances", 5
    )

    rows: list[list[str]] = []
    for model, source_rows in (
        ("Oxidation", oxidation_rows),
        ("Diffusion", diffusion_rows),
    ):
        for case, analytic, tool, difference, tolerance in source_rows:
            analytic_num, unit = split_number_unit(analytic)
            tool_num, tool_unit = split_number_unit(tool)
            diff_num, diff_unit = split_number_unit(difference)
            if diff_num.startswith("+"):
                diff_num = diff_num[1:]
            if tool_unit != unit or diff_unit != unit:
                raise SystemExit(
                    f"unit mismatch in row {case!r}: {unit!r}, {tool_unit!r}, {diff_unit!r}"
                )
            tolerance_text = tolerance.strip()
            if tolerance_text.startswith("+/-"):
                tolerance_text = "±" + tolerance_text[3:].strip()
            elif tolerance_text.startswith("±"):
                tolerance_text = "±" + tolerance_text[1:].strip()
            else:
                raise SystemExit(f"unexpected tolerance prefix in {tolerance!r}")
            tolerance_num, tolerance_unit = split_number_unit(tolerance_text[1:])
            if tolerance_unit != unit:
                raise SystemExit(
                    f"unit mismatch in tolerance for {case!r}: {tolerance_unit!r} vs {unit!r}"
                )
            rows.append(
                [
                    model,
                    clean_case(case),
                    f"{clean_number_text(analytic_num)} {unit}".strip(),
                    f"{format_g(tool_num, '.4g')} {unit}".strip(),
                    f"{format_g(diff_num, '+.2g')} {unit}".strip(),
                    f"±{clean_number_text(tolerance_num)} {unit}".strip(),
                ]
            )

    lines = [
        "**TABLE II.** Hand-check comparison of the closed-form kernels against the analytic values.",
        "",
        "| Model | Case | Analytic | Tool | Difference | Tolerance |",
        "|:---|:---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "Table note. Built by `project-fabrication-sim/report/tables/make_report_tables.py` "
        "from the comparison table in `project-fabrication-sim/VERIFICATION.md` (#178 oxidation) "
        "and `project-fabrication-sim/verification/p2-diffusion-proof.md` (#179 diffusion). "
        "Analytic values and tolerances are copied from those tables, which justify each "
        "tolerance from the quoted significant figures. Tool values are rounded to four "
        "significant figures and differences to two significant figures; the difference is "
        "tool minus analytic. Units use µm, cm⁻², and cm⁻³.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "table_parameters.md").write_text(build_parameters_table(), encoding="utf-8")
    (HERE / "table_handcheck.md").write_text(build_handcheck_table(), encoding="utf-8")
    print(f"wrote {HERE / 'table_parameters.md'}")
    print(f"wrote {HERE / 'table_handcheck.md'}")


if __name__ == "__main__":
    main()
