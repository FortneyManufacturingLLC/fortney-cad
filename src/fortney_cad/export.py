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
# STEP real literals (always contain a decimal point or an exponent).
_REAL_RE = re.compile(r"[-+]?(?:(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)")
_SIGNIFICANT_DIGITS = 11
_QUOTE = "'"


def _format_real(token: str) -> str:
    value = float(token)
    if value == 0.0:
        return "0."
    text = f"{value:.{_SIGNIFICANT_DIGITS}g}"
    if "e" in text or "E" in text:
        mantissa, exponent = text.lower().split("e")
        if "." not in mantissa:
            mantissa += "."
        exp = int(exponent)
        sign = "+" if exp >= 0 else "-"
        return f"{mantissa}E{sign}{abs(exp):02d}"
    return text if "." in text else text + "."


def _normalise_reals(line: str) -> str:
    """Round STEP reals outside quoted strings to 11 significant digits.

    OCCT/OCCT-adjacent geometry code can differ in the last few binary floating-point
    digits between operating systems (libm, FMA usage). Formatting numbers to 11
    significant digits (still nanometre-level precision for millimetre CAD) removes
    that platform jitter so generated STEP bytes are identical on Windows and Linux.
    """
    parts = line.split(_QUOTE)
    for i in range(0, len(parts), 2):
        parts[i] = _REAL_RE.sub(lambda m: _format_real(m.group(0)), parts[i])
    return _QUOTE.join(parts)


def export_step(shape, path: str | Path, *, write_pcurves: bool = False) -> Path:
    """Write ``shape`` as STEP with a normalised timestamp; return the output path.

    Use this instead of ``build123d.export_step`` for files that are committed to a
    product repository: the reusable CAD CI workflow regenerates the exports and fails
    when the bytes differ from what is committed.

    Two normalisations make the output byte-reproducible across operating systems:

    * Parameter-space curves (pcurves) are omitted by default. They are optional in
      STEP AP214 and recomputing them produces last-digit floating-point differences
      between platforms. Pass ``write_pcurves=True`` if a consumer needs them.
    * STEP real literals are rounded to 11 significant digits to discard last-bit
      floating-point differences in vertices and control points.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    _bd_export_step(shape, str(out), write_pcurves=write_pcurves)
    text = out.read_text(encoding="utf-8")
    text, count = _FILE_NAME_RE.subn(rf"\g<1>{_FIXED_STEP_TIMESTAMP}\g<3>", text, count=1)
    if count != 1:
        raise RuntimeError(f"could not normalise STEP timestamp in {out}")
    normalised = "\n".join(_normalise_reals(line) for line in text.splitlines()) + "\n"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(normalised)
    return out
