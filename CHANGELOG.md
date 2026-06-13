# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

<!--
Add entries here as you merge PRs. When cutting a release, rename this
heading to `## [X.Y.Z] - YYYY-MM-DD` and start a fresh `## [Unreleased]`
section above it. Categories (use only the ones that apply):

  ### Added       — new features
  ### Changed     — changes in existing functionality
  ### Deprecated  — soon-to-be removed features
  ### Removed     — now removed features
  ### Fixed       — bug fixes
  ### Security    — vulnerability fixes
-->

## [0.1.0] - 2026-06-13

### Added
- Initial release.
- Bayesian inverse-variance fusion of FIDE, Chess.com and Lichess ratings.
- `Rating`, `Prior`, `Calibration`, `TimeControl`, `FusionResult` data models.
- `fuse()` entry point with full edge-case coverage:
  no ratings, single rating, missing sigma, provisional ratings,
  invalid inputs, custom priors, custom calibration.
- Default per-time-control calibration constants
  (Bullet / Blitz / Rapid / Classical).
- Command-line interface (`unirating`).
- Full mathematical derivation with proof (MLE, Gauss–Markov, Bayes).
- Citations document.
- Test suite (unit + property-based via Hypothesis).

[Unreleased]: https://github.com/souravsahums/unirating/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/souravsahums/unirating/releases/tag/v0.1.0
