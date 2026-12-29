"""Tests for docs/api.md snippets and the public fabsim package exports."""

from __future__ import annotations

import contextlib
import io
import re
from pathlib import Path

import fabsim

REPO_ROOT = Path(__file__).resolve().parents[2]
DOCS_PATH = REPO_ROOT / "docs" / "api.md"
PYTHON_BLOCK_RE = re.compile(r"```python\n(.*?)```", re.DOTALL)

REQUIRED_PUBLIC_NAMES = {
    "OxidationStep",
    "Recipe",
    "OxidationLeg",
    "Predeposition",
    "DriveIn",
    "presets",
    "oxidize_step",
    "lookup_constants",
    "run_oxidation_sequence",
    "diffusivity",
    "predeposition",
    "drivein",
    "thermal_budget",
    "run_recipe",
    "sweep",
    "compare",
    "write_csv",
    "write_json",
    "list_models",
    "get_model",
    "list_constants",
    "get_constant",
    "registry_to_dict",
    "Registry",
}

REQUIRED_SECTIONS = (
    "## Oxidation kernels",
    "## Dopant diffusion and thermal budget",
    "## Recipe schema",
    "## Study helpers",
    "## Registry",
    "## Plugin seam",
)

EXPECTED_SNIPPET_OUTPUTS = (
    "0.2.0 7 71",
    "0.2772 um, tau 0.37 h, time 2.8539 h",
    "0.213006 um after 2 h",
    "D=9.308e-16 cm^2/s, Q=1.096e+14 cm^-2",
    "predep x_j=41.8 nm",
    "drive-in x_j=1077.8 nm",
    "budget sqrt(Dt)=227.8 nm",
    "500.0118 nm, 2 sweep rows, csv exists True",
    "identical=True final=99.9992 nm",
    "json exists True, text lines",
    "7 DECK04 1.68 dimensionless",
    "EXAMPLE 1.5",
)


def test_api_doc_exists_and_has_required_sections() -> None:
    text = DOCS_PATH.read_text(encoding="utf-8")
    for section in REQUIRED_SECTIONS:
        assert section in text
    assert "fabsim.models" in text
    assert "fabsim constants --json" in text
    assert "fabsim models --json" in text


def test_api_doc_python_snippets_execute(
    tmp_path: Path,
    monkeypatch,
    capsys,
) -> None:
    text = DOCS_PATH.read_text(encoding="utf-8")
    blocks = PYTHON_BLOCK_RE.findall(text)
    assert len(blocks) >= 7

    monkeypatch.chdir(tmp_path)
    outputs: list[str] = []
    for index, block in enumerate(blocks, start=1):
        buffer = io.StringIO()
        namespace = {"__name__": "__main__"}
        with contextlib.redirect_stdout(buffer):
            exec(compile(block, f"{DOCS_PATH} block {index}", "exec"), namespace)
        outputs.append(buffer.getvalue())

    # capsys is not used for the snippet output, so nothing leaked to pytest.
    assert capsys.readouterr().out == ""
    combined = "\n".join(outputs)
    for expected in EXPECTED_SNIPPET_OUTPUTS:
        assert expected in combined, f"missing snippet output: {expected!r}"


def test_public_api_importable_from_package_root() -> None:
    assert len(fabsim.__all__) == len(set(fabsim.__all__))
    missing_attrs = [name for name in fabsim.__all__ if not hasattr(fabsim, name)]
    assert missing_attrs == []
    missing_required = REQUIRED_PUBLIC_NAMES - set(fabsim.__all__)
    assert missing_required == set()
    assert fabsim.__version__ == "0.2.0"

    from fabsim import (  # noqa: F401
        DriveIn,
        OxidationLeg,
        OxidationStep,
        Predeposition,
        Recipe,
        Registry,
        compare,
        diffusivity,
        drivein,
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
        sweep,
        thermal_budget,
        write_csv,
        write_json,
    )
