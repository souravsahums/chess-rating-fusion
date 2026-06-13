"""Minimal example: fuse three ratings into one FIDE-scale rating.

Run from the repo root:
    python examples/basic_usage.py
"""

from __future__ import annotations

from chess_rating_fusion import Rating, TimeControl, fuse


def main() -> None:
    # Worked example from docs/derivation.md sec. 7
    result = fuse(
        fide=Rating(value=1820, sigma=60),
        chesscom=Rating(value=1950, sigma=55),
        lichess=Rating(value=2100, sigma=50),
        time_control=TimeControl.RAPID,
    )

    low, high = result.ci95
    print(f"Unified rating: {result.rating:.0f} +/- {result.sigma:.0f}  (FIDE scale)")
    print(f"95% CI:         [{low:.0f}, {high:.0f}]")
    print(f"Sources used:   {', '.join(result.used_sources)}")
    print("Contributions:")
    for source, weight in sorted(result.contributions.items(), key=lambda kv: -kv[1]):
        print(f"  {source:8s} {100 * weight:5.1f} %")


if __name__ == "__main__":
    main()
