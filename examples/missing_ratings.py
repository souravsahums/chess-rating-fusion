"""Example: gracefully handling missing ratings.

Demonstrates the four interesting input patterns:
  1. All three ratings present.
  2. Only one rating present (shrinkage to prior).
  3. No ratings (returns the prior -- the "base rating").
  4. Custom prior for a junior population.
"""

from __future__ import annotations

import warnings

from chess_rating_fusion import (
    MissingSigmaWarning,
    Prior,
    Rating,
    TimeControl,
    fuse,
)


def show(label: str, result) -> None:
    low, high = result.ci95
    src = ", ".join(result.used_sources) if result.used_sources else "(prior only)"
    print(f"-- {label}")
    print(f"   rating = {result.rating:.0f} +/- {result.sigma:.0f}   "
          f"CI95 = [{low:.0f}, {high:.0f}]   sources = {src}")


def main() -> None:
    # 1. All three present
    r = fuse(
        fide=Rating(1820, sigma=60),
        chesscom=Rating(1950, sigma=55),
        lichess=Rating(2100, sigma=50),
        time_control=TimeControl.RAPID,
    )
    show("All three sources", r)

    # 2. Lichess only
    r = fuse(lichess=Rating(2050, sigma=55), time_control=TimeControl.RAPID)
    show("Lichess only (shrinks toward prior 1500)", r)

    # 3. No ratings at all -- the "base rating" is the prior mean.
    r = fuse(time_control=TimeControl.RAPID)
    show("No ratings -- returns prior", r)

    # 4. Custom prior (e.g. for a U16 tournament where median is ~1200)
    r = fuse(
        chesscom=Rating(1400, sigma=70),
        time_control=TimeControl.RAPID,
        prior=Prior(mu=1200, sigma=250),
    )
    show("Single Chess.com + junior prior", r)

    # 5. Missing sigma -- works but emits a warning
    print()
    print("Demonstrating MissingSigmaWarning:")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", MissingSigmaWarning)
        r = fuse(fide=Rating(1800), time_control=TimeControl.RAPID)
        for w in caught:
            print(f"   [{w.category.__name__}] {w.message}")
    show("FIDE only, sigma omitted", r)


if __name__ == "__main__":
    main()
