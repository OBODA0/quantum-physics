"""Tests for the pure study helpers in fabsim.study."""

from __future__ import annotations

import math
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

import fabsim.study as study
from fabsim.recipe import (
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)
from fabsim.study import (
    SWEEP_TARGETS,
    VERSION,
    compare,
    flatten_outputs,
    run_recipe,
    sweep,
    write_csv,
)


def _junction_series(rows: list[dict[str, Any]]) -> list[float]:
    return [row["drivein.junction_depth_nm"] for row in rows]


def test_run_recipe_dry_preset_matches_handcheck() -> None:
    recipe = presets()["dry_100nm_1000c"]
    result = run_recipe(recipe)
    assert result["version"] == VERSION
    assert result["rate_model"] == "table"
    assert result["inputs"] == recipe.to_dict()
    assert result["timestamp_utc"].endswith("Z")
    parsed = datetime.fromisoformat(result["timestamp_utc"].replace("Z", "+00:00"))
    assert parsed.tzinfo == timezone.utc
    assert parsed.utcoffset() == timedelta(0)

    outputs = result["outputs"]
    assert outputs["predeposition"] is None
    assert outputs["drivein"] is None
    assert outputs["thermal_budget"] is None
    oxidation = outputs["oxidation"]
    assert oxidation is not None
    assert oxidation["total_time_h"] == pytest.approx(2.8539)
    assert oxidation["final_thickness_nm"] == pytest.approx(100.0, abs=0.01)
    assert len(oxidation["legs"]) == 1
    leg = oxidation["legs"][0]
    assert leg["ambient"] == "dry"
    assert leg["temperature_c"] == 1000.0
    assert leg["time_h"] == 2.8539
    assert leg["elapsed_h"] == pytest.approx(2.8539)
    assert leg["thickness_nm"] == pytest.approx(100.0, abs=0.01)
    assert leg["start_thickness_nm"] == pytest.approx(14.824118, abs=1e-5)
    assert leg["tau_h"] == pytest.approx(0.37)
    assert leg["rate_model"] == "table"
    assert "D04 s13 Table 2" in leg["source"]


def test_run_recipe_wet_preset_matches_handcheck() -> None:
    recipe = presets()["wet_500nm_1100c"]
    result = run_recipe(recipe)
    oxidation = result["outputs"]["oxidation"]
    assert oxidation is not None
    assert oxidation["total_time_h"] == pytest.approx(0.6714)
    assert oxidation["final_thickness_nm"] == pytest.approx(500.0, abs=0.02)
    leg = oxidation["legs"][0]
    assert leg["ambient"] == "wet"
    assert leg["temperature_c"] == 1100.0
    assert leg["tau_h"] == 0.0
    assert leg["regime"] == "parabolic"
    assert "D04 s13 Table 1" in leg["source"]


def test_run_recipe_deck05_preset_matches_handcheck_and_report() -> None:
    result = run_recipe(presets()["deck05_boron"])
    outputs = result["outputs"]
    assert outputs["oxidation"] is None
    predep = outputs["predeposition"]
    drive = outputs["drivein"]
    budget = outputs["thermal_budget"]
    assert predep is not None and drive is not None and budget is not None

    assert predep["species"] == "B"
    assert predep["temperature_c"] == 900.0
    assert predep["time_s"] == 600.0
    assert predep["surface_cm3"] == 1.3e20
    assert predep["diffusivity_cm2_per_s"] == pytest.approx(9.308e-16, rel=1e-3)
    assert predep["dose_cm2"] == pytest.approx(1.1e14, abs=5.0e12)
    assert predep["dose_cm2"] == pytest.approx(1.096252e14, rel=1e-5)
    assert predep["junction_depth_nm"] == pytest.approx(41.8, abs=0.05)

    assert drive["temperature_c"] == 1100.0
    assert drive["time_s"] == 3600.0
    assert drive["dose_cm2"] == pytest.approx(predep["dose_cm2"])
    assert drive["surface_cm3"] == pytest.approx(2.717e18, rel=1e-3)
    assert drive["junction_depth_um"] == pytest.approx(1.076, abs=0.005)
    assert drive["junction_depth_nm"] == pytest.approx(1077.806, abs=0.01)

    assert budget["species"] == "B"
    assert budget["sqrt_dt_nm"] == pytest.approx(227.0, abs=1.0)
    assert budget["sqrt_dt_nm"] == pytest.approx(227.7547, abs=0.01)
    assert len(budget["steps"]) == 2
    assert budget["steps"][0]["temperature_c"] == 900.0
    assert budget["steps"][1]["temperature_c"] == 1100.0


def test_run_recipe_chains_multi_leg_oxidation() -> None:
    recipe = Recipe(
        name="wet_dry_cycle",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
        orientation="100",
        rate_model="table",
    )
    oxidation = run_recipe(recipe)["outputs"]["oxidation"]
    assert oxidation is not None
    first, second = oxidation["legs"]
    assert first["thickness_nm"] == pytest.approx(196.0, abs=1.0)
    assert second["start_thickness_nm"] == pytest.approx(first["thickness_nm"])
    assert second["thickness_nm"] == pytest.approx(213.0, abs=1.0)
    added_nm = second["thickness_nm"] - second["start_thickness_nm"]
    assert added_nm == pytest.approx(17.0, abs=0.5)
    assert oxidation["final_thickness_nm"] == pytest.approx(second["thickness_nm"])
    assert oxidation["total_time_h"] == pytest.approx(2.0)


def test_run_recipe_initial_oxide_and_tau_override() -> None:
    base = presets()["dry_100nm_1000c"]
    initial_recipe = replace(base, initial_oxide_nm=20.0)
    leg = run_recipe(initial_recipe)["outputs"]["oxidation"]["legs"][0]
    assert leg["start_thickness_nm"] == pytest.approx(20.0)
    assert leg["tau_h"] == pytest.approx(0.508034, abs=1e-4)

    override_recipe = replace(base, tau_override_h=0.0)
    override_leg = run_recipe(override_recipe)["outputs"]["oxidation"]["legs"][0]
    assert override_leg["start_thickness_nm"] == pytest.approx(0.0)
    assert override_leg["tau_h"] == 0.0


def test_run_recipe_records_arrhenius_rate_model() -> None:
    table_result = run_recipe(presets()["dry_100nm_1000c"])
    arrhenius_recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    arrhenius_result = run_recipe(arrhenius_recipe)
    assert arrhenius_result["rate_model"] == "arrhenius"
    leg = arrhenius_result["outputs"]["oxidation"]["legs"][0]
    assert leg["rate_model"] == "arrhenius"
    assert "D04 s16 Table 6.2" in leg["source"]
    table_nm = table_result["outputs"]["oxidation"]["final_thickness_nm"]
    arrhenius_nm = arrhenius_result["outputs"]["oxidation"]["final_thickness_nm"]
    assert abs(arrhenius_nm - table_nm) > 1e-3


def test_run_recipe_allows_predeposition_without_surface() -> None:
    recipe = Recipe(
        name="predep_only",
        oxidation_steps=(),
        predeposition=Predeposition("B", 900.0, 600.0),
        drivein=None,
        background_cm3=1.0e16,
    )
    outputs = run_recipe(recipe)["outputs"]
    predep = outputs["predeposition"]
    assert predep is not None
    assert predep["surface_cm3"] is None
    assert predep["dose_cm2"] is None
    assert predep["junction_depth_nm"] is None
    assert predep["diffusivity_cm2_per_s"] > 0.0
    assert outputs["drivein"] is None
    budget = outputs["thermal_budget"]
    assert budget is not None
    assert budget["sqrt_dt_nm"] == pytest.approx(7.473, abs=1e-3)


def test_run_recipe_rejects_non_recipe() -> None:
    with pytest.raises(ValueError, match="Recipe"):
        run_recipe({"name": "not-a-recipe"})  # type: ignore[arg-type]


def test_sweep_oxidation_temperature_monotonic_and_row_count() -> None:
    recipe = presets()["dry_100nm_1000c"]
    values = [920.0, 1000.0, 1100.0, 1200.0]
    rows = sweep(recipe, "oxidation_temperature_c", values)
    assert len(rows) == len(values)
    assert [row["value"] for row in rows] == values
    assert all(row["target"] == "oxidation_temperature_c" for row in rows)
    thickness = [row["oxidation.final_thickness_nm"] for row in rows]
    assert thickness == sorted(thickness)
    assert len(set(thickness)) == len(thickness)
    assert all(row["oxidation.legs.0.temperature_c"] == row["value"] for row in rows)


def test_sweep_documented_targets_are_monotonic() -> None:
    dry = presets()["dry_100nm_1000c"]
    wet = presets()["wet_500nm_1100c"]
    deck = presets()["deck05_boron"]

    assert SWEEP_TARGETS == (
        "oxidation_temperature_c",
        "oxidation_time_h",
        "predep_temperature_c",
        "predep_time_s",
        "drivein_temperature_c",
        "drivein_time_s",
        "background_cm3",
        "surface_cm3",
    )

    time_rows = sweep(wet, "oxidation_time_h", [0.2, 0.5, 1.0])
    assert len(time_rows) == 3
    time_nm = [row["oxidation.final_thickness_nm"] for row in time_rows]
    assert time_nm == sorted(time_nm)
    assert len(set(time_nm)) == 3

    predep_temp = sweep(deck, "predep_temperature_c", [900.0, 950.0, 1000.0])
    assert len(predep_temp) == 3
    assert _junction_series(predep_temp) == sorted(_junction_series(predep_temp))

    predep_time = sweep(deck, "predep_time_s", [300.0, 600.0, 1200.0])
    assert len(predep_time) == 3
    assert _junction_series(predep_time) == sorted(_junction_series(predep_time))

    surface = sweep(deck, "surface_cm3", [1.0e20, 1.3e20, 2.0e20])
    assert len(surface) == 3
    assert _junction_series(surface) == sorted(_junction_series(surface))
    assert [row["value"] for row in surface] == [1.0e20, 1.3e20, 2.0e20]

    drive_temp = sweep(deck, "drivein_temperature_c", [1000.0, 1100.0, 1200.0])
    assert len(drive_temp) == 3
    assert _junction_series(drive_temp) == sorted(_junction_series(drive_temp))

    drive_time = sweep(deck, "drivein_time_s", [1800.0, 3600.0, 7200.0])
    assert len(drive_time) == 3
    assert _junction_series(drive_time) == sorted(_junction_series(drive_time))

    background = sweep(deck, "background_cm3", [1.0e15, 1.0e16, 1.0e17])
    assert len(background) == 3
    junctions = _junction_series(background)
    assert junctions == sorted(junctions, reverse=True)
    assert len(set(junctions)) == 3

    alias_rows = sweep(deck, "surface", [1.3e20])
    assert len(alias_rows) == 1
    assert alias_rows[0]["target"] == "surface_cm3"
    assert alias_rows[0]["value"] == 1.3e20


def test_sweep_validation_errors() -> None:
    dry = presets()["dry_100nm_1000c"]
    deck = presets()["deck05_boron"]

    with pytest.raises(ValueError, match="unknown sweep target.*documented targets"):
        sweep(dry, "nonsense", [1.0])
    with pytest.raises(ValueError, match="at least one"):
        sweep(dry, "oxidation_time_h", [])
    with pytest.raises(ValueError, match="finite positive"):
        sweep(dry, "oxidation_time_h", [0.0])
    with pytest.raises(ValueError, match="finite positive"):
        sweep(dry, "oxidation_time_h", [-1.0])
    with pytest.raises(ValueError, match="finite positive"):
        sweep(dry, "oxidation_time_h", [math.nan])
    with pytest.raises(ValueError, match="finite positive"):
        sweep(dry, "oxidation_time_h", ["1.0"])
    with pytest.raises(ValueError, match="sweep values"):
        sweep(dry, "oxidation_time_h", "1.0")
    with pytest.raises(ValueError, match="requires recipe.predeposition"):
        sweep(dry, "predep_temperature_c", [900.0])
    with pytest.raises(ValueError, match="requires recipe.drivein"):
        sweep(dry, "drivein_temperature_c", [1100.0])
    with pytest.raises(ValueError, match="requires recipe.oxidation_steps"):
        sweep(deck, "oxidation_temperature_c", [1000.0])
    with pytest.raises(ValueError, match="Recipe"):
        sweep({"name": "not-a-recipe"}, "background_cm3", [1e16])  # type: ignore[arg-type]


def test_write_csv_golden_and_deterministic(tmp_path: Path) -> None:
    rows = [
        {"b": 2.0, "a": "x", "value": 1.5},
        {"value": 2.5, "a": "y", "b": 3.0},
    ]
    path_one = write_csv(rows, tmp_path / "one.csv")
    expected = "a,b,value\nx,2.0,1.5\ny,3.0,2.5\n"
    assert path_one.read_text(encoding="utf-8") == expected

    reordered = [
        {"value": 1.5, "a": "x", "b": 2.0},
        {"b": 3.0, "value": 2.5, "a": "y"},
    ]
    path_two = write_csv(reordered, tmp_path / "two.csv")
    assert path_two.read_text(encoding="utf-8") == expected

    empty_path = write_csv([], tmp_path / "empty.csv")
    assert empty_path.read_text(encoding="utf-8") == ""


def test_write_csv_sweep_rows_and_validation(tmp_path: Path) -> None:
    rows = sweep(presets()["wet_500nm_1100c"], "oxidation_time_h", [0.2, 0.5])
    path = write_csv(rows, tmp_path / "sweep.csv")
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    assert lines[0] == ",".join(sorted(rows[0]))
    assert "oxidation.final_thickness_nm" in lines[0]
    assert lines[1].endswith(",oxidation_time_h,0.2")
    second_path = write_csv(rows, tmp_path / "sweep2.csv")
    assert second_path.read_text(encoding="utf-8") == path.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="mapping"):
        write_csv([1], tmp_path / "bad.csv")  # type: ignore[list-item]
    with pytest.raises(ValueError, match="flat values"):
        write_csv([{"nested": {"x": 1}}], tmp_path / "bad2.csv")


def test_compare_numeric_and_relative_diffs() -> None:
    base = presets()["wet_500nm_1100c"]
    result_a = run_recipe(base)
    slower = replace(base, oxidation_steps=(replace(base.oxidation_steps[0], time_h=0.8),))
    result_b = run_recipe(slower)
    diff = compare(result_a, result_b)
    assert diff["identical"] is False
    assert "oxidation.final_thickness_nm" in diff["changed"]
    entry = diff["differences"]["oxidation.final_thickness_nm"]
    value_a = result_a["outputs"]["oxidation"]["final_thickness_nm"]
    value_b = result_b["outputs"]["oxidation"]["final_thickness_nm"]
    assert entry["a"] == value_a
    assert entry["b"] == value_b
    assert entry["diff"] == pytest.approx(value_b - value_a)
    assert entry["relative_diff"] == pytest.approx((value_b - value_a) / abs(value_a))
    assert diff["max_abs_diff"] >= abs(entry["diff"])
    assert diff["a"]["version"] == VERSION
    assert diff["b"]["timestamp_utc"] == result_b["timestamp_utc"]

    same = compare(result_a, run_recipe(base))
    assert same["identical"] is True
    assert same["changed"] == []
    assert same["max_abs_diff"] == 0.0
    assert all(item["diff"] == 0.0 for item in same["differences"].values())

    different_structure = compare(
        run_recipe(presets()["dry_100nm_1000c"]),
        run_recipe(presets()["deck05_boron"]),
    )
    assert different_structure["identical"] is False
    missing_entry = different_structure["differences"]["oxidation.final_thickness_nm"]
    assert missing_entry["a"] is not None
    assert missing_entry["b"] is None
    assert missing_entry["diff"] is None
    assert missing_entry["relative_diff"] is None

    with pytest.raises(ValueError, match="outputs"):
        compare({"outputs": None}, {"outputs": {}})
    with pytest.raises(ValueError, match="run_recipe"):
        compare({}, {})


def test_flatten_outputs_excludes_text_and_none() -> None:
    flat = flatten_outputs(run_recipe(presets()["deck05_boron"]))
    assert "drivein.junction_depth_nm" in flat
    assert "predeposition.dose_cm2" in flat
    assert "thermal_budget.sqrt_dt_nm" in flat
    assert "drivein.source" not in flat
    assert "oxidation" not in flat


def test_100_point_sweep_timing_bound() -> None:
    recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    values = [900.0 + 300.0 * index / 99.0 for index in range(100)]
    start = time.perf_counter()
    rows = sweep(recipe, "oxidation_temperature_c", values)
    elapsed = time.perf_counter() - start
    assert len(rows) == 100
    assert rows[0]["value"] == 900.0
    assert rows[-1]["value"] == 1200.0
    thickness = [row["oxidation.final_thickness_nm"] for row in rows]
    assert thickness == sorted(thickness)
    assert elapsed < 1.0


def test_study_module_does_not_import_matplotlib() -> None:
    source = Path(study.__file__).read_text(encoding="utf-8").lower()
    assert "matplotlib" not in source
    assert "tkinter" not in source
