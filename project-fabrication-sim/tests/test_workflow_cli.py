"""Tests for the Phase 1B CLI workflow: run, sweep, compare, presets, parity."""

from __future__ import annotations

import json
import math
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

import fabsim
import fabsim.gui as gui
from fabsim.cli import main
from fabsim.gui import StepRow, build_recipe, run_gui_recipe
from fabsim.recipe import (
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)
from fabsim.study import flatten_outputs, run_recipe, sweep


def _max_numeric_diff(a: Any, b: Any) -> float:
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return math.inf
        return max((_max_numeric_diff(a[key], b[key]) for key in a), default=0.0)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return math.inf
        return max(
            (_max_numeric_diff(x, y) for x, y in zip(a, b)), default=0.0
        )
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a == b else math.inf
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b))
    return 0.0 if a == b else math.inf


def test_json_round_trip_all_presets_to_1e9(tmp_path: Path) -> None:
    for name, recipe in presets().items():
        path = recipe.save(tmp_path / f"{name}.json")
        loaded = Recipe.load(path)
        assert loaded == recipe
        assert _max_numeric_diff(recipe.to_dict(), loaded.to_dict()) <= 1e-9
        result = run_recipe(loaded)
        assert _max_numeric_diff(result["inputs"], recipe.to_dict()) <= 1e-9
        assert result["inputs"]["schema_version"] == 1

    custom = Recipe(
        name="custom_mixed",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=Predeposition("P", 950.0, 900.0, 1.0e20),
        drivein=DriveIn(1150.0, 7200.0),
        background_cm3=5.0e15,
        orientation="111",
        rate_model="arrhenius",
        initial_oxide_nm=0.0,
        tau_override_h=None,
    )
    path = custom.save(tmp_path / "custom.json")
    assert _max_numeric_diff(custom.to_dict(), Recipe.load(path).to_dict()) <= 1e-9


def test_cli_presets_list_and_export(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main(["presets"])
    out = capsys.readouterr().out
    assert rc == 0
    for key in ("dry_100nm_1000c", "wet_500nm_1100c", "deck05_boron"):
        assert key in out

    rc = main(["presets", "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert set(payload) == {"dry_100nm_1000c", "wet_500nm_1100c", "deck05_boron"}
    assert payload["dry_100nm_1000c"]["schema_version"] == 1

    target = tmp_path / "dry.json"
    rc = main(["presets", "dry_100nm_1000c", "--out", str(target)])
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    assert target.exists()
    assert Recipe.load(target) == presets()["dry_100nm_1000c"]

    rc = main(["presets", "missing"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "unknown preset" in captured.err


def test_cli_run_json_out_and_text(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe_path = presets()["dry_100nm_1000c"].save(tmp_path / "dry.json")
    out_path = tmp_path / "out" / "result.json"

    rc = main(["run", str(recipe_path), "--json", "--out", str(out_path)])
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    printed = json.loads(captured.out)
    written = json.loads(out_path.read_text(encoding="utf-8"))
    assert printed == written
    assert printed["version"] == fabsim.__version__
    assert printed["timestamp_utc"].endswith("Z")
    parsed = datetime.fromisoformat(
        printed["timestamp_utc"].replace("Z", "+00:00")
    )
    assert parsed.tzinfo == timezone.utc
    assert parsed.utcoffset() == timedelta(0)
    assert printed["rate_model"] == "table"
    assert printed["inputs"] == presets()["dry_100nm_1000c"].to_dict()
    oxidation = printed["outputs"]["oxidation"]
    assert oxidation["final_thickness_nm"] == pytest.approx(100.0, abs=0.01)
    assert oxidation["total_time_h"] == pytest.approx(2.8539)
    assert printed["outputs"]["predeposition"] is None
    assert printed["outputs"]["drivein"] is None

    rc = main(["run", str(recipe_path)])
    text = capsys.readouterr().out
    assert rc == 0
    assert "Recipe: dry_100nm_1000c" in text
    assert "Oxidation final thickness" in text
    assert "D04 s13 Table 2" in text
    assert "Predeposition: none" in text


def test_cli_run_deck05_text_and_plot(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe_path = presets()["deck05_boron"].save(tmp_path / "deck.json")
    rc = main(["run", str(recipe_path)])
    text = capsys.readouterr().out
    assert rc == 0
    assert "Predeposition: B at 900 C for 600 s" in text
    assert "Drive-in: B at 1100 C for 3600 s" in text
    assert "Thermal budget: B" in text

    png = tmp_path / "profile.png"
    rc = main(
        [
            "plot",
            str(recipe_path),
            "--kind",
            "profile",
            "--out",
            str(png),
            "--samples",
            "20",
        ]
    )
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    assert png.exists() and png.stat().st_size > 0
    assert "Wrote profile plot" in captured.out

    dry_path = presets()["dry_100nm_1000c"].save(tmp_path / "dry.json")
    pdf = tmp_path / "oxidation.pdf"
    rc = main(["plot", str(dry_path), "--kind", "oxidation", "--out", str(pdf)])
    assert rc == 0
    assert pdf.exists() and pdf.stat().st_size > 0


def test_cli_sweep_writes_csv_and_manifest(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe_path = presets()["dry_100nm_1000c"].save(tmp_path / "dry.json")
    out_dir = tmp_path / "sweep_out"
    rc = main(
        [
            "sweep",
            str(recipe_path),
            "--sweep",
            "oxidation_time_h:0.5:1.5:5",
            "--out",
            str(out_dir),
        ]
    )
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    assert "Rows: 5" in captured.out
    csv_path = out_dir / "sweep.csv"
    manifest_path = out_dir / "manifest.json"
    assert csv_path.exists() and manifest_path.exists()
    lines = csv_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 6
    assert "oxidation.final_thickness_nm" in lines[0]

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["version"] == fabsim.__version__
    assert manifest["schema_version"] == 1
    assert manifest["timestamp_utc"].endswith("Z")
    assert manifest["inputs"]["recipe"] == presets()["dry_100nm_1000c"].to_dict()
    sweep_block = manifest["inputs"]["sweep"]
    assert sweep_block["target"] == "oxidation_time_h"
    assert sweep_block["steps"] == 5
    assert sweep_block["start"] == pytest.approx(0.5)
    assert sweep_block["stop"] == pytest.approx(1.5)
    assert len(sweep_block["values"]) == 5
    assert manifest["model"]["rate_model"] == "table"
    assert "Deal-Grove" in manifest["model"]["description"]
    assert manifest["sources"]
    assert any("D04 s13 Table 2" in source for source in manifest["sources"])
    assert manifest["row_count"] == 5
    assert manifest["files"] == ["sweep.csv", "manifest.json"]
    assert "value" in manifest["columns"]


def test_cli_sweep_export_golden_diff(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe_path = presets()["wet_500nm_1100c"].save(tmp_path / "wet.json")
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    for out_dir in (dir_a, dir_b):
        rc = main(
            [
                "sweep",
                str(recipe_path),
                "--sweep",
                "oxidation_time_h:0.2:0.5:2",
                "--out",
                str(out_dir),
            ]
        )
        assert rc == 0, capsys.readouterr().err

    expected_csv = (
        "oxidation.final_thickness_nm,oxidation.legs.0.A_um,"
        "oxidation.legs.0.B_um2_per_h,oxidation.legs.0.elapsed_h,"
        "oxidation.legs.0.start_thickness_nm,oxidation.legs.0.tau_h,"
        "oxidation.legs.0.temperature_c,oxidation.legs.0.thickness_nm,"
        "oxidation.legs.0.time_h,oxidation.total_time_h,"
        "oxidation.total_time_s,target,value\n"
        "240.07219432608196,0.1848,0.51,0.2,0.0,0.0,1100.0,"
        "240.07219432608196,0.2,0.2,720.0,oxidation_time_h,0.2\n"
        "420.95928938707243,0.1848,0.51,0.5,0.0,0.0,1100.0,"
        "420.95928938707243,0.5,0.5,1800.0,oxidation_time_h,0.5\n"
    )
    csv_a = (dir_a / "sweep.csv").read_text(encoding="utf-8")
    csv_b = (dir_b / "sweep.csv").read_text(encoding="utf-8")
    assert csv_a == expected_csv
    assert csv_a == csv_b

    manifest_a = json.loads((dir_a / "manifest.json").read_text(encoding="utf-8"))
    manifest_b = json.loads((dir_b / "manifest.json").read_text(encoding="utf-8"))
    manifest_a.pop("timestamp_utc")
    manifest_b.pop("timestamp_utc")
    assert manifest_a == manifest_b
    assert manifest_a["row_count"] == 2
    assert manifest_a["inputs"]["sweep"]["values"] == [0.2, 0.5]


def test_cli_compare_recipes_and_run_results(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = presets()["wet_500nm_1100c"]
    changed = replace(
        base,
        oxidation_steps=(replace(base.oxidation_steps[0], time_h=0.8),),
    )
    a_path = base.save(tmp_path / "a.json")
    b_path = changed.save(tmp_path / "b.json")
    run_a_path = tmp_path / "run_a.json"
    assert main(["run", str(a_path), "--json", "--out", str(run_a_path)]) == 0
    capsys.readouterr()

    rc = main(["compare", str(a_path), str(b_path), "--json"])
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    diff = json.loads(captured.out)
    assert diff["identical"] is False
    assert "oxidation.final_thickness_nm" in diff["changed"]
    entry = diff["differences"]["oxidation.final_thickness_nm"]
    assert entry["a"] == pytest.approx(500.01181622246526)
    assert entry["b"] == pytest.approx(552.9973659692143)
    assert entry["diff"] == pytest.approx(52.985549746749086)
    assert entry["relative_diff"] == pytest.approx(0.10596859519650782)
    assert diff["max_abs_diff"] > 0

    out_path = tmp_path / "diff.json"
    rc = main(
        ["compare", str(a_path), str(run_a_path), "--json", "--out", str(out_path)]
    )
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    same = json.loads(captured.out)
    assert same == json.loads(out_path.read_text(encoding="utf-8"))
    assert same["identical"] is True

    rc = main(["compare", str(a_path), str(b_path)])
    text = capsys.readouterr().out
    assert rc == 0
    assert "Compare A vs B" in text
    assert "Identical: False" in text
    assert "oxidation.final_thickness_nm" in text


def test_cli_workflow_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    rc = main(["run", str(bad)])
    captured = capsys.readouterr()
    assert rc == 2
    assert "error:" in captured.err

    dry_path = presets()["dry_100nm_1000c"].save(tmp_path / "dry.json")
    rc = main(
        [
            "sweep",
            str(dry_path),
            "--sweep",
            "nonsense:1:2:3",
            "--out",
            str(tmp_path / "out"),
        ]
    )
    captured = capsys.readouterr()
    assert rc == 2
    assert "unknown sweep target" in captured.err

    rc = main(
        [
            "sweep",
            str(dry_path),
            "--sweep",
            "oxidation_time_h:0.2:0.5:0",
            "--out",
            str(tmp_path / "out2"),
        ]
    )
    captured = capsys.readouterr()
    assert rc == 2
    assert "at least 1" in captured.err

    rc = main(["compare", str(dry_path), str(bad)])
    captured = capsys.readouterr()
    assert rc == 2
    assert "error:" in captured.err


PARITY_CASES: list[tuple[str, Recipe]] = [
    ("preset_dry", presets()["dry_100nm_1000c"]),
    ("preset_wet", presets()["wet_500nm_1100c"]),
    ("preset_deck05", presets()["deck05_boron"]),
    (
        "dry_1000_1h_table",
        Recipe(
            name="dry_1000_1h_table",
            oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
        ),
    ),
    (
        "wet_1100_0p5h_111_table",
        Recipe(
            name="wet_1100_0p5h_111_table",
            oxidation_steps=(OxidationLeg("wet", 1100.0, 0.5),),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
            orientation="111",
        ),
    ),
    (
        "untabulated_dry_1050_1h_arrhenius",
        Recipe(
            name="untabulated_dry_1050_1h_arrhenius",
            oxidation_steps=(OxidationLeg("dry", 1050.0, 1.0),),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
            rate_model="arrhenius",
        ),
    ),
    (
        "untabulated_wet_1050_1h_111_arrhenius",
        Recipe(
            name="untabulated_wet_1050_1h_111_arrhenius",
            oxidation_steps=(OxidationLeg("wet", 1050.0, 1.0),),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
            orientation="111",
            rate_model="arrhenius",
        ),
    ),
    (
        "multi_leg_table",
        Recipe(
            name="multi_leg_table",
            oxidation_steps=(
                OxidationLeg("wet", 920.0, 1.0),
                OxidationLeg("dry", 1000.0, 1.0),
            ),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
        ),
    ),
    (
        "multi_leg_arrhenius_untabulated",
        Recipe(
            name="multi_leg_arrhenius_untabulated",
            oxidation_steps=(
                OxidationLeg("dry", 1050.0, 1.0),
                OxidationLeg("wet", 920.0, 1.0),
            ),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
            rate_model="arrhenius",
        ),
    ),
    (
        "mixed_all_sections",
        Recipe(
            name="mixed_all_sections",
            oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
            predeposition=Predeposition("B", 950.0, 900.0, 1.0e20),
            drivein=DriveIn(1150.0, 7200.0),
            background_cm3=5.0e15,
            orientation="111",
            rate_model="table",
        ),
    ),
]


def _gui_recipe_from(recipe: Recipe) -> Recipe:
    return build_recipe(
        name=recipe.name,
        oxidation_steps=tuple(
            StepRow(leg.ambient, leg.temperature_c, leg.time_h)
            for leg in recipe.oxidation_steps
        ),
        predeposition=recipe.predeposition,
        drivein=recipe.drivein,
        background_cm3=recipe.background_cm3,
        orientation=recipe.orientation,
        rate_model=recipe.rate_model,
        initial_oxide_nm=recipe.initial_oxide_nm,
        tau_override_h=recipe.tau_override_h,
    )


@pytest.mark.parametrize(
    ("case", "recipe"),
    PARITY_CASES,
    ids=[case for case, _ in PARITY_CASES],
)
def test_cli_and_gui_recipe_parity(
    case: str,
    recipe: Recipe,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = recipe.save(tmp_path / f"{case}.json")
    rc = main(["run", str(path), "--json"])
    captured = capsys.readouterr()
    assert rc == 0, captured.err
    cli_result = json.loads(captured.out)
    gui_result = run_gui_recipe(_gui_recipe_from(recipe))
    assert cli_result["inputs"] == gui_result["inputs"]
    flat_cli = flatten_outputs(cli_result)
    flat_gui = flatten_outputs(gui_result)
    assert set(flat_cli) == set(flat_gui)
    for key in flat_cli:
        assert flat_cli[key] == pytest.approx(flat_gui[key], rel=1e-12, abs=1e-12), key


def test_100_point_sweep_benchmark_under_one_second() -> None:
    recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    values = [900.0 + 300.0 * index / 99.0 for index in range(100)]
    start = time.perf_counter()
    rows = sweep(recipe, "oxidation_temperature_c", values)
    elapsed = time.perf_counter() - start
    assert len(rows) == 100
    assert elapsed < 1.0
