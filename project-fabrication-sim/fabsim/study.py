"""Pure study helpers over the fabsim kernels and recipe schema.

This module adds the workflow layer for ticket #253:

- `run_recipe(recipe)` runs one `fabsim.recipe.Recipe` through the existing
  oxidation, predeposition, drive-in and thermal-budget kernels and returns a
  JSON-ready result dictionary with an inputs snapshot, outputs, the rate model
  used, package version and a UTC timestamp.
- `sweep(recipe, target, values)` replaces one documented recipe field across
  a sequence of values and returns one flat row per value.
- `write_csv(rows, path)` writes flat row dictionaries as deterministic CSV.
- `compare(a, b)` returns numeric and relative differences between the outputs
  of two `run_recipe` results.

The module has no plotting or GUI imports and does not change the existing
kernels.  A 100-point sweep stays far below one second of compute.
"""

from __future__ import annotations

import csv
import math
import numbers
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .diffusion import CONSTANT_SOURCE_REGIME, diffusivity, predeposition
from .drivein import drivein, thermal_budget
from .oxidation import OxidationStep, run_oxidation_sequence
from .recipe import Recipe

try:  # #249 adds __version__; stay usable on origin/main before that merge.
    from fabsim import __version__ as VERSION
except ImportError:  # pragma: no cover - exercised on main without #249
    VERSION = "0.1.0"

# Canonical sweep targets.  Aliases are accepted for convenience but rows and
# documentation use these names.
SWEEP_TARGETS = (
    "oxidation_temperature_c",
    "oxidation_time_h",
    "predep_temperature_c",
    "predep_time_s",
    "drivein_temperature_c",
    "drivein_time_s",
    "background_cm3",
    "surface_cm3",
)

_SWEEP_ALIASES = {
    "oxidation_temperature": "oxidation_temperature_c",
    "oxidation_temperature_c": "oxidation_temperature_c",
    "oxidation_time": "oxidation_time_h",
    "oxidation_time_h": "oxidation_time_h",
    "predep_temperature": "predep_temperature_c",
    "predep_temperature_c": "predep_temperature_c",
    "predep_time": "predep_time_s",
    "predep_time_s": "predep_time_s",
    "drivein_temperature": "drivein_temperature_c",
    "drivein_temperature_c": "drivein_temperature_c",
    "drivein_time": "drivein_time_s",
    "drivein_time_s": "drivein_time_s",
    "background": "background_cm3",
    "background_cm3": "background_cm3",
    "surface": "surface_cm3",
    "predep_surface_cm3": "surface_cm3",
    "surface_cm3": "surface_cm3",
}


def _utc_timestamp() -> str:
    """Return the current UTC time in ISO 8601 form with a trailing Z."""
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )


def _positive_sweep_value(target: str, value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(
            f"sweep values for {target!r} must be finite positive numbers; "
            f"got {value!r}"
        )
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(
            f"sweep values for {target!r} must be finite positive numbers; "
            f"got {value!r}"
        )
    return number


def _run_oxidation(recipe: Recipe) -> dict[str, Any] | None:
    if not recipe.oxidation_steps:
        return None
    steps = [
        OxidationStep(
            ambient=leg.ambient,
            temperature_c=leg.temperature_c,
            duration_h=leg.time_h,
            orientation=recipe.orientation,
            rate_model=recipe.rate_model,
        )
        for leg in recipe.oxidation_steps
    ]
    kwargs: dict[str, Any] = {}
    if recipe.initial_oxide_nm > 0.0:
        kwargs["initial_thickness_um"] = recipe.initial_oxide_nm / 1000.0
    if recipe.tau_override_h is not None:
        kwargs["initial_tau_h"] = recipe.tau_override_h
    sequence = run_oxidation_sequence(steps, **kwargs)
    legs = []
    for result in sequence.steps:
        legs.append(
            {
                "ambient": result.step.ambient,
                "temperature_c": result.step.temperature_c,
                "time_h": result.step.duration_h,
                "start_thickness_nm": result.start_thickness_um * 1000.0,
                "thickness_nm": result.end_thickness_um * 1000.0,
                "elapsed_h": result.elapsed_h,
                "tau_h": result.tau_h,
                "regime": result.regime,
                "rate_model": result.constants.rate_model,
                "A_um": result.constants.A_um,
                "B_um2_per_h": result.constants.B_um2_per_h,
                "source": result.constants.source,
            }
        )
    return {
        "legs": legs,
        "final_thickness_nm": sequence.final_thickness_um * 1000.0,
        "total_time_h": sequence.total_time_h,
        "total_time_s": sequence.total_time_h * 3600.0,
        "regime": sequence.regime,
    }


def _run_predeposition(
    recipe: Recipe,
) -> tuple[dict[str, Any] | None, float | None]:
    step = recipe.predeposition
    if step is None:
        return None, None
    if step.surface_cm3 is None:
        D = diffusivity(step.species, step.temperature_c)
        output = {
            "species": step.species,
            "temperature_c": step.temperature_c,
            "time_s": step.time_s,
            "surface_cm3": None,
            "diffusivity_cm2_per_s": D,
            "dose_cm2": None,
            "junction_depth_nm": None,
            "regime": CONSTANT_SOURCE_REGIME,
            "source": (
                "D05 s11-s12, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9 "
                "Table 7.3 p. 349; constants.md sections 2.2 and 4.6-4.7; "
                "surface_cm3 not supplied"
            ),
        }
        return output, None
    result = predeposition(
        step.temperature_c,
        step.time_s,
        step.species,
        step.surface_cm3,
    )
    junction_nm = result.profile.junction_depth_cm(recipe.background_cm3) * 1e7
    output = {
        "species": step.species,
        "temperature_c": step.temperature_c,
        "time_s": step.time_s,
        "surface_cm3": step.surface_cm3,
        "diffusivity_cm2_per_s": result.D_cm2_per_s,
        "dose_cm2": result.Q_cm2,
        "junction_depth_nm": junction_nm,
        "regime": result.regime,
        "source": result.source,
    }
    return output, result.Q_cm2


def _run_drivein(
    recipe: Recipe,
    dose_cm2: float | None,
) -> dict[str, Any] | None:
    step = recipe.drivein
    if step is None:
        return None
    if recipe.predeposition is None or dose_cm2 is None:
        raise ValueError(
            "drivein requires a predeposition with surface_cm3 to supply the dose"
        )
    result = drivein(
        step.temperature_c,
        step.time_s,
        recipe.predeposition.species,
        dose_cm2,
    )
    junction_cm = result.profile.junction_depth_cm(recipe.background_cm3)
    return {
        "species": recipe.predeposition.species,
        "temperature_c": step.temperature_c,
        "time_s": step.time_s,
        "dose_cm2": result.dose_cm2,
        "diffusivity_cm2_per_s": result.D_cm2_per_s,
        "surface_cm3": result.surface_concentration_cm3,
        "junction_depth_nm": junction_cm * 1e7,
        "junction_depth_um": junction_cm * 1e4,
        "regime": result.regime,
        "source": result.source,
    }


def _run_thermal_budget(recipe: Recipe) -> dict[str, Any] | None:
    if recipe.predeposition is None and recipe.drivein is None:
        return None
    if recipe.predeposition is None:
        raise ValueError("thermal budget requires a predeposition species")
    steps: list[tuple[float, float]] = []
    if recipe.predeposition is not None:
        steps.append(
            (recipe.predeposition.temperature_c, recipe.predeposition.time_s)
        )
    if recipe.drivein is not None:
        steps.append((recipe.drivein.temperature_c, recipe.drivein.time_s))
    budget = thermal_budget(recipe.predeposition.species, steps)
    return {
        "species": budget.species,
        "dt_eff_cm2": budget.Dt_cm2,
        "sqrt_dt_cm": budget.diffusion_length_cm,
        "sqrt_dt_nm": budget.diffusion_length_cm * 1e7,
        "steps": [
            {
                "temperature_c": step.temperature_c,
                "time_s": step.time_s,
                "diffusivity_cm2_per_s": step.D_cm2_per_s,
                "dt_cm2": step.Dt_cm2,
                "sqrt_dt_nm": step.diffusion_length_cm * 1e7,
            }
            for step in budget.steps
        ],
        "source": budget.source,
    }


def run_recipe(recipe: Recipe) -> dict[str, Any]:
    """Run one recipe through the kernels and return a provenance result.

    The result has top-level keys `version`, `timestamp_utc`, `rate_model`,
    `inputs` and `outputs`.  `inputs` is the recipe dictionary snapshot;
    `outputs` holds `oxidation` (per-leg and total), `predeposition`,
    `drivein` and `thermal_budget` sections, with `None` for sections the
    recipe does not contain.
    """
    if not isinstance(recipe, Recipe):
        raise ValueError(
            f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
        )
    recipe.validate()
    oxidation = _run_oxidation(recipe)
    predep, dose_cm2 = _run_predeposition(recipe)
    drive = _run_drivein(recipe, dose_cm2)
    budget = _run_thermal_budget(recipe)
    return {
        "version": VERSION,
        "timestamp_utc": _utc_timestamp(),
        "rate_model": recipe.rate_model,
        "inputs": recipe.to_dict(),
        "outputs": {
            "oxidation": oxidation,
            "predeposition": predep,
            "drivein": drive,
            "thermal_budget": budget,
        },
    }


def _flatten_numeric(value: Any, prefix: str = "") -> dict[str, float]:
    """Flatten numeric leaves of an outputs tree to dotted paths."""
    flat: dict[str, float] = {}

    def walk(item: Any, path: str) -> None:
        if item is None or isinstance(item, bool):
            return
        if isinstance(item, numbers.Real):
            if path:
                flat[path] = float(item)
            return
        if isinstance(item, Mapping):
            for key in sorted(item, key=str):
                child = f"{path}.{key}" if path else str(key)
                walk(item[key], child)
            return
        if isinstance(item, (list, tuple)):
            for index, element in enumerate(item):
                child = f"{path}.{index}" if path else str(index)
                walk(element, child)
            return

    walk(value, prefix)
    return flat


def flatten_outputs(result: Mapping[str, Any]) -> dict[str, float]:
    """Return the numeric leaves of a `run_recipe` result's outputs."""
    if not isinstance(result, Mapping) or "outputs" not in result:
        raise ValueError("expected a run_recipe result dictionary with 'outputs'")
    outputs = result["outputs"]
    if not isinstance(outputs, Mapping):
        raise ValueError("result['outputs'] must be a mapping")
    return _flatten_numeric(outputs)


def _resolve_target(target: str) -> str:
    if not isinstance(target, str):
        raise ValueError(f"sweep target must be a string; got {target!r}")
    canonical = _SWEEP_ALIASES.get(target)
    if canonical is None:
        choices = ", ".join(SWEEP_TARGETS)
        raise ValueError(
            f"unknown sweep target {target!r}; documented targets: {choices}"
        )
    return canonical


def _apply_sweep_value(recipe: Recipe, target: str, value: float) -> Recipe:
    if target in {"oxidation_temperature_c", "oxidation_time_h"}:
        if not recipe.oxidation_steps:
            raise ValueError(
                f"sweep target {target!r} requires recipe.oxidation_steps to "
                "contain at least one leg"
            )
        first = recipe.oxidation_steps[0]
        if target == "oxidation_temperature_c":
            updated = replace(first, temperature_c=value)
        else:
            updated = replace(first, time_h=value)
        return replace(
            recipe,
            oxidation_steps=(updated,) + recipe.oxidation_steps[1:],
        )
    if target in {"predep_temperature_c", "predep_time_s", "surface_cm3"}:
        if recipe.predeposition is None:
            raise ValueError(
                f"sweep target {target!r} requires recipe.predeposition"
            )
        step = recipe.predeposition
        if target == "predep_temperature_c":
            updated_step = replace(step, temperature_c=value)
        elif target == "predep_time_s":
            updated_step = replace(step, time_s=value)
        else:
            updated_step = replace(step, surface_cm3=value)
        return replace(recipe, predeposition=updated_step)
    if target in {"drivein_temperature_c", "drivein_time_s"}:
        if recipe.drivein is None:
            raise ValueError(f"sweep target {target!r} requires recipe.drivein")
        step = recipe.drivein
        if target == "drivein_temperature_c":
            updated_step = replace(step, temperature_c=value)
        else:
            updated_step = replace(step, time_s=value)
        return replace(recipe, drivein=updated_step)
    if target == "background_cm3":
        return replace(recipe, background_cm3=value)
    raise AssertionError(f"unhandled sweep target {target!r}")


def sweep(
    recipe: Recipe,
    target: str,
    values: Sequence[float],
) -> list[dict[str, Any]]:
    """Sweep one documented recipe field and return flat result rows.

    Documented targets are `SWEEP_TARGETS`: the first oxidation leg's
    `oxidation_temperature_c` or `oxidation_time_h`, the
    `predep_temperature_c`, `predep_time_s` or `surface_cm3`, the
    `drivein_temperature_c` or `drivein_time_s`, and `background_cm3`.
    Values must be a non-empty sequence of finite positive numbers.  Each row
    contains `target`, `value` and the flattened numeric outputs of
    `run_recipe`, such as `oxidation.final_thickness_nm` or
    `drivein.junction_depth_nm`.
    """
    if not isinstance(recipe, Recipe):
        raise ValueError(
            f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
        )
    recipe.validate()
    canonical = _resolve_target(target)
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise ValueError(
            "sweep values must be a non-empty sequence of finite positive numbers; "
            f"got {type(values).__name__}"
        )
    if len(values) == 0:
        raise ValueError("sweep values must contain at least one number")
    checked = [_positive_sweep_value(canonical, value) for value in values]

    rows: list[dict[str, Any]] = []
    for value in checked:
        modified = _apply_sweep_value(recipe, canonical, value)
        result = run_recipe(modified)
        row: dict[str, Any] = {"target": canonical, "value": value}
        row.update(flatten_outputs(result))
        rows.append(row)
    return rows


def _csv_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, numbers.Real):
        return str(value)
    if isinstance(value, str):
        return value
    raise ValueError(
        "write_csv rows must be flat values (number, string, bool or None); "
        f"got {type(value).__name__}"
    )


def write_csv(
    rows: Sequence[Mapping[str, Any]],
    path: str | Path,
    *,
    fieldnames: Sequence[str] | None = None,
) -> Path:
    """Write flat row dictionaries as deterministic UTF-8 CSV.

    Column order is `fieldnames` when given, otherwise the sorted union of all
    row keys, so dictionary insertion order cannot change the file.  Line
    endings are LF on every platform and rows use the standard csv module.
    """
    row_list = list(rows)
    for index, row in enumerate(row_list):
        if not isinstance(row, Mapping):
            raise ValueError(
                f"rows[{index}] must be a mapping; got {type(row).__name__}"
            )
    target = Path(path)
    if target.parent and not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
    if not row_list:
        target.write_text("", encoding="utf-8")
        return target
    if fieldnames is None:
        keys: set[str] = set()
        for row in row_list:
            keys.update(str(key) for key in row.keys())
        columns = sorted(keys)
    else:
        columns = [str(name) for name in fieldnames]
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=columns,
            extrasaction="raise",
            lineterminator="\n",
        )
        writer.writeheader()
        for row in row_list:
            writer.writerow({name: _csv_cell(row.get(name)) for name in columns})
    return target


def _metadata(result: Mapping[str, Any]) -> dict[str, Any]:
    return {
        key: result.get(key)
        for key in ("version", "timestamp_utc", "rate_model")
        if key in result
    }


def compare(
    a: Mapping[str, Any],
    b: Mapping[str, Any],
) -> dict[str, Any]:
    """Compare the numeric outputs of two `run_recipe` results.

    Returns `a` and `b` metadata, a `differences` mapping from dotted output
    path to `{"a", "b", "diff", "relative_diff"}` (diff is b minus a; relative
    diff is diff / abs(a), or None when a is zero or a field is missing),
    `changed` paths, `identical` and `max_abs_diff`.  Timestamps and metadata
    are excluded from the comparison.
    """
    if not isinstance(a, Mapping) or not isinstance(b, Mapping):
        raise ValueError("compare expects two run_recipe result dictionaries")
    flat_a = flatten_outputs(a)
    flat_b = flatten_outputs(b)
    differences: dict[str, dict[str, Any]] = {}
    changed: list[str] = []
    for path in sorted(set(flat_a) | set(flat_b)):
        value_a = flat_a.get(path)
        value_b = flat_b.get(path)
        if value_a is None or value_b is None:
            diff = None
            relative = None
        else:
            diff = value_b - value_a
            relative = None if value_a == 0.0 else diff / abs(value_a)
        differences[path] = {
            "a": value_a,
            "b": value_b,
            "diff": diff,
            "relative_diff": relative,
        }
        if value_a != value_b:
            changed.append(path)
    max_abs_diff = max(
        (
            abs(entry["diff"])
            for entry in differences.values()
            if entry["diff"] is not None
        ),
        default=0.0,
    )
    return {
        "a": _metadata(a),
        "b": _metadata(b),
        "differences": differences,
        "changed": changed,
        "identical": not changed,
        "max_abs_diff": max_abs_diff,
    }


__all__ = [
    "SWEEP_TARGETS",
    "VERSION",
    "compare",
    "flatten_outputs",
    "run_recipe",
    "sweep",
    "write_csv",
]
