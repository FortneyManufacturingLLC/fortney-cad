# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Shared build123d CAD toolkit for Fortney Manufacturing LLC product repositories.

Product repositories keep only product-specific parameters, geometry, tests and
exports. Generic helpers (coloured STEP export, metrics, scaffolding) live here.
"""
from .export import export_step
from .metrics import shape_metrics
from .step_builder import StepBuilder, expand_step_face_colors

__version__ = "0.1.0"

__all__ = [
    "StepBuilder",
    "expand_step_face_colors",
    "export_step",
    "shape_metrics",
    "__version__",
]
