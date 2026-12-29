"""CLI and GUI rate-model parity tests over a small matrix."""

from __future__ import annotations

import json

import pytest

from fabsim.cli import main
from fabsim.gui import GuiInputs, compute


def _run_cli_json(
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
) -> tuple[int, dict | None, str]:
    rc = main([*argv, "--json"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out) if rc == 0 else None
    return rc, payload, captured.err


SINGLE_CASES = [
    (
        "tabulated-dry-100",
        dict(
            ambient="dry",
            temperature_c=1000.0,
            orientation="100",
            duration_h=1.0,
            rate_model="table",
        ),
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "100",
            "--time-h",
            "1",
        ],
    ),
    (
        "tabulated-wet-111",
        dict(
            ambient="wet",
            temperature_c=1100.0,
            orientation="111",
            duration_h=0.5,
            rate_model="table",
        ),
        [
            "--ambient",
            "wet",
            "--temperature-c",
            "1100",
            "--orientation",
            "111",
            "--time-h",
            "0.5",
        ],
    ),
    (
        "untabulated-arrhenius-dry-100",
        dict(
            ambient="dry",
            temperature_c=1050.0,
            orientation="100",
            duration_h=1.0,
            rate_model="arrhenius",
        ),
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1050",
            "--orientation",
            "100",
            "--time-h",
            "1",
            "--rate-model",
            "arrhenius",
        ],
    ),
    (
        "untabulated-arrhenius-wet-111",
        dict(
            ambient="wet",
            temperature_c=1050.0,
            orientation="111",
            duration_h=1.0,
            rate_model="arrhenius",
        ),
        [
            "--ambient",
            "wet",
            "--temperature-c",
            "1050",
            "--orientation",
            "111",
            "--time-h",
            "1",
            "--rate-model",
            "arrhenius",
        ],
    ),
]


@pytest.mark.parametrize(
    ("case", "gui_kwargs", "cli_argv"),
    SINGLE_CASES,
    ids=[case[0] for case in SINGLE_CASES],
)
def test_single_step_cli_and_gui_agree(
    case: str,
    gui_kwargs: dict,
    cli_argv: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc, payload, err = _run_cli_json(capsys, cli_argv)
    assert rc == 0, err
    assert payload is not None
    result = compute(GuiInputs(**gui_kwargs))
    assert payload["rate_model"] == gui_kwargs["rate_model"]
    assert payload["outputs"]["thickness_nm"] == pytest.approx(
        result.thickness_nm, rel=1e-12
    )
    assert payload["outputs"]["source"] == result.oxidation_source


REJECT_CASES = [
    (
        "table-dry-1050-100",
        dict(
            ambient="dry",
            temperature_c=1050.0,
            orientation="100",
            duration_h=1.0,
            rate_model="table",
        ),
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1050",
            "--orientation",
            "100",
            "--time-h",
            "1",
        ],
    ),
    (
        "table-wet-1050-111",
        dict(
            ambient="wet",
            temperature_c=1050.0,
            orientation="111",
            duration_h=1.0,
            rate_model="table",
        ),
        [
            "--ambient",
            "wet",
            "--temperature-c",
            "1050",
            "--orientation",
            "111",
            "--time-h",
            "1",
        ],
    ),
]


@pytest.mark.parametrize(
    ("case", "gui_kwargs", "cli_argv"),
    REJECT_CASES,
    ids=[case[0] for case in REJECT_CASES],
)
def test_table_rejects_untabulated_temperature_in_cli_and_gui(
    case: str,
    gui_kwargs: dict,
    cli_argv: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc, payload, err = _run_cli_json(capsys, cli_argv)
    assert rc == 2
    assert payload is None
    assert "not tabulated" in err
    assert f"{gui_kwargs['temperature_c']:g}" in err
    assert "arrhenius" in err

    with pytest.raises(ValueError) as excinfo:
        compute(GuiInputs(**gui_kwargs))
    message = str(excinfo.value)
    assert "not tabulated" in message
    assert f"{gui_kwargs['temperature_c']:g}" in message
    assert "arrhenius" in message


SEQUENCE_CASES = [
    (
        "tabulated-dry-wet-100",
        dict(
            orientation="100",
            rate_model="table",
            sequence="dry 1000 1; wet 920 1",
        ),
        [
            "--step",
            "dry:1000:1",
            "--step",
            "wet:920:1",
            "--orientation",
            "100",
        ],
    ),
    (
        "tabulated-wet-dry-111",
        dict(
            orientation="111",
            rate_model="table",
            sequence="wet 920 1; dry 1000 1",
        ),
        [
            "--step",
            "wet:920:1",
            "--step",
            "dry:1000:1",
            "--orientation",
            "111",
        ],
    ),
    (
        "arrhenius-untabulated-100",
        dict(
            orientation="100",
            rate_model="arrhenius",
            sequence="dry 1050 1; wet 920 1",
        ),
        [
            "--step",
            "dry:1050:1",
            "--step",
            "wet:920:1",
            "--orientation",
            "100",
            "--rate-model",
            "arrhenius",
        ],
    ),
]


@pytest.mark.parametrize(
    ("case", "gui_kwargs", "cli_argv"),
    SEQUENCE_CASES,
    ids=[case[0] for case in SEQUENCE_CASES],
)
def test_sequence_cli_and_gui_agree(
    case: str,
    gui_kwargs: dict,
    cli_argv: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc, payload, err = _run_cli_json(capsys, cli_argv)
    assert rc == 0, err
    assert payload is not None
    result = compute(GuiInputs(**gui_kwargs))
    assert payload["rate_model"] == gui_kwargs["rate_model"]
    assert payload["outputs"]["final_thickness_nm"] == pytest.approx(
        result.thickness_nm, rel=1e-12
    )


def test_sequence_table_rejects_untabulated_leg_in_cli_and_gui(
    capsys: pytest.CaptureFixture[str],
) -> None:
    cli_argv = [
        "--step",
        "dry:1050:1",
        "--step",
        "wet:920:1",
        "--orientation",
        "100",
    ]
    rc, payload, err = _run_cli_json(capsys, cli_argv)
    assert rc == 2
    assert payload is None
    assert "not tabulated" in err
    assert "1050" in err
    assert "arrhenius" in err

    with pytest.raises(ValueError) as excinfo:
        compute(
            GuiInputs(
                orientation="100",
                rate_model="table",
                sequence="dry 1050 1; wet 920 1",
            )
        )
    message = str(excinfo.value)
    assert "not tabulated" in message
    assert "1050" in message
    assert "arrhenius" in message
