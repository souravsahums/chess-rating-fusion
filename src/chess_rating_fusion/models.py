"""Data models: Rating, Prior, FusionResult.

All models are immutable (frozen dataclasses) and validate on construction.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Mapping, Optional, Tuple

from .exceptions import InvalidRatingError

# Plausible rating bounds on the native scale of any of the three systems.
# Wide enough to admit any human rating ever recorded; tight enough to catch
# obvious typos (e.g. someone passing a percentage instead of an Elo).
_DEFAULT_MIN_RATING = 100.0
_DEFAULT_MAX_RATING = 3500.0

# Default prior on the FIDE scale.
# mu0=1500 is the historical Elo starting point and roughly the world median
# of rated adult club players. sigma0=350 covers ~800-2200 within +/-2sigma.
_DEFAULT_PRIOR_MU = 1500.0
_DEFAULT_PRIOR_SIGMA = 350.0


def _validate_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise InvalidRatingError(f"{name} must be a finite number, got {value!r}")


def _validate_rating_bounds(
    value: float,
    min_value: float = _DEFAULT_MIN_RATING,
    max_value: float = _DEFAULT_MAX_RATING,
) -> None:
    if not (min_value <= value <= max_value):
        raise InvalidRatingError(
            f"rating value {value!r} is outside the plausible range "
            f"[{min_value}, {max_value}]. If your data legitimately lies "
            f"outside, construct Rating with min_value/max_value overrides."
        )


@dataclass(frozen=True)
class Rating:
    """A noisy measurement of a player's strength from a single source.

    Attributes:
        value: The rating on the source's native scale (FIDE Elo, Chess.com
            Glicko, Lichess Glicko-2, etc.).
        sigma: The 1-sigma measurement uncertainty on the same native scale.
            For Lichess and Chess.com this is the Glicko RD exposed by the API.
            For FIDE, use a rule of thumb (~60 for settled players) or
            leave as None to fall back to a coarse default.
        min_value, max_value: Plausibility bounds for the rating value.
            Defaults reject anything outside [100, 3500].
    """

    value: float
    sigma: Optional[float] = None
    min_value: float = _DEFAULT_MIN_RATING
    max_value: float = _DEFAULT_MAX_RATING

    def __post_init__(self) -> None:
        _validate_finite("Rating.value", float(self.value))
        _validate_rating_bounds(float(self.value), self.min_value, self.max_value)
        if self.sigma is not None:
            _validate_finite("Rating.sigma", float(self.sigma))
            if self.sigma <= 0.0:
                raise InvalidRatingError(
                    f"Rating.sigma must be strictly positive, got {self.sigma!r}. "
                    "A non-positive sigma implies infinite precision, which is "
                    "never true of a real rating measurement."
                )


@dataclass(frozen=True)
class Prior:
    """Gaussian prior on the latent FIDE-scale skill theta.

    Defaults to N(1500, 350^2), appropriate for an adult club-player
    population. Lower mu for juniors, raise it for titled-player populations.

    Attributes:
        mu: Prior mean of latent skill (FIDE scale).
        sigma: Prior standard deviation. MUST be strictly positive and finite;
            use a large value (e.g. 1e6) to obtain an effectively flat prior.
    """

    mu: float = _DEFAULT_PRIOR_MU
    sigma: float = _DEFAULT_PRIOR_SIGMA

    def __post_init__(self) -> None:
        _validate_finite("Prior.mu", float(self.mu))
        _validate_finite("Prior.sigma", float(self.sigma))
        if self.sigma <= 0.0:
            raise InvalidRatingError(
                f"Prior.sigma must be strictly positive, got {self.sigma!r}."
            )

    @property
    def precision(self) -> float:
        """1 / sigma^2."""
        return 1.0 / (self.sigma * self.sigma)


@dataclass(frozen=True)
class FusionResult:
    """The output of `fuse()`.

    Attributes:
        rating: The unified rating on the FIDE scale (posterior mean of theta).
        sigma: 1-sigma posterior uncertainty on the FIDE scale.
        contributions: For each source key ('prior', 'fide', 'chesscom',
            'lichess'), its share of the total precision -- i.e. how much
            it pulled the answer. Always sums to 1.0.
        used_sources: The subset of {'fide', 'chesscom', 'lichess'} that
            actually contributed observations (sigma>0 and value present).
        is_prior_only: True iff no rating sources were available and the
            returned (rating, sigma) is exactly the prior.
        prior: The Prior used.
    """

    rating: float
    sigma: float
    contributions: Mapping[str, float] = field(default_factory=dict)
    used_sources: Tuple[str, ...] = ()
    is_prior_only: bool = False
    prior: Prior = field(default_factory=Prior)

    @property
    def ci95(self) -> Tuple[float, float]:
        """The 95% credible interval, computed as mean +/- 1.96 sigma."""
        half = 1.96 * self.sigma
        return (self.rating - half, self.rating + half)

    def __repr__(self) -> str:
        sources = ",".join(self.used_sources) if self.used_sources else "prior-only"
        return (
            f"FusionResult(rating={self.rating:.1f}, sigma={self.sigma:.1f}, "
            f"sources=[{sources}])"
        )
