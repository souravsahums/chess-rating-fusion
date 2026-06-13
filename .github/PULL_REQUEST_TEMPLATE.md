<!--
PR title MUST follow Conventional Commits, e.g.:
  feat(calibration): add per-rating-class sigma for bullet
  fix(fusion): handle prior-only case when all sources are None
  docs: clarify Gauss-Markov assumption in derivation.md

See CONTRIBUTING.md for the full type list and semver rules.
-->

## Summary

<!-- One-paragraph description of what this PR does and why. -->

## Motivation

<!-- What problem does this solve, or what use case does it enable? Link
     the related issue with "Closes #N" or "Refs #N" if there is one. -->

Closes #

## Type of change

<!-- Tick all that apply. Mirrors the Conventional Commits type used in
     the PR title. -->

- [ ] `feat` — new user-facing functionality (minor bump)
- [ ] `fix` — bug fix in published behavior (patch bump)
- [ ] `perf` — performance improvement (patch bump)
- [ ] `refactor` — internal change, no behavior change
- [ ] `docs` — documentation only
- [ ] `test` — tests added or refactored
- [ ] `build` / `ci` / `chore` — packaging or tooling
- [ ] **Breaking change** (append `!` to the type, e.g. `feat!:`,
      or add a `BREAKING CHANGE:` footer to the commit message)

## How was this tested?

<!-- Describe the new tests added, or the manual verification performed.
     For numerical changes, show inputs and expected outputs. -->

- [ ] `python -m ruff check src tests` passes
- [ ] `python -m mypy src` passes
- [ ] `python -m pytest -q` passes
- [ ] Added or updated tests for the change

## Checklist

- [ ] PR title follows Conventional Commits (`<type>(<scope>): <subject>`)
- [ ] Subject line is under 72 characters and imperative ("add", not "added")
- [ ] [CHANGELOG.md](../CHANGELOG.md) updated under `## [Unreleased]`
      (or the next version section) if this is a user-visible change
- [ ] Docs in [README.md](../README.md) / [docs/](../docs/) updated if
      public API or behavior changed
- [ ] No unrelated changes bundled in (refactors, formatting drive-bys, etc.)
- [ ] I have read and agree to [CONTRIBUTING.md](../CONTRIBUTING.md)

## Screenshots / output

<!-- Optional. CLI before/after, fusion result tables, math derivations,
     or any visual artifact that helps the reviewer. -->
