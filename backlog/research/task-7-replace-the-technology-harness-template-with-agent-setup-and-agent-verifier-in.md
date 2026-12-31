---
task_id: task-7
task_title: Replace the technology harness template with agent setup and agent verifier in the harness skill
date: 2026-12-31
status: validated
---

# Research Report: Replace the technology harness template with agent setup and agent verifier in the harness skill

## Context

The `harness` skill currently generates `harness/technology.md`, a technology
inventory (language, framework, tooling, commands) that an agent can rebuild by
reading config files. Task-7 removes that document from the skill and replaces
it with two agent-facing templates:

- `harness/agent-setup.md`: how an agent installs and configures the
  environment, plus the prerequisites the user installs.
- `harness/agent-verifier.md`: the checks an agent runs to verify a change,
  including a reproduction of the configured git hooks, with a fix-directly and
  auto-fix-first rule.

`AGENTS.md` keeps an `## Agent capabilities` block that links both documents.
`/harness.init` extracts both documents from the project and migrates an
existing `harness/technology.md` before proposing its deletion. `harness-scan`
must report git hooks and hook configuration files so `/harness.init` and the
templates can reuse them.

This research maps every place that names `technology.md` or the technology
pillar, the scan script shape, the template and reference conventions, and the
test conventions for the new acceptance cases.

---

## Impact Map

### Code Zones

- `skills/harness/scripts/scan.py(25:66)` — static config file names and globs; hook configuration files must be added here
- `skills/harness/scripts/scan.py(324:394)` — `discover_config_files` and `scan_directory` payload; hook discovery and JSON fields go here
- `skills/harness/scripts/verify_agents.py(76:101)` — dataclass docstring examples naming `technology.md`; matches the `rg -i technology` cleanup check
- `tests/acceptances/test_harness_scan.py(10:16)` — `run_scan` subprocess helper reused by the new cases
- `tests/acceptances/test_harness_scan.py(19:93)` — existing config-file and limit acceptance case
- `skills/harness/references/harness.init.md(3:10)` — init workflow steps: scan, extract, migrate, write, verify
- `skills/harness/references/agents.template.md(18:51)` — sommaire template and `## Agent capabilities` block
- `skills/harness/references/agents.template.md(53:102)` — `harness/technology.md` output template to replace with the agent documents
- `skills/harness/SKILL.md(16:26)` — core principle and the three pillars naming Technology
- `skills/harness/SKILL.md(49:64)` — harness structure tree listing `technology.md`
- `skills/harness/SKILL.md(90:107)` — worked examples naming `harness/technology.md`
- `skills/harness/references/harness.audit.md(56:103)` — guideline load and `Audit technology` section
- `skills/harness/references/harness.audit.md(197:210)` — audit example counting technology statements
- `skills/harness/references/harness.improve.md(60:64)` — map of documented technology, organization, guidelines
- `skills/harness/references/harness.improve.md(87:94)` — `Technology changes` section naming `technology.md`
- `skills/harness/references/harness.improve.md(134:140)` — session-insight example pointing to `technology.md`
- `skills/harness/references/harness.improve.md(144:154)` — proposal type table with `technology`
- `skills/harness/references/harness.improve.md(160:189)` — proposal output example naming `technology.md`
- `skills/harness/references/harness.improve.md(195:207)` — apply-proposal rules for type `technology`
- `skills/harness/references/harness.improve.md(218:229)` — worked example reading `technology.md`
- `skills/harness/references/harness.retro.md(15:26)` — category table mapping automated checks to `technology.md`
- `skills/harness/references/harness.add.md(162:168)` — worked example listing `technology.md`
- `skills/harness/references/hard-limits.md(5:13)` — `harness-scan` usage and reported fields
- `skills/harness/pyproject.toml(12:18)` — console script entry point for `harness-scan`

### Harness Rules

- `AGENTS.md(5:20)` — generated sommaire and `## Agent capabilities` of this repository
- `harness/skill-instructions.md(8:13)` — carry instructions by command/script, otherwise one EARS sentence; governs every reference and template edit
- `harness/tests-guideline.md(8:38)` — check and acceptance test levels, naming, fixtures and runner commands
- `harness/work-review.md(10:28)` — commands to run per changed path and the report requirement
- `harness/technology.md(10:17)` — current repository technology document; task assumption keeps it unchanged
- `harness/organization.md(8:15)` — repository layout: skills, tests, backlog
- `harness/guidelines.md(8:11)` — English-only files and public-repository rule
- `harness/skillsh-pack.md(10:18)` — skill packaging rules checked when files under `skills/` change
- `docs/adr/0003-skill-instructions.md(47:79)` — decisions `adr-0003-01` to `adr-0003-05` on skill instructions
- `skills/harness/references/agent-writing.md(5:9)` — writing rules for harness documents and the sommaire
- `tests/acceptances/README.md(3:17)` — acceptance test entry point, observable result and anti-mock rules

---

## Codebase Analysis

### Dominant Architectural Patterns

- **Skill reference documents carry agent instructions in EARS**:
  `references/harness.init.md`, `harness.*.md` and templates under
  `skills/harness/references/` state instructions in EARS; templates keep
  placeholders and output formats as data unless they direct agent behaviour.
- **One CLI module per harness utility**: `scan.py`, `targets.py`,
  `changes.py` and `sessions.py` use `argparse` with a `main(argv)` returning an
  exit code and printing JSON; `verify_agents.py` alone uses Click.
- **`harness-scan` is a static reader with a JSON contract**:
  `scan_directory(root)` returns `directory`, `config_files`, `limits`,
  `manual_reads`, `unreadable`. Acceptance tests run the installed
  `harness-scan` executable through `subprocess.run` and assert on JSON keys.
- **Templates live beside references as `*.template.md`**:
  `agents.template.md` is the only existing template; task-7 adds
  `agent-verifier.template.md` and `agent-setup.template.md`.
- **The `AGENTS.md` sommaire is generated from `harness/*.md` frontmatters**:
  `harness-verify-agents --fix` rewrites the entry list; the `## Agent
  capabilities` block sits outside the generated block and is hand-written.

### Naming Conventions and Code Style

- File naming: snake_case Python modules; kebab-case harness documents;
  acceptance tests `test_<feature>.py`; reference templates
  `<document>.template.md`.
- Function naming: snake_case; private helpers have no underscore prefix
  (`scan_directory`, `discover_config_files`).
- Class naming: PascalCase dataclasses (`HarnessDoc`, `SommaireEntry`).
- Import organization: stdlib, blank line, third-party, local.
- Ruff: single quotes, line length 120 (lint tolerance 320), target Python
  3.10.
- Skill references: EARS sentences (`WHEN … the agent SHALL …`), one topic per
  file, pointers instead of duplicated commands.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| `harness-scan` CLI | `skills/harness/scripts/scan.py` | Console script | Installed in tool env; JSON output consumed by `/harness.init` and `/harness.add` |
| `harness-scan` contract | `skills/harness/references/hard-limits.md` | Reference | Names reported fields (`config_files`, `limits`, `manual_reads`, `unreadable`) |
| `/harness.init` workflow | `skills/harness/references/harness.init.md` | Reference | Runs `harness-scan`, reads reported files, writes `AGENTS.md` + `harness/*.md` |
| `AGENTS.md` template | `skills/harness/references/agents.template.md` | Template | Defines sommaire, `## Agent capabilities`, and per-file output shapes |
| Sommaire verifier | `skills/harness/scripts/verify_agents.py` | Console script | Regenerates and validates `AGENTS.md` entries from `harness/*.md` frontmatter |
| Git hooks directory | `.git/hooks` and `core.hooksPath` | Git config | Resolved with `git rev-parse --git-path hooks`; active hooks are executable, non-`.sample` files |
| Hook configuration files | `.pre-commit-config.yaml`, husky, lefthook | Static config | Present in a fresh clone with no installed hook |

### Anti-patterns and Known Pitfalls

- **Stale `technology.md` references across many files**: the word appears in
  `SKILL.md`, `agents.template.md`, `harness.audit.md`, `harness.improve.md`,
  `harness.retro.md`, `harness.add.md` and docstring examples in
  `verify_agents.py`. A partial cleanup leaves the todo's `rg -n -i
  "technology" skills/harness` check failing.
- **`rg -i technology` catches more than `technology.md`**: `harness.audit.md`
  has an `Audit technology` heading and "technology statements" wording;
  `SKILL.md` names the Technology pillar; `verify_agents.py` docstrings mention
  `technology.md` and "Technology stack". Decide whether the check forbids the
  word everywhere or only references to the document and pillar.
- **Generated shim hooks hide the real checks**: `.git/hooks/pre-commit` in
  this repository is a pre-commit framework shim that delegates to
  `.pre-commit-config.yaml`. Reporting only the shim path does not reveal the
  commands; the hook configuration file must also be reported.
- **Fresh clones have no installed hooks**: hook discovery must read the hooks
  directory when present and fall back to hook configuration files. Do not
  require hooks to exist.
- **`*.sample` files are executable in a fresh repository**: `.git/hooks`
  ships executable `*.sample` files (e.g. `pre-commit.sample`); filtering only
  by executable bit would report them as active hooks.
- **`core.hooksPath` and worktrees move the hooks directory**: reading
  `.git/hooks` directly is wrong when `core.hooksPath` is set or the repository
  is a worktree.
- **`harness-scan` reads and never executes hooks**: treat hook files as data;
  do not run them during the scan.
- **`harness-scan` may be called on a non-git directory**: `git rev-parse`
  fails outside a repository; the scan must still report config files and
  limits without crashing.
- **Auto-fix commands touch more than the current change**: `ruff check --fix`
  and `ruff format` rewrite files; the verifier template must state the
  auto-fix-first rule with awareness of scope.

---

## Constraints Analysis

### Technical Constraints

- Python >= 3.10; `harness-scan` must stay dependency-free (stdlib only).
- `harness-scan` is installed as an editable tool; after changing
  `skills/harness/scripts/scan.py`, reinstall with `uv tool install --force .`
  in `skills/harness` before running the acceptance tests.
- `harness-verify-agents --fix` regenerates the `AGENTS.md` sommaire from
  `harness/*.md` frontmatters; a new harness document needs `title` and
  `description` (≤ 100 chars).
- `harness-scan` output is JSON on stdout; existing keys must stay compatible
  because `test_harness_scan.py` and reference docs consume them.
- The git hooks directory is resolved with `git rev-parse --git-path hooks`;
  the scan runs in the target directory.
- Hook configuration files to report include `.pre-commit-config.yaml` and
  the husky and lefthook config files named in the task note.

### Business Constraints

- The skill must keep `/harness.init` able to migrate an existing
  `harness/technology.md`: move useful content to the new documents, then ask
  the user before deleting it.
- The skill must no longer generate `technology.md`; an existing
  `harness/technology.md` in a target repository is migration input only.
- The task assumption keeps this repository's own `harness/technology.md` and
  `harness/work-review.md` unchanged.
- `harness.audit`, `harness.improve`, `harness.retro` and `harness.add` must
  stop depending on `technology.md` and the technology pillar.
- The list of verifier checks is open; the template ends with `...`.
- `AGENTS.md` `## Agent capabilities` repeats no command from
  `agent-setup.md` or `agent-verifier.md`; it links them.

### Organizational Constraints

- Every file and commit is in English (`harness/guidelines.md`).
- Skill references and templates follow `harness/skill-instructions.md` and
  ADR 0003: command/script first, otherwise EARS.
- Work review runs the rows for changed paths: `uv run pytest`,
  `uv run ruff check .`, `uv run ruff format --check .`,
  `npx skills add . --list` and `harness-verify-agents .`.
- The `work review` todo requires every matching command in
  `harness/work-review.md` to exit 0.

---

## Testing Conventions

Discovered from: `AGENTS.md`, `harness/tests-guideline.md`,
`tests/acceptances/README.md`, `tests/checks/README.md`,
`tests/fixtures/README.md`, root `pyproject.toml`, `harness/technology.md`,
`harness/work-review.md`, `tests/acceptances/test_harness_scan.py`.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| check | `tests/checks/` | `uv run pytest tests/checks` | `harness/tests-guideline.md`, `tests/checks/README.md` |
| acceptance | `tests/acceptances/` | `uv run pytest tests/acceptances` | `harness/tests-guideline.md`, `tests/acceptances/README.md` |
| all tests | `tests/` | `uv run pytest` | `harness/technology.md`, `harness/work-review.md` |

- **Category names**: check, acceptance (as named by the project; no unit
  category in this repository).
- **Naming / AAA / docstring**: pytest functions in Arrange / Act / Assert
  order, `test_<action>_should_<expected_result>`, one `Rule:` docstring per
  test checking one rule. Acceptance files are named after the feature:
  `test_<feature>.py`. Check modules are
  `test_<property>_should_<expectation>.py`.
- **Fixture & fake policy**: tests write real files into `tmp_path`; acceptance
  tests run the installed CLI via `subprocess.run` and assert on exit code and
  JSON output. Hook cases create a real `git init` repository under `tmp_path`
  with real hook files and real hook configuration files.
- **Anti-mock rule observed**: "`unittest.mock` and `monkeypatch` are never
  used in the test itself." (`tests/acceptances/README.md`); "The application
  code runs for real; `requests-mock` or an architecture-level fixture
  simulates an external system, never `unittest.mock` or `monkeypatch`."
  (`harness/tests-guideline.md`).
- **Fallback notes**: no missing category for this task. The template and
  command reference changes are agent instruction text and are deliberately
  not tested (task Test Plan).

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| A — Extend `harness-scan` with `git rev-parse --git-path hooks` hook listing and hook config detection; add both templates; rewrite `harness.init.md` with extraction sources and migration; move `AGENTS.md` capabilities to links; strip all `technology.md` and pillar references across skill files and `verify_agents.py` docstrings | Satisfies every todo and both Test Plan cases; reuses existing JSON/subprocess test pattern and EARS conventions | Touches many reference files; new scan fields need documentation in `hard-limits.md`/`harness.init.md`; requires CLI reinstall before tests | High — matches existing `scan.py` shape and acceptance test style | Y |
| B — Keep hook detection in the `/harness.init` instructions only, without changing `harness-scan` | Smaller code change | Fails the todo "Report the configured git hooks in `harness-scan`" and the two acceptance scenarios; relies on agent discovery of hooks | Low — contradicts task Test Plan | N |
| C — Report only installed hooks, not hook configuration files | Simple directory listing | Fails the fresh-clone scenario where no hook is installed; generated shim hides the real checks | Medium — misses the clone case | N |

---

## Open Questions

1. **Question**: What exact files count as husky and lefthook hook configuration in `harness-scan`?
   - **Impact**: Defines `CONFIG_GLOBS`/`EXACT_CONFIG_FILES` additions and the assertion set of the clone acceptance test.
   - **Suggested Answer**: Report `.pre-commit-config.yaml`, `.pre-commit-config.yml`, `.husky/` hook files (e.g. `.husky/pre-commit`, `.husky/commit-msg`, any non-directory file under `.husky/`), and lefthook files `lefthook.yml`, `lefthook.yaml`, `.lefthook.yml`, `.lefthook.yaml`, `lefthook.toml`. Confirm with the user or pick this documented set.

2. **Question**: How should `harness-scan` present hooks and hook configuration in its JSON payload?
   - **Impact**: Reference docs and tests depend on the field names and on whether hook entries carry executable status or path.
   - **Suggested Answer**: Add `hooks` (list of `{path, executable}` or relative paths of active non-`.sample` files) and `hook_configs` (list of relative config file paths); or fold config files into `config_files` and add a `hooks` list. Choose one shape and document it in `hard-limits.md` and `harness.init.md`.

3. **Question**: Should a non-executable file in the hooks directory be reported at all?
   - **Impact**: The Test Plan says "every executable hook"; the Description says "active hook". A non-executable `pre-commit` is ignored by git.
   - **Suggested Answer**: Report executable, non-`.sample` files in the hooks directory as hooks; do not report non-executable files.

4. **Question**: What should `harness-scan` do when the target is not a git repository or git is unavailable?
   - **Impact**: The existing scan works on any directory (`tmp_path` tests without git); the hook addition must not make it exit 1 or crash.
   - **Suggested Answer**: Report `hooks: []` when `git rev-parse --git-path hooks` fails, and still report hook configuration files found at the root.

5. **Question**: Does the todo's `rg -n -i "technology" skills/harness` require zero matches, including "technology" in prose such as `Audit technology` and dataclass examples?
   - **Impact**: Determines how much wording in `harness.audit.md` and `verify_agents.py` must change.
   - **Suggested Answer**: Remove every `technology.md` reference and the technology pillar; keep the word only where no equivalent exists (e.g. rename `Audit technology` to a tooling/commands audit or drop the step). Confirm the intended strictness.

6. **Question**: When `/harness.init` migrates an existing `harness/technology.md`, which content counts as useful?
   - **Impact**: Risk of losing a rule no config file holds vs. copying a rebuildable inventory.
   - **Suggested Answer**: Move only rules and context not derivable from config (e.g. manual setup prerequisites, rationale notes, special commands) into `agent-setup.md` or `agent-verifier.md`; drop the stack inventory; then ask the user before deleting `technology.md`.

7. **Question**: Are the new template filenames `agent-verifier.template.md` and `agent-setup.template.md` (as listed in `Files`) or `agent-verifier.md` / `agent-setup.md` (as the Description names the generated documents)?
   - **Impact**: Reference links in `SKILL.md`, `agents.template.md` and `harness.init.md`.
   - **Suggested Answer**: Templates are `agent-verifier.template.md` and `agent-setup.template.md`; generated project documents are `harness/agent-verifier.md` and `harness/agent-setup.md`.

---

## Preliminary Recommendation

Use option A. Extend `skills/harness/scripts/scan.py` with hook discovery: resolve the hooks directory with `git rev-parse --git-path hooks` in the target directory, list executable non-`.sample` files, and detect hook configuration files (`.pre-commit-config.yaml`, husky, lefthook). Keep the existing JSON keys and add the new hook data. Add `agent-verifier.template.md` and `agent-setup.template.md` under `skills/harness/references/` written in EARS per ADR 0003, covering the open check list, hook reproduction, fix-directly and auto-fix-first rules, install/configuration steps and a separate prerequisites list. Update `harness.init.md` to extract both documents from the project, name the sources including `harness-scan` hook output, and migrate an existing `harness/technology.md` before asking to delete it. Rewrite the `AGENTS.md` `## Agent capabilities` template to link both documents without repeating commands. Remove the `technology.md` template and rewrite every remaining `technology.md`/pillar reference in `SKILL.md`, `agents.template.md`, `harness.audit.md`, `harness.improve.md`, `harness.retro.md`, `harness.add.md` and `verify_agents.py` docstrings. Add acceptance tests for active hooks, `core.hooksPath`, `.sample` filtering, no-hook repositories and hook configuration files.

**Recommended Option**: Option A

**Justification**:
- It covers every todo and both acceptance scenarios in the task's Test Plan.
- It fits the existing static-reader JSON contract and subprocess acceptance tests.
- It follows the EARS and template conventions already used by the skill.

**Next Steps**:
1. Add hook discovery and hook configuration reporting to `scan.py` and document the new fields where `harness-scan` is referenced.
2. Write `agent-verifier.template.md` and `agent-setup.template.md`, then update `agents.template.md`, `harness.init.md` and `SKILL.md`.
3. Clean up `technology.md` references in `harness.audit.md`, `harness.improve.md`, `harness.retro.md`, `harness.add.md` and `verify_agents.py`.
4. Add the acceptance cases to `tests/acceptances/test_harness_scan.py`, reinstall the CLI and run the Test Plan.
5. Run the work review commands for every changed path.

---

## Research Notes

- `skills/harness/scripts/verify_agents.py` mentions `technology.md` and "Technology stack" in dataclass field comments (lines 80, 99-101); they match the todo's `rg` check and are easy to miss because they are code comments rather than reference prose.
- `skills/harness/scripts/scan.py` currently has no `subprocess` import and no git call; adding `git rev-parse` must handle non-git directories and missing git gracefully.
- This repository's `.git/hooks/` contains executable `pre-commit` and `commit-msg` shims plus `*.sample` files; `pre-commit` delegates to `.pre-commit-config.yaml`, whose hooks are `infos-erase-history`, `infos-erase-message`, `check-tests`, `ruff-check` and `ruff-format`.
- `harness/work-review.md` already documents the local check commands and says the pre-commit hooks run only the INFOS_ERASE guard, `tests/checks`, `ruff check` and `ruff format --check`; the verifier template can point to the hook configuration rather than duplicating its command list, which lowers the drift risk named in the task.
- `harness.retro.md` line 20 mentions `technology.md` in the Automated checks category; it should point to the agent documents or verification hook config instead.
- `harness.add.md` line 168 and `harness.improve.md` examples use `technology.md` as a sample existing file; replace those examples with another harness document (e.g. `organization.md` or `agent-verifier.md`) so no stale reference remains.
- The task assumption says this repository's own `harness/technology.md` and `harness/work-review.md` stay unchanged; only the skill under `skills/harness/` is in scope for this task. The further consideration suggests running `/harness.init` later to migrate this repository's harness.
- `harness-scan` reads hooks and never executes them; the acceptance tests should create real executable hook files, not run them.

---

*Last updated: 2026-12-31*  
*Status: validated*
