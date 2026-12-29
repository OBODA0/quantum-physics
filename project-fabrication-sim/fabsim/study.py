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
import json
import math
import numbers
import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .diffusion import CONSTANT_SOURCE_REGIME, diffusivity, predeposition
from .drivein import drivein, thermal_budget
from .oxidation import OxidationStep, run_oxidation_sequence
from .recipe import SCHEMA_VERSION, Recipe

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


MODEL_DESCRIPTION = (
    "Deal-Grove thermal oxidation; constant-source erfc predeposition; "
    "limited-source Gaussian drive-in; intrinsic Arrhenius diffusivity "
    "and thermal budget"
)

MODEL_UNITS = {
    "oxidation_temperature_c": "degC",
    "oxidation_time_h": "h",
    "diffusion_temperature_c": "degC",
    "diffusion_time_s": "s",
    "concentration_cm3": "cm^-3",
    "oxide_thickness_nm": "nm",
    "junction_depth_nm": "nm",
}


def sweep_values(start: float, stop: float, steps: int) -> list[float]:
    """Return `steps` evenly spaced positive values from start to stop."""
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise ValueError(f"sweep steps must be an integer; got {steps!r}")
    if steps < 1:
        raise ValueError(f"sweep steps must be at least 1; got {steps!r}")
    first = _positive_sweep_value("sweep", start)
    last = _positive_sweep_value("sweep", stop)
    if steps == 1:
        return [first]
    return [first + (last - first) * index / (steps - 1) for index in range(steps)]


def parse_sweep_spec(text: str) -> dict[str, Any]:
    """Parse `TARGET:START:STOP:STEPS` into a canonical sweep specification."""
    if not isinstance(text, str):
        raise ValueError(f"sweep spec must be a string; got {text!r}")
    parts = text.split(":")
    if len(parts) != 4:
        raise ValueError(
            f"--sweep wants TARGET:START:STOP:STEPS; got {text!r}"
        )
    target_text, start_text, stop_text, steps_text = (
        part.strip() for part in parts
    )
    canonical = _resolve_target(target_text)
    try:
        start = float(start_text)
        stop = float(stop_text)
        steps_float = float(steps_text)
    except ValueError as exc:
        raise ValueError(
            f"--sweep START, STOP and STEPS must be numbers; got {text!r}"
        ) from exc
    if not math.isfinite(steps_float) or steps_float != int(steps_float):
        raise ValueError(
            f"--sweep STEPS must be a positive integer; got {steps_text!r}"
        )
    steps = int(steps_float)
    values = sweep_values(start, stop, steps)
    return {
        "target": canonical,
        "requested_target": target_text,
        "start": values[0],
        "stop": values[-1],
        "steps": steps,
        "values": values,
    }


def write_json(data: Any, path: str | Path) -> Path:
    """Write deterministic JSON (sorted keys, two-space indent) and return path."""
    target = Path(path)
    if target.parent and not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return target


def collect_sources(outputs: Mapping[str, Any]) -> list[str]:
    """Return the sorted unique source strings anywhere in an outputs tree."""
    found: set[str] = set()

    def walk(item: Any) -> None:
        if isinstance(item, Mapping):
            for key, value in item.items():
                if key in {"source", "sources"} and isinstance(value, str):
                    found.add(value)
                else:
                    walk(value)
        elif isinstance(item, (list, tuple)):
            for element in item:
                walk(element)

    walk(outputs)
    return sorted(found)


def build_sweep_manifest(
    recipe: Recipe,
    target: str,
    values: Sequence[float],
    rows: Sequence[Mapping[str, Any]],
    *,
    sweep_spec: Mapping[str, Any] | None = None,
    files: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Build the JSON manifest written next to a sweep CSV."""
    canonical = _resolve_target(target)
    checked = [float(value) for value in values]
    result = run_recipe(recipe)
    columns: set[str] = set()
    for row in rows:
        columns.update(str(key) for key in row.keys())
    sweep_block: dict[str, Any] = {
        "target": canonical,
        "start": checked[0] if checked else None,
        "stop": checked[-1] if checked else None,
        "steps": len(checked),
        "values": checked,
    }
    if sweep_spec is not None:
        sweep_block["requested_target"] = sweep_spec.get("requested_target")
    return {
        "schema_version": SCHEMA_VERSION,
        "version": VERSION,
        "timestamp_utc": result["timestamp_utc"],
        "model": {
            "name": "fabsim",
            "description": MODEL_DESCRIPTION,
            "rate_model": recipe.rate_model,
            "units": MODEL_UNITS,
        },
        "inputs": {
            "recipe": recipe.to_dict(),
            "sweep": sweep_block,
        },
        "sources": collect_sources(result["outputs"]),
        "row_count": len(rows),
        "columns": sorted(columns),
        "files": list(files or []),
    }


def format_result_text(result: Mapping[str, Any]) -> str:
    """Format one `run_recipe` result as plain text."""
    inputs = result.get("inputs", {})
    outputs = result.get("outputs", {})
    lines = [
        f"Recipe: {inputs.get('name', '(unnamed)')}",
        f"Version: {result.get('version')}",
        f"Timestamp (UTC): {result.get('timestamp_utc')}",
        f"Rate model: {result.get('rate_model')}",
        f"Inputs: {json.dumps(inputs, sort_keys=True)}",
        "",
        "Outputs:",
    ]
    oxidation = outputs.get("oxidation") if isinstance(outputs, Mapping) else None
    if oxidation is not None:
        lines.append(
            f"  Oxidation final thickness: "
            f"{oxidation['final_thickness_nm']:.6f} nm in "
            f"{oxidation['total_time_h']:g} h"
        )
        for index, leg in enumerate(oxidation["legs"], start=1):
            lines.append(
                f"  Leg {index}: {leg['ambient']} at {leg['temperature_c']:g} C "
                f"for {leg['time_h']:g} h, "
                f"{leg['start_thickness_nm']:.4f} to "
                f"{leg['thickness_nm']:.4f} nm, tau {leg['tau_h']:g} h, "
                f"{leg['rate_model']} ({leg['regime']})"
            )
            lines.append(f"    source: {leg['source']}")
    else:
        lines.append("  Oxidation: none")
    predep = outputs.get("predeposition") if isinstance(outputs, Mapping) else None
    if predep is not None:
        lines.append(
            f"  Predeposition: {predep['species']} at "
            f"{predep['temperature_c']:g} C for {predep['time_s']:g} s, "
            f"D = {predep['diffusivity_cm2_per_s']:.6e} cm^2/s"
        )
        if predep.get("dose_cm2") is not None:
            lines.append(
                f"    Q = {predep['dose_cm2']:.6e} cm^-2, "
                f"junction depth = {predep['junction_depth_nm']:.4f} nm"
            )
        lines.append(f"    source: {predep['source']}")
    else:
        lines.append("  Predeposition: none")
    drive = outputs.get("drivein") if isinstance(outputs, Mapping) else None
    if drive is not None:
        lines.append(
            f"  Drive-in: {drive['species']} at {drive['temperature_c']:g} C "
            f"for {drive['time_s']:g} s, D = "
            f"{drive['diffusivity_cm2_per_s']:.6e} cm^2/s, "
            f"C(0,t) = {drive['surface_cm3']:.6e} cm^-3, "
            f"junction depth = {drive['junction_depth_nm']:.4f} nm"
        )
        lines.append(f"    source: {drive['source']}")
    else:
        lines.append("  Drive-in: none")
    budget = outputs.get("thermal_budget") if isinstance(outputs, Mapping) else None
    if budget is not None:
        lines.append(
            f"  Thermal budget: {budget['species']} (Dt)_eff = "
            f"{budget['dt_eff_cm2']:.6e} cm^2, sqrt((Dt)_eff) = "
            f"{budget['sqrt_dt_nm']:.4f} nm"
        )
        lines.append(f"    source: {budget['source']}")
    else:
        lines.append("  Thermal budget: none")
    return "\n".join(lines)


def format_compare_text(diff: Mapping[str, Any]) -> str:
    """Format a `compare` dictionary as a plain-text table."""
    meta_a = diff.get("a", {})
    meta_b = diff.get("b", {})
    lines = [
        "Compare A vs B",
        f"A: version={meta_a.get('version')} timestamp={meta_a.get('timestamp_utc')} "
        f"rate_model={meta_a.get('rate_model')}",
        f"B: version={meta_b.get('version')} timestamp={meta_b.get('timestamp_utc')} "
        f"rate_model={meta_b.get('rate_model')}",
        f"Identical: {diff.get('identical')}",
        f"Max abs diff: {diff.get('max_abs_diff'):.6g}",
    ]
    changed = diff.get("changed", [])
    lines.append(f"Changed outputs: {len(changed)}")
    if changed:
        lines.append("path | a | b | diff | relative_diff")
        for path in changed:
            entry = diff["differences"][path]
            lines.append(
                f"{path} | {entry['a']} | {entry['b']} | {entry['diff']} | "
                f"{entry['relative_diff']}"
            )
    else:
        lines.append("No output differences.")
    return "\n".join(lines)


def provenance_text(result: Mapping[str, Any]) -> str:
    """Return version, timestamp, inputs, model and sources for a result."""
    lines = [
        f"Version: {result.get('version')}",
        f"Timestamp (UTC): {result.get('timestamp_utc')}",
        f"Rate model: {result.get('rate_model')}",
        f"Model: {MODEL_DESCRIPTION}",
        "Inputs:",
        json.dumps(result.get("inputs", {}), indent=2, sort_keys=True),
        "Sources:",
    ]
    lines.extend(f"- {source}" for source in collect_sources(result.get("outputs", {})))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Saved runs: local run store (recipe + result + provenance)
# ---------------------------------------------------------------------------

SAVED_RUN_KIND = "fabsim.saved_run"


def default_runs_dir() -> Path:
    """Return a writable per-user run store, falling back if config is unusable.

    The primary location is `fabsim/runs` beside the palette config file
    (XDG config on Linux, APPDATA on Windows, Application Support on macOS).
    If that directory cannot be created or written, the store falls back to
    `~/.fabsim/runs` and then `./.fabsim-runs`.
    """
    try:
        from .palette import config_path

        primary = config_path().parent / "runs"
    except Exception:  # pragma: no cover - defensive fallback
        primary = Path.home() / ".config" / "fabsim" / "runs"
    candidates = (
        primary,
        Path.home() / ".fabsim" / "runs",
        Path.cwd() / ".fabsim-runs",
    )
    for candidate in candidates:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            if os.access(candidate, os.W_OK):
                return candidate
        except OSError:
            continue
    return primary


def runs_dir(store_dir: str | Path | None = None) -> Path:
    """Return the run store directory, creating it when possible."""
    if store_dir is not None:
        directory = Path(store_dir)
        directory.mkdir(parents=True, exist_ok=True)
        return directory
    return default_runs_dir()


def _slug(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", str(text)).strip("-")
    return (cleaned or "run")[:60]


def _saved_run_document(
    recipe: Recipe,
    result: Mapping[str, Any],
    *,
    name: str | None = None,
    saved_utc: str | None = None,
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": SAVED_RUN_KIND,
        "name": name or recipe.name,
        "saved_utc": saved_utc or _utc_timestamp(),
        "recipe": recipe.to_dict(),
        "result": dict(result),
        "provenance": {
            "version": result.get("version", VERSION),
            "timestamp_utc": result.get("timestamp_utc"),
            "rate_model": result.get("rate_model", recipe.rate_model),
            "model": MODEL_DESCRIPTION,
            "units": MODEL_UNITS,
            "sources": collect_sources(result.get("outputs", {})),
        },
    }


def save_run(
    recipe: Recipe,
    result: Mapping[str, Any] | None = None,
    *,
    name: str | None = None,
    store_dir: str | Path | None = None,
) -> Path:
    """Save a recipe run (recipe, result and provenance) to the run store.

    Returns the written JSON path. The filename is `<slug>-<timestamp>.json`
    and a numeric suffix is added if a file with the same stamp exists.
    """
    if not isinstance(recipe, Recipe):
        raise ValueError(
            f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
        )
    recipe.validate()
    if result is None:
        result = run_recipe(recipe)
    if not isinstance(result, Mapping) or "outputs" not in result:
        raise ValueError("result must be a run_recipe result dictionary")
    directory = runs_dir(store_dir)
    saved_utc = _utc_timestamp()
    document = _saved_run_document(
        recipe, result, name=name, saved_utc=saved_utc
    )
    stem = _slug(name or recipe.name)
    stamp = saved_utc.replace("-", "").replace(":", "").replace(".", "")
    path = directory / f"{stem}-{stamp}.json"
    counter = 1
    while path.exists():
        path = directory / f"{stem}-{stamp}-{counter}.json"
        counter += 1
    return write_json(document, path)


def _normalise_run_document(data: Any, *, source: Path | None = None) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        raise ValueError("saved run must be a JSON object")
    if data.get("kind") == SAVED_RUN_KIND:
        if "recipe" not in data or "result" not in data:
            raise ValueError("saved run needs recipe and result sections")
        recipe = Recipe.from_dict(data["recipe"])
        result = data["result"]
        if not isinstance(result, Mapping) or "outputs" not in result:
            raise ValueError("saved run result needs an outputs mapping")
        document = dict(data)
        document["recipe"] = recipe.to_dict()
        document["result"] = dict(result)
        if "provenance" not in document:
            document["provenance"] = _saved_run_document(recipe, result)["provenance"]
        document.setdefault("name", recipe.name)
        document.setdefault("saved_utc", result.get("timestamp_utc"))
        return document
    if "outputs" in data and "inputs" in data:
        recipe = Recipe.from_dict(data["inputs"])
        document = _saved_run_document(
            recipe,
            data,
            saved_utc=data.get("timestamp_utc"),
        )
        return document
    recipe = Recipe.from_dict(data)
    result = run_recipe(recipe)
    return _saved_run_document(recipe, result, saved_utc=result["timestamp_utc"])


def load_run(path: str | Path) -> dict[str, Any]:
    """Load a saved run, plain run result, or recipe file as a run document."""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {source}: {exc}") from exc
    return _normalise_run_document(data, source=source)


def _run_headline(result: Mapping[str, Any]) -> str:
    outputs = result.get("outputs", {})
    if not isinstance(outputs, Mapping):
        return ""
    oxidation = outputs.get("oxidation")
    if isinstance(oxidation, Mapping) and "final_thickness_nm" in oxidation:
        return f"{oxidation['final_thickness_nm']:.1f} nm oxide"
    drive = outputs.get("drivein")
    if isinstance(drive, Mapping) and "junction_depth_nm" in drive:
        return f"{drive['junction_depth_nm']:.1f} nm junction"
    predep = outputs.get("predeposition")
    if isinstance(predep, Mapping) and "diffusivity_cm2_per_s" in predep:
        return f"{predep['diffusivity_cm2_per_s']:.3e} cm^2/s"
    return ""


def list_runs(
    store_dir: str | Path | None = None,
    *,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """List recent saved runs, newest first, skipping unreadable files."""
    if store_dir is not None:
        directory = Path(store_dir)
    else:
        directory = default_runs_dir()
    if not directory.exists():
        return []
    entries: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            document = _normalise_run_document(data, source=path)
            stat = path.stat()
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        result = document["result"]
        entries.append(
            {
                "path": str(path),
                "name": document.get("name") or document["recipe"].get("name"),
                "recipe_name": document["recipe"].get("name"),
                "saved_utc": document.get("saved_utc")
                or result.get("timestamp_utc"),
                "version": result.get("version"),
                "summary": _run_headline(result),
                "mtime": stat.st_mtime,
            }
        )
    entries.sort(
        key=lambda entry: (entry.get("saved_utc") or "", entry.get("mtime", 0.0)),
        reverse=True,
    )
    if limit is not None:
        return entries[:limit]
    return entries


def compare_saved_runs(
    a_path: str | Path,
    b_path: str | Path,
) -> dict[str, Any]:
    """Compare two saved runs (or recipe/result JSON files)."""
    return compare(load_run(a_path)["result"], load_run(b_path)["result"])


__all__ = [
    "MODEL_DESCRIPTION",
    "MODEL_UNITS",
    "SAVED_RUN_KIND",
    "SWEEP_TARGETS",
    "VERSION",
    "build_sweep_manifest",
    "collect_sources",
    "compare",
    "compare_saved_runs",
    "default_runs_dir",
    "flatten_outputs",
    "format_compare_text",
    "format_result_text",
    "list_runs",
    "load_run",
    "parse_sweep_spec",
    "provenance_text",
    "run_recipe",
    "runs_dir",
    "save_run",
    "sweep",
    "sweep_values",
    "write_csv",
    "write_json",
]
