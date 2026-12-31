---
id: task-7
depends: []
flags:
  researched: true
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
- Reproduce what the configured git hooks do. Analyze the git hooks directory to find all of them.
- Fix the errors directly. When a tool can fix them (`ruff check --fix`, `ruff format`), use the tool.

The list of checks is open: the user ended it with "...".

Add a `harness/agent-setup.md` template. It describes how to install and configure the environment for an agent. `/harness.init` extracts it from the project. It also lists the prerequisites that the user must install themselves.

Remove `harness/technology.md` from the harness skill for good: an agent can easily rebuild that map. In a repository that already has this document, `/harness.init` moves the useful content to the new documents, then proposes its deletion.

A project that was initialized before this change keeps its old documents. `/harness.audit` reports them as deprecated and proposes the same migration.

The agent capabilities live directly in `AGENTS.md`, with links to `agent-setup.md` and `agent-verifier.md`.

### Benefits

- An agent can set up a project and validate its own change without guessing commands.
- The local verification matches the checks that the commit hook enforces.
- The harness no longer stores a technology inventory that the agent can read from config files.

### Risks

- The migration of an existing `harness/technology.md` can lose a rule that no config file holds.
- `/harness.audit`, `/harness.improve` and `/harness.retro` depend on `technology.md`; a partial removal leaves them inconsistent.
- A copy of the pre-commit commands in `agent-verifier.md` drifts when the hook configuration changes.
- Auto-fix commands change files beyond the current change when they run on the whole repository.

## Implementation Plan

### Todo

- [ ] Add the `agent-verifier.md` template under `skills/harness/references/`

A read of the template finds each check of the Description, the rule that reuses the configured git hooks, the fix-directly rule and the auto-fix-first rule, written per `docs/adr/0003-skill-instructions.md`.

- [ ] Add the `agent-setup.md` template under `skills/harness/references/`

A read of the template finds the agent install and configuration steps and a separate list of the prerequisites that the user installs.

- [ ] Make `/harness.init` generate both documents from the project

`references/harness.init.md` names the sources to extract from, including the hooks that `harness-scan` reports, and the two output files.

- [ ] Make `/harness.init` migrate an existing `harness/technology.md`

`references/harness.init.md` moves the useful content to the new documents and asks the user before the deletion.

- [ ] Make `/harness.audit` deprecate the old documents and propose the migration

`references/harness.audit.md` reports `harness/technology.md` as deprecated and reports a missing `agent-setup.md` or `agent-verifier.md`. It proposes the migration and changes nothing before the user accepts. `harness.init.md` and `harness.audit.md` point to one shared migration procedure, `references/migrate-technology.md`: move only what no config file holds, update the `AGENTS.md` links, ask before the deletion of `technology.md`.

- [ ] Make `AGENTS.md` carry the agent capabilities as links to the agent documents

In `references/agents.template.md`, `## Agent capabilities` links `agent-setup.md` and `agent-verifier.md` and repeats none of their commands.

- [ ] Report the configured git hooks in `harness-scan`

`uv run pytest tests/acceptances/test_harness_scan.py` passes with the cases of the Test Plan: every active hook of the git hooks directory, and the hook configuration files of the repository.

- [ ] Remove the `technology.md` template and move its remaining uses to the new documents

`rg -n -i "technology" skills/harness` returns only the deprecation and migration instructions, and no technology pillar. `SKILL.md`, `agents.template.md` (including `## Agent capabilities`), `harness.audit.md`, `harness.improve.md`, `harness.retro.md` and `harness.add.md` agree.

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
- `skills/harness/references/migrate-technology.md` (new)
- `skills/harness/scripts/scan.py`
- `tests/acceptances/test_harness_scan.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `harness-scan` reports every executable hook of the hooks directory, `core.hooksPath` included; it ignores `*.sample` files and reports none on a repository without a hook
  - Environment: `tmp_path` git repository with real hook files
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `harness-scan` reports the hook configuration files of a clone that has no installed hook
  - Environment: `tmp_path` repository with real hook configuration files
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: check — `tests/checks/`
  - Scenario: the skill metadata and repository invariants stay green
  - Environment: repository files
  - Runner: `uv run pytest tests/checks`
- Behavior deliberately not tested: the templates, command references and migration procedure; they are agent instruction text with no executable behavior.

## Implementation note

- Resolve the hooks directory with `git rev-parse --git-path hooks`: it honors `core.hooksPath` and worktrees.
- A fresh clone has no installed hook. `harness-scan` therefore reads the directory and the repository configuration (`.pre-commit-config.yaml`, husky, lefthook); `skills/harness/scripts/scan.py` lists only `.pre-commit-config.yaml` today.
- An installed hook can be a generated shim: `.git/hooks/pre-commit` of this repository delegates to `.pre-commit-config.yaml`, where the checks are.
- `harness-scan` reads hooks and never executes them.
- Assumption to confirm: the scope is the harness skill. This repository's own `harness/technology.md` and `harness/work-review.md` stay unchanged.

## Research

- Research report: not written yet
- Key findings: none

## Further consideration

- Migrate this repository's harness to the new documents with `/harness.init`.
