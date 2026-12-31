---
id: task-7
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Change the documents that `/harness.init` generates for a project.

Add a `harness/agent-verifier.md` template. It guides an agent that verifies the project:

- Run the tests one by one.
- Run the short tests.
- Check syntax.
- Check that no secret is present.
- When git has a pre-commit hook configured, reproduce what that hook does.
- Fix the errors directly. When a tool can fix them (`ruff check --fix`, `ruff format`), use the tool.

The list of checks is open: the user ended it with "...".

Add a `harness/agent-setup.md` template. It describes how to install and configure the environment for an agent. `/harness.init` extracts it from the project. It also lists the prerequisites that the user must install themselves.

Remove `harness/technology.md` from the harness skill for good: an agent can easily rebuild that map.

### Benefits

- An agent can set up a project and validate its own change without guessing commands.
- The local verification matches the checks that the commit hook enforces.
- The harness no longer stores a technology inventory that the agent can read from config files.

### Risks

- Repositories that already have `harness/technology.md` keep a document that the skill no longer describes.
- `/harness.audit`, `/harness.improve` and `/harness.retro` depend on `technology.md`; a partial removal leaves them inconsistent.
- A copy of the pre-commit commands in `agent-verifier.md` drifts when the hook configuration changes.
- Auto-fix commands change files beyond the current change when they run on the whole repository.

## Implementation Plan

### Todo

- [ ] Add the `agent-verifier.md` template under `skills/harness/references/`

A read of the template finds each check of the Description, the rule that reuses the configured pre-commit hook, the fix-directly rule and the auto-fix-first rule, written per `docs/adr/0003-skill-instructions.md`.

- [ ] Add the `agent-setup.md` template under `skills/harness/references/`

A read of the template finds the agent install and configuration steps and a separate list of the prerequisites that the user installs.

- [ ] Make `/harness.init` generate both documents from the project

`references/harness.init.md` names the sources to extract from, including the pre-commit configuration, and the two output files.

- [ ] Report the configured git hooks in `harness-scan`

`uv run pytest tests/acceptances/test_harness_scan.py` passes with a case for each hook source that the plan retains.

- [ ] Remove the `technology.md` template and move its remaining uses to the new documents

`rg -n -i "technology" skills/harness` returns no reference to `technology.md` and no technology pillar. `SKILL.md`, `agents.template.md` (including `## Agent capabilities`), `harness.audit.md`, `harness.improve.md`, `harness.retro.md` and `harness.add.md` agree.

- [ ] Run the work review

Each command of `harness/work-review.md` that matches a changed path exits 0.

### Files

- `skills/harness/SKILL.md`
- `skills/harness/references/agents.template.md`
- `skills/harness/references/harness.init.md`
- `skills/harness/references/harness.audit.md`
- `skills/harness/references/harness.improve.md`
- `skills/harness/references/harness.retro.md`
- `skills/harness/references/harness.add.md`
- `skills/harness/references/agent-verifier.template.md` (new)
- `skills/harness/references/agent-setup.template.md` (new)
- `skills/harness/scripts/scan.py`
- `tests/acceptances/test_harness_scan.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `harness-scan` reports each retained git hook source, and reports none on a repository without a hook
  - Environment: `tmp_path` repository with real hook configuration files
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: check — `tests/checks/`
  - Scenario: the skill metadata and repository invariants stay green
  - Environment: repository files
  - Runner: `uv run pytest tests/checks`
- Behavior deliberately not tested: the templates and command references; they are agent instruction text with no executable behavior.

## Implementation note

- "git pre-commit" covers more than `.pre-commit-config.yaml`: `.git/hooks/pre-commit`, `core.hooksPath`, husky and lefthook are candidates. `skills/harness/scripts/scan.py` lists only `.pre-commit-config.yaml` today.
- Assumption to confirm: the scope is the harness skill. This repository's own `harness/technology.md` and `harness/work-review.md` stay unchanged.

## Research

- Research report: not written yet
- Key findings: none

## Further consideration

- Open question: what does `/harness.init` or `/harness.audit` do with an existing `harness/technology.md`: migrate its useful content then delete it, or leave it?
- Open question: does `## Agent capabilities` (boot the app, CI, browser testing) stay in `AGENTS.md`, or move to `agent-setup.md` and `agent-verifier.md`?
- Migrate this repository's harness to the new documents with `/harness.init`.
