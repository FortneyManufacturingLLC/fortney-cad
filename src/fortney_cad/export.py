# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Deterministic, reviewable geometry exports for product repositories."""
from __future__ import annotations

import re
from pathlib import Path

from build123d import export_step as _bd_export_step

# OCCT writes the wall-clock export time into the STEP FILE_NAME entity. Replacing it
# with a fixed timestamp keeps committed STEP files byte-reproducible in CI.
_FIXED_STEP_TIMESTAMP = "1970-01-01T00:00:00"
_FILE_NAME_RE = re.compile(r"(FILE_NAME\(\s*'[^']*'\s*,\s*')([^']*)(')")


def export_step(shape, path: str | Path, *, write_pcurves: bool = False) -> Path:
    """Write ``shape`` as STEP with a normalised timestamp; return the output path.

    Use this instead of ``build123d.export_step`` for files that are committed to a
    product repository: the reusable CAD CI workflow regenerates the exports and fails
    when the bytes differ from what is committed.

    Parameter-space curves (pcurves) are omitted by default.  They are optional in
    STEP AP214 and recomputing them produces last-digit floating-point differences
    between operating systems, which would break byte-level drift checks when a
    Windows-authored commit is verified on a Linux runner.  Pass
    ``write_pcurves=True`` if a downstream consumer needs them.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    _bd_export_step(shape, str(out), write_pcurves=write_pcurves)
    text = out.read_text(encoding="utf-8")
    text, count = _FILE_NAME_RE.subn(rf"\g<1>{_FIXED_STEP_TIMESTAMP}\g<3>", text, count=1)
    if count != 1:
        raise RuntimeError(f"could not normalise STEP timestamp in {out}")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return out
