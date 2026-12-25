# SPDX-License-Identifier: CERN-OHL-S-2.0
"""__NAME__ geometry.

Starter shape: a rounded mounting plate with four corner holes. Replace
``build_part`` with the real product geometry; keep dimensions in ``params.py``.
The plate is centred on the origin with its thickness along Z (top face at +Z).
"""
from __future__ import annotations

from build123d import Axis, Box, BuildPart, Cylinder, Locations, Mode, Part, fillet

from .params import Params


def hole_positions(params: Params) -> list[tuple[float, float]]:
    """Centres of the four corner holes in the XY plane."""
    dx = params.length_mm / 2.0 - params.hole_inset_mm
    dy = params.width_mm / 2.0 - params.hole_inset_mm
    return [(sx * dx, sy * dy) for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]


def build_part(params: Params) -> Part:
    """Build one plate variant from its parameters (millimetres)."""
    with BuildPart() as part:
        Box(params.length_mm, params.width_mm, params.thickness_mm)
        fillet(part.edges().filter_by(Axis.Z), radius=params.corner_radius_mm)
        with Locations(*hole_positions(params)):
            Cylinder(
                radius=params.hole_diameter_mm / 2.0,
                height=params.thickness_mm + 2.0,
                mode=Mode.SUBTRACT,
            )
    return part.part
