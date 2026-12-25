# SPDX-License-Identifier: CERN-OHL-S-2.0
"""__NAME__ parametric CAD."""
from .model import build_part
from .params import VARIANTS, Params

__all__ = ["Params", "VARIANTS", "build_part"]
