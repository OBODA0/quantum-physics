"""Tests for Figure 6: the measured rightward shift and the numbers it prints."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest

from report.numbers_source import (figure_numbers, half_decay_s, shift_curves,
                                   shift_table)


def _outputs(tau, y, beta=0.85):
    return SimpleNamespace(
        autocorrelation=SimpleNamespace(tau_s=np.asarray(tau, dtype=float),
                                        g2_minus_1=np.asarray(y, dtype=float)),
        inputs=SimpleNamespace(intercept_beta=beta),
    )


def test_half_decay_is_the_half_height_point() -> None:
    """For a single exponential, g2 - 1 = beta/2 at tau = ln 2 / (2 Gamma)."""
    curve = next(c for c in shift_curves() if c.key == "size20")
    expected = np.log(2.0) / (2.0 * curve.gamma_bar_s_inv)
    assert curve.tau_half_s == pytest.approx(expected, rel=0.01)


def test_half_decay_refuses_a_curve_it_cannot_sample() -> None:
    """A grid that already starts below beta/2 would make the marker a guess."""
    tau = np.logspace(-7, -3, 50)
    y = np.full_like(tau, 0.1)
    with pytest.raises(ValueError, match="beta / 2"):
        half_decay_s(_outputs(tau, y))


def test_half_decay_interpolates_between_samples() -> None:
    """The crossing is interpolated in log tau, not snapped to the nearest sample."""
    tau = np.logspace(-5, -4, 200)
    beta = 0.85
    gamma = np.log(2.0) / (2.0 * 3.16e-5)      # half point at 31.6 us
    y = beta * np.exp(-2.0 * gamma * tau)
    assert half_decay_s(_outputs(tau, y, beta)) == pytest.approx(3.16e-5, rel=1e-2)


def test_larger_particles_decay_later_at_the_same_q() -> None:
    """Both sweeps share the instrument: one q, and tau_half grows with d0."""
    curves = {c.key: c for c in shift_curves()}
    qs = {c.outputs.q_m_inv for c in curves.values()}
    assert len(qs) == 1
    ordered = [curves[k].tau_half_s for k in ("size20", "size50", "size120")]
    assert ordered[0] < ordered[1] < ordered[2]


def test_every_printed_number_is_in_the_printed_block() -> None:
    """The block, not a second formatter, carries the values the figure legend shows."""
    block = "\n".join(shift_table())
    for name, value in figure_numbers().items():
        assert value in block, f"{name} = {value!r} is not in the block"
