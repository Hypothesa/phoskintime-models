# Contributing to phoskintime-models

Thanks for helping. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## The one rule without exceptions: no real or paper-derived data
Never put real, private or paper-derived data in a commit, an issue, a pull request or a comment. That covers values, tables,
figures, digitized points and rounded readings ("about 40"), whatever the licence of the paper. Use invented numbers and label
them as invented. Everything in a public repository stays in its history.

This holds for every contribution. The only study data that ever enter the repository are inside runs the maintainer registers with
`pkt-models register --public`, from an openly licensed study, with its licence and attribution beside them.

## What is welcome
- Documentation, tests and bug fixes: open a pull request.
- Changes to model, fitting, ODE or data-processing code, to run specs or to licence records are reviewed by the owner. Open an
  issue first. Please do not change the flags `numeric_values_ok` and `redistribute_data`.

## Workflow
1. Fork, then branch from `main`: `git switch -c short-description`.
2. Set up: `uv sync --locked --extra dev` and `uvx pre-commit install`.
3. Make focused commits with clear messages (what and why). Add a test for any behaviour change.
4. Run `uv run pytest -q`, `uv run pkt-models verify` and `python3 tools/check_public_safe.py`.
5. Open a pull request with the template. The checks must pass. Pull requests are squashed on merge.

One person maintains this project, so a review can take a while.

## Scientific claims
Say what you ran to check a result, not only that tests pass. Passing tests do not validate a model.

## Security
Not here: see [SECURITY.md](SECURITY.md).
