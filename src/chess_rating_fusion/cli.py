"""Command-line interface for chess-rating-fusion."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from . import __version__
from .calibration import TimeControl
from .fusion import fuse
from .models import Prior, Rating


def _maybe_rating(value: Optional[float], sigma: Optional[float]) -> Optional[Rating]:
    if value is None:
        return None
    return Rating(value=value, sigma=sigma)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="chess-rating-fusion",
        description=(
            "Fuse FIDE, Chess.com and Lichess ratings into a single FIDE-scale "
            "rating using Bayesian inverse-variance weighting."
        ),
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument(
        "--time-control", "-t",
        choices=[tc.value for tc in TimeControl],
        default=TimeControl.RAPID.value,
        help="Time control bucket all ratings belong to (default: rapid).",
    )
    p.add_argument("--fide", type=float, default=None, help="FIDE rating value.")
    p.add_argument("--fide-sigma", type=float, default=None,
                   help="FIDE rating 1-sigma uncertainty (default: time-control fallback).")
    p.add_argument("--chesscom", type=float, default=None, help="Chess.com rating value.")
    p.add_argument("--chesscom-rd", type=float, default=None,
                   help="Chess.com Glicko RD (preferred name for --chesscom-sigma).")
    p.add_argument("--chesscom-sigma", type=float, default=None,
                   help=argparse.SUPPRESS)
    p.add_argument("--lichess", type=float, default=None, help="Lichess rating value.")
    p.add_argument("--lichess-rd", type=float, default=None,
                   help="Lichess Glicko-2 RD (preferred name for --lichess-sigma).")
    p.add_argument("--lichess-sigma", type=float, default=None,
                   help=argparse.SUPPRESS)
    p.add_argument("--prior-mu", type=float, default=None,
                   help="Prior mean on the FIDE scale (default: 1500).")
    p.add_argument("--prior-sigma", type=float, default=None,
                   help="Prior std-dev on the FIDE scale (default: 350).")
    p.add_argument("--json", action="store_true",
                   help="Emit a JSON object instead of human-readable output.")
    return p


def _pct(x: float) -> str:
    return f"{100.0 * x:.0f}%"


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    tc = TimeControl(args.time_control)

    cc_sigma = args.chesscom_rd if args.chesscom_rd is not None else args.chesscom_sigma
    li_sigma = args.lichess_rd if args.lichess_rd is not None else args.lichess_sigma

    prior_kwargs = {}
    if args.prior_mu is not None:
        prior_kwargs["mu"] = args.prior_mu
    if args.prior_sigma is not None:
        prior_kwargs["sigma"] = args.prior_sigma
    prior = Prior(**prior_kwargs) if prior_kwargs else None

    result = fuse(
        fide=_maybe_rating(args.fide, args.fide_sigma),
        chesscom=_maybe_rating(args.chesscom, cc_sigma),
        lichess=_maybe_rating(args.lichess, li_sigma),
        time_control=tc,
        prior=prior,
    )

    if args.json:
        import json

        payload = {
            "rating": result.rating,
            "sigma": result.sigma,
            "ci95_low": result.ci95[0],
            "ci95_high": result.ci95[1],
            "used_sources": list(result.used_sources),
            "is_prior_only": result.is_prior_only,
            "contributions": dict(result.contributions),
            "prior": {"mu": result.prior.mu, "sigma": result.prior.sigma},
            "time_control": tc.value,
        }
        print(json.dumps(payload, indent=2))
    else:
        low, high = result.ci95
        sources = ", ".join(result.used_sources) if result.used_sources else "(none, prior only)"
        contrib_parts = [f"{k}={_pct(v)}" for k, v in result.contributions.items()]
        print(f"Unified rating (FIDE scale): {result.rating:.0f} +/- {result.sigma:.0f}")
        print(f"95% CI: [{low:.0f}, {high:.0f}]")
        print(f"Sources used: {sources}")
        print(f"Contributions: {'  '.join(contrib_parts)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
