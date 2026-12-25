# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed exports for every variant of __NAME__.

Run from the repository root:

    uv run python -m __PACKAGE__.export

The reusable CAD workflow reruns this and fails when the committed files differ.
"""
from __future__ import annotations

import json
from pathlib import Path

from build123d import export_stl
from fortney_cad import export_step, shape_metrics

from .model import build_part
from .params import VARIANTS

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"


def main() -> int:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    metrics: dict[str, dict] = {}
    for name in sorted(VARIANTS):
        part = build_part(VARIANTS[name])
        export_step(part, EXPORTS / f"{name}.step")
        export_stl(part, str(EXPORTS / f"{name}.stl"))
        metrics[name] = shape_metrics(part)
        print(f"wrote exports for {name} ({metrics[name]['volume_mm3']} mm^3)")
    (EXPORTS / "metrics.json").write_text(
        json.dumps(metrics, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
