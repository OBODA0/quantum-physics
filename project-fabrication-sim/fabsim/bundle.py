"""Reproducible study bundles for `fabsim`.

A study bundle is a ZIP archive with deterministic member metadata.  It holds:

- `recipe.json`: the schema version 1 recipe;
- `sweep.csv`: one row per swept value;
- `report.txt`: the plain-text report block for the recipe run, with the
  timestamp line pointing to `manifest.json`;
- `figures/*.png` and `figures/*.pdf`: oxidation, profile and sweep plots
  when Matplotlib is available (a `.txt` table fallback otherwise);
- `manifest.json`: version, UTC timestamp, inputs, model and source strings,
  row count, columns and the SHA-256 hash of every other member.

`create_bundle` writes the archive.  `verify_bundle` and `open_bundle` check
every member hash against the manifest before returning any content, so a
truncated or edited member fails loudly instead of being read as valid data.

The UTC timestamp lives only in `manifest.json`; `report.txt` points to it.
Apart from that timestamp, the contents are deterministic for the same recipe,
sweep specification and library versions.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import numbers
import zipfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import __version__
from .plotting import export_plot
from .recipe import SCHEMA_VERSION, Recipe
from .study import (
    MODEL_DESCRIPTION,
    MODEL_UNITS,
    build_sweep_manifest,
    collect_sources,
    format_result_text,
    parse_sweep_spec,
    run_recipe,
    sweep as study_sweep,
    write_csv,
)

BUNDLE_KIND = "fabsim.study_bundle"
BUNDLE_VERSION = 1
ZIP_DATE_TIME = (1980, 1, 1, 0, 0, 0)


def _utc_timestamp() -> str:
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(data: Any) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _normalise_sweep(sweep: str | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(sweep, str):
        return parse_sweep_spec(sweep)
    if not isinstance(sweep, Mapping):
        raise ValueError(
            f"sweep must be a spec string or mapping; got {type(sweep).__name__}"
        )
    if "target" not in sweep:
        raise ValueError("sweep mapping needs a target")
    target = str(sweep["target"])
    if "values" in sweep:
        values = [float(value) for value in sweep["values"]]
        if not values:
            raise ValueError("sweep values must not be empty")
        spec = parse_sweep_spec(
            f"{target}:{values[0]:g}:{values[-1]:g}:{len(values)}"
        )
        spec["values"] = values
        spec["start"] = values[0]
        spec["stop"] = values[-1]
        spec["steps"] = len(values)
        return spec
    if all(key in sweep for key in ("start", "stop", "steps")):
        return parse_sweep_spec(
            f"{target}:{sweep['start']:g}:{sweep['stop']:g}:{sweep['steps']}"
        )
    raise ValueError("sweep mapping needs values or start/stop/steps")


def _write_member(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=ZIP_DATE_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def _sweep_csv_bytes(rows: Sequence[Mapping[str, Any]]) -> bytes:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = write_csv(rows, Path(tmp) / "sweep.csv")
        return path.read_bytes()


def _available_plot_kinds(recipe: Recipe) -> list[str]:
    kinds: list[str] = []
    if recipe.oxidation_steps:
        kinds.append("oxidation")
    if recipe.predeposition is not None and recipe.predeposition.surface_cm3 is not None:
        kinds.append("profile")
    return kinds


def _sweep_plot_bytes(
    rows: Sequence[Mapping[str, Any]],
    target: str,
) -> dict[str, bytes]:
    import tempfile

    members: dict[str, bytes] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for suffix in (".png", ".pdf"):
            requested = Path(tmp) / f"sweep{suffix}"
            written = export_sweep_plot(rows, target, requested)
            rel = f"figures/{written.name}"
            members[rel] = written.read_bytes()
    return members


def _report_block(result: Mapping[str, Any]) -> str:
    """Return the report block with the timestamp delegated to manifest.json."""
    lines = []
    for line in format_result_text(result).splitlines():
        if line.startswith("Timestamp (UTC):"):
            lines.append("Timestamp (UTC): see manifest.json")
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def _figure_bytes(
    recipe: Recipe,
    rows: Sequence[Mapping[str, Any]],
    target: str,
) -> dict[str, bytes]:
    import tempfile

    members: dict[str, bytes] = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for kind in _available_plot_kinds(recipe):
            for suffix in (".png", ".pdf"):
                requested = root / "figures" / f"{kind}{suffix}"
                written = export_plot(recipe, kind, requested)
                rel = f"figures/{written.name}"
                members[rel] = written.read_bytes()
    if rows:
        members.update(_sweep_plot_bytes(rows, target))
    return members


def create_bundle(
    recipe: Recipe,
    out_path: str | Path,
    *,
    sweep: str | Mapping[str, Any],
    timestamp_utc: str | None = None,
) -> Path:
    """Write a reproducible study bundle ZIP and return its path."""
    if not isinstance(recipe, Recipe):
        raise ValueError(
            f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
        )
    recipe.validate()
    spec = _normalise_sweep(sweep)
    rows = study_sweep(recipe, spec["target"], spec["values"])
    result = run_recipe(recipe)
    timestamp = timestamp_utc or result["timestamp_utc"]
    result["timestamp_utc"] = timestamp

    recipe_bytes = _json_bytes(recipe.to_dict())
    sweep_bytes = _sweep_csv_bytes(rows)
    report_bytes = _report_block(result).encode("utf-8")
    members: dict[str, bytes] = {
        "recipe.json": recipe_bytes,
        "sweep.csv": sweep_bytes,
        "report.txt": report_bytes,
    }
    members.update(_figure_bytes(recipe, rows, spec["target"]))

    files = [
        {
            "path": name,
            "sha256": _sha256(data),
            "bytes": len(data),
        }
        for name, data in sorted(members.items())
    ]
    sweep_manifest = build_sweep_manifest(
        recipe,
        spec["target"],
        spec["values"],
        rows,
        sweep_spec=spec,
    )
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "kind": BUNDLE_KIND,
        "bundle_version": BUNDLE_VERSION,
        "version": __version__,
        "timestamp_utc": timestamp,
        "inputs": sweep_manifest["inputs"],
        "model": sweep_manifest["model"],
        "sources": collect_sources(result["outputs"]),
        "row_count": len(rows),
        "columns": sweep_manifest["columns"],
        "files": files,
    }
    members["manifest.json"] = _json_bytes(manifest)

    target_path = Path(out_path)
    if target_path.parent and not target_path.parent.exists():
        target_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        target_path,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for name in sorted(members):
            _write_member(archive, name, members[name])
    return target_path


def verify_bundle(path: str | Path) -> dict[str, Any]:
    """Verify every manifest hash in a bundle and return the manifest."""
    source = Path(path)
    try:
        archive = zipfile.ZipFile(source)
    except zipfile.BadZipFile as exc:
        raise ValueError(f"not a valid bundle zip: {source}: {exc}") from exc
    with archive:
        names = set(archive.namelist())
        if "manifest.json" not in names:
            raise ValueError(f"bundle {source} has no manifest.json")
        try:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid manifest.json in {source}: {exc}") from exc
        if not isinstance(manifest, dict):
            raise ValueError("bundle manifest must be a JSON object")
        if manifest.get("kind") != BUNDLE_KIND:
            raise ValueError(
                f"unexpected bundle kind {manifest.get('kind')!r}; expected {BUNDLE_KIND!r}"
            )
        entries = manifest.get("files")
        if not isinstance(entries, list) or not entries:
            raise ValueError("bundle manifest needs a non-empty files list")
        seen: set[str] = set()
        for entry in entries:
            if not isinstance(entry, Mapping):
                raise ValueError("manifest file entry must be an object")
            rel = entry.get("path")
            expected = entry.get("sha256")
            if not isinstance(rel, str) or not rel or not isinstance(expected, str):
                raise ValueError("manifest file entry needs path and sha256")
            if rel in seen:
                raise ValueError(f"duplicate manifest entry for {rel}")
            seen.add(rel)
            try:
                data = archive.read(rel)
            except KeyError as exc:
                raise ValueError(f"bundle missing member {rel}") from exc
            actual = _sha256(data)
            if actual != expected:
                raise ValueError(
                    f"hash mismatch for {rel}: manifest {expected}, actual {actual}"
                )
        extra = sorted(
            name
            for name in names
            if name != "manifest.json"
            and not name.endswith("/")
            and name not in seen
        )
        if extra:
            raise ValueError(
                f"bundle {source} has members absent from manifest.json: "
                + ", ".join(extra)
            )
        return manifest


def open_bundle(path: str | Path) -> dict[str, Any]:
    """Verify a bundle and return its read-only contents for inspection."""
    source = Path(path)
    manifest = verify_bundle(source)
    with zipfile.ZipFile(source) as archive:
        files = {
            name: archive.read(name)
            for name in sorted(archive.namelist())
            if not name.endswith("/")
        }
    if "recipe.json" not in files:
        raise ValueError("bundle has no recipe.json")
    try:
        recipe_data = json.loads(files["recipe.json"].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid recipe.json in bundle: {exc}") from exc
    recipe = Recipe.from_dict(recipe_data)
    report_text = files.get("report.txt", b"").decode("utf-8", errors="replace")
    sweep_csv = files.get("sweep.csv", b"").decode("utf-8", errors="replace")
    sweep_rows = list(csv.DictReader(io.StringIO(sweep_csv))) if sweep_csv else []
    return {
        "path": str(source),
        "manifest": manifest,
        "recipe": recipe,
        "recipe_dict": recipe.to_dict(),
        "report_text": report_text,
        "sweep_csv": sweep_csv,
        "sweep_rows": sweep_rows,
        "files": files,
        "file_names": sorted(files),
        "verified": True,
        "read_only": True,
    }


def bundle_summary_text(bundle: Mapping[str, Any]) -> str:
    """Return a plain-text summary of an opened bundle."""
    manifest = bundle.get("manifest", {})
    recipe = bundle.get("recipe")
    inputs = manifest.get("inputs", {})
    sweep_block = inputs.get("sweep", {}) if isinstance(inputs, Mapping) else {}
    entries = manifest.get("files", [])
    lines = [
        "fabsim study bundle (read-only, hashes verified)",
        f"Path: {bundle.get('path')}",
        f"Version: {manifest.get('version')}",
        f"Timestamp (UTC): {manifest.get('timestamp_utc')}",
        f"Recipe: {recipe.name if isinstance(recipe, Recipe) else inputs.get('recipe', {}).get('name')}",
        (
            f"Sweep: {sweep_block.get('target')} from {sweep_block.get('start')} "
            f"to {sweep_block.get('stop')} in {sweep_block.get('steps')} steps"
        ),
        f"Files: {len(entries)} (hashes verified)",
        "Members: " + ", ".join(sorted(bundle.get("file_names", []))),
        "",
        "Report block:",
        str(bundle.get("report_text", "")).strip(),
    ]
    return "\n".join(lines)


def _select_sweep_series(rows: Sequence[Mapping[str, Any]]) -> str:
    preferred = (
        "oxidation.final_thickness_nm",
        "drivein.junction_depth_nm",
        "predeposition.junction_depth_nm",
        "predeposition.dose_cm2",
        "thermal_budget.dt_eff_cm2",
    )
    available = {
        key
        for row in rows
        for key in row
        if key not in {"target", "value"}
    }
    for key in preferred:
        if key in available:
            return key
    for key in sorted(available):
        values = [row.get(key) for row in rows if row.get(key) is not None]
        if values and all(
            isinstance(value, numbers.Real) and not isinstance(value, bool)
            for value in values
        ):
            return key
    raise ValueError("sweep rows have no numeric output column to plot")


def sweep_plot_fallback_text(
    rows: Sequence[Mapping[str, Any]],
    target: str,
    series: str,
) -> str:
    lines = [
        f"fabsim sweep: {target}",
        f"value,{series}",
    ]
    for row in rows:
        lines.append(f"{row.get('value')},{row.get(series)}")
    return "\n".join(lines) + "\n"


def export_sweep_plot(
    rows: Sequence[Mapping[str, Any]],
    target: str,
    path: str | Path,
    *,
    dpi: int = 150,
) -> Path:
    """Export a sweep curve as PNG/PDF, or a text table without Matplotlib."""
    if not rows:
        raise ValueError("sweep plot needs at least one row")
    target_path = Path(path)
    suffix = target_path.suffix.lower()
    if suffix not in {".png", ".pdf"}:
        raise ValueError(f"sweep plot path must end in .png or .pdf; got {target_path}")
    series = _select_sweep_series(rows)
    values = [float(row["value"]) for row in rows]
    outputs = [float(row[series]) for row in rows]
    try:
        import matplotlib

        try:
            matplotlib.use("Agg", force=True)
        except Exception:  # pragma: no cover - backend already fixed
            pass
        import matplotlib.pyplot as plt
    except ImportError:
        fallback = target_path.with_suffix(".txt")
        fallback.parent.mkdir(parents=True, exist_ok=True)
        fallback.write_text(
            sweep_plot_fallback_text(rows, target, series), encoding="utf-8"
        )
        return fallback

    if target_path.parent and not target_path.parent.exists():
        target_path.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(6.4, 4.0), dpi=dpi)
    try:
        axis.plot(values, outputs, color="#1f4e79", linewidth=1.8)
        axis.set_xlabel(target)
        axis.set_ylabel(series)
        axis.set_title(f"Sweep: {target}")
        axis.grid(True, alpha=0.3)
        figure.tight_layout()
        if suffix == ".pdf":
            metadata = {
                "Creator": "fabsim",
                "Producer": "fabsim",
                "CreationDate": None,
            }
        else:
            metadata = {"Software": "fabsim"}
        figure.savefig(target_path, format=suffix[1:], dpi=dpi, metadata=metadata)
    finally:
        plt.close(figure)
    return target_path


__all__ = [
    "BUNDLE_KIND",
    "BUNDLE_VERSION",
    "bundle_summary_text",
    "create_bundle",
    "export_sweep_plot",
    "open_bundle",
    "sweep_plot_fallback_text",
    "verify_bundle",
]
