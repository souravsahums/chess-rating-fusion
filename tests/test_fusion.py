"""Tests for fuse(): the core entry point.

Includes:
  - the worked example from docs/derivation.md (regression test)
  - posterior-mean math identities (collapses to MLE in the flat-prior limit)
  - missing-rating edge cases (one, two, three, none)
  - warnings: missing sigma, provisional ratings
  - invalid inputs (bad beta, wrong time_control type, bad sigma at construction)
  - property-based tests via Hypothesis: posterior lies between min and max
    observation, posterior tightens monotonically as evidence accumulates.
"""

from __future__ import annotations

import math
import warnings

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from chess_rating_fusion import (
    Calibration,
    InvalidRatingError,
    MissingSigmaWarning,
    Prior,
    ProvisionalRatingWarning,
    Rating,
    TimeControl,
    fuse,
)


# -- Worked example ---------------------------------------------------------

def test_docs_worked_example_matches_proof() -> None:
    """The numbers in docs/derivation.md must match the implementation."""
    result = fuse(
        fide=Rating(value=1820, sigma=60),
        chesscom=Rating(value=1950, sigma=55),
        lichess=Rating(value=2100, sigma=50),
        time_control=TimeControl.RAPID,  # alpha_C=100, alpha_L=250
        prior=Prior(mu=1500, sigma=350),
    )
    # Hand-derived in docs/derivation.md sec. 7: posterior mean = 1838.95...
    assert result.rating == pytest.approx(1838.95, abs=0.05)
    assert result.sigma == pytest.approx(31.36, abs=0.1)
    assert set(result.used_sources) == {"fide", "chesscom", "lichess"}
    assert not result.is_prior_only


# -- Mathematical identities ------------------------------------------------

def test_no_ratings_returns_prior() -> None:
    result = fuse(time_control=TimeControl.RAPID)
    assert result.is_prior_only is True
    assert result.rating == pytest.approx(1500.0)
    assert result.sigma == pytest.approx(350.0)
    assert result.used_sources == ()


def test_no_ratings_with_custom_prior() -> None:
    p = Prior(mu=1200, sigma=200)
    result = fuse(time_control=TimeControl.RAPID, prior=p)
    assert result.rating == pytest.approx(1200.0)
    assert result.sigma == pytest.approx(200.0)


def test_single_fide_rating_shrinks_toward_prior() -> None:
    # With sigma_F = sigma_0, posterior mean is exactly the average.
    result = fuse(
        fide=Rating(value=2200, sigma=100),
        time_control=TimeControl.RAPID,
        prior=Prior(mu=1500, sigma=100),
    )
    assert result.rating == pytest.approx(1850.0, abs=1e-6)

    # Posterior precision = sum of precisions => sigma = 100 / sqrt(2)
    assert result.sigma == pytest.approx(100.0 / math.sqrt(2.0), abs=1e-6)


def test_flat_prior_limit_collapses_to_mle() -> None:
    """As sigma_0 -> infty, posterior mean approaches the inverse-variance MLE."""
    # Two FIDE-scale measurements; mle = weighted avg.
    obs1, sig1 = 1800.0, 50.0
    obs2, sig2 = 1900.0, 25.0

    w1, w2 = 1.0 / sig1**2, 1.0 / sig2**2
    mle = (w1 * obs1 + w2 * obs2) / (w1 + w2)

    # Use FIDE for one and Chess.com with zeroed alpha and unit beta
    # so chesscom acts as a second FIDE-scale measurement.
    calib = Calibration(chesscom_alpha=0.0, chesscom_beta=1.0,
                        lichess_alpha=250.0, lichess_beta=1.0)

    result = fuse(
        fide=Rating(value=obs1, sigma=sig1),
        chesscom=Rating(value=obs2, sigma=sig2),
        time_control=TimeControl.RAPID,
        prior=Prior(mu=0.0, sigma=1e9),
        calibration=calib,
    )
    assert result.rating == pytest.approx(mle, rel=1e-6)


def test_contributions_sum_to_one() -> None:
    result = fuse(
        fide=Rating(value=1800, sigma=60),
        chesscom=Rating(value=1950, sigma=55),
        lichess=Rating(value=2100, sigma=50),
        time_control=TimeControl.RAPID,
    )
    assert sum(result.contributions.values()) == pytest.approx(1.0, abs=1e-12)
    assert set(result.contributions) == {"prior", "fide", "chesscom", "lichess"}


def test_more_precise_source_gets_more_weight() -> None:
    result = fuse(
        fide=Rating(value=1800, sigma=200),     # imprecise
        lichess=Rating(value=2050, sigma=20),   # precise
        time_control=TimeControl.RAPID,
    )
    assert result.contributions["lichess"] > result.contributions["fide"]


def test_calibration_inverts_correctly_for_chesscom() -> None:
    # Identity prior (effectively flat) so posterior == calibrated estimate.
    result = fuse(
        chesscom=Rating(value=1900, sigma=10),
        time_control=TimeControl.RAPID,    # alpha_C = 100, beta_C = 1
        prior=Prior(mu=1500, sigma=1e9),
    )
    # chesscom = 1900 -> fide-equivalent = 1800
    assert result.rating == pytest.approx(1800.0, abs=1e-3)


def test_calibration_inverts_correctly_for_lichess() -> None:
    result = fuse(
        lichess=Rating(value=2050, sigma=10),
        time_control=TimeControl.RAPID,    # alpha_L = 250, beta_L = 1
        prior=Prior(mu=1500, sigma=1e9),
    )
    # lichess = 2050 -> fide-equivalent = 1800
    assert result.rating == pytest.approx(1800.0, abs=1e-3)


def test_posterior_variance_decreases_monotonically_with_evidence() -> None:
    base_kwargs = dict(time_control=TimeControl.RAPID, prior=Prior(mu=1500, sigma=350))
    s0 = fuse(**base_kwargs).sigma
    s1 = fuse(fide=Rating(1800, sigma=60), **base_kwargs).sigma
    s2 = fuse(fide=Rating(1800, sigma=60),
              chesscom=Rating(1900, sigma=55), **base_kwargs).sigma
    s3 = fuse(fide=Rating(1800, sigma=60),
              chesscom=Rating(1900, sigma=55),
              lichess=Rating(2050, sigma=50), **base_kwargs).sigma
    assert s0 > s1 > s2 > s3


# -- Warnings ----------------------------------------------------------------

def test_missing_sigma_emits_warning_and_uses_default() -> None:
    with pytest.warns(MissingSigmaWarning):
        result = fuse(
            lichess=Rating(value=1850),  # no sigma
            time_control=TimeControl.RAPID,
        )
    assert "lichess" in result.used_sources


def test_provisional_rating_emits_warning() -> None:
    with pytest.warns(ProvisionalRatingWarning):
        fuse(
            lichess=Rating(value=1500, sigma=200),  # large RD
            time_control=TimeControl.RAPID,
        )


def test_provisional_rating_receives_low_weight() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ProvisionalRatingWarning)
        result = fuse(
            fide=Rating(value=1900, sigma=50),
            lichess=Rating(value=1000, sigma=350),  # huge RD
            time_control=TimeControl.RAPID,
        )
    assert result.contributions["lichess"] < 0.05
    # Posterior should be very close to the FIDE value, not pulled to 1000.
    assert result.rating > 1800


def test_no_warning_for_normal_sigma() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any warning fails the test
        fuse(
            fide=Rating(value=1800, sigma=60),
            chesscom=Rating(value=1950, sigma=55),
            lichess=Rating(value=2100, sigma=50),
            time_control=TimeControl.RAPID,
        )


# -- Invalid inputs ----------------------------------------------------------

def test_invalid_time_control_type_raises() -> None:
    with pytest.raises(TypeError):
        fuse(fide=Rating(1800, sigma=60), time_control="rapid")  # type: ignore[arg-type]


def test_zero_beta_in_calibration_raises() -> None:
    bad = Calibration(chesscom_alpha=100, chesscom_beta=0.0)
    with pytest.raises(InvalidRatingError):
        fuse(
            chesscom=Rating(1900, sigma=50),
            time_control=TimeControl.RAPID,
            calibration=bad,
        )


def test_negative_beta_in_calibration_raises() -> None:
    bad = Calibration(lichess_alpha=250, lichess_beta=-1.0)
    with pytest.raises(InvalidRatingError):
        fuse(
            lichess=Rating(2100, sigma=50),
            time_control=TimeControl.RAPID,
            calibration=bad,
        )


# -- Property-based tests ---------------------------------------------------

@settings(deadline=None, max_examples=200)
@given(
    a=st.floats(min_value=800, max_value=2800, allow_nan=False, allow_infinity=False),
    b=st.floats(min_value=800, max_value=2800, allow_nan=False, allow_infinity=False),
    sa=st.floats(min_value=10, max_value=300, allow_nan=False, allow_infinity=False),
    sb=st.floats(min_value=10, max_value=300, allow_nan=False, allow_infinity=False),
)
def test_posterior_lies_between_extreme_estimates(
    a: float, b: float, sa: float, sb: float
) -> None:
    """Posterior mean must lie inside [min, max] of {prior_mu, fide, chesscom_calibrated}.

    Convex combination property -- a weighted average of three numbers cannot
    exceed any of them.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = fuse(
            fide=Rating(value=a, sigma=sa),
            chesscom=Rating(value=b, sigma=sb),
            time_control=TimeControl.RAPID,
            prior=Prior(mu=1500, sigma=350),
        )
    # chesscom value is calibrated to FIDE by subtracting alpha_C=100 (beta=1)
    chesscom_fide = b - 100.0
    lo = min(a, chesscom_fide, 1500.0)
    hi = max(a, chesscom_fide, 1500.0)
    assert lo - 1e-6 <= result.rating <= hi + 1e-6


@settings(deadline=None, max_examples=100)
@given(
    v=st.floats(min_value=800, max_value=2800),
    s=st.floats(min_value=10, max_value=300),
)
def test_adding_more_data_never_increases_posterior_sigma(v: float, s: float) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s_with = fuse(
            fide=Rating(value=1800, sigma=60),
            lichess=Rating(value=v, sigma=s),
            time_control=TimeControl.RAPID,
        ).sigma
        s_without = fuse(
            fide=Rating(value=1800, sigma=60),
            time_control=TimeControl.RAPID,
        ).sigma
    assert s_with <= s_without + 1e-9
