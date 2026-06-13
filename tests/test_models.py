"""Unit tests for the data models (Rating, Prior, FusionResult)."""

from __future__ import annotations

import math
from dataclasses import FrozenInstanceError

import pytest

from unirating import FusionResult, InvalidRatingError, Prior, Rating


class TestRating:
    def test_construct_with_value_only(self) -> None:
        r = Rating(value=1500)
        assert r.value == 1500
        assert r.sigma is None

    def test_construct_with_value_and_sigma(self) -> None:
        r = Rating(value=1500, sigma=60)
        assert r.sigma == 60

    def test_is_immutable(self) -> None:
        r = Rating(value=1500, sigma=60)
        with pytest.raises(FrozenInstanceError):
            r.value = 1600  # type: ignore[misc]

    @pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_value_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Rating(value=bad)

    @pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_sigma_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Rating(value=1500, sigma=bad)

    @pytest.mark.parametrize("bad", [0.0, -1.0, -1e-9])
    def test_non_positive_sigma_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Rating(value=1500, sigma=bad)

    @pytest.mark.parametrize("bad", [-100, 0, 50, 99, 3501, 100_000])
    def test_out_of_bounds_value_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Rating(value=bad)

    def test_custom_bounds_allow_extreme_value(self) -> None:
        r = Rating(value=10_000, sigma=50, min_value=0, max_value=20_000)
        assert r.value == 10_000


class TestPrior:
    def test_defaults(self) -> None:
        p = Prior()
        assert p.mu == 1500.0
        assert p.sigma == 350.0

    def test_precision(self) -> None:
        p = Prior(mu=1500, sigma=100)
        assert p.precision == pytest.approx(1.0 / (100.0 ** 2))

    @pytest.mark.parametrize("bad", [0.0, -1.0, float("nan"), float("inf")])
    def test_invalid_sigma_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Prior(sigma=bad)

    @pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
    def test_non_finite_mu_rejected(self, bad: float) -> None:
        with pytest.raises(InvalidRatingError):
            Prior(mu=bad)


class TestFusionResult:
    def test_ci95_symmetry(self) -> None:
        r = FusionResult(rating=1800.0, sigma=50.0)
        low, high = r.ci95
        assert (high - r.rating) == pytest.approx(r.rating - low)
        assert (high - low) == pytest.approx(2 * 1.96 * 50.0)

    def test_repr_shows_sources(self) -> None:
        r = FusionResult(
            rating=1800.0,
            sigma=50.0,
            used_sources=("fide", "lichess"),
        )
        s = repr(r)
        assert "fide" in s and "lichess" in s

    def test_repr_prior_only(self) -> None:
        r = FusionResult(rating=1500.0, sigma=350.0, is_prior_only=True)
        assert "prior-only" in repr(r)

    def test_default_prior(self) -> None:
        r = FusionResult(rating=1500.0, sigma=350.0)
        assert math.isclose(r.prior.mu, 1500.0)
        assert math.isclose(r.prior.sigma, 350.0)
