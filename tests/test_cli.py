"""Tests for the command-line interface."""

from __future__ import annotations

import json

import pytest

from chess_rating_fusion.cli import main


def test_cli_no_args_returns_prior(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--time-control", "rapid"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "1500" in out
    assert "prior" in out.lower()


def test_cli_full_input(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main([
        "--fide", "1820", "--fide-sigma", "60",
        "--chesscom", "1950", "--chesscom-rd", "55",
        "--lichess", "2100", "--lichess-rd", "50",
        "--time-control", "rapid",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    # Hand-computed: 1838.95 -> rounded to 1839; allow neighbours for safety.
    assert ("1839" in out) or ("1838" in out) or ("1840" in out)
    assert "fide" in out and "chesscom" in out and "lichess" in out


def test_cli_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main([
        "--fide", "1820", "--fide-sigma", "60",
        "--lichess", "2100", "--lichess-rd", "50",
        "--time-control", "rapid",
        "--json",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    payload = json.loads(out)
    assert "rating" in payload
    assert "sigma" in payload
    assert "used_sources" in payload
    assert set(payload["used_sources"]) == {"fide", "lichess"}


def test_cli_custom_prior(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main([
        "--time-control", "rapid",
        "--prior-mu", "1200",
        "--prior-sigma", "200",
        "--json",
    ])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["rating"] == pytest.approx(1200.0)
    assert payload["is_prior_only"] is True


def test_cli_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
