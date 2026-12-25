# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Parameters for __NAME__.

Every dimension the geometry depends on lives here so a variant is a new entry in
``VARIANTS``, not a second copy of the model. Units are millimetres.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Params:
    """Dimensions of one mounting-plate variant (starter shape)."""

    length_mm: float = 80.0
    width_mm: float = 50.0
    thickness_mm: float = 4.0
    corner_radius_mm: float = 4.0
    hole_diameter_mm: float = 3.4
    hole_inset_mm: float = 10.0


# Replace these starter variants with the real product family.
VARIANTS: dict[str, Params] = {
    "standard": Params(),
    "large": Params(
        length_mm=110.0,
        width_mm=70.0,
        thickness_mm=6.0,
        corner_radius_mm=6.0,
        hole_diameter_mm=4.5,
        hole_inset_mm=12.0,
    ),
}
