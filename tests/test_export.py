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


def test_export_step_rounds_reals_to_eleven_significant_digits(tmp_path):
    from fortney_cad.export import _normalise_reals

    assert _normalise_reals("#1 = CARTESIAN_POINT('',(164.3281314741,96.693448092892,34.677));") == (
        "#1 = CARTESIAN_POINT('',(164.32813147,96.693448093,34.677));"
    )
    # Values inside quoted strings are left untouched.
    assert _normalise_reals("#2 = NAME('Open CASCADE STEP processor 8.0');") == (
        "#2 = NAME('Open CASCADE STEP processor 8.0');"
    )
    # Exponents keep a decimal point and signed two-digit exponent.
    assert _normalise_reals("#3 = UNCERTAINTY_MEASURE_WITH_UNIT(1.0E-07,#4);") == (
        "#3 = UNCERTAINTY_MEASURE_WITH_UNIT(1.E-07,#4);"
    )
    assert _normalise_reals("#5 = EDGE_CURVE('',#12,#13,#14,.T.);") == (
        "#5 = EDGE_CURVE('',#12,#13,#14,.T.);"
    )


def test_export_step_is_byte_stable_against_last_digit_jitter(tmp_path):
    from fortney_cad.export import _normalise_reals

    windows = "#1 = CARTESIAN_POINT('',(164.3281314741,96.693448092892,34.677));"
    linux = "#1 = CARTESIAN_POINT('',(164.3281314741,96.693448092891,34.677));"
    assert _normalise_reals(windows) == _normalise_reals(linux)
