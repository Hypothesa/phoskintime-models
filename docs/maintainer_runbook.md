# Maintainer runbook

Run from the repository root, signed in with `gh` as the owner. Each command changes a GitHub setting.

```bash
R=bibymaths/phoskintime-models
```

**Protect `main`:** pull requests and passing checks, no force push, no deletion. An admin can bypass it.

```bash
gh api -X POST repos/$R/rulesets --input .github/rulesets/protect-main.json
```

**Protect release tags:** a published `v*` tag cannot be moved or deleted, by anyone.

```bash
gh api -X POST repos/$R/rulesets --input .github/rulesets/protect-tags.json
```

**Check both, and the classic protection that may exist beside them** (both apply; the stricter rule wins).

```bash
gh api repos/$R/rulesets --jq '.[] | {id, name, enforcement}'
gh api repos/$R/branches/main/protection
```

**Update a ruleset after a check name changes** (a required check that never runs blocks every merge).

```bash
gh api -X PUT repos/$R/rulesets/RULESET_ID --input .github/rulesets/protect-main.json
```

**Private vulnerability reporting:** `SECURITY.md` points to it.

```bash
gh api -X PUT repos/$R/private-vulnerability-reporting
```

**Secret scanning and push protection:** stop a key before it reaches GitHub (free for public repositories).

```bash
gh api -X PATCH repos/$R -F 'security_and_analysis[secret_scanning][status]=enabled' \
  -F 'security_and_analysis[secret_scanning_push_protection][status]=enabled'
```

**Dependency alerts:** the dependency-review check and Dependabot need them.

```bash
gh api -X PUT repos/$R/vulnerability-alerts
gh api -X PUT repos/$R/automated-security-fixes
```

**Read-only workflow token by default:** each workflow asks for more where it needs it.

```bash
gh api -X PUT repos/$R/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

**Squash merges only, delete merged branches:** keeps `main` linear.

```bash
gh repo edit $R --enable-squash-merge --enable-merge-commit=false --enable-rebase-merge=false --delete-branch-on-merge
```

**Documentation site:** enable Pages, then start the first deploy. Until then the deploy workflow skips itself.

```bash
gh api -X POST repos/$R/pages -f build_type=workflow
gh workflow run docs-deploy.yml -R $R
gh repo edit $R --homepage https://bibymaths.github.io/phoskintime-models/
```

**Social card:** web page only. *Settings → General → Social preview*, upload `docs/assets/brand/social-preview.png`.

**Local hooks:** run the same public-safety check and gitleaks before every commit.

```bash
uvx pre-commit install
```

## Release

A `v*` tag cannot be moved or deleted once pushed (the tag ruleset above). Release only from `main`, after its CI has passed.
Pushing the tag starts `.github/workflows/release.yml`: release check, tests, build, smoke test of the installed wheel, the
GitHub release, then PyPI.

**Once, before the first release** (web pages, as the owner):

- PyPI → *Your projects* → *Publishing* → add a pending trusted publisher: project `phoskintime-models`, owner
  `bibymaths`, repository `phoskintime-models`, workflow `release.yml`, environment `pypi`.
- GitHub → *Settings* → *Environments* → new environment `pypi`; under *Deployment branches and tags* allow only tags `v*`.
- Zenodo → *GitHub* → switch the repository on. Each GitHub release then gets a DOI; `.zenodo.json` holds the metadata.

1. **Pin the released tools.** `pyproject.toml` pins phoskintime exactly (`phoskintime==0.8.0`) and the other tools
   from below; after a change, `uv lock` and run the tests. When a pin or `uv.lock` changed, rebuild the docs' "A full
   run" (`tests/test_run_page.py` fails until you do): `uv run --locked --extra dev python tools/build_run_page.py`.
   It takes about 15 minutes (real fits of the invented data) and needs a headless Chromium for the app's screenshot
   (Playwright's, or Chromium or Chrome on the PATH); commit `docs/run/`.
2. **Set the date.** Replace `RELEASE-DATE` in `CHANGELOG.md` with the day of the tag (`YYYY-MM-DD`), and add
   `date-released: YYYY-MM-DD` to `CITATION.cff`. Version 0.1.0 is already in `pyproject.toml`,
   `src/pktmodels/__init__.py` and `CITATION.cff`.
3. **Check, on the merged `main`** (the workflow runs the same release check first and stops on any problem):

```bash
git switch main && git pull
python3 tools/check_release.py v0.1.0
uv run --locked --extra dev pytest -q
uv run --locked pkt-models verify
python3 tools/check_public_safe.py
```

4. **Tag** (an annotated tag; use `-s` instead of `-a` if you sign with a key). The workflow creates the release, with
   `release-notes/v0.1.0.md` as its text, and publishes to PyPI:

```bash
git tag -a v0.1.0 -m "phoskintime-models 0.1.0"
git push origin v0.1.0
gh run watch "$(gh run list --workflow release.yml --limit 1 --json databaseId --jq '.[0].databaseId')"
```

5. **Afterwards:** add the new version's Zenodo DOI to the `identifiers` in `CITATION.cff` in a pull request. The
   concept DOI (`10.5281/zenodo.25401334`, all versions; in `doi:` and the README badge) stays the same. Do not put a DOI
   in `.zenodo.json`: Zenodo assigns one to each version.

A release attaches no bundle and no data: the built files and the source archives hold only tracked files, which the
public-safety check covers. If the workflow stops after the tag, fix the cause on `main` and release a new patch version:
the tag cannot be moved.
