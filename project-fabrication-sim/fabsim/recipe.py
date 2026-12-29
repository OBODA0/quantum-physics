"""Versioned recipe schema for the silicon thermal-budget simulator.

A recipe describes one run of the oxidation and two-step dopant-diffusion
kernels.  The schema is versioned (`schema_version: 1`) and built from frozen
dataclasses, so a recipe can be constructed in code, saved to JSON, loaded
back and passed to `fabsim.study.run_recipe` without changing its values.

Units are fixed and match the kernels:

- oxidation temperature in degrees Celsius and time in hours;
- predeposition and drive-in temperature in degrees Celsius and time in
  seconds;
- background and surface concentrations in cm^-3;
- initial oxide thickness in nanometres;
- an optional tau override in hours.

The three worked recipes in `presets()` come from the repository evidence:

- dry 100 nm at 1000 C on (100), 2.8539 h: constants.md section 4.1 (branch
  `research/p2-constants`), tests/test_handcheck_oxidation.py and the first
  row of report/tables/table_handcheck.md;
- wet 500 nm at 1100 C on (100), 0.6714 h: constants.md section 4.2,
  tests/test_handcheck_oxidation.py and the second row of
  report/tables/table_handcheck.md;
- Deck 05 boron predeposition (900 C, 600 s, C_s = 1.3e20 cm^-3) plus
  drive-in (1100 C, 3600 s) at C_B = 1e16 cm^-3: constants.md sections
  4.7-4.9, tests/test_handcheck_diffusion.py and the Deck 05 rows of
  report/tables/table_parameters.md.
"""

from __future__ import annotations

import json
import math
import numbers
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

AMBIENTS = ("dry", "wet")
ORIENTATIONS = ("100", "111")
RATE_MODELS = ("table", "arrhenius")
SPECIES = ("B", "P", "As")

# Background concentration used by oxidation-only presets.  The value is the
# Deck 05 background (constants.md sections 4.7-4.9; report/tables/
# table_parameters.md "Diffusion: Deck 05 C_B"); an oxidation-only recipe does
# not read it, but the schema keeps it positive and explicit.
_PRESET_BACKGROUND_CM3 = 1.0e16


def _require_string(name: str, value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string; got {value!r}")
    return value


def _require_nonempty_string(name: str, value: Any) -> str:
    text = _require_string(name, value)
    if not text.strip():
        raise ValueError(f"{name} must be a non-empty string; got {value!r}")
    return text


def _require_positive_float(name: str, value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")
    return number


def _require_nonnegative_float(name: str, value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")
    number = float(value)
    if not math.isfinite(number) or number < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")
    return number


def _require_mapping(data: Any, where: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"{where} must be a JSON object; got {type(data).__name__}")
    return data


def _check_keys(
    data: dict[str, Any],
    *,
    allowed: set[str],
    required: set[str],
    where: str,
) -> None:
    unknown = sorted((key for key in data if key not in allowed), key=str)
    if unknown:
        raise ValueError(f"unknown key(s) in {where}: {unknown}")
    missing = sorted(required - set(data))
    if missing:
        raise ValueError(f"missing required key(s) in {where}: {missing}")


@dataclass(frozen=True)
class OxidationLeg:
    """One thermal-oxidation leg: ambient, temperature and duration."""

    ambient: str
    temperature_c: float
    time_h: float

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "temperature_c", _require_positive_float("temperature_c", self.temperature_c)
        )
        object.__setattr__(self, "time_h", _require_positive_float("time_h", self.time_h))
        self.validate()

    def validate(self) -> None:
        """Validate the ambient and the already-normalised numeric fields."""
        _require_string("ambient", self.ambient)
        if self.ambient not in AMBIENTS:
            raise ValueError(
                f"ambient must be one of {AMBIENTS}; got {self.ambient!r}"
            )
        _require_positive_float("temperature_c", self.temperature_c)
        _require_positive_float("time_h", self.time_h)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ambient": self.ambient,
            "temperature_c": self.temperature_c,
            "time_h": self.time_h,
        }

    @classmethod
    def from_dict(
        cls, data: Any, *, where: str = "oxidation leg"
    ) -> "OxidationLeg":
        mapping = _require_mapping(data, where)
        _check_keys(
            mapping,
            allowed={"ambient", "temperature_c", "time_h"},
            required={"ambient", "temperature_c", "time_h"},
            where=where,
        )
        return cls(
            ambient=mapping["ambient"],
            temperature_c=mapping["temperature_c"],
            time_h=mapping["time_h"],
        )


@dataclass(frozen=True)
class Predeposition:
    """Constant-source predeposition step; surface concentration is optional."""

    species: str
    temperature_c: float
    time_s: float
    surface_cm3: float | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "temperature_c", _require_positive_float("temperature_c", self.temperature_c)
        )
        object.__setattr__(self, "time_s", _require_positive_float("time_s", self.time_s))
        if self.surface_cm3 is not None:
            object.__setattr__(
                self,
                "surface_cm3",
                _require_positive_float("surface_cm3", self.surface_cm3),
            )
        self.validate()

    def validate(self) -> None:
        """Validate the species, time, temperature and optional C_s."""
        _require_string("species", self.species)
        if self.species not in SPECIES:
            raise ValueError(
                f"species must be one of {SPECIES}; got {self.species!r}"
            )
        _require_positive_float("temperature_c", self.temperature_c)
        _require_positive_float("time_s", self.time_s)
        if self.surface_cm3 is not None:
            _require_positive_float("surface_cm3", self.surface_cm3)

    def to_dict(self) -> dict[str, Any]:
        return {
            "species": self.species,
            "temperature_c": self.temperature_c,
            "time_s": self.time_s,
            "surface_cm3": self.surface_cm3,
        }

    @classmethod
    def from_dict(
        cls, data: Any, *, where: str = "predeposition"
    ) -> "Predeposition":
        mapping = _require_mapping(data, where)
        _check_keys(
            mapping,
            allowed={"species", "temperature_c", "time_s", "surface_cm3"},
            required={"species", "temperature_c", "time_s"},
            where=where,
        )
        return cls(
            species=mapping["species"],
            temperature_c=mapping["temperature_c"],
            time_s=mapping["time_s"],
            surface_cm3=mapping.get("surface_cm3"),
        )


@dataclass(frozen=True)
class DriveIn:
    """Limited-source Gaussian drive-in step."""

    temperature_c: float
    time_s: float

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "temperature_c", _require_positive_float("temperature_c", self.temperature_c)
        )
        object.__setattr__(self, "time_s", _require_positive_float("time_s", self.time_s))
        self.validate()

    def validate(self) -> None:
        """Validate the already-normalised temperature and time."""
        _require_positive_float("temperature_c", self.temperature_c)
        _require_positive_float("time_s", self.time_s)

    def to_dict(self) -> dict[str, Any]:
        return {
            "temperature_c": self.temperature_c,
            "time_s": self.time_s,
        }

    @classmethod
    def from_dict(cls, data: Any, *, where: str = "drivein") -> "DriveIn":
        mapping = _require_mapping(data, where)
        _check_keys(
            mapping,
            allowed={"temperature_c", "time_s"},
            required={"temperature_c", "time_s"},
            where=where,
        )
        return cls(
            temperature_c=mapping["temperature_c"],
            time_s=mapping["time_s"],
        )


_RECIPE_ALLOWED_KEYS = {
    "schema_version",
    "name",
    "oxidation_steps",
    "predeposition",
    "drivein",
    "background_cm3",
    "orientation",
    "rate_model",
    "initial_oxide_nm",
    "tau_override_h",
}
_RECIPE_REQUIRED_KEYS = {"schema_version", "name", "background_cm3"}


@dataclass(frozen=True)
class Recipe:
    """One complete oxidation and/or dopant-diffusion recipe."""

    name: str
    oxidation_steps: tuple[OxidationLeg, ...]
    predeposition: Predeposition | None
    drivein: DriveIn | None
    background_cm3: float
    orientation: str = "100"
    rate_model: str = "table"
    initial_oxide_nm: float = 0.0
    tau_override_h: float | None = None

    def __post_init__(self) -> None:
        if isinstance(self.oxidation_steps, (str, bytes)) or not isinstance(
            self.oxidation_steps, (list, tuple)
        ):
            raise ValueError(
                "oxidation_steps must be a list or tuple of OxidationLeg; "
                f"got {type(self.oxidation_steps).__name__}"
            )
        steps = tuple(self.oxidation_steps)
        for index, leg in enumerate(steps):
            if not isinstance(leg, OxidationLeg):
                raise ValueError(
                    f"oxidation_steps[{index}] must be an OxidationLeg; "
                    f"got {type(leg).__name__}"
                )
        object.__setattr__(self, "oxidation_steps", steps)

        if self.predeposition is not None and not isinstance(
            self.predeposition, Predeposition
        ):
            raise ValueError(
                "predeposition must be a Predeposition or None; "
                f"got {type(self.predeposition).__name__}"
            )
        if self.drivein is not None and not isinstance(self.drivein, DriveIn):
            raise ValueError(
                f"drivein must be a DriveIn or None; got {type(self.drivein).__name__}"
            )

        object.__setattr__(
            self,
            "background_cm3",
            _require_positive_float("background_cm3", self.background_cm3),
        )
        if isinstance(self.orientation, int) and not isinstance(self.orientation, bool):
            if self.orientation in (100, 111):
                object.__setattr__(self, "orientation", str(self.orientation))
        object.__setattr__(
            self,
            "initial_oxide_nm",
            _require_nonnegative_float("initial_oxide_nm", self.initial_oxide_nm),
        )
        if self.tau_override_h is not None:
            object.__setattr__(
                self,
                "tau_override_h",
                _require_nonnegative_float("tau_override_h", self.tau_override_h),
            )
        self.validate()

    def validate(self) -> None:
        """Validate every field and the recipe-level consistency rules."""
        _require_nonempty_string("name", self.name)
        _require_string("orientation", self.orientation)
        if self.orientation not in ORIENTATIONS:
            raise ValueError(
                f"orientation must be one of {ORIENTATIONS}; got {self.orientation!r}"
            )
        _require_string("rate_model", self.rate_model)
        if self.rate_model not in RATE_MODELS:
            raise ValueError(
                f"rate_model must be one of {RATE_MODELS}; got {self.rate_model!r}"
            )
        _require_positive_float("background_cm3", self.background_cm3)
        _require_nonnegative_float("initial_oxide_nm", self.initial_oxide_nm)
        if self.tau_override_h is not None:
            _require_nonnegative_float("tau_override_h", self.tau_override_h)

        for index, leg in enumerate(self.oxidation_steps):
            if not isinstance(leg, OxidationLeg):
                raise ValueError(
                    f"oxidation_steps[{index}] must be an OxidationLeg; "
                    f"got {type(leg).__name__}"
                )
            leg.validate()

        if self.predeposition is not None:
            if not isinstance(self.predeposition, Predeposition):
                raise ValueError(
                    "predeposition must be a Predeposition or None; "
                    f"got {type(self.predeposition).__name__}"
                )
            self.predeposition.validate()
        if self.drivein is not None:
            if not isinstance(self.drivein, DriveIn):
                raise ValueError(
                    f"drivein must be a DriveIn or None; got {type(self.drivein).__name__}"
                )
            self.drivein.validate()

        if self.initial_oxide_nm > 0.0 and self.tau_override_h is not None:
            raise ValueError(
                "specify either initial_oxide_nm or tau_override_h, not both"
            )
        if not self.oxidation_steps and self.predeposition is None and self.drivein is None:
            raise ValueError(
                "recipe must contain at least one oxidation step, a predeposition, "
                "or a drive-in"
            )
        if self.drivein is not None:
            if self.predeposition is None:
                raise ValueError(
                    "drivein requires a predeposition to supply the inherited dose"
                )
            if self.predeposition.surface_cm3 is None:
                raise ValueError(
                    "drivein requires predeposition.surface_cm3 to compute the "
                    "inherited dose"
                )
        if (
            self.predeposition is not None
            and self.predeposition.surface_cm3 is not None
            and self.background_cm3 >= self.predeposition.surface_cm3
        ):
            raise ValueError(
                "background_cm3 must be below predeposition.surface_cm3 so a "
                f"junction exists; got C_B={self.background_cm3!r}, "
                f"C_s={self.predeposition.surface_cm3!r}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-ready dictionary with the schema version included."""
        return {
            "schema_version": SCHEMA_VERSION,
            "name": self.name,
            "oxidation_steps": [leg.to_dict() for leg in self.oxidation_steps],
            "predeposition": (
                None if self.predeposition is None else self.predeposition.to_dict()
            ),
            "drivein": None if self.drivein is None else self.drivein.to_dict(),
            "background_cm3": self.background_cm3,
            "orientation": self.orientation,
            "rate_model": self.rate_model,
            "initial_oxide_nm": self.initial_oxide_nm,
            "tau_override_h": self.tau_override_h,
        }

    @classmethod
    def from_dict(cls, data: Any) -> "Recipe":
        """Build a recipe from a dictionary, rejecting unknown keys."""
        mapping = _require_mapping(data, "recipe")
        _check_keys(
            mapping,
            allowed=_RECIPE_ALLOWED_KEYS,
            required=_RECIPE_REQUIRED_KEYS,
            where="recipe",
        )
        schema_version = mapping["schema_version"]
        if (
            isinstance(schema_version, bool)
            or not isinstance(schema_version, int)
            or schema_version != SCHEMA_VERSION
        ):
            raise ValueError(
                f"unsupported schema_version {schema_version!r}; expected "
                f"{SCHEMA_VERSION}"
            )

        steps_data = mapping.get("oxidation_steps", [])
        if not isinstance(steps_data, list):
            raise ValueError(
                "oxidation_steps must be a list; "
                f"got {type(steps_data).__name__}"
            )
        steps = tuple(
            OxidationLeg.from_dict(item, where=f"oxidation_steps[{index}]")
            for index, item in enumerate(steps_data)
        )

        predep_data = mapping.get("predeposition")
        predeposition = (
            None
            if predep_data is None
            else Predeposition.from_dict(predep_data, where="predeposition")
        )
        drive_data = mapping.get("drivein")
        drivein = (
            None if drive_data is None else DriveIn.from_dict(drive_data, where="drivein")
        )
        return cls(
            name=mapping["name"],
            oxidation_steps=steps,
            predeposition=predeposition,
            drivein=drivein,
            background_cm3=mapping["background_cm3"],
            orientation=mapping.get("orientation", "100"),
            rate_model=mapping.get("rate_model", "table"),
            initial_oxide_nm=mapping.get("initial_oxide_nm", 0.0),
            tau_override_h=mapping.get("tau_override_h"),
        )

    def save(self, path: str | Path) -> Path:
        """Write the recipe as deterministic JSON and return the path."""
        target = Path(path)
        if target.parent and not target.parent.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"
        target.write_text(text, encoding="utf-8")
        return target

    @classmethod
    def load(cls, path: str | Path) -> "Recipe":
        """Read a recipe JSON file; malformed JSON raises ValueError."""
        source = Path(path)
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid recipe JSON in {source}: {exc}") from exc
        return cls.from_dict(data)


PRESET_KEYS = ("dry_100nm_1000c", "wet_500nm_1100c", "deck05_boron")


def presets() -> dict[str, Recipe]:
    """Return the three worked recipes with sourced inputs.

    Each preset returns a fresh dictionary of immutable recipes; mutating the
    returned dictionary cannot change another caller's recipe.

    Sources for every input:

    - `dry_100nm_1000c`: 100 nm dry at 1000 C on (100) takes 2.8539 h
      (constants.md section 4.1; tests/test_handcheck_oxidation.py;
      report/tables/table_handcheck.md row 1).
    - `wet_500nm_1100c`: 500 nm wet at 1100 C on (100) takes 0.6714 h
      (constants.md section 4.2; tests/test_handcheck_oxidation.py;
      report/tables/table_handcheck.md row 2).
    - `deck05_boron`: boron predeposition at 900 C for 600 s with
      C_s = 1.3e20 cm^-3, drive-in at 1100 C for 3600 s, C_B = 1e16 cm^-3
      (constants.md sections 4.7-4.9; tests/test_handcheck_diffusion.py;
      report/tables/table_parameters.md Deck 05 rows).
    """
    return {
        "dry_100nm_1000c": Recipe(
            name="dry_100nm_1000c",
            oxidation_steps=(OxidationLeg(ambient="dry", temperature_c=1000.0, time_h=2.8539),),
            predeposition=None,
            drivein=None,
            background_cm3=_PRESET_BACKGROUND_CM3,
            orientation="100",
            rate_model="table",
            initial_oxide_nm=0.0,
            tau_override_h=None,
        ),
        "wet_500nm_1100c": Recipe(
            name="wet_500nm_1100c",
            oxidation_steps=(OxidationLeg(ambient="wet", temperature_c=1100.0, time_h=0.6714),),
            predeposition=None,
            drivein=None,
            background_cm3=_PRESET_BACKGROUND_CM3,
            orientation="100",
            rate_model="table",
            initial_oxide_nm=0.0,
            tau_override_h=None,
        ),
        "deck05_boron": Recipe(
            name="deck05_boron",
            oxidation_steps=(),
            predeposition=Predeposition(
                species="B",
                temperature_c=900.0,
                time_s=600.0,
                surface_cm3=1.3e20,
            ),
            drivein=DriveIn(temperature_c=1100.0, time_s=3600.0),
            background_cm3=1.0e16,
            orientation="100",
            rate_model="table",
            initial_oxide_nm=0.0,
            tau_override_h=None,
        ),
    }


__all__ = [
    "AMBIENTS",
    "DriveIn",
    "ORIENTATIONS",
    "OxidationLeg",
    "PRESET_KEYS",
    "Predeposition",
    "RATE_MODELS",
    "Recipe",
    "SCHEMA_VERSION",
    "SPECIES",
    "presets",
]
