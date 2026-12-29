"""Headless tests for saved runs and reproducible study bundles (Phase 3)."""

from __future__ import annotations

import hashlib
import json
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

import fabsim
from fabsim import cli
from fabsim.bundle import (
    BUNDLE_KIND,
    create_bundle,
    export_sweep_plot,
    open_bundle,
    verify_bundle,
)
from fabsim.recipe import (
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)
from fabsim.study import (
    compare_saved_runs,
    default_runs_dir,
    list_runs,
    load_run,
    run_recipe,
    save_run,
    sweep,
)


def _mixed_recipe() -> Recipe:
    return Recipe(
        name="mixed_study",
        oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
        predeposition=Predeposition("B", 950.0, 900.0, 1.0e20),
        drivein=DriveIn(1150.0, 7200.0),
        background_cm3=5.0e15,
        orientation="111",
        rate_model="table",
    )


def _tamper_member(source: Path, target: Path, member: str, replacement: bytes) -> Path:
    with zipfile.ZipFile(source) as reader:
        members = {name: reader.read(name) for name in reader.namelist()}
    members[member] = replacement
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as writer:
        for name in sorted(members):
            writer.writestr(name, members[name])
    return target


def test_saved_run_save_list_load_and_compare(tmp_path: Path) -> None:
    store = tmp_path / "runs"
    base = presets()["wet_500nm_1100c"]
    changed = replace(
        base,
        oxidation_steps=(replace(base.oxidation_steps[0], time_h=0.8),),
    )
    first = save_run(base, store_dir=store)
    second = save_run(changed, store_dir=store)
    assert first.exists() and second.exists()
    assert first.parent == store

    entries = list_runs(store)
    assert len(entries) == 2
    assert {entry["recipe_name"] for entry in entries} == {"wet_500nm_1100c"}
    assert all(entry["summary"].endswith("nm oxide") for entry in entries)
    assert entries[0]["saved_utc"] >= entries[1]["saved_utc"]

    document = load_run(first)
    assert document["kind"] == "fabsim.saved_run"
    assert document["recipe"] == base.to_dict()
    assert document["result"]["outputs"]["oxidation"]["final_thickness_nm"] == pytest.approx(
        500.0, abs=0.05
    )
    provenance = document["provenance"]
    assert provenance["version"] == fabsim.__version__
    assert provenance["model"]
    assert provenance["sources"]
    assert provenance["timestamp_utc"] == document["result"]["timestamp_utc"]

    diff = compare_saved_runs(first, second)
    assert diff["identical"] is False
    assert "oxidation.final_thickness_nm" in diff["changed"]
    entry = diff["differences"]["oxidation.final_thickness_nm"]
    assert entry["relative_diff"] is not None
    assert entry["relative_diff"] > 0.0


def test_load_run_accepts_plain_result_and_recipe_files(tmp_path: Path) -> None:
    recipe = presets()["dry_100nm_1000c"]
    recipe_path = recipe.save(tmp_path / "recipe.json")
    from_recipe = load_run(recipe_path)
    assert from_recipe["recipe"] == recipe.to_dict()
    assert from_recipe["result"]["outputs"]["oxidation"]["final_thickness_nm"] == pytest.approx(
        100.0, abs=0.01
    )

    result = run_recipe(recipe)
    result_path = tmp_path / "result.json"
    result_path.write_text(json.dumps(result), encoding="utf-8")
    from_result = load_run(result_path)
    assert from_result["recipe"] == recipe.to_dict()
    assert from_result["result"]["timestamp_utc"] == result["timestamp_utc"]


def test_default_runs_dir_uses_xdg_and_falls_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    expected = tmp_path / "xdg" / "fabsim" / "runs"
    if not str(expected).startswith(str(tmp_path)):
        pytest.skip("XDG layout only on Linux")
    import sys

    if not sys.platform.startswith("linux"):
        pytest.skip("XDG layout only on Linux")
    assert default_runs_dir() == expected

    # A file where the config directory should be forces the home fallback.
    blocker = tmp_path / "blocked"
    blocker.write_text("not a directory", encoding="utf-8")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(blocker))
    monkeypatch.setattr(
        Path, "home", classmethod(lambda cls: tmp_path / "home")
    )
    assert default_runs_dir() == tmp_path / "home" / ".fabsim" / "runs"


def test_bundle_cli_round_trip_and_manifest_hashes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe = _mixed_recipe()
    recipe_path = recipe.save(tmp_path / "recipe.json")
    bundle_path = tmp_path / "study.zip"
    status = cli.main(
        [
            "bundle",
            str(recipe_path),
            "--sweep",
            "oxidation_time_h:0.5:1.5:3",
            "--out",
            str(bundle_path),
            "--json",
        ]
    )
    assert status == 0
    created = json.loads(capsys.readouterr().out)
    assert created["kind"] == BUNDLE_KIND
    assert created["version"] == fabsim.__version__
    assert created["timestamp_utc"].endswith("Z")
    assert created["inputs"]["recipe"]["name"] == "mixed_study"
    assert created["inputs"]["sweep"]["target"] == "oxidation_time_h"
    assert created["inputs"]["sweep"]["steps"] == 3
    assert created["row_count"] == 3
    assert created["model"]["description"]
    assert created["sources"]
    assert bundle_path.exists() and bundle_path.stat().st_size > 0

    with zipfile.ZipFile(bundle_path) as archive:
        names = set(archive.namelist())
        assert {
            "recipe.json",
            "manifest.json",
            "sweep.csv",
            "report.txt",
            "figures/oxidation.png",
            "figures/oxidation.pdf",
            "figures/profile.png",
            "figures/profile.pdf",
            "figures/sweep.png",
            "figures/sweep.pdf",
        } <= names
        assert len(archive.read("sweep.csv").decode().splitlines()) == 4
        entries = created["files"]
        assert {entry["path"] for entry in entries} == names - {"manifest.json"}
        for entry in entries:
            data = archive.read(entry["path"])
            assert entry["bytes"] == len(data)
            assert entry["sha256"] == hashlib.sha256(data).hexdigest()

    status = cli.main(["open-bundle", str(bundle_path), "--json"])
    assert status == 0
    reopened = json.loads(capsys.readouterr().out)
    assert reopened == created

    status = cli.main(["open-bundle", str(bundle_path)])
    assert status == 0
    summary = capsys.readouterr().out
    assert "read-only, hashes verified" in summary
    assert "mixed_study" in summary
    assert "Recipe: mixed_study" in summary


def test_bundle_deterministic_apart_from_timestamp(tmp_path: Path) -> None:
    recipe = _mixed_recipe()
    first = create_bundle(
        recipe,
        tmp_path / "a.zip",
        sweep="oxidation_time_h:0.5:1.5:3",
        timestamp_utc="2026-12-29T00:00:00.000000Z",
    )
    second = create_bundle(
        recipe,
        tmp_path / "b.zip",
        sweep="oxidation_time_h:0.5:1.5:3",
        timestamp_utc="2026-12-29T00:00:00.000000Z",
    )
    assert first.read_bytes() == second.read_bytes()

    third = create_bundle(
        recipe,
        tmp_path / "c.zip",
        sweep="oxidation_time_h:0.5:1.5:3",
        timestamp_utc="2026-12-30T12:34:56.000000Z",
    )
    with zipfile.ZipFile(first) as a, zipfile.ZipFile(third) as c:
        assert set(a.namelist()) == set(c.namelist())
        for name in a.namelist():
            if name == "manifest.json":
                assert a.read(name) != c.read(name)
            else:
                assert a.read(name) == c.read(name), name
        manifest_a = json.loads(a.read("manifest.json"))
        manifest_c = json.loads(c.read("manifest.json"))
        assert manifest_a["timestamp_utc"] != manifest_c["timestamp_utc"]
        manifest_a.pop("timestamp_utc")
        manifest_c.pop("timestamp_utc")
        assert manifest_a == manifest_c


def test_bundle_manifest_hash_failure_is_rejected(tmp_path: Path) -> None:
    recipe = presets()["dry_100nm_1000c"]
    bundle = create_bundle(
        recipe,
        tmp_path / "bundle.zip",
        sweep="oxidation_time_h:1:3:3",
    )
    tampered = _tamper_member(
        bundle,
        tmp_path / "tampered.zip",
        "recipe.json",
        b'{"tampered": true}\n',
    )
    with pytest.raises(ValueError, match="hash mismatch for recipe.json"):
        verify_bundle(tampered)
    with pytest.raises(ValueError, match="hash mismatch for recipe.json"):
        open_bundle(tampered)

    missing = tmp_path / "missing.zip"
    with zipfile.ZipFile(bundle) as reader:
        members = {
            name: reader.read(name)
            for name in reader.namelist()
            if name != "report.txt"
        }
    with zipfile.ZipFile(missing, "w", compression=zipfile.ZIP_DEFLATED) as writer:
        for name in sorted(members):
            writer.writestr(name, members[name])
    with pytest.raises(ValueError, match="missing member report.txt"):
        open_bundle(missing)


def test_bundle_rejects_member_absent_from_manifest(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe = presets()["dry_100nm_1000c"]
    bundle = create_bundle(
        recipe,
        tmp_path / "bundle.zip",
        sweep="oxidation_time_h:1:3:3",
    )
    extra = tmp_path / "extra_member.zip"
    with zipfile.ZipFile(bundle) as reader:
        members = {name: reader.read(name) for name in reader.namelist()}
    members["evil.txt"] = b"not in the manifest\n"
    with zipfile.ZipFile(extra, "w", compression=zipfile.ZIP_DEFLATED) as writer:
        for name in sorted(members):
            writer.writestr(name, members[name])
    with pytest.raises(ValueError, match="absent from manifest.json: evil.txt"):
        verify_bundle(extra)
    with pytest.raises(ValueError, match="absent from manifest.json: evil.txt"):
        open_bundle(extra)
    status = cli.main(["open-bundle", str(extra)])
    assert status == 2
    captured = capsys.readouterr()
    assert "absent from manifest.json: evil.txt" in captured.err


def test_cli_open_bundle_rejects_tampered_member(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    recipe = presets()["dry_100nm_1000c"]
    bundle = create_bundle(
        recipe,
        tmp_path / "bundle.zip",
        sweep="oxidation_time_h:1:3:3",
    )
    tampered = _tamper_member(
        bundle,
        tmp_path / "tampered.zip",
        "sweep.csv",
        b"tampered\n",
    )
    status = cli.main(["open-bundle", str(tampered)])
    assert status == 2
    captured = capsys.readouterr()
    assert "hash mismatch for sweep.csv" in captured.err


def test_open_bundle_is_verified_and_read_only(tmp_path: Path) -> None:
    recipe = _mixed_recipe()
    bundle_path = create_bundle(
        recipe,
        tmp_path / "bundle.zip",
        sweep="oxidation_time_h:0.5:1.5:3",
    )
    opened = open_bundle(bundle_path)
    assert opened["verified"] is True
    assert opened["read_only"] is True
    assert isinstance(opened["recipe"], Recipe)
    assert opened["recipe"].to_dict() == recipe.to_dict()
    assert "Recipe: mixed_study" in opened["report_text"]
    assert len(opened["sweep_rows"]) == 3
    assert opened["sweep_rows"][0]["target"] == "oxidation_time_h"
    assert "manifest.json" in opened["file_names"]


def test_export_sweep_plot_writes_png_and_pdf(tmp_path: Path) -> None:
    recipe = presets()["dry_100nm_1000c"]
    rows = sweep(recipe, "oxidation_time_h", [1.0, 2.0, 3.0])
    png = export_sweep_plot(rows, "oxidation_time_h", tmp_path / "sweep.png")
    pdf = export_sweep_plot(rows, "oxidation_time_h", tmp_path / "sweep.pdf")
    assert png.exists() and png.stat().st_size > 0
    assert pdf.exists() and pdf.read_bytes().startswith(b"%PDF")
    if png.suffix.lower() == ".png":
        assert png.read_bytes().startswith(b"\x89PNG")
    again = export_sweep_plot(rows, "oxidation_time_h", tmp_path / "again.png")
    assert again.read_bytes() == png.read_bytes()
