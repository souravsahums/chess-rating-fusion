"""Source <-> FIDE affine calibration constants per time control.

A measurement on a non-FIDE source is modelled as

    R_source = alpha + beta * theta + noise

so the FIDE-equivalent estimate is

    theta_hat = (R_source - alpha) / beta

with variance (sigma_source / beta)^2.

The default constants below come from community regressions; they are not
authoritative. Pass your own `Calibration` instance to `fuse()` when you have
better-fitted constants (e.g. a dataset of players holding ratings on multiple
sites for the time control you care about).

Default sigma values are coarse fallbacks used only when the caller does not
supply an explicit sigma for a Rating. They will trigger MissingSigmaWarning.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict


class TimeControl(str, Enum):
    """Standard chess time-control buckets."""

    BULLET = "bullet"
    BLITZ = "blitz"
    RAPID = "rapid"
    CLASSICAL = "classical"


# (chesscom_alpha, chesscom_beta, lichess_alpha, lichess_beta)
# Source: see docs/citations.md (Lichess FAQ, Chess.com community regressions,
# Reddit r/chess long-running comparisons).
_DEFAULT_CALIBRATION_BY_TC: Dict[TimeControl, tuple] = {
    TimeControl.BULLET:    (150.0, 1.0, 400.0, 1.0),
    TimeControl.BLITZ:     (120.0, 1.0, 350.0, 1.0),
    TimeControl.RAPID:     (100.0, 1.0, 250.0, 1.0),
    TimeControl.CLASSICAL: ( 50.0, 1.0, 200.0, 1.0),
}


# Default fallback sigmas (per native scale) when a Rating supplies no sigma.
# Deliberately conservative so a missing-sigma input contributes little.
_DEFAULT_SIGMA_BY_TC: Dict[TimeControl, Dict[str, float]] = {
    TimeControl.BULLET:    {"fide": 100.0, "chesscom": 100.0, "lichess": 100.0},
    TimeControl.BLITZ:     {"fide":  90.0, "chesscom":  90.0, "lichess":  90.0},
    TimeControl.RAPID:     {"fide":  80.0, "chesscom":  80.0, "lichess":  80.0},
    TimeControl.CLASSICAL: {"fide":  70.0, "chesscom":  70.0, "lichess":  70.0},
}


@dataclass(frozen=True)
class Calibration:
    """Affine calibration source -> FIDE.

    For FIDE the identity is implicit: alpha=0, beta=1.

    Override any subset of fields; the rest are filled from the time-control
    defaults at fuse() time.
    """

    chesscom_alpha: float = float("nan")
    chesscom_beta: float = float("nan")
    lichess_alpha: float = float("nan")
    lichess_beta: float = float("nan")

    @classmethod
    def for_time_control(cls, tc: TimeControl) -> "Calibration":
        a_c, b_c, a_l, b_l = _DEFAULT_CALIBRATION_BY_TC[tc]
        return cls(
            chesscom_alpha=a_c,
            chesscom_beta=b_c,
            lichess_alpha=a_l,
            lichess_beta=b_l,
        )

    def filled(self, tc: TimeControl) -> "Calibration":
        """Return a Calibration with NaN slots filled from the TC defaults."""
        import math

        a_c, b_c, a_l, b_l = _DEFAULT_CALIBRATION_BY_TC[tc]
        return Calibration(
            chesscom_alpha=self.chesscom_alpha if math.isfinite(self.chesscom_alpha) else a_c,
            chesscom_beta=self.chesscom_beta if math.isfinite(self.chesscom_beta) else b_c,
            lichess_alpha=self.lichess_alpha if math.isfinite(self.lichess_alpha) else a_l,
            lichess_beta=self.lichess_beta if math.isfinite(self.lichess_beta) else b_l,
        )


def default_sigma(tc: TimeControl, source: str) -> float:
    """Fallback sigma on the source's native scale when the caller omits one."""
    try:
        return _DEFAULT_SIGMA_BY_TC[tc][source]
    except KeyError as exc:
        raise KeyError(
            f"no default sigma registered for time_control={tc!r} source={source!r}"
        ) from exc
