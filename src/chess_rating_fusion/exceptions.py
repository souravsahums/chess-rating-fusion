"""Exception and warning types raised by chess_rating_fusion."""

from __future__ import annotations


class ChessRatingFusionError(Exception):
    """Base class for all errors raised by this package."""


class InvalidRatingError(ChessRatingFusionError, ValueError):
    """Raised when a Rating or Prior contains an invalid value.

    Cases:
        - non-finite value or sigma (NaN, +/-inf)
        - non-positive sigma
        - rating outside the configured plausible bounds
    """


class MissingSigmaWarning(UserWarning):
    """Emitted when a Rating has no sigma and a default had to be substituted.

    A default sigma is a coarse approximation. Pass an explicit sigma whenever
    you can — Lichess exposes RD via the public API, and Chess.com exposes it
    via /pub/player/{user}/stats.
    """


class ProvisionalRatingWarning(UserWarning):
    """Emitted when a rating's sigma indicates a provisional account.

    Glicko-2 considers RD >= 110 provisional (Lichess shows '?' next to it).
    The fusion still works — such ratings simply receive near-zero weight —
    but the caller is warned in case they want to treat it specially.
    """
