# SPDX-License-Identifier: GPL-3.0-only
"""Tests for deterministic STEP export."""
from __future__ import annotations

import re

import pytest
from build123d import Box, import_step

from fortney_cad import export_step


def test_export_step_is_byte_reproducible(tmp_path):
    part = Box(10, 20, 5)

    first = export_step(part, tmp_path / "a.step")
    second = export_step(part, tmp_path / "nested" / "b.step")

    assert first.read_bytes() == second.read_bytes()
    text = first.read_text(encoding="utf-8")
    match = re.search(r"FILE_NAME\('[^']*','([^']*)'", text)
    assert match is not None
    assert match.group(1) == "1970-01-01T00:00:00"

    imported = import_step(str(first))
    assert sum(float(s.volume) for s in imported.solids()) == pytest.approx(1000.0)


def test_export_step_omits_pcurves_by_default(tmp_path):
    part = Box(10, 20, 5)

    default = export_step(part, tmp_path / "default.step")
    with_pcurves = export_step(part, tmp_path / "pcurves.step", write_pcurves=True)

    assert "PCURVE" not in default.read_text(encoding="utf-8")
    assert "PCURVE" in with_pcurves.read_text(encoding="utf-8")
    assert len(default.read_text(encoding="utf-8").splitlines()) < len(
        with_pcurves.read_text(encoding="utf-8").splitlines()
    )
