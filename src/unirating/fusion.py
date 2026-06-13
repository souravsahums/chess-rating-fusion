"""The fusion entry point.

`fuse()` computes the Bayesian posterior mean and standard deviation of the
latent FIDE-scale skill theta given any subset of {FIDE, Chess.com, Lichess}
ratings, with a Gaussian prior. See docs/derivation.md for the proof.
"""

from __future__ import annotations

import math
import warnings
from typing import Dict, List, Optional

from .calibration import Calibration, TimeControl, default_sigma
from .exceptions import (
    InvalidRatingError,
    MissingSigmaWarning,
    ProvisionalRatingWarning,
)
from .models import FusionResult, Prior, Rating

# Glicko-2 threshold beyond which Lichess displays '?' (provisional).
_PROVISIONAL_RD_THRESHOLD = 110.0


def _coerce_sigma(
    source: str,
    rating: Rating,
    tc: TimeControl,
) -> float:
    """Return the sigma to use for `rating`, emitting warnings where needed."""
    if rating.sigma is None:
        fallback = default_sigma(tc, source)
        warnings.warn(
            f"{source}: no sigma supplied; using default {fallback} for "
            f"time_control={tc.value!r}. Pass an explicit sigma (e.g. the "
            "Glicko RD from the API) for a tighter estimate.",
            MissingSigmaWarning,
            stacklevel=3,
        )
        return fallback

    sigma = float(rating.sigma)
    if source in {"chesscom", "lichess"} and sigma >= _PROVISIONAL_RD_THRESHOLD:
        warnings.warn(
            f"{source}: sigma={sigma} indicates a provisional rating "
            f"(>= {_PROVISIONAL_RD_THRESHOLD}); it will receive very little "
            "weight in the fusion.",
            ProvisionalRatingWarning,
            stacklevel=3,
        )
    return sigma


def fuse(
    *,
    fide: Optional[Rating] = None,
    chesscom: Optional[Rating] = None,
    lichess: Optional[Rating] = None,
    time_control: TimeControl = TimeControl.RAPID,
    prior: Optional[Prior] = None,
    calibration: Optional[Calibration] = None,
) -> FusionResult:
    """Fuse up to three ratings into a single FIDE-scale rating.

    Args:
        fide: FIDE rating measurement, or None if unavailable.
        chesscom: Chess.com rating measurement, or None if unavailable.
        lichess: Lichess rating measurement, or None if unavailable.
        time_control: Which time-control bucket the ratings belong to.
            All three Rating arguments MUST be from the same bucket --
            mixing time controls is a user error this function cannot
            detect, so the caller is responsible.
        prior: Gaussian prior over the latent skill theta on the FIDE scale.
            Defaults to N(1500, 350^2).
        calibration: Affine source->FIDE calibration. Any field left as NaN
            is filled from the per-time-control defaults. Defaults to the
            time-control defaults entirely.

    Returns:
        A FusionResult on the FIDE scale.

    Raises:
        TypeError: if `time_control` is not a TimeControl.
        InvalidRatingError: if any Rating or Prior is malformed
            (already raised at construction time, but re-raised here for
            programmatic checks like negative beta).
    """
    if not isinstance(time_control, TimeControl):
        raise TypeError(
            f"time_control must be a TimeControl, got {type(time_control).__name__}"
        )

    prior = prior if prior is not None else Prior()
    calibration = (calibration or Calibration()).filled(time_control)

    # Sanity-check calibration slopes -- a zero or non-finite beta would
    # produce a degenerate (infinite-variance) calibrated estimate.
    for name, beta in (
        ("chesscom_beta", calibration.chesscom_beta),
        ("lichess_beta", calibration.lichess_beta),
    ):
        if not math.isfinite(beta) or beta <= 0.0:
            raise InvalidRatingError(
                f"Calibration.{name} must be a positive finite number, got {beta!r}"
            )

    # Accumulators on the FIDE scale.
    # We work in PRECISION space (1/variance) to avoid catastrophic
    # cancellation when one source dominates the others.
    w_total = prior.precision
    wx_total = prior.mu * prior.precision

    per_source_weight: Dict[str, float] = {"prior": prior.precision}
    used_sources: List[str] = []

    if fide is not None:
        sigma = _coerce_sigma("fide", fide, time_control)
        theta_hat = float(fide.value)            # alpha=0, beta=1
        tau2 = sigma * sigma                     # variance on FIDE scale
        w = 1.0 / tau2
        w_total += w
        wx_total += w * theta_hat
        per_source_weight["fide"] = w
        used_sources.append("fide")

    if chesscom is not None:
        sigma = _coerce_sigma("chesscom", chesscom, time_control)
        a, b = calibration.chesscom_alpha, calibration.chesscom_beta
        theta_hat = (float(chesscom.value) - a) / b
        tau2 = (sigma * sigma) / (b * b)
        w = 1.0 / tau2
        w_total += w
        wx_total += w * theta_hat
        per_source_weight["chesscom"] = w
        used_sources.append("chesscom")

    if lichess is not None:
        sigma = _coerce_sigma("lichess", lichess, time_control)
        a, b = calibration.lichess_alpha, calibration.lichess_beta
        theta_hat = (float(lichess.value) - a) / b
        tau2 = (sigma * sigma) / (b * b)
        w = 1.0 / tau2
        w_total += w
        wx_total += w * theta_hat
        per_source_weight["lichess"] = w
        used_sources.append("lichess")

    # w_total can never be 0: the prior always contributes prior.precision > 0.
    posterior_mu = wx_total / w_total
    posterior_sigma = math.sqrt(1.0 / w_total)

    contributions = {k: v / w_total for k, v in per_source_weight.items()}

    return FusionResult(
        rating=posterior_mu,
        sigma=posterior_sigma,
        contributions=contributions,
        used_sources=tuple(used_sources),
        is_prior_only=len(used_sources) == 0,
        prior=prior,
    )
