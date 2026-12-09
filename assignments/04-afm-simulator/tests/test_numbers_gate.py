"""Tests for the numbers gate: the PDF's text must agree with the committed code.

The gate is only worth its runtime if it fails when the two disagree, so most of these
tests are about the failure paths. The one slow test runs the real registry against the
committed PDF; the rest work on small synthetic text layers.
"""

from __future__ import annotations

import pathlib

import pytest

from afmsim.simulator import AFMInputs, simulate_afm

from report import check_numbers, numbers_source

BODY = ("1. Executive Summary & Design Assignment Alignment\n"
        "The soft benchmark reads 4.76 nm raw and 4.47 nm leveled, over 25 seeds.\n"
        "References\n")


def small_registry() -> dict[str, str]:
    """Two registered values, one of them a cell with two numbers in it."""
    return {"soft_contact_rmse_nm": "4.76", "soft_contact_leveled_rmse_nm": "4.47",
            "monte_carlo_seeds": "25 seeds"}


def test_gate_passes_on_the_committed_pdf() -> None:
    """The committed report is the one the gate has to pass: the numbers are current."""
    numbers = numbers_source.all_numbers()
    failures = check_numbers.check(check_numbers.pdf_text(check_numbers.DEFAULT_PDF), numbers)
    assert failures == []
    assert len(numbers) > 200, "the registry is suspiciously small"


def test_a_perturbed_number_fails_and_names_its_registration() -> None:
    """One changed digit in the PDF is a stale build, and the gate says which one."""
    doctored = BODY.replace("4.76 nm", "4.77 nm")
    failures = check_numbers.value_failures(doctored, small_registry())
    assert any("soft_contact_rmse_nm" in failure and "'4.76'" in failure
               for failure in failures), failures


def test_an_unregistered_number_fails() -> None:
    """A number no registration explains is a number typed by hand, and it fails."""
    doctored = BODY.replace("4.76 nm raw", "4.76 nm raw, 6.78 nm biased")
    failures = check_numbers.token_failures(doctored, small_registry())
    assert any("'6.78'" in failure for failure in failures), failures


def test_the_gate_matches_numbers_not_units() -> None:
    """A recorded limit, not a claim of coverage: the registry holds bare numerals.

    Units live in the prose around each number, so '4.47' printed in the wrong unit still
    matches. ``VERIFICATION.md`` names this; a check on units would have to register the
    formatted sentence, which the builder does not expose.
    """
    doctored = BODY.replace("4.47 nm leveled", "4.47 um leveled")
    assert check_numbers.value_failures(doctored, small_registry()) == []
    assert check_numbers.token_failures(doctored, small_registry()) == []


@pytest.mark.parametrize("line", [
    "Page 4 of 39",
    "Gerber [1], and later [2, 6]",
    "Figures 3, 4, and 5 present the maps",
    "Table 7 tests it",
    "(4) In addition, within the spherical regime",
    "2.3 Contact Mode: Hertz-Sneddon Mechanics",
    "the benchmark reads 4.76 nm",
])
def test_expected_exemptions_do_not_make_the_audit_fail(line: str) -> None:
    """Footers, citations, cross-references, notation and headings are not claims."""
    text = f"1. Executive Summary & Design Assignment Alignment\n{line}\n4.76\nReferences\n"
    assert check_numbers.token_failures(text, {"rmse": "4.76"}) == []


@pytest.mark.parametrize("line", ["Win32 PrintWindow", "Fused Silica (SiO2)",
                                  "Assignment 4"])
def test_names_with_digits_are_not_numbers(line: str) -> None:
    """A numeral glued to a word is part of a name, not a value to recompute."""
    text = f"1. Executive Summary & Design Assignment Alignment\n{line}\nReferences\n"
    assert check_numbers.token_failures(text, {}) == []


def test_numbers_come_from_the_model_not_from_the_pdf() -> None:
    """The registry is recomputed: the same run, done here independently, agrees."""
    out = simulate_afm(AFMInputs(surface="soft", roughness_ra_nm=10.0, mode="contact",
                                 force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0,
                                 grid_n=256, seed=42))
    numbers = numbers_source.quoted_numbers()
    assert out.contact_diag is not None
    assert numbers["soft_contact_rmse_nm"] == f"{out.errors.rmse_nm:.2f}"
    assert numbers["soft_contact_leveled_rmse_nm"] == f"{out.errors.leveled_rmse_nm:.2f}"
    assert numbers["soft_contact_mean_indent_nm"] == f"{out.contact_diag.mean_indentation_nm:.2f}"


def test_the_registry_reads_no_pdf() -> None:
    """numbers_source must not be able to agree with the PDF by reading it."""
    source = pathlib.Path(numbers_source.__file__).read_text(encoding="utf-8")
    for forbidden in ("pypdf", "PdfReader", ".pdf"):
        assert forbidden not in source, f"numbers_source mentions {forbidden!r}"
