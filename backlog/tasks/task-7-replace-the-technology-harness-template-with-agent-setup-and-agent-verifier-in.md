---
id: task-7
depends: []
flags:
  researched: true
  planned: true
  implemented: true
  reviewed: false
  done: false
---

## Description

Change the documents that `/harness.init` generates for a project.

Add a `harness/agent-verifier.md` template. It guides an agent that verifies the project:

- Run the tests one by one: each test related to the change that was just implemented, with its failure fixed before the next test.
- Run the short tests: the fast suites of the project.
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
- A copy of the hook commands in `agent-verifier.md` drifts when the hook configuration changes; the document names the hook runner and its configuration file instead.
- Auto-fix commands change files beyond the current change when they run on the whole repository; the template limits them to the changed files.

## Implementation Plan

### Todo

- [x] Report the git hooks in `harness-scan`

`skills/harness/scripts/scan.py` adds a `hooks` key and extends `config_files`, as defined in the Implementation note. `references/hard-limits.md` names the new key. After `uv tool install --force .` in `skills/harness`, `uv run pytest tests/acceptances/test_harness_scan.py` passes with every scan case of the Test Plan.

- [x] Add `references/agent-setup.template.md`

A read finds the frontmatter, then four parts: prerequisites that the user installs, install steps, configuration steps, and the command that boots the application. The agent asks the user for a missing prerequisite and does not install it.

- [x] Add `references/agent-verifier.template.md`

A read finds the frontmatter, each check of the Description, an open slot for project checks, and these rules in EARS:
  - Hooks: run the hook runner when one exists (`pre-commit run`, `lefthook run`); otherwise run the checks that the hook script contains. Name the configuration file and copy no command list from it.
  - Secrets: run the configured scanner; without one, read the diff for secrets and install nothing.
  - Fixes: fix each error directly, with the auto-fix of the tool first, on the changed files only. Report an error that comes from an unchanged file.

- [x] Add the shared procedure `references/migrate-technology.md`

A read finds the steps in this order: sort each statement of `harness/technology.md`; move to the new documents only what no config file holds; list the dropped statements to the user; update the links to `technology.md` in `AGENTS.md` and `harness/`; run `harness-verify-agents <root> --fix` until exit 0; ask before the deletion; run the verifier again after the deletion. Without an answer, the file stays.

- [x] Make `/harness.init` generate both documents and migrate the old one

`references/harness.init.md` reads both templates and names the extraction sources: `config_files` and `hooks` of `harness-scan`, CI files and the README setup section. It links `migrate-technology.md` for a target that holds `harness/technology.md`. Its confirmation step still precedes every write.

- [x] Replace `technology.md` in `references/agents.template.md`

The `harness/technology.md` section is gone and links to the two templates replace it. The sommaire example lists both documents. `## Agent capabilities` links `agent-setup.md` and `agent-verifier.md` without a command from them, and keeps the browser testing and skills bullets.

- [x] Make `/harness.audit` deprecate the old document

`references/harness.audit.md` reports `harness/technology.md` as deprecated and a missing `agent-setup.md` or `agent-verifier.md` as an improvement plan, outside the scores. It links `migrate-technology.md` and changes nothing before the user accepts. Step 4 audits the commands, tools and versions of the two agent documents.

- [x] Align the remaining skill files

  - `SKILL.md`: the first pillar becomes the agent environment (setup and verification); the structure tree and the examples name the new documents.
  - `harness.improve.md`: the proposal type `technology` becomes `environment` and targets the two documents.
  - `harness.retro.md`, `harness.add.md` and the comments of `scripts/verify_agents.py` name current documents.

`rg -l -i "technology" skills/harness` returns only `migrate-technology.md`, `harness.init.md` and `harness.audit.md`, and each match in them concerns the deprecation or the migration.

- [x] Run the work review

Each command of `harness/work-review.md` that matches a changed path exits 0, and its manual checks for `skills/` are done.

### Files

- `skills/harness/SKILL.md`
- `skills/harness/references/agents.template.md`
- `skills/harness/references/hard-limits.md`
- `skills/harness/references/harness.init.md`
- `skills/harness/references/harness.audit.md`
- `skills/harness/references/harness.improve.md`
- `skills/harness/references/harness.retro.md`
- `skills/harness/references/harness.add.md`
- `skills/harness/references/agent-verifier.template.md` (new)
- `skills/harness/references/agent-setup.template.md` (new)
- `skills/harness/references/migrate-technology.md` (new)
- `skills/harness/scripts/scan.py`
- `skills/harness/scripts/verify_agents.py` (comments only)
- `tests/acceptances/test_harness_scan.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `harness-scan` reports each executable git hook, and omits `*.sample` files, non-executable hooks and executable files that are not named after a git hook
  - Environment: `tmp_path` repository created by `git init`, with real hook files
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `harness-scan` reads the directory set by `core.hooksPath`, from the repository root and from a sub-project
  - Environment: `tmp_path` repository with a relative `core.hooksPath` in its local config
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `hooks` is empty and the exit code is 0 for a repository without an active hook and for a directory outside git
  - Environment: `tmp_path`, with and without `git init`
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: acceptance — `tests/acceptances/test_harness_scan.py`
  - Scenario: `config_files` lists the pre-commit, husky, lefthook and `.githooks/` files of a clone that has no installed hook
  - Environment: `tmp_path` repository with real hook configuration files, one parametrized case per tool
  - Runner: `uv run pytest tests/acceptances/test_harness_scan.py`
- Test category: check — `tests/checks/`
  - Scenario: the skill metadata and repository invariants stay green
  - Environment: repository files
  - Runner: `uv run pytest tests/checks`
- Behavior deliberately not tested: the templates, command references and migration procedure, which are agent instruction text with no executable behavior; and a missing `git` executable, which `INSTALL.md` lists as a requirement.

## Implementation note

- Decision: the scope is the harness skill. This repository's own `harness/technology.md` and `harness/work-review.md` stay unchanged; the user confirmed that they are migrated later with `/harness.init`.
- Decision: "one by one" means the tests related to the change that was just implemented, not every test of the project.
- `hooks` contract: a sorted list of paths relative to the scanned directory, `[]` outside git. Keep an entry only when it is an executable file named after a git hook: git ignores the others, and husky puts helper scripts in the same directory.
- Hook configuration goes in `config_files`, which `/harness.init` already reads. Add `.pre-commit-config.yml`, `lefthook` and `.lefthook` with the extensions `yml`, `yaml`, `toml` and `json`, `.husky/<hook name>` and `.githooks/<hook name>`.
- Resolve the directory with `git -C <dir> rev-parse --git-path hooks`. Its output is relative to `<dir>`, also with a relative `core.hooksPath` (checked with git 2.34.1): join it to the scanned directory.
- `harness-scan` reads hooks and never executes them.
- An installed hook can be a generated shim: `.git/hooks/pre-commit` of this repository delegates to `.pre-commit-config.yaml`, where the checks are.
- The hook tests set `GIT_CONFIG_GLOBAL` to `/dev/null` in the environment of the command: a global `core.hooksPath` of the developer would change the result.
- The tests run the installed `harness-scan`, not the working tree: reinstall it after each change of `scan.py`.
- `discover_hooks` in `skills/harness/scripts/scan.py` joins the `git -C <root> rev-parse --git-path hooks` output to the scanned directory; scanning a sub-project returns paths relative to that sub-project (e.g. `../custom/hooks/pre-commit`).
- Work review: `uv run pytest -q` 80 passed; `uv run ruff check .` all checks passed; `uv run ruff format --check .` 78 files formatted; `npx skills add . --list` listed `harness`; `harness-verify-agents .` exited 0.

## Research

- Research report: `backlog/research/task-7-replace-the-technology-harness-template-with-agent-setup-and-agent-verifier-in.md`
- Key findings: option A is retained. `scripts/verify_agents.py` and `references/hard-limits.md` were missing from `Files`.

## Further consideration
