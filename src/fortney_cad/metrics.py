# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Shape metrics for CAD regression tests and export manifests."""
from __future__ import annotations

from build123d import Shape


def shape_metrics(shape: Shape, *, density_g_cm3: float | None = None, ndigits: int = 4) -> dict:
    """Return deterministic, JSON-serialisable metrics for a build123d shape.

    Lengths are millimetres, volume is cubic millimetres. When ``density_g_cm3`` is
    given, ``mass_g`` is included (volume_mm3 / 1000 * density).
    """
    bb = shape.bounding_box()
    volume_mm3 = float(shape.volume)
    out: dict = {
        "volume_mm3": round(volume_mm3, ndigits),
        "size_mm": [round(float(v), ndigits) for v in (bb.size.X, bb.size.Y, bb.size.Z)],
        "min_mm": [round(float(v), ndigits) for v in (bb.min.X, bb.min.Y, bb.min.Z)],
        "max_mm": [round(float(v), ndigits) for v in (bb.max.X, bb.max.Y, bb.max.Z)],
        "solid_count": len(shape.solids()),
    }
    if density_g_cm3 is not None:
        out["mass_g"] = round(volume_mm3 / 1000.0 * float(density_g_cm3), ndigits)
    return out
