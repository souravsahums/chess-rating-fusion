"""Tests for the Calibration data class and TimeControl helpers."""

from __future__ import annotations

import math

import pytest

from chess_rating_fusion import Calibration, TimeControl
from chess_rating_fusion.calibration import default_sigma


class TestTimeControl:
    @pytest.mark.parametrize(
        "tc",
        [TimeControl.BULLET, TimeControl.BLITZ, TimeControl.RAPID, TimeControl.CLASSICAL],
    )
    def test_string_values(self, tc: TimeControl) -> None:
        assert tc.value in {"bullet", "blitz", "rapid", "classical"}

    def test_from_string(self) -> None:
        assert TimeControl("rapid") is TimeControl.RAPID


class TestCalibration:
    @pytest.mark.parametrize(
        "tc",
        [TimeControl.BULLET, TimeControl.BLITZ, TimeControl.RAPID, TimeControl.CLASSICAL],
    )
    def test_for_time_control_finite(self, tc: TimeControl) -> None:
        c = Calibration.for_time_control(tc)
        assert math.isfinite(c.chesscom_alpha)
        assert math.isfinite(c.chesscom_beta) and c.chesscom_beta > 0
        assert math.isfinite(c.lichess_alpha)
        assert math.isfinite(c.lichess_beta) and c.lichess_beta > 0

    def test_defaults_increase_with_speed(self) -> None:
        # Lichess and Chess.com inflate more vs FIDE at faster time controls.
        cls_lichess = Calibration.for_time_control(TimeControl.CLASSICAL).lichess_alpha
        rap_lichess = Calibration.for_time_control(TimeControl.RAPID).lichess_alpha
        blz_lichess = Calibration.for_time_control(TimeControl.BLITZ).lichess_alpha
        bul_lichess = Calibration.for_time_control(TimeControl.BULLET).lichess_alpha
        assert cls_lichess < rap_lichess < blz_lichess < bul_lichess

    def test_filled_preserves_overrides(self) -> None:
        c = Calibration(chesscom_alpha=42.0).filled(TimeControl.RAPID)
        assert c.chesscom_alpha == 42.0
        # the un-set fields are filled from the rapid defaults
        assert math.isfinite(c.chesscom_beta)
        assert math.isfinite(c.lichess_alpha)
        assert math.isfinite(c.lichess_beta)

    def test_filled_replaces_nan(self) -> None:
        c = Calibration().filled(TimeControl.RAPID)
        assert math.isfinite(c.chesscom_alpha)
        assert math.isfinite(c.chesscom_beta)
        assert math.isfinite(c.lichess_alpha)
        assert math.isfinite(c.lichess_beta)


class TestDefaultSigma:
    @pytest.mark.parametrize("source", ["fide", "chesscom", "lichess"])
    @pytest.mark.parametrize(
        "tc",
        [TimeControl.BULLET, TimeControl.BLITZ, TimeControl.RAPID, TimeControl.CLASSICAL],
    )
    def test_all_combinations_positive(self, tc: TimeControl, source: str) -> None:
        sig = default_sigma(tc, source)
        assert sig > 0.0
        assert math.isfinite(sig)

    def test_unknown_source_raises(self) -> None:
        with pytest.raises(KeyError):
            default_sigma(TimeControl.RAPID, "bogus")
