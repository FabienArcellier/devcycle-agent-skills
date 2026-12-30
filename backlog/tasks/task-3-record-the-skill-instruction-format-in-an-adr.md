---
id: task-3
depends: []
flags:
  researched: true
  planned: true
  implemented: true
  reviewed: false
  done: false
---

## Description

Add an ADR that sets how a skill writes the instructions it gives to an agent.

The decision, in order of preference:

1. When a command or a script can carry the instruction, the skill ships it and tells the agent to run it.
2. Otherwise, the skill writes the instruction in EARS (Easy Approach to Requirements Syntax).

EARS writes one sentence per instruction, in a fixed clause order: `WHILE <preconditions>, WHEN <trigger>, the <system> SHALL <response>`.

| Pattern | Keyword | Use |
|---------|---------|-----|
| Ubiquitous | none | always true |
| Event-driven | `WHEN` | something happens at a point in time |
| State-driven | `WHILE` | a state lasts |
| Optional feature | `WHERE` | a variant includes the feature |
| Unwanted behaviour | `IF` / `THEN` | error or unwanted situation |
| Complex | combination | several conditions |

The rule applies to every skill under `skills/`, the local skills of this repository. It also covers templates that hold instructions. This task audits the existing skills and modifies each instruction that breaks the rule.

Decided by the user during planning:

- An instruction is imperative prose addressed to the agent. Examples, placeholders, data and output formats stay as they are, unless they direct agent behaviour.
- New commands extend the CLI of `skills/harness/scripts/`. `INSTALL.md` and `pyproject.toml` document the prerequisites.
- EARS has no exception: every instruction that no command or script carries is written in EARS.

Public sources: <https://alistairmavin.com/ears/> and <https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax>.

### Benefits

- A script gives the same result on every run and keeps the procedure out of the agent context.
- EARS forces the author to name the condition, the actor and the response.
- An `IF` / `THEN` sentence makes error cases visible.

### Risks

- EARS checks the form, not the content: a well-formed instruction can stay unverifiable.
- EARS fits badly with more than three preconditions, formulas and state machines. No exception is allowed, so such an instruction is split into several sentences or moved to a script.
- A script adds a runtime dependency. ADR 0002 leaves the distribution of a skill CLI out of scope.
- Rewriting an existing instruction can change the behaviour of a skill without any check failing.

## Implementation Plan

### Todo

- [x] Write the ADR of the capability "Skill instructions", following `harness/harness-docs-adr.md`

Done when `docs/adr/0003-skill-instructions.md` holds `[adr-0003-yy]` decisions, each with its reason and discarded alternatives, for: the two-level preference; when a script can carry an instruction (its result follows from files or command output, without judgement); the definition of an instruction; EARS without exception; the scope (every skill under `skills/`, templates included). It also holds the EARS pattern table, one example of an EARS sentence that introduces a list or a table, and the public sources.

- [x] Add the harness guideline that relays the ADR

Done when `harness/skill-instructions.md` states each active decision in short imperative form with its identifier, and the ADR `Enforcement` table links to it.

- [x] Audit every skill under `skills/` against the ADR

Done when `backlog/research/task-3-audit-of-skill-instructions.md` lists every file of `find skills -name '*.md'`, files without finding included, and each instruction that breaks the rule with its location and its target: `command` (an existing CLI), `script` (a new or extended CLI) or `EARS`. Every step in the "Script candidates" table of the implementation note has a finding.

- [x] Make the harness CLI testable from the root pytest setup

Done when the `dev` group of the root `pyproject.toml` holds `harness` as an editable path source (`skills/harness`), `uv.lock` is regenerated, and `uv run --locked pytest` and `uv run --locked harness-verify-agents --help` succeed.

- [x] Extend `harness-import` to carry the whole conversion of `harness.import.md`

Done when it creates a missing target directory, takes the title from the H1 only with the file stem as fallback, and refuses a source that is not a `.md` file, and `tests/harness/test_harness_import.py` passes.

- [x] Add the new commands of the "Script candidates" table

Done when `harness-changes`, `harness-sessions`, `harness-scan` and `harness-targets` are declared in `skills/harness/pyproject.toml`, each prints JSON on stdout, exits 1 with a message on stderr when it cannot answer, and its Test Plan entry passes.

- [x] Document the commands and their prerequisites in `skills/harness/INSTALL.md`

Done when `INSTALL.md` lists every entry of `[project.scripts]` with its usage, and the external programs they call: `git` and `opencode`.

- [x] Replace the instructions that a command or a script carries

Done when every `command` and `script` finding of the audit is marked applied, each rewritten step runs its command, and no reference still describes the replaced procedure.

- [x] Rewrite the remaining instructions in EARS

Done when every `EARS` finding of the audit is marked applied, and a second read of every listed file, recorded in the audit, finds no instruction outside the rule and no lost condition, prohibition or completion bound compared with `git show HEAD:<file>`.

- [x] Update the repository documentation

Done when `harness/technology.md` gives the test command and says that it covers the skill CLI, its `description` has at most 100 characters, and the `tests/` row of `harness/organization.md` names `scripts/` and the skill CLIs.

- [x] Regenerate the ADR summary and the `AGENTS.md` harness list

Done when `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py` and `uv run harness-verify-agents . --fix` succeed, and both lists name the new files.

### Files

- `docs/adr/0003-skill-instructions.md`
- `docs/adr/README.md`
- `harness/skill-instructions.md`
- `harness/technology.md`
- `harness/organization.md`
- `AGENTS.md`
- `backlog/research/task-3-audit-of-skill-instructions.md`
- `pyproject.toml`
- `uv.lock`
- `skills/harness/SKILL.md`
- `skills/harness/INSTALL.md`
- `skills/harness/commands/`
- `skills/harness/references/`
- `skills/harness/pyproject.toml`
- `skills/harness/uv.lock`
- `skills/harness/scripts/harness_import.py`
- `skills/harness/scripts/changes.py`
- `skills/harness/scripts/sessions.py`
- `skills/harness/scripts/scan.py`
- `skills/harness/scripts/targets.py`
- `tests/harness/test_harness_import.py`
- `tests/harness/test_verify_agents.py`
- `tests/harness/test_changes.py`
- `tests/harness/test_sessions.py`
- `tests/harness/test_scan.py`
- `tests/harness/test_targets.py`

### Test Plan

Each unit test runs the installed command in a subprocess and checks its exit code and output.

- Test category: unit — `tests/harness/test_harness_import.py`
  - Scenario: frontmatter converted; H1 title, stem fallback when only an H2 exists; suffix on name conflict; target directory created; non-Markdown source refused; source unchanged
  - Environment: `tmp_path`
  - Runner: `uv run pytest tests/harness/test_harness_import.py`
- Test category: unit — `tests/harness/test_verify_agents.py`
  - Scenario: `--fix` regenerates the list and exits 0; `--fix` exits 1 when an error remains, so that one command replaces the `--fix` then `--quiet` pair
  - Environment: `tmp_path`
  - Runner: `uv run pytest tests/harness/test_verify_agents.py`
- Test category: unit — `tests/harness/test_changes.py`
  - Scenario: scope detected on a feature branch and on the base branch; `main` then `master` then their `origin/` refs; explicit range; untracked, renamed and deleted files; no change; outside a git repository
  - Environment: throwaway git repositories in `tmp_path`, isolated from `GIT_*` variables like `tests/checks/test_check_infos_erase.py`
  - Runner: `uv run pytest tests/harness/test_changes.py`
- Test category: unit — `tests/harness/test_sessions.py`
  - Scenario: scopes `current`, `ses_<id>`, `last <n>` and `since <date>`; one exported file per session, without `--sanitize`; exit 1 when `opencode` is missing or fails
  - Environment: `tmp_path` and a fake `opencode` executable first on `PATH`; the fake replaces an external process whose real sessions are private and change between runs
  - Runner: `uv run pytest tests/harness/test_sessions.py`
- Test category: unit — `tests/harness/test_scan.py`
  - Scenario: each statically readable key of `hard-limits.md` returned with its file; unset limit absent; JavaScript ESLint config reported as to be read by the agent; config files present are listed
  - Environment: `tmp_path` with real config files
  - Runner: `uv run pytest tests/harness/test_scan.py`
- Test category: unit — `tests/harness/test_targets.py`
  - Scenario: root and nested `AGENTS.md` found; `.venv`, `node_modules`, vendor and build directories excluded; next free `order` per harness; missing `harness/` reported
  - Environment: `tmp_path`
  - Runner: `uv run pytest tests/harness/test_targets.py`
- Test category: documentation checks — no test file
  - Scenario: the ADR is listed, its links resolve and the harness list is consistent
  - Environment: the repository working tree
  - Runner: `python3 scripts/adr_summary.py --check`, `python3 scripts/adr_check_links.py`, `uv run harness-verify-agents . --quiet`
- Test category: smoke, for the modified skills — no test file
  - Scenario: the CLI still finds the `harness` skill after the rewrite
  - Environment: the repository working tree
  - Runner: `npx skills add . --list`
- Behavior deliberately not tested: conformance of skill instructions to EARS and unchanged skill behaviour, checked by the second read; no linter is in scope

## Implementation note

- ADR 0002 (`docs/adr/0002-skill-packaging.md`) excludes skill content from its scope: this is a separate capability.
- `harness` is the only skill under `skills/` as of 2026-12-30.
- Script candidates, from a read of every reference. The audit can add a finding, not drop one:

  | Command | Carries | Replaces steps of |
  |---------|---------|-------------------|
  | `harness-import` (extended) | conversion, title, file name, write | `harness.import.md` 1 to 5 |
  | `harness-verify-agents --fix` (existing) | regeneration, then verification | every `--fix` then `--quiet` pair; `harness.audit.md` 2 uses it without `--fix` |
  | `harness-changes [scope]` | base branch, scope, changed files with status | `harness.improve.md` 1 and 2 |
  | `harness-sessions <scope>` | session selection and export to a temporary directory | `harness.retro.md` 1 and the export of 2 |
  | `harness-scan [dir]` | config files present, configured hard limits with their source | `harness.init.md` 3 and 5, `harness.interview.md` 1, `hard-limits.md` |
  | `harness-targets [dir]` | every `AGENTS.md`, its `harness/` directory, next free `order` | `harness.designer.ticket-step-guideline.md` 1, `order` choice in `harness.add.md` and `harness.add.glossary.md` |

- Audit scores in `harness.audit.md` 6 stay in EARS: their inputs come from the agent's judgement.
- The SQLite and JSON fallbacks of `harness.retro.md` stay in the skill as `IF` / `THEN` sentences.
- `opencode session list --format json` (v2.3.2) returns `id`, `title`, `updated`, `created` (integers), `projectId` and `directory`. `OPENCODE_SESSION_ID` holds the current session.
- `harness` requires Python >= 3.10 and `tomllib` starts at 3.11: `harness-scan` needs a conditional `tomli` dependency.
- An editable `harness` path source in the root project was tried in a scratch copy: `uv run pytest` runs the installed commands.
- At planning time the root `pyproject.toml`, `uv.lock`, `tests/`, the pre-commit setup and edits to `harness/*.md`, `AGENTS.md` and `README.md` were uncommitted work from outside this task. Extend them, do not recreate them, and keep them out of the task commits unless the user agrees.
- The uncommitted `description` of `harness/technology.md` exceeds 100 characters, so `harness-verify-agents . --quiet` fails until it is shortened.
- Related writing rules live in `skills/harness/references/agent-writing.md`.
- The repository is public (`harness/guidelines.md`): cite only the public EARS sources.

## Implementation notes

- `docs/adr/0003-skill-instructions.md` records the five decisions, the EARS pattern table, the example, the public sources and the enforcement links; `harness/skill-instructions.md` relays them with identifiers.
- `backlog/research/task-3-audit-of-skill-instructions.md` covers all 26 skill Markdown files; all 288 findings are marked `applied`, and the second read compares every file with `git show HEAD:<file>`.
- `harness-import` was extended (missing target directory, H1-only title with stem fallback, refusal of `.md` sources only, missing `harness_library` warning); `harness-changes`, `harness-sessions`, `harness-scan` and `harness-targets` were added, declared in `skills/harness/pyproject.toml`, locked and documented in `INSTALL.md`.
- Root `pyproject.toml` has an editable `harness` dev dependency; the lock files are regenerated. Tests for the six commands live in `tests/harness/`.
- Todo 8 and 9 rewrote the skill instructions as commands, scripts or EARS. The second read fixed the remaining imperative prose and restored conditions and completion bounds in `harness.improve.md`, `harness.retro.md`, `harness.audit.md`, `harness.audit.compress.md`, `harness.interview.md`, `harness.init.md` and `skills/harness/SKILL.md`.
- `harness/technology.md` documents the test commands, including `uv run pytest tests/harness` for the skill CLI; `harness/organization.md` names `scripts/`, `tests/checks/` and `tests/harness/`.
- `docs/adr/README.md` was regenerated and `AGENTS.md` includes `harness/skill-instructions.md`.
- Verification passed on 2026-12-30: `uv run pytest tests/harness/test_*.py` (31 passed), `uv run pytest tests/checks` (16 passed), `python3 scripts/adr_summary.py --check`, `python3 scripts/adr_check_links.py`, `uv run harness-verify-agents . --quiet`, `npx skills add . --list` (finds `harness`).
- Concurrent uncommitted work outside task-3 (the pre-commit `check-tests` hook, `tests/checks/`, `harness/tests-guideline.md`, and related edits in `AGENTS.md`, `harness/technology.md`, `harness/organization.md` and `docs/adr/0002-skill-packaging.md`) stays out of the task commit and remains in the working tree.

## Research

- Research report: `backlog/research/task-3-record-the-skill-instruction-format-in-an-adr.md`
- Key findings: the Impact Map covers all 26 skill Markdown files. Its notes on EARS exceptions and on the missing pytest setup are outdated: see the Description and the implementation note.

## Further consideration
