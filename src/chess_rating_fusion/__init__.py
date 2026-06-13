"""Bayesian inverse-variance fusion of FIDE, Chess.com and Lichess ratings.

Public API:
    Rating, Prior, Calibration, TimeControl, FusionResult, fuse
    InvalidRatingError, MissingSigmaWarning, ProvisionalRatingWarning

See README.md and docs/derivation.md for the mathematical background.
"""

from __future__ import annotations

from ._version import __version__
from .calibration import Calibration, TimeControl
from .exceptions import (
    ChessRatingFusionError,
    InvalidRatingError,
    MissingSigmaWarning,
    ProvisionalRatingWarning,
)
from .fusion import fuse
from .models import FusionResult, Prior, Rating

__all__ = [
    "__version__",
    "Rating",
    "Prior",
    "Calibration",
    "TimeControl",
    "FusionResult",
    "fuse",
    "ChessRatingFusionError",
    "InvalidRatingError",
    "MissingSigmaWarning",
    "ProvisionalRatingWarning",
]
