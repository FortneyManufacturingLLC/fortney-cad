# SPDX-License-Identifier: GPL-3.0-only
"""Geometry regression checks for __NAME__."""
from __future__ import annotations

import math

import pytest
from fortney_cad import shape_metrics

from __PACKAGE__.model import build_part
from __PACKAGE__.params import VARIANTS


@pytest.mark.parametrize("variant", sorted(VARIANTS))
def test_variant_envelope_matches_parameters(variant: str) -> None:
    params = VARIANTS[variant]
    part = build_part(params)
    assert len(part.solids()) == 1

    metrics = shape_metrics(part)
    assert metrics["size_mm"] == pytest.approx(
        [params.length_mm, params.width_mm, params.thickness_mm], abs=1e-3
    )


@pytest.mark.parametrize("variant", sorted(VARIANTS))
def test_variant_volume_matches_parameters(variant: str) -> None:
    params = VARIANTS[variant]
    part = build_part(params)
    area = (
        params.length_mm * params.width_mm
        - (4.0 - math.pi) * params.corner_radius_mm**2
    )
    holes = 4.0 * math.pi * (params.hole_diameter_mm / 2.0) ** 2
    expected = (area - holes) * params.thickness_mm
    assert part.volume == pytest.approx(expected, rel=1e-4)
