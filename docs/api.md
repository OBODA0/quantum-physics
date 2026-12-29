# fabsim Python API

`fabsim` is the Project II silicon thermal-budget simulator. This page documents the public Python API for the oxidation and diffusion kernels, the versioned recipe schema, the study helpers and the model and constant registry. Every `python` block below is executed by `project-fabrication-sim/tests/test_api_docs.py`.

The public names are importable from the package root. The module paths remain valid as well.

```python
import fabsim
from fabsim import (
    OxidationStep,
    Recipe,
    OxidationLeg,
    Predeposition,
    DriveIn,
    presets,
    oxidize_step,
    lookup_constants,
    run_oxidation_sequence,
    diffusivity,
    predeposition,
    drivein,
    thermal_budget,
    run_recipe,
    sweep,
    compare,
    write_csv,
    write_json,
    list_models,
    get_model,
    list_constants,
    get_constant,
    registry_to_dict,
    Registry,
)

print(fabsim.__version__, len(list_models()), len(list_constants()))
```

## Units

The kernels use fixed units. Recipe fields use the same units.

| Quantity | Unit |
|---|---|
| temperature | degrees Celsius |
| oxidation time | hours |
| oxidation thickness, `A` | micrometres |
| `B` | micrometres squared per hour |
| `B/A` | micrometres per hour |
| diffusion time | seconds |
| diffusivity `D` | centimetres squared per second |
| concentration, `C_s`, `C_B` | cm^-3 |
| dose `Q` | cm^-2 |
| diffusion length, junction depth | centimetres in the kernel, nanometres or micrometres in reports |

## Oxidation kernels

`lookup_constants(ambient, temperature_c, orientation="100", *, rate_model="table")` returns `OxidationConstants` with `A_um`, `B_um2_per_h`, `tau_h`, `source` and `rate_model`. The `table` model reads the D04 s13 Table 1 wet and Table 2 dry rows for (111) silicon and applies the 1.68 (100) factor to `A`. The `arrhenius` model evaluates `B = C1 exp(-E1/kT)` and `B/A = C2 exp(-E2/kT)` from D04 s16 Table 6.2 over 700 to 1200 C with `tau = 0`.

`oxidize_step` runs one leg from a duration or a target thickness. `run_oxidation_sequence` chains each leg's final thickness into the next leg as its initial oxide. `thickness_after_time_h`, `time_to_thickness_h`, `tau_from_initial_oxide_h`, `regime_for_thickness` and `regime_for_time` expose the closed-form pieces.

```python
from fabsim import OxidationStep, lookup_constants, oxidize_step, run_oxidation_sequence

consts = lookup_constants("dry", 1000.0, "100", rate_model="table")
step = oxidize_step(
    ambient="dry",
    temperature_c=1000.0,
    target_thickness_um=0.1,
    orientation="100",
    rate_model="table",
)
sequence = run_oxidation_sequence(
    [
        OxidationStep(ambient="wet", temperature_c=920.0, duration_h=1.0, orientation="100"),
        OxidationStep(ambient="dry", temperature_c=1000.0, duration_h=1.0, orientation="100"),
    ]
)
print(f"{consts.A_um:.4f} um, tau {consts.tau_h:g} h, time {step.elapsed_h:.4f} h")
print(f"{sequence.final_thickness_um:.6f} um after {sequence.total_time_h:g} h")
```

The dry 100 nm case at 1000 C on (100) takes 2.8539 h. The D04 s19-s20 wet-dry cycle reaches 0.213006 um.

## Dopant diffusion and thermal budget

`diffusivity(species, temperature_c)` returns the intrinsic diffusivity in cm^2/s for `B`, `P` or `As` over 600 to 1200 C. `predeposition(temperature_c, time_s, species, surface_concentration_cm3)` returns `PredepositionResult` with `D_cm2_per_s`, `Q_cm2` and an `ErfcProfile`. `drivein(temperature_c, time_s, species, dose_cm2)` returns `DriveInResult` with a `GaussianProfile` and `surface_concentration_cm3`. `thermal_budget(species, steps)` accumulates `(Dt)_eff = sum D_i t_i` over `(temperature_c, time_s)` pairs.

The profile objects expose `concentration_at(x_cm)` and `junction_depth_cm(background_concentration_cm3)`.

```python
from fabsim import diffusivity, predeposition, drivein, thermal_budget

D = diffusivity("B", 900.0)
predep = predeposition(900.0, 600.0, "B", 1.3e20)
drive = drivein(1100.0, 3600.0, "B", predep.Q_cm2)
budget = thermal_budget("B", [(900.0, 600.0), (1100.0, 3600.0)])
print(f"D={D:.3e} cm^2/s, Q={predep.Q_cm2:.3e} cm^-2")
print(f"predep x_j={predep.profile.junction_depth_cm(1e16) * 1e7:.1f} nm")
print(f"drive-in x_j={drive.profile.junction_depth_cm(1e16) * 1e7:.1f} nm")
print(f"budget sqrt(Dt)={budget.diffusion_length_cm * 1e7:.1f} nm")
```

The Deck 05 boron example gives `D = 9.308e-16` cm^2/s, `Q = 1.096e14` cm^-2, predeposition junction 41.8 nm, drive-in junction 1077.8 nm and a 227.8 nm thermal-budget diffusion length.

## Recipe schema

`Recipe` is a frozen dataclass with `schema_version: 1`. `OxidationLeg`, `Predeposition` and `DriveIn` validate their fields. `Recipe.to_dict()` and `Recipe.from_dict()` round-trip a recipe, and `Recipe.save(path)` and `Recipe.load(path)` read and write deterministic JSON. `presets()` returns the three worked recipes `dry_100nm_1000c`, `wet_500nm_1100c` and `deck05_boron`.

```python
import tempfile
from pathlib import Path
from fabsim import Recipe, presets, run_recipe, sweep, write_csv

recipe = presets()["wet_500nm_1100c"]
with tempfile.TemporaryDirectory() as tmp:
    path = recipe.save(Path(tmp) / "wet.json")
    loaded = Recipe.load(path)
    result = run_recipe(loaded)
    rows = sweep(loaded, "oxidation_time_h", [0.2, 0.5])
    csv_path = write_csv(rows, Path(tmp) / "sweep.csv")
    print(
        f"{result['outputs']['oxidation']['final_thickness_nm']:.4f} nm, "
        f"{len(rows)} sweep rows, csv exists {csv_path.exists()}"
    )
```

## Study helpers

`run_recipe(recipe)` returns a dictionary with `version`, `timestamp_utc`, `rate_model`, `inputs` and `outputs`. The `outputs` sections are `oxidation`, `predeposition`, `drivein` and `thermal_budget`, with `None` for sections the recipe does not contain.

`sweep(recipe, target, values)` replaces one documented field over a sequence of values and returns one flat row per value. `compare(a, b)` returns per-output `a`, `b`, `diff`, `relative_diff`, `changed`, `identical` and `max_abs_diff`. `flatten_outputs(result)` returns the numeric leaves of an outputs tree. `write_csv(rows, path)` and `write_json(data, path)` write deterministic exports. `build_sweep_manifest`, `parse_sweep_spec`, `sweep_values`, `format_result_text`, `format_compare_text` and `provenance_text` support the CLI and GUI export paths.

```python
import tempfile
from pathlib import Path
from fabsim import presets, run_recipe, compare, flatten_outputs, format_result_text, write_json

a = run_recipe(presets()["dry_100nm_1000c"])
b = run_recipe(presets()["dry_100nm_1000c"])
diff = compare(a, b)
flat = flatten_outputs(a)
print(f"identical={diff['identical']} final={flat['oxidation.final_thickness_nm']:.4f} nm")
with tempfile.TemporaryDirectory() as tmp:
    out = write_json(a, Path(tmp) / "result.json")
    print(f"json exists {out.exists()}, text lines {len(format_result_text(a).splitlines())}")
```

`fabsim.study` and `fabsim.plotting` do not import Tkinter. `fabsim.plotting.export_plot` imports Matplotlib only when an export runs.

## Registry

`fabsim.registry` holds one `ModelEntry` per implemented model and one `ConstantEntry` per sourced constant. Each entry carries a name, units, validity range, assumptions, source string and source citation keys. The citation keys resolve in `CITATIONS`, which mirrors `project-fabrication-sim/references.md`.

`list_models()` and `list_constants()` return sorted tuples of entries. `get_model(name)` and `get_constant(name)` return one entry or raise `ValueError`. `registry_to_dict()` returns the JSON-ready view with `schema_version`, `entry_point_group`, `plugins`, `models`, `constants` and `citations`.

The constants come from the kernel tables and `constants.md`. `orientation_factor_110_100`, the wet O2 alternative ambient, the SI form of `k_B`, the oxide prose properties and the solid-solubility reference model are marked `implemented=False` in the registry. The (110) orientation factor is tabulated as 1.45 but `lookup_constants` accepts only 100 and 111.

```python
from fabsim import get_constant, get_model, list_constants, list_models, registry_to_dict

models = list_models()
table_model = get_model("deal_grove_table")
factor = get_constant("orientation_factor_111_100")
view = registry_to_dict()
print(len(models), table_model.citation_key, factor.value, factor.units)
print(sorted(view["models"][0]), len(view["constants"]))
```

### CLI views

The same registry is available from the command line:

```bash
fabsim models
fabsim models --json
fabsim constants
fabsim constants --json
fabsim constants orientation_factor_111_100 --json
```

`fabsim models --json` returns `schema_version`, `entry_point_group`, `plugins` and `models`. `fabsim constants --json` returns `schema_version`, `entry_point_group`, `plugins`, `constants` and `citations`. Both accept `--out PATH` to write the JSON view to a file.

## Plugin seam

Third party packages can add models, constants and citations without editing the kernels or the GUI. The entry point group is `fabsim.models`. Each entry point resolves to a callable `register(registry)` or to an object or module with a callable `register` method. `load_plugins(registry)` loads the group, calls each `register(registry)` and records the entry point names in `registry.plugins`.

In a plugin package's `pyproject.toml`:

```toml
[project.entry-points."fabsim.models"]
example = "fabsim_example_plugin:register"
```

The plugin module registers entries on the `Registry` it receives:

```python
from fabsim import Citation, ConstantEntry, ModelEntry, Registry

registry = Registry(load_entry_points=False)
registry.register_citation(
    Citation(
        key="EXAMPLE",
        citation="Example plugin source.",
        doi_or_url="https://example.invalid/plugin",
        checked="2026-12-29",
        notes="Documentation example only.",
    )
)
registry.register_constant(
    ConstantEntry(
        name="example_etch_rate",
        value=1.5,
        units="nm/s",
        validity="example range",
        assumptions=("Example plugin constant.",),
        source="example plugin",
        citation_keys=("EXAMPLE",),
    )
)
registry.register_model(
    ModelEntry(
        name="example_linear_etch",
        title="Example linear etch model",
        equation="d = r * t",
        units={"d": "nm", "r": "nm/s", "t": "s"},
        validity="example range",
        assumptions=("Example plugin model.",),
        source="example plugin",
        citation_keys=("EXAMPLE",),
        constants=("example_etch_rate",),
    )
)
print(
    registry.get_model("example_linear_etch").citation_key,
    registry.get_constant("example_etch_rate").value,
)
```

`Registry.register_model` and `Registry.register_constant` reject duplicate names, missing units, validity, assumptions or source, and citation keys that are not registered. `build_registry(load_entry_points=True)` includes installed plugins. `fabsim models` and `fabsim constants` use that path, so an installed plugin appears in both views. The test suite includes a working example plugin installed only in a temporary directory under `tests/test_registry.py`.
