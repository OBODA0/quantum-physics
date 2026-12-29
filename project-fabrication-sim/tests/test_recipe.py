"""Tests for the versioned fabsim recipe schema."""

from __future__ import annotations

import json
import math
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest

from fabsim.recipe import (
    PRESET_KEYS,
    SCHEMA_VERSION,
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)


def _max_numeric_diff(a: Any, b: Any) -> float:
    """Return the largest absolute numeric difference between two JSON trees."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return math.inf
        return max((_max_numeric_diff(a[key], b[key]) for key in a), default=0.0)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return math.inf
        return max((_max_numeric_diff(x, y) for x, y in zip(a, b)), default=0.0)
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a == b else math.inf
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b))
    return 0.0 if a == b else math.inf


def test_roundtrip_dict_and_json_files(tmp_path: Path) -> None:
    """Every preset survives to_dict/from_dict and save/load within 1e-9."""
    for name, recipe in presets().items():
        payload = recipe.to_dict()
        assert payload["schema_version"] == SCHEMA_VERSION == 1
        rebuilt = Recipe.from_dict(json.loads(json.dumps(payload)))
        assert _max_numeric_diff(payload, rebuilt.to_dict()) <= 1e-9
        assert rebuilt == recipe

        first_path = recipe.save(tmp_path / f"{name}-a.json")
        second_path = recipe.save(tmp_path / f"{name}-b.json")
        assert first_path.read_text(encoding="utf-8") == second_path.read_text(
            encoding="utf-8"
        )
        loaded = Recipe.load(first_path)
        assert _max_numeric_diff(payload, loaded.to_dict()) <= 1e-9
        assert loaded == recipe


def test_recipe_dataclasses_are_frozen() -> None:
    recipe = presets()["dry_100nm_1000c"]
    with pytest.raises(FrozenInstanceError):
        recipe.name = "changed"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        recipe.oxidation_steps[0].time_h = 1.0  # type: ignore[misc]
    assert isinstance(recipe.oxidation_steps, tuple)


def test_presets_match_sourced_handcheck_inputs() -> None:
    """Preset inputs match constants.md sections 4.1, 4.2 and 4.7-4.9."""
    table = presets()
    assert tuple(table) == PRESET_KEYS
    assert len(table) == 3

    dry = table["dry_100nm_1000c"]
    assert dry.oxidation_steps == (OxidationLeg("dry", 1000.0, 2.8539),)
    assert dry.orientation == "100"
    assert dry.rate_model == "table"
    assert dry.initial_oxide_nm == 0.0
    assert dry.tau_override_h is None
    assert dry.predeposition is None and dry.drivein is None
    assert dry.background_cm3 == pytest.approx(1.0e16)

    wet = table["wet_500nm_1100c"]
    assert wet.oxidation_steps == (OxidationLeg("wet", 1100.0, 0.6714),)
    assert wet.orientation == "100"
    assert wet.rate_model == "table"
    assert wet.initial_oxide_nm == 0.0
    assert wet.tau_override_h is None
    assert wet.predeposition is None and wet.drivein is None

    deck = table["deck05_boron"]
    assert deck.oxidation_steps == ()
    assert deck.predeposition == Predeposition("B", 900.0, 600.0, 1.3e20)
    assert deck.drivein == DriveIn(1100.0, 3600.0)
    assert deck.background_cm3 == pytest.approx(1.0e16)
    assert deck.orientation == "100"
    assert deck.rate_model == "table"

    doc = presets.__doc__ or ""
    assert "constants.md section 4.1" in doc
    assert "constants.md section 4.2" in doc
    assert "constants.md sections 4.7-4.9" in doc


def test_presets_returns_fresh_dict_with_immutable_recipes() -> None:
    first = presets()
    recipe = first.pop("dry_100nm_1000c")
    second = presets()
    assert "dry_100nm_1000c" in second
    assert second["dry_100nm_1000c"] == recipe


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"ambient": "argon", "temperature_c": 1000.0, "time_h": 1.0}, "ambient"),
        ({"ambient": "dry", "temperature_c": 0.0, "time_h": 1.0}, "temperature_c"),
        ({"ambient": "dry", "temperature_c": 1000.0, "time_h": -1.0}, "time_h"),
        ({"ambient": "dry", "temperature_c": math.nan, "time_h": 1.0}, "temperature_c"),
    ],
)
def test_oxidation_leg_validation(kwargs: dict[str, Any], match: str) -> None:
    with pytest.raises(ValueError, match=match):
        OxidationLeg(**kwargs)


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"species": "N", "temperature_c": 900.0, "time_s": 600.0}, "species"),
        ({"species": "B", "temperature_c": 0.0, "time_s": 600.0}, "temperature_c"),
        ({"species": "B", "temperature_c": 900.0, "time_s": 0.0}, "time_s"),
        (
            {"species": "B", "temperature_c": 900.0, "time_s": 600.0, "surface_cm3": 0.0},
            "surface_cm3",
        ),
    ],
)
def test_predeposition_validation(kwargs: dict[str, Any], match: str) -> None:
    with pytest.raises(ValueError, match=match):
        Predeposition(**kwargs)


def test_predeposition_surface_is_optional() -> None:
    step = Predeposition("B", 900.0, 600.0)
    assert step.surface_cm3 is None
    payload = step.to_dict()
    assert payload["surface_cm3"] is None
    assert Predeposition.from_dict(payload) == step


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"temperature_c": 0.0, "time_s": 600.0}, "temperature_c"),
        ({"temperature_c": 900.0, "time_s": -1.0}, "time_s"),
    ],
)
def test_drivein_validation(kwargs: dict[str, Any], match: str) -> None:
    with pytest.raises(ValueError, match=match):
        DriveIn(**kwargs)


def _base_recipe_kwargs() -> dict[str, Any]:
    return {
        "name": "base",
        "oxidation_steps": (OxidationLeg("dry", 1000.0, 1.0),),
        "predeposition": None,
        "drivein": None,
        "background_cm3": 1.0e16,
    }


@pytest.mark.parametrize(
    "overrides, match",
    [
        ({"name": "   "}, "name"),
        ({"orientation": "110"}, "orientation"),
        ({"rate_model": "lookup"}, "rate_model"),
        ({"background_cm3": 0.0}, "background_cm3"),
        ({"initial_oxide_nm": -1.0}, "initial_oxide_nm"),
        ({"tau_override_h": -0.1}, "tau_override_h"),
        ({"initial_oxide_nm": 10.0, "tau_override_h": 0.1}, "not both"),
        (
            {
                "oxidation_steps": (),
                "predeposition": None,
                "drivein": None,
            },
            "at least one",
        ),
        (
            {
                "oxidation_steps": (),
                "predeposition": None,
                "drivein": DriveIn(1100.0, 3600.0),
            },
            "requires a predeposition",
        ),
        (
            {
                "oxidation_steps": (),
                "predeposition": Predeposition("B", 900.0, 600.0),
                "drivein": DriveIn(1100.0, 3600.0),
            },
            "surface_cm3",
        ),
        (
            {
                "oxidation_steps": (),
                "predeposition": Predeposition("B", 900.0, 600.0, 1.0e16),
                "drivein": None,
                "background_cm3": 1.0e16,
            },
            "junction exists",
        ),
    ],
)
def test_recipe_validation_errors(overrides: dict[str, Any], match: str) -> None:
    kwargs = _base_recipe_kwargs()
    kwargs.update(overrides)
    with pytest.raises(ValueError, match=match):
        Recipe(**kwargs)


def test_recipe_accepts_valid_orientation_and_rate_model_variants() -> None:
    recipe = Recipe(
        **_base_recipe_kwargs(),
        orientation="111",
        rate_model="arrhenius",
    )
    assert recipe.orientation == "111"
    assert recipe.rate_model == "arrhenius"
    int_recipe = Recipe(**_base_recipe_kwargs(), orientation=100)  # type: ignore[arg-type]
    assert int_recipe.orientation == "100"


def test_unknown_keys_are_rejected_with_clear_errors() -> None:
    payload = presets()["deck05_boron"].to_dict()
    with pytest.raises(ValueError, match=r"unknown key.*extra"):
        Recipe.from_dict({**payload, "extra": 1})

    dry_payload = presets()["dry_100nm_1000c"].to_dict()
    bad_leg = dict(dry_payload)
    bad_leg["oxidation_steps"] = [{**dry_payload["oxidation_steps"][0], "extra": 1}]
    with pytest.raises(ValueError, match=r"unknown key.*oxidation_steps\[0\].*extra"):
        Recipe.from_dict(bad_leg)

    bad_predep = dict(payload)
    bad_predep["predeposition"] = {**payload["predeposition"], "extra": 1}
    with pytest.raises(ValueError, match=r"unknown key.*predeposition.*extra"):
        Recipe.from_dict(bad_predep)

    bad_drive = dict(payload)
    bad_drive["drivein"] = {**payload["drivein"], "extra": 1}
    with pytest.raises(ValueError, match=r"unknown key.*drivein.*extra"):
        Recipe.from_dict(bad_drive)


def test_schema_version_and_missing_keys_are_rejected(tmp_path: Path) -> None:
    payload = presets()["dry_100nm_1000c"].to_dict()
    with pytest.raises(ValueError, match="unsupported schema_version"):
        Recipe.from_dict({**payload, "schema_version": 2})
    with pytest.raises(ValueError, match="missing required key"):
        Recipe.from_dict({key: value for key, value in payload.items() if key != "name"})
    with pytest.raises(ValueError, match="must be a JSON object"):
        Recipe.from_dict([])  # type: ignore[arg-type]

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid recipe JSON"):
        Recipe.load(bad_json)


def test_from_dict_uses_documented_defaults_for_omitted_optional_keys() -> None:
    payload = {
        "schema_version": 1,
        "name": "minimal",
        "background_cm3": 1.0e16,
        "oxidation_steps": [
            {"ambient": "dry", "temperature_c": 1000.0, "time_h": 1.0}
        ],
    }
    recipe = Recipe.from_dict(payload)
    assert recipe.orientation == "100"
    assert recipe.rate_model == "table"
    assert recipe.initial_oxide_nm == 0.0
    assert recipe.tau_override_h is None
    assert recipe.predeposition is None
    assert recipe.drivein is None
