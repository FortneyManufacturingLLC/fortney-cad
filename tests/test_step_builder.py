# SPDX-License-Identifier: GPL-3.0-only
"""Tests for the shared coloured-XCAF STEP writer."""
from __future__ import annotations

import re

from build123d import import_step

from fortney_cad import StepBuilder


def test_save_writes_coloured_step_with_per_face_styles(tmp_path):
    builder = StepBuilder()
    builder.box(0, 10, 0, 20, 0, 5, (0.81, 0.12, 0.05))
    builder.cyl(5, 10, 5, 9, 2.0, (0.05, 0.62, 0.14), sides=12)
    builder.cyl_y(5, 2.5, -5, 0, 1.0, (0.08, 0.11, 0.71))

    path = tmp_path / "sample.step"
    builder.save(str(path))

    text = path.read_text(encoding="utf-8")
    assert "COLOUR_RGB" in text
    # One solid-level style per solid plus the expanded per-face styles KiCad reads.
    styled_items = re.findall(r"= STYLED_ITEM\(", text)
    assert len(styled_items) > 3

    imported = import_step(str(path))
    solids = list(imported.solids())
    assert len(solids) == 3

    expected_volume = sum(float(shape.volume) for shape, _, _ in builder.items)
    actual_volume = sum(float(solid.volume) for solid in solids)
    assert abs(actual_volume - expected_volume) < 1e-3
