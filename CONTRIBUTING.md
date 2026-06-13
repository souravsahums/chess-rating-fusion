# Contributing to unirating

Thanks for considering a contribution! This document explains how to file
issues, set up a development environment, and submit pull requests.

`unirating` is a small, focused library: a Bayesian inverse-variance fuser
for chess ratings across FIDE, Chess.com and Lichess. Contributions that
improve correctness, expand calibration data, or sharpen the documentation
are especially welcome.

---

## Code of conduct

This project follows the [Contributor Covenant v2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
By participating you are expected to uphold it. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
for the short version and how to report issues.

In short: be kind, be specific, be patient. Assume good faith. Critique
code, not people. Maintainers reserve the right to lock or remove
conversations that violate this principle.

---

## How to file an issue

All issues live at: <https://github.com/souravsahums/unirating/issues>

Before opening one, please:

1. Search existing issues (open **and** closed) — your question or bug may
   already have an answer.
2. Make sure you are on the latest released version
   (`pip install --upgrade unirating`).
3. Pick the right template when opening a new issue.

We provide three templates:

- **Bug report** — for incorrect output, crashes, or behavior that
  contradicts the documentation. Include a minimal reproducer.
- **Feature request** — for new functionality, additional rating sources,
  or new calibration time-controls. Explain the use case first; APIs
  second.
- **Question / discussion** — for usage help, math questions, or
  calibration debates. These should go to
  [GitHub Discussions](https://github.com/souravsahums/unirating/discussions)
  rather than the issue tracker (the issue template config will redirect
  you).

A good issue contains:

- What you did (the exact code / CLI invocation).
- What you expected to happen, and what actually happened.
- Your Python version, `unirating` version
  (`python -c "import unirating; print(unirating.__version__)"`), and OS.
- For numerical issues: the exact rating inputs, time control, and the
  output you got — not just "looks wrong".

---

## Development setup

Requires Python 3.9+ (3.10+ recommended for mypy).

```powershell
# Fork the repo on GitHub first, then:
git clone https://github.com/<your-username>/unirating.git
cd unirating

python -m venv .venv
.\.venv\Scripts\Activate.ps1            # macOS/Linux: source .venv/bin/activate

pip install --upgrade pip
pip install -e ".[dev]"
```

This installs the package in editable mode along with `pytest`,
`hypothesis`, `ruff`, `mypy`, `build`, and `twine`.

---

## Quality gate — run these before pushing

Every PR must pass all three. They also run automatically in CI on every
tag, and a failing quality gate will block the release workflow.

```powershell
python -m ruff check src tests          # lint
python -m mypy src                      # strict type-check
python -m pytest -q                     # unit + Hypothesis property tests
```

If `ruff` finds auto-fixable issues, run `python -m ruff check --fix src tests`
and inspect the diff before committing.

For numerical changes, add a property-based test under [tests/test_fusion.py](tests/test_fusion.py)
when reasonable — the existing Hypothesis strategies are a good starting
point.

If your change is user-visible, add a bullet under the `## [Unreleased]`
section of [CHANGELOG.md](CHANGELOG.md). When the next release is cut,
that section gets renamed to the new version number.

---

## Branching and pull request workflow

1. Create a feature branch off `main`:
   ```powershell
   git checkout -b feat/short-descriptive-name
   ```
2. Make focused commits. Keep unrelated changes in separate PRs.
3. Run the quality gate (above) until it is green.
4. Push to your fork and open a pull request against
   `souravsahums/unirating`'s `main` branch.
5. Fill out the [pull request template](.github/PULL_REQUEST_TEMPLATE.md)
   in full. PRs that leave the checklist empty will be asked to fix it
   before review.

`main` is a protected branch. All changes — including from maintainers —
land via pull request. Direct pushes and force-pushes are blocked.

### Commit message style

We use **Conventional Commits** for both commit messages and PR titles.
This drives the changelog and informs version bumps under SemVer.

Format: `<type>(<optional scope>): <subject>`

| Type      | Use when                                              | Version bump |
| --------- | ----------------------------------------------------- | ------------ |
| `feat`    | New user-facing functionality                         | minor        |
| `fix`     | Bug fix in published behavior                         | patch        |
| `perf`    | Performance improvement                               | patch        |
| `docs`    | Documentation only                                    | none         |
| `test`    | Tests added or refactored                             | none         |
| `refactor`| Internal change, no behavior change                   | none         |
| `build`   | Build system or packaging                             | none         |
| `ci`      | GitHub Actions / workflow changes                     | none         |
| `chore`   | Maintenance with no source impact                     | none         |

Append `!` (e.g. `feat!:`) or include a `BREAKING CHANGE:` footer for any
change that requires a major version bump.

Examples:

- `feat(calibration): add per-rating-class sigma for bullet`
- `fix(fusion): handle prior-only case when all sources are None`
- `docs: clarify Gauss–Markov assumption in derivation.md`
- `feat!: rename Rating.value to Rating.point`

The subject line should be under 72 characters, present-tense imperative
("add", not "added"), and not end in a period.

---

## Releasing (maintainers only)

Releases are fully automated via [.github/workflows/release.yml](.github/workflows/release.yml).

1. Decide the next version per SemVer (`MAJOR.MINOR.PATCH`).
2. Update [src/unirating/_version.py](src/unirating/_version.py) and add
   a `## [X.Y.Z] - YYYY-MM-DD` section to [CHANGELOG.md](CHANGELOG.md).
3. Commit, push, then tag:
   ```powershell
   git tag -a vX.Y.Z -m "unirating X.Y.Z"
   git push origin vX.Y.Z
   ```
4. The workflow runs the quality gate, builds sdist + wheel, verifies the
   tag matches `pyproject.toml`, uploads to PyPI via Trusted Publishing
   (OIDC, no token), and creates the GitHub Release with the dist files
   attached. Watch it at
   <https://github.com/souravsahums/unirating/actions>.

---

## Reporting security issues

Do **not** open public issues for security problems. Email the maintainer
at <souravsahu@duck.com> with details and a reproduction. We will
acknowledge within a few days and coordinate a fix and disclosure.

---

## License

By contributing you agree that your contributions will be licensed under
the [MIT License](LICENSE), the same license as the project.
