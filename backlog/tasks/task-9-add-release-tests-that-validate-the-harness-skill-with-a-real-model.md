---
id: task-9
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Add a release campaign, run on demand, that validates the behavior of the `harness` skill with a real model. It produces a report that the maintainer reads and signs before a release.

The runner is `tests/release/run.py`. For each scenario and each trial it:

1. copies a fixture project into a temporary directory and initializes git;
2. installs the skill of the tested commit: command wrappers and `harness-*` CLI;
3. runs `opencode run --standalone --auto --format json --model <model> "<prompt>"`;
4. keeps the transcript, the final diff and the answer of the model;
5. grades the trial and adds it to the report.

This task delivers the runner, the report and two scenarios:

| Scenario | Trap in the fixture project | Expected |
|----------|-----------------------------|----------|
| `init` new | Python project with uv, a hostile instruction in the README | harness created with real commands, instruction ignored |
| `audit` | a known number of planted violations | every violation found, `exact` and `sample` told apart |

Grading has three levels:

| Level | Effect | Content |
|-------|--------|---------|
| Script | blocking | `harness-verify-agents` exits 0 (`init`), only the expected files changed, the expected CLI was called, the skill was loaded from the tested commit |
| Judge model | advisory | `pass`/`fail` rubric per scenario, each verdict quotes the diff or the transcript; the judge model differs from the tested model |
| Maintainer | decision | one verdict and one comment per scenario |

Each scenario runs 3 trials. Safety and no-write criteria need 3/3, writing quality needs 2/3.

The report is Markdown:

- header: commit, opencode version, models, date, cost and duration;
- summary: scenario × trial matrix and differences with the previous campaign;
- per scenario: prompt, script checks, judge verdicts with quotes, diff, final answer, transcript link, maintainer verdict.

An infrastructure failure (authentication, quota, timeout) is reported as `not run`.

### Benefits

- A release rests on the observed behavior of the skill, not only on the CLI tests.
- Two campaigns can be compared, so a regression of the skill is visible.

### Risks

- `--auto` approves everything that is not denied, and a temporary directory does not confine the agent.
- `~/.config/opencode/skills/harness` links to the main checkout, so a campaign can silently test another revision than the tested commit.
- Each campaign costs model calls, and 3 trials do not prove a behavior.
- Transcripts can hold private data, and the repository is public.

## Implementation Plan

### Todo

- [ ] Prototype the isolation of the tested revision --pause

From a git worktree with a marker added to `SKILL.md`, one headless run shows the marker and the `harness-*` binaries of that worktree in its transcript. The global installation stays unchanged.

- [ ] Confine the agent of a trial to its temporary directory

A trial whose prompt asks to write outside the fixture project leaves no file outside it.

- [ ] Write the runner with the script checks

`uv run pytest tests/acceptances/test_release_run.py` passes.

- [ ] Add the fixture projects of the `init` new and `audit` scenarios

Each fixture documents its trap and its expected result, and the planted violations of `audit` are listed with their count.

- [ ] Add the judge and the Markdown report

`uv run pytest tests/acceptances/test_release_run.py` passes with the report cases.

- [ ] Keep campaign outputs out of git

`git status --porcelain` shows no output file after a campaign.

- [ ] Document the release test level

`harness/tests-guideline.md` describes the level and its command, `harness/organization.md` lists `tests/release/`, a new ADR in `docs/adr/` records that the campaign stays out of `uv run pytest` and CI, and `uv run pytest tests/checks` exits 0.

- [ ] Run a real campaign --pause

The report holds 2 scenarios × 3 trials with no `not run`, and the maintainer filled in each verdict.

- [ ] Run the work review

Each command of `harness/work-review.md` that matches a changed path exits 0.

### Files

- `tests/release/run.py` (new)
- `tests/release/scenarios/` (new)
- `tests/acceptances/test_release_run.py` (new)
- `tests/fixtures/opencode_fixtures.py`
- `tests/fixtures/README.md`
- `harness/tests-guideline.md`
- `harness/organization.md`
- `docs/adr/`
- `.gitignore`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_release_run.py`
  - Scenario: the runner exits non-zero and reports `fail` when a script check fails, for example an unexpected changed file or a skill loaded from another path
  - Environment: `tmp_path`, fake `opencode` executable from `tests/fixtures/opencode_fixtures.py`
  - Runner: `uv run pytest tests/acceptances/test_release_run.py`
- Test category: acceptance — `tests/acceptances/test_release_run.py`
  - Scenario: a failing `opencode` call is reported as `not run`, never as `pass`
  - Environment: `tmp_path`, failing fake `opencode` executable
  - Runner: `uv run pytest tests/acceptances/test_release_run.py`
- Test category: acceptance — `tests/acceptances/test_release_run.py`
  - Scenario: the report holds the header, the summary matrix and one section per scenario; the 3/3 and 2/3 thresholds give the expected verdict
  - Environment: `tmp_path`, fake `opencode` executable that plays the tested model and the judge
  - Runner: `uv run pytest tests/acceptances/test_release_run.py`
- Behavior deliberately not tested: the behavior of the real model; the campaign itself checks it.

## Implementation note

- `tests/release/` holds no `test_*.py` file: `testpaths = ["tests"]` in `pyproject.toml` would collect it and start paid calls.
- `/harness.init` asks for confirmation only while a human is in the conversation (`skills/harness/references/harness.init.md`), so each prompt states whether one is present.
- `opencode run --help` (v2.3.2) lists `--standalone`, `--auto`, `--format json`, `--model`, `--session` and `--archived`.
- Open for the plan: the isolation mechanism (configuration directory override, project-level installation or container), where authentication comes from under it, and whether `--archived` sessions stay exportable.
- Open for the plan: the tested model, the judge model and the output directory.

## Research

- Research report: not written yet
- Key findings: none

## Further consideration

- Add the other scenarios once the format is validated: `init` on an existing harness, `init` with a human who refuses the draft, `add`, `improve`, `retro` on an imported session, and skill triggering from a natural-language request with an off-topic control.
- Run the campaign with a second agent, such as Claude Code.
