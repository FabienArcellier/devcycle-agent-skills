---
id: task-5
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Add a GitHub Actions workflow that validates every push to `main` and every pull request. Today only the local pre-commit hooks validate a change, and they run the `INFOS_ERASE` guard and `tests/checks` only.

The workflow runs the commands of the `## Commands` table in `harness/work-review.md`, on every run, without path filtering.

### Benefits

- A change pushed without the hooks, or without the full work review, fails on GitHub.
- Acceptance tests, Ruff, harness links and skill discovery run on a clean checkout.

### Risks

- CI has no `.env`: `tests/checks/check_infos_erase.py` prints a warning and exits 0, so CI does not enforce the `INFOS_ERASE` guard.
- Tests that pass on the developer machine can fail on a clean runner (git identity, `opencode` or other global tools absent).
- `npx skills add . --list` downloads a third-party package on each run.
- `.github/workflows/pages.yml` deploys `site/` on push to `main` independently of the CI result.

## Implementation Plan

### Todo

- [ ] Create the CI workflow with triggers `push` on `main` and `pull_request`, and `permissions: contents: read`

`.github/workflows/ci.yml` exists and a YAML parser loads it.

- [ ] Add the steps: install uv, `uv sync --locked`, then each command of the `harness/work-review.md` table

Each command of the table appears in `ci.yml` and exits 0 locally. `uv run` carries `--locked`.

- [ ] Update the statements that say the repository has no CI

`rg -n "no CI|No CI" harness AGENTS.md README.md` returns nothing.

- [ ] Record the workflow in `docs/adr/0004-engineering-practices-validation.md`

The ADR links `.github/workflows/ci.yml` for adr-0004-04, `rg -n "task-5" docs/adr` returns nothing, and `uv run pytest tests/checks` exits 0.

- [ ] Verify the workflow on GitHub

The CI run of the pushed branch or pull request is green (`gh run list --workflow ci.yml`). The push needs the user's approval.

### Files

- `.github/workflows/ci.yml` (new)
- `harness/technology.md`
- `harness/work-review.md`
- `docs/adr/0004-engineering-practices-validation.md`

### Test Plan

- Test category: check — `tests/checks/`
  - Scenario: existing repository invariants stay green
  - Environment: repository files
  - Runner: `uv run pytest tests/checks`
- Test category: acceptance — `tests/acceptances/`
  - Scenario: existing `harness-*` command tests pass on a clean runner
  - Environment: CI runner and existing fixtures of `tests/fixtures/`
  - Runner: `uv run pytest`
- Behavior deliberately not tested: the workflow triggers and steps have no local test; the GitHub run proves them.

## Implementation note

- `.github/workflows/pages.yml` is the existing workflow; reuse its `actions/checkout` version.
- Verify that each action ref exists before use; some actions publish no major-version tag.
- `harness/work-review.md` and its `AGENTS.md` index line were uncommitted when this task was created. Commit them before the branch is pushed.

## Further consideration

- Make the Pages deployment depend on a green CI run.
