"""unirating — Bayesian inverse-variance fusion of FIDE, Chess.com and Lichess ratings.

Public API:
    Rating, Prior, Calibration, TimeControl, FusionResult, fuse
    InvalidRatingError, MissingSigmaWarning, ProvisionalRatingWarning

See README.md and docs/derivation.md for the mathematical background.
"""

from __future__ import annotations

from ._version import __version__
from .calibration import Calibration, TimeControl
from .exceptions import (
    InvalidRatingError,
    MissingSigmaWarning,
    ProvisionalRatingWarning,
    UniratingError,
)
from .fusion import fuse
from .models import FusionResult, Prior, Rating

__all__ = [
    "Calibration",
    "FusionResult",
    "InvalidRatingError",
    "MissingSigmaWarning",
    "Prior",
    "ProvisionalRatingWarning",
    "Rating",
    "TimeControl",
    "UniratingError",
    "__version__",
    "fuse",
]
