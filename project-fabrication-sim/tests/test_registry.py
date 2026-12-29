"""Tests for the fabsim model and constant registry, CLI views and plugins."""

from __future__ import annotations

import importlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import pytest

from fabsim import (
    ARRHENIUS_TABLE,
    CITATIONS,
    DIFFUSIVITY_TABLE,
    KELVIN_OFFSET,
    K_B_EV_PER_K,
    ORIENTATION_FACTOR_100,
    RATE_TABLE,
    Citation,
    ConstantEntry,
    ModelEntry,
    OxidationStep,
    Registry,
    build_registry,
    diffusivity,
    drivein,
    flatten_outputs,
    get_constant,
    get_model,
    list_constants,
    list_models,
    lookup_constants,
    oxidize_step,
    predeposition,
    presets,
    registry_to_dict,
    run_oxidation_sequence,
    run_recipe,
    thermal_budget,
)
from fabsim.cli import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REFERENCES_PATH = PROJECT_ROOT / "references.md"

# Every constants.md section 1.1-1.4 row mapped to its registry entry:
# name -> (value, units, primary citation key).
EXPECTED_CONSTANTS: dict[str, tuple[object, str, str]] = {
    # 1.1 Universal constants.
    "boltzmann_ev_per_k": (8.62e-5, "eV/K", "DECK05"),
    "kelvin_offset": (273.15, "K", "ICW4"),
    "boltzmann_si": (1.380649e-23, "J/K", "SI_DEF"),
    # 1.2 Deal-Grove Arrhenius rows (D04 s16 Table 6.2).
    "oxidation_arrhenius_dry_C1": (7.72e2, "um^2/h", "DECK04"),
    "oxidation_arrhenius_dry_E1": (1.23, "eV", "DECK04"),
    "oxidation_arrhenius_dry_C2": (6.23e6, "um/h", "DECK04"),
    "oxidation_arrhenius_dry_E2": (2.0, "eV", "DECK04"),
    "oxidation_arrhenius_wet_C1": (3.86e2, "um^2/h", "DECK04"),
    "oxidation_arrhenius_wet_E1": (0.78, "eV", "DECK04"),
    "oxidation_arrhenius_wet_C2": (1.63e8, "um/h", "DECK04"),
    "oxidation_arrhenius_wet_E2": (2.05, "eV", "DECK04"),
    "oxidation_arrhenius_wet_o2_C1": (2.14e2, "um^2/h", "DECK04"),
    "oxidation_arrhenius_wet_o2_E1": (0.71, "eV", "DECK04"),
    "oxidation_arrhenius_wet_o2_C2": (8.95e7, "um/h", "DECK04"),
    "oxidation_arrhenius_wet_o2_E2": (2.05, "eV", "DECK04"),
    # 1.2 / 3.2 Tabulated Deal-Grove rows (D04 s13 Tables 1-2).
    "oxidation_table_dry_1200C_A111": (0.040, "um", "DECK04"),
    "oxidation_table_dry_1200C_B": (0.045, "um^2/h", "DECK04"),
    "oxidation_table_dry_1200C_tau": (0.027, "h", "DECK04"),
    "oxidation_table_dry_1100C_A111": (0.090, "um", "DECK04"),
    "oxidation_table_dry_1100C_B": (0.027, "um^2/h", "DECK04"),
    "oxidation_table_dry_1100C_tau": (0.067, "h", "DECK04"),
    "oxidation_table_dry_1000C_A111": (0.165, "um", "DECK04"),
    "oxidation_table_dry_1000C_B": (0.0117, "um^2/h", "DECK04"),
    "oxidation_table_dry_1000C_tau": (0.37, "h", "DECK04"),
    "oxidation_table_dry_920C_A111": (0.235, "um", "DECK04"),
    "oxidation_table_dry_920C_B": (0.0049, "um^2/h", "DECK04"),
    "oxidation_table_dry_920C_tau": (1.40, "h", "DECK04"),
    "oxidation_table_dry_800C_A111": (0.370, "um", "DECK04"),
    "oxidation_table_dry_800C_B": (0.0011, "um^2/h", "DECK04"),
    "oxidation_table_dry_800C_tau": (9.0, "h", "DECK04"),
    "oxidation_table_dry_700C_tau": (81.0, "h", "DECK04"),
    "oxidation_table_wet_1200C_A111": (0.05, "um", "DECK04"),
    "oxidation_table_wet_1200C_B": (0.720, "um^2/h", "DECK04"),
    "oxidation_table_wet_1200C_tau": (0.0, "h", "DECK04"),
    "oxidation_table_wet_1100C_A111": (0.11, "um", "DECK04"),
    "oxidation_table_wet_1100C_B": (0.510, "um^2/h", "DECK04"),
    "oxidation_table_wet_1100C_tau": (0.0, "h", "DECK04"),
    "oxidation_table_wet_1000C_A111": (0.226, "um", "DECK04"),
    "oxidation_table_wet_1000C_B": (0.287, "um^2/h", "DECK04"),
    "oxidation_table_wet_1000C_tau": (0.0, "h", "DECK04"),
    "oxidation_table_wet_920C_A111": (0.50, "um", "DECK04"),
    "oxidation_table_wet_920C_B": (0.203, "um^2/h", "DECK04"),
    "oxidation_table_wet_920C_tau": (0.0, "h", "DECK04"),
    # 1.2 Orientation and silicon-consumption fractions.
    "orientation_factor_111_100": (1.68, "dimensionless", "DECK04"),
    "orientation_factor_110_100": (1.45, "dimensionless", "DECK04"),
    "orientation_ratio_A100_A111": (1.68, "dimensionless", "DECK04"),
    "silicon_consumed_fraction": (0.44, "fraction of x_ox", "DECK04"),
    "oxide_above_interface_fraction": (0.56, "fraction of x_ox", "DECK04"),
    # 1.3 Dopant diffusivity rows (D05 s20; Plummer Table 7.3).
    "diffusion_B_D0": (1.0, "cm^2/s", "DECK05"),
    "diffusion_B_Ea": (3.5, "eV", "DECK05"),
    "diffusion_P_D0": (4.70, "cm^2/s", "DECK05"),
    "diffusion_P_Ea": (3.68, "eV", "DECK05"),
    "diffusion_As_D0": (9.17, "cm^2/s", "DECK05"),
    "diffusion_As_Ea": (3.99, "eV", "DECK05"),
    "diffusion_intrinsic_carrier_reference": (None, "cm^-3", "DECK05"),
    # 1.3 Solid solubility C_s table (Plummer Fig. 7.4).
    "diffusion_Cs_B_800C": (7.00e19, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_B_900C": (1.20e20, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_B_1000C": (2.00e20, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_B_1100C": (2.70e20, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_B_1200C": (2.70e20, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_P_900C": (7.00e20, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_P_1000C": (1.20e21, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_P_1100C": (1.30e21, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_P_1200C": (1.50e21, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_As_1100C": (2.00e21, "atoms/cm^3", "PLUMMER"),
    "diffusion_Cs_As_1200C": (2.00e21, "atoms/cm^3", "PLUMMER"),
    # 1.4 Oxide properties for report prose only.
    "oxide_relative_permittivity": (3.9, "dimensionless", "DECK04"),
    "oxide_breakdown_field": ("1-1.5e7", "V/cm", "DECK04"),
    "oxide_refractive_index": (1.46, "dimensionless", "DECK04"),
    "oxide_density_dry": (2.25, "g/cm^3", "DECK04"),
    "oxide_density_wet": (2.15, "g/cm^3", "DECK04"),
}


def _approx(expected: float) -> pytest.Approx:
    return pytest.approx(expected, rel=1e-12, abs=0.0)


def test_every_constant_has_units_validity_assumptions_and_source() -> None:
    registry = build_registry(load_entry_points=False)
    assert len(registry.constants) == len(EXPECTED_CONSTANTS) == 71
    for entry in registry.list_constants():
        assert entry.name
        assert entry.units
        assert entry.validity
        assert entry.assumptions and all(entry.assumptions)
        assert entry.source
        assert any(
            key in entry.source for key in ("D04", "D05", "Plummer", "ICW4", "SI")
        ), entry.name
        assert entry.citation_keys
        for key in entry.citation_keys:
            assert key in registry.citations
            citation = registry.citations[key]
            assert citation.key == key
            assert citation.citation
            assert citation.doi_or_url
            assert citation.checked
        if isinstance(entry.value, float):
            assert math.isfinite(entry.value)
        else:
            assert entry.value is None or isinstance(entry.value, str)


def test_every_model_has_metadata_and_resolves_constants() -> None:
    registry = build_registry(load_entry_points=False)
    assert len(registry.models) == 7
    for entry in registry.list_models():
        assert entry.name
        assert entry.title
        assert entry.equation
        assert entry.units and all(entry.units.values())
        assert entry.validity
        assert entry.assumptions and all(entry.assumptions)
        assert entry.source
        assert entry.citation_keys
        for key in entry.citation_keys:
            assert key in registry.citations
        for name in entry.constants:
            assert name in registry.constants, (entry.name, name)


def test_registry_marks_tabulated_110_and_alternatives_not_implemented() -> None:
    factor_110 = get_constant("orientation_factor_110_100", include_plugins=False)
    assert factor_110.value == 1.45
    assert factor_110.implemented is False
    assert any("not implemented" in line for line in factor_110.assumptions)
    assert lookup_constants("dry", 1000.0, "100").orientation == "100"
    with pytest.raises(ValueError):
        lookup_constants("dry", 1000.0, "110")

    for name in (
        "orientation_factor_110_100",
        "oxidation_arrhenius_wet_o2_C1",
        "oxidation_arrhenius_wet_o2_E1",
        "oxidation_arrhenius_wet_o2_C2",
        "oxidation_arrhenius_wet_o2_E2",
        "boltzmann_si",
        "diffusion_intrinsic_carrier_reference",
        "oxide_relative_permittivity",
        "oxide_breakdown_field",
        "oxide_refractive_index",
        "oxide_density_dry",
        "oxide_density_wet",
    ):
        assert get_constant(name, include_plugins=False).implemented is False
    assert get_model("solid_solubility_reference", include_plugins=False).implemented is False


def test_registry_completeness_against_constants_md() -> None:
    registry = build_registry(load_entry_points=False)
    assert set(registry.constants) == set(EXPECTED_CONSTANTS)
    for name, (expected_value, expected_units, expected_key) in EXPECTED_CONSTANTS.items():
        entry = registry.constants[name]
        assert entry.units == expected_units, name
        assert entry.citation_key == expected_key, name
        if expected_value is None:
            assert entry.value is None, name
        elif isinstance(expected_value, str):
            assert entry.value == expected_value, name
        else:
            assert entry.value == _approx(float(expected_value)), name


def test_reference_keys_match_references_md() -> None:
    text = REFERENCES_PATH.read_text(encoding="utf-8")
    reference_keys = set(re.findall(r"^\|\s*([A-Z0-9]+)\s*\|", text, re.MULTILINE))
    assert {"PLUMMER", "DG65", "DECK04", "DECK05", "ICW4", "FAIR81"} <= reference_keys
    for key in reference_keys:
        assert key in CITATIONS
    assert "SI_DEF" in CITATIONS
    for key, citation in CITATIONS.items():
        assert citation.key == key
        assert citation.citation and citation.doi_or_url and citation.checked


def test_registry_values_match_kernel_tables() -> None:
    registry = build_registry(load_entry_points=False)
    assert registry.constants["boltzmann_ev_per_k"].value == K_B_EV_PER_K
    assert registry.constants["kelvin_offset"].value == KELVIN_OFFSET
    assert (
        registry.constants["orientation_factor_111_100"].value
        == ORIENTATION_FACTOR_100
    )
    for ambient, row in ARRHENIUS_TABLE.items():
        assert registry.constants[f"oxidation_arrhenius_{ambient}_C1"].value == row.C1_um2_per_h
        assert registry.constants[f"oxidation_arrhenius_{ambient}_E1"].value == row.E1_ev
        assert registry.constants[f"oxidation_arrhenius_{ambient}_C2"].value == row.C2_um_per_h
        assert registry.constants[f"oxidation_arrhenius_{ambient}_E2"].value == row.E2_ev
    for (ambient, temperature_c), row in RATE_TABLE.items():
        prefix = f"oxidation_table_{ambient}_{temperature_c:g}C"
        if row.A111_um is not None:
            assert registry.constants[f"{prefix}_A111"].value == row.A111_um
        if row.B_um2_per_h is not None:
            assert registry.constants[f"{prefix}_B"].value == row.B_um2_per_h
        assert registry.constants[f"{prefix}_tau"].value == row.tau_h
    for species, row in DIFFUSIVITY_TABLE.items():
        assert registry.constants[f"diffusion_{species}_D0"].value == row.D0_cm2_per_s
        assert registry.constants[f"diffusion_{species}_Ea"].value == row.Ea_eV


def test_kernel_results_unchanged_to_1e_12() -> None:
    dry = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        target_thickness_um=0.1,
        orientation="100",
        rate_model="table",
    )
    assert dry.elapsed_h == _approx(2.853931623931624)
    assert dry.constants.A_um == _approx(0.2772)
    assert dry.constants.B_um2_per_h == _approx(0.0117)
    assert dry.tau_h == _approx(0.37)

    wet = oxidize_step(
        ambient="wet",
        temperature_c=1100.0,
        target_thickness_um=0.5,
        orientation="100",
        rate_model="table",
    )
    assert wet.elapsed_h == _approx(0.6713725490196077)
    assert wet.constants.A_um == _approx(0.1848)
    assert wet.constants.B_um2_per_h == _approx(0.51)
    assert wet.tau_h == _approx(0.0)

    dry_arr = oxidize_step(
        ambient="dry",
        temperature_c=1050.0,
        duration_h=1.0,
        orientation="100",
        rate_model="arrhenius",
    )
    assert dry_arr.end_thickness_um == _approx(0.06566204286633122)
    assert dry_arr.constants.A_um == _approx(0.17799299604588265)
    assert dry_arr.constants.B_um2_per_h == _approx(0.015998887609651388)

    wet_arr = oxidize_step(
        ambient="wet",
        temperature_c=1050.0,
        duration_h=1.0,
        orientation="111",
        rate_model="arrhenius",
    )
    assert wet_arr.end_thickness_um == _approx(0.5670545931603274)

    sequence = run_oxidation_sequence(
        [
            OxidationStep(
                ambient="wet",
                temperature_c=920.0,
                duration_h=1.0,
                orientation="100",
                rate_model="table",
            ),
            OxidationStep(
                ambient="dry",
                temperature_c=1000.0,
                duration_h=1.0,
                orientation="100",
                rate_model="table",
            ),
        ]
    )
    assert sequence.final_thickness_um == _approx(0.2130059481324096)
    assert sequence.total_time_h == _approx(2.0)

    assert diffusivity("B", 900.0) == _approx(9.308355844597517e-16)
    assert diffusivity("B", 1100.0) == _approx(1.439343059904154e-13)
    assert diffusivity("P", 900.0) == _approx(7.378047477386343e-16)
    assert diffusivity("P", 1100.0) == _approx(1.478512199718595e-13)
    assert diffusivity("As", 900.0) == _approx(6.712503572794001e-17)
    assert diffusivity("As", 1100.0) == _approx(2.1022127138339723e-14)

    predep = predeposition(900.0, 600.0, "B", 1.3e20)
    assert predep.D_cm2_per_s == _approx(9.308355844597517e-16)
    assert predep.Q_cm2 == _approx(109625232006219.94)
    assert predep.profile.junction_depth_cm(1e16) == _approx(4.178694870247519e-06)

    drive = drivein(1100.0, 3600.0, "B", predep.Q_cm2)
    assert drive.D_cm2_per_s == _approx(1.439343059904154e-13)
    assert drive.surface_concentration_cm3 == _approx(2.7170784610607114e18)
    assert drive.profile.junction_depth_cm(1e16) == _approx(0.0001077806136875145)

    budget = thermal_budget("B", [(900.0, 600.0), (1100.0, 3600.0)])
    assert budget.Dt_cm2 == _approx(5.187220029161712e-10)
    assert budget.diffusion_length_cm == _approx(2.2775469323730108e-05)

    dry_result = run_recipe(presets()["dry_100nm_1000c"])
    wet_result = run_recipe(presets()["wet_500nm_1100c"])
    deck_result = run_recipe(presets()["deck05_boron"])
    assert flatten_outputs(dry_result)["oxidation.final_thickness_nm"] == _approx(
        99.99922464249545
    )
    assert flatten_outputs(wet_result)["oxidation.final_thickness_nm"] == _approx(
        500.01181622246526
    )
    deck_outputs = flatten_outputs(deck_result)
    assert deck_outputs["predeposition.dose_cm2"] == _approx(109625232006219.94)
    assert deck_outputs["drivein.junction_depth_nm"] == _approx(1077.806136875145)
    assert deck_outputs["thermal_budget.sqrt_dt_nm"] == _approx(227.75469323730107)


def test_cli_models_json_shape(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["models", "--json"])
    captured = capsys.readouterr()
    assert rc == 0
    payload = json.loads(captured.out)
    assert set(payload) == {
        "schema_version",
        "entry_point_group",
        "plugins",
        "models",
    }
    assert payload["schema_version"] == 1
    assert payload["entry_point_group"] == "fabsim.models"
    assert payload["plugins"] == []
    assert [model["name"] for model in payload["models"]] == sorted(
        model["name"] for model in payload["models"]
    )
    assert "deal_grove_table" in {model["name"] for model in payload["models"]}
    expected_keys = {
        "name",
        "title",
        "equation",
        "units",
        "validity",
        "assumptions",
        "source",
        "citation_keys",
        "constants",
        "implemented",
    }
    for model in payload["models"]:
        assert set(model) == expected_keys
        assert model["units"]
        assert model["validity"]
        assert model["assumptions"]
        assert model["source"]
        assert model["citation_keys"]


def test_cli_constants_json_shape_and_filter(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(["constants", "--json"])
    captured = capsys.readouterr()
    assert rc == 0
    payload = json.loads(captured.out)
    assert set(payload) == {
        "schema_version",
        "entry_point_group",
        "plugins",
        "constants",
        "citations",
    }
    assert payload["schema_version"] == 1
    assert payload["entry_point_group"] == "fabsim.models"
    assert payload["plugins"] == []
    assert len(payload["constants"]) == 71
    expected_keys = {
        "name",
        "value",
        "units",
        "validity",
        "assumptions",
        "source",
        "citation_keys",
        "implemented",
    }
    for entry in payload["constants"]:
        assert set(entry) == expected_keys
        assert entry["units"]
        assert entry["validity"]
        assert entry["assumptions"]
        assert entry["source"]
        assert entry["citation_keys"]
    assert set(payload["citations"]) == set(CITATIONS)

    rc = main(["constants", "orientation_factor_111_100", "--json"])
    filtered = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert len(filtered["constants"]) == 1
    assert filtered["constants"][0]["name"] == "orientation_factor_111_100"
    assert filtered["constants"][0]["value"] == 1.68

    out_path = tmp_path / "constants.json"
    rc = main(["constants", "--json", "--out", str(out_path)])
    out_text = capsys.readouterr().out
    assert rc == 0
    assert json.loads(out_text) == json.loads(out_path.read_text(encoding="utf-8"))

    rc = main(["constants", "not_a_constant"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "unknown constant" in captured.err


def test_cli_models_text_and_subprocess(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["models"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "deal_grove_table" in out
    assert "deal_grove_arrhenius" in out
    assert "fabsim.models" in out

    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "models", "--json"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["entry_point_group"] == "fabsim.models"
    assert "thermal_budget" in {model["name"] for model in payload["models"]}


def test_registry_rejects_bad_registration_and_lookup() -> None:
    registry = Registry(load_entry_points=False)
    with pytest.raises(ValueError):
        registry.register_constant(registry.get_constant("boltzmann_ev_per_k"))
    with pytest.raises(ValueError):
        registry.register_model(registry.get_model("deal_grove_table"))
    with pytest.raises(ValueError):
        registry.register_constant(
            ConstantEntry(
                name="bad_units",
                value=1.0,
                units="",
                validity="test",
                assumptions=("test",),
                source="test D04",
                citation_keys=("DECK04",),
            )
        )
    with pytest.raises(ValueError):
        registry.register_constant(
            ConstantEntry(
                name="bad_citation",
                value=1.0,
                units="s",
                validity="test",
                assumptions=("test",),
                source="test",
                citation_keys=("NOPE",),
            )
        )
    with pytest.raises(ValueError):
        registry.register_model(
            ModelEntry(
                name="bad_model",
                title="Bad model",
                equation="x = 1",
                units={"x": "s"},
                validity="test",
                assumptions=("test",),
                source="test",
                citation_keys=("DECK04",),
                constants=("missing_constant",),
            )
        )
    with pytest.raises(ValueError):
        registry.get_model("missing_model")
    with pytest.raises(ValueError):
        registry.get_constant("missing_constant")


def test_example_plugin_entry_point_not_installed_globally(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = build_registry(load_entry_points=False)
    assert "example_linear_etch" not in base.models
    assert "example_etch_rate" not in base.constants
    assert base.plugins == []

    plugin_module = tmp_path / "fabsim_example_plugin.py"
    plugin_module.write_text(
        "from fabsim import Citation, ConstantEntry, ModelEntry\n"
        "\n"
        "def register(registry):\n"
        "    registry.register_citation(Citation(\n"
        "        key='EXAMPLE',\n"
        "        citation='Example plugin source.',\n"
        "        doi_or_url='https://example.invalid/plugin',\n"
        "        checked='2026-12-29',\n"
        "        notes='Test fixture only.',\n"
        "    ))\n"
        "    registry.register_constant(ConstantEntry(\n"
        "        name='example_etch_rate',\n"
        "        value=1.5,\n"
        "        units='nm/s',\n"
        "        validity='example range',\n"
        "        assumptions=('Example plugin constant.',),\n"
        "        source='example plugin',\n"
        "        citation_keys=('EXAMPLE',),\n"
        "    ))\n"
        "    registry.register_model(ModelEntry(\n"
        "        name='example_linear_etch',\n"
        "        title='Example linear etch model',\n"
        "        equation='d = r * t',\n"
        "        units={'d': 'nm', 'r': 'nm/s', 't': 's'},\n"
        "        validity='example range',\n"
        "        assumptions=('Example plugin model.',),\n"
        "        source='example plugin',\n"
        "        citation_keys=('EXAMPLE',),\n"
        "        constants=('example_etch_rate',),\n"
        "    ))\n",
        encoding="utf-8",
    )
    module_plugin = tmp_path / "fabsim_module_plugin.py"
    module_plugin.write_text(
        "from fabsim import Citation, ConstantEntry, ModelEntry\n"
        "\n"
        "def register(registry):\n"
        "    registry.register_citation(Citation(\n"
        "        key='MODULE',\n"
        "        citation='Module plugin source.',\n"
        "        doi_or_url='https://example.invalid/module',\n"
        "        checked='2026-12-29',\n"
        "        notes='Test fixture only.',\n"
        "    ))\n"
        "    registry.register_constant(ConstantEntry(\n"
        "        name='module_constant',\n"
        "        value=2.0,\n"
        "        units='s',\n"
        "        validity='example range',\n"
        "        assumptions=('Example module plugin constant.',),\n"
        "        source='module plugin',\n"
        "        citation_keys=('MODULE',),\n"
        "    ))\n"
        "    registry.register_model(ModelEntry(\n"
        "        name='module_model',\n"
        "        title='Example module plugin model',\n"
        "        equation='y = x',\n"
        "        units={'x': 's', 'y': 's'},\n"
        "        validity='example range',\n"
        "        assumptions=('Example module plugin model.',),\n"
        "        source='module plugin',\n"
        "        citation_keys=('MODULE',),\n"
        "        constants=('module_constant',),\n"
        "    ))\n",
        encoding="utf-8",
    )
    dist_info = tmp_path / "fabsim_example_plugin-0.1.0.dist-info"
    dist_info.mkdir()
    (dist_info / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: fabsim-example-plugin\nVersion: 0.1.0\n",
        encoding="utf-8",
    )
    (dist_info / "entry_points.txt").write_text(
        "[fabsim.models]\n"
        "example = fabsim_example_plugin:register\n"
        "example_module = fabsim_module_plugin\n",
        encoding="utf-8",
    )

    try:
        with monkeypatch.context() as context:
            context.syspath_prepend(str(tmp_path))
            importlib.invalidate_caches()

            registry = build_registry(load_entry_points=True)
            assert registry.plugins == ["example", "example_module"]
            assert registry.get_model("example_linear_etch").citation_key == "EXAMPLE"
            assert registry.get_constant("example_etch_rate").value == 1.5
            assert registry.get_model("module_model").citation_key == "MODULE"
            assert registry.get_constant("module_constant").value == 2.0
            assert "EXAMPLE" in registry.citations
            assert "MODULE" in registry.citations

            assert "example_linear_etch" in {
                entry.name for entry in list_models()
            }
            assert get_constant("module_constant").value == 2.0
            view = registry_to_dict()
            assert view["plugins"] == ["example", "example_module"]

            rc = main(["models", "--json"])
            models_payload = json.loads(capsys.readouterr().out)
            assert rc == 0
            assert models_payload["plugins"] == ["example", "example_module"]
            assert "example_linear_etch" in {
                model["name"] for model in models_payload["models"]
            }

            rc = main(["constants", "--json"])
            constants_payload = json.loads(capsys.readouterr().out)
            assert rc == 0
            assert "example_etch_rate" in {
                entry["name"] for entry in constants_payload["constants"]
            }
            assert "EXAMPLE" in constants_payload["citations"]
            assert "MODULE" in constants_payload["citations"]
    finally:
        sys.modules.pop("fabsim_example_plugin", None)
        sys.modules.pop("fabsim_module_plugin", None)

    importlib.invalidate_caches()
    after = build_registry(load_entry_points=True)
    assert after.plugins == []
    assert "example_linear_etch" not in after.models
    assert "example_etch_rate" not in after.constants
