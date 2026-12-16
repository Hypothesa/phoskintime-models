# Contributing to phoskintime-models

Thanks for helping. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## Before you start
- Search existing issues and discussions. For a bug use the bug template; for an idea open a feature request or discussion first.
- Large changes: open an issue and agree on the approach before writing code.

## Workflow
1. Fork, then branch from `main`: `git switch -c short-description`.
2. Make focused commits with clear messages ("what and why").
3. Add or update tests and docs for any behaviour change. Run the tests locally.
4. Open a pull request using the template; link the issue. CI must pass.
5. A maintainer reviews. Address comments with new commits; we squash on merge.

## Scientific and data changes
State the source (DOI, figure/table, version), units, and how a number was obtained. Do not include values that cannot be
traced to a source. Say what you ran to check a result, not only that tests pass.

## Reporting security issues
Not here. See [SECURITY.md](SECURITY.md).
