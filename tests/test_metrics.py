# SPDX-License-Identifier: GPL-3.0-only
"""Tests for shape metrics."""
from __future__ import annotations

import pytest
from build123d import Box

from fortney_cad import shape_metrics


def test_shape_metrics_reports_volume_bounds_and_mass():
    metrics = shape_metrics(Box(10, 20, 30), density_g_cm3=1.24)

    assert metrics["volume_mm3"] == pytest.approx(6000.0)
    assert metrics["size_mm"] == pytest.approx([10.0, 20.0, 30.0])
    assert metrics["min_mm"] == pytest.approx([-5.0, -10.0, -15.0])
    assert metrics["max_mm"] == pytest.approx([5.0, 10.0, 15.0])
    assert metrics["solid_count"] == 1
    assert metrics["mass_g"] == pytest.approx(7.44)


def test_shape_metrics_omits_mass_without_density():
    metrics = shape_metrics(Box(10, 20, 30))
    assert "mass_g" not in metrics
