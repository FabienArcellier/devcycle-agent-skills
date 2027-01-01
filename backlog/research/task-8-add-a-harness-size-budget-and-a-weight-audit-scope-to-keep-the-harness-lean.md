---
task_id: task-8
task_title: Add a harness size budget and a weight audit scope to keep the harness lean
date: 2027-01-01
status: validated
---

# Research Report: Add a harness size budget and a weight audit scope to keep the harness lean

## Context

Task-8 adds two separate controls that keep a harness from growing too verbose
for the model that reads it:

1. `harness-verify-agents` measures volume in estimated tokens (`characters / 4`)
   against three starting budgets: `AGENTS.md` 1000, each `harness/*.md` 1500,
   and `AGENTS.md` plus all `harness/*.md` 6000. An overrun warns without
   changing the exit code; a project can adjust the budgets.
2. `/harness.audit weight` finds sentences the target model does not need. It
   starts from the files flagged by the size budget, separates project facts
   from behaviour rules, runs 3 trials per behaviour rule with a fresh subagent
   on the target model and without the harness, and proposes deletion only when
   all 3 trials follow the rule. Security and irreversible-action rules always
   stay. The report names the tested model, lists each proposed sentence with
   its evidence and gives no compliance score. The scope is explicit and stays
   out of `all`.

This research maps the verifier code, its warning path, the audit reference and
report format, the places that list audit scopes, and the test and isolation
constraints.

---

## Impact Map

### Code Zones

- `skills/harness/scripts/verify_agents.py(12:17)` — CLI usage docstring to extend for the budget behavior
- `skills/harness/scripts/verify_agents.py(229:319)` — `verify()` returns `(errors, warnings)` with an empty warnings list; size budget checks belong here
- `skills/harness/scripts/verify_agents.py(423:470)` — `main()` quiet handling and the `--fix` branch that discards warnings
- `skills/harness/references/harness.audit.md(7:15)` — audit scope list and default; add `weight` while keeping it out of `all`
- `skills/harness/references/harness.audit.md(17:25)` — standard audit output and compliance-score shape; weight must not reuse it
- `skills/harness/references/harness.audit.md(146:182)` — standard audit report template; weight needs its own report format
- `skills/harness/references/harness.audit.md(184:201)` — manual-action rule and when-to-use list
- `skills/harness/SKILL.md(2:8)` — frontmatter command list
- `skills/harness/SKILL.md(67:79)` — Available Commands table and command routing rules
- `skills/harness/INSTALL.md(1:11)` — install rules and console-script list; candidate place for budget configuration documentation
- `skills/harness/commands/harness.audit.md(1:7)` — command wrapper that forwards `/harness.audit $ARGUMENTS`
- `skills/harness/pyproject.toml(6:17)` — dependencies (`tomli` already present for Python < 3.11) and console-script entry point
- `tests/acceptances/test_harness_verify_agents.py(7:41)` — subprocess helpers reused by the new budget acceptance cases
- `tests/acceptances/test_harness_verify_agents.py(44:257)` — existing acceptance cases and style to extend

### Harness Rules

- `AGENTS.md(5:20)` — generated sommaire and Agent capabilities of this repository
- `harness/guidelines.md(8:12)` — English-only files and public-repository rule
- `harness/organization.md(8:15)` — repository layout: skills, harness, tests and backlog
- `harness/skill-instructions.md(8:13)` — command/script first, otherwise one EARS sentence per instruction; governs the new weight instructions
- `harness/skillsh-pack.md(10:18)` — skill packaging rules checked when files under `skills/` change
- `harness/tests-guideline.md(8:38)` — check and acceptance levels, conventions and runner commands
- `harness/work-review.md(10:29)` — commands per changed path and report requirement
- `harness/technology.md(10:18)` — local test and CLI commands
- `docs/adr/0003-skill-instructions.md(47:79)` — decisions `adr-0003-01` to `adr-0003-05` on skill instructions
- `skills/harness/references/agent-writing.md(1:9)` — writing rules for harness documents
- `tests/acceptances/README.md(3:17)` — acceptance test entry point, observable result and anti-mock rules

---

## Codebase Analysis

### Dominant Architectural Patterns

- **`harness-verify-agents` uses Click and already has a warnings channel**:
  `verify(project_root)` returns `(errors, warnings)`; `main()` prints warnings
  as `WARN: ...` when `--quiet` is false, prints errors and exits 1 on errors,
  and otherwise exits 0. The `--fix` branch calls `verify(root)` but assigns
  warnings to `_` and never prints them; `fix_sommaire` returns its own action
  messages.
- **One CLI module per harness utility**: `scan.py`, `targets.py`, `changes.py`
  and `sessions.py` use `argparse` with a `main(argv)` returning an exit code;
  `verify_agents.py` alone uses Click. Skill scripts print a JSON contract where
  another agent consumes structured data; `verify_agents.py` prints human text.
- **Skill references carry agent instructions in EARS**:
  `references/harness.audit.md`, `harness.*.md`, templates and
  `references/agent-writing.md` state instructions in EARS. Output examples and
  templates stay as data unless they direct agent behaviour (ADR 0003-03).
- **`/harness.audit` is organized by scope**: the `[scope]` list appears in
  `references/harness.audit.md` lines 9-14 with four scopes (`sommaire`,
  `repo`, `guidelines`, `all`). Sections 0-8 describe the repo/guidelines audit
  pipeline and score computation; `weight` needs an explicit separate path and
  report format because it returns no compliance score.
- **Harness skill config dependencies already include TOML**:
  `skills/harness/pyproject.toml` declares `tomli` for Python < 3.11 and
  `scan.py` imports `tomllib`/`tomli`; reading a TOML project config adds no
  dependency.
- **Target discovery already supports nested harnesses**: `harness-targets`
  reports every `AGENTS.md` with its sibling `harness/` directory. A per-target
  budget config naturally lives beside the target's harness documents.

### Naming Conventions and Code Style

- File naming: snake_case Python modules; kebab-case repository harness docs;
  skill references `<command>.md` and templates `*.template.md`; acceptance
  tests `test_<feature>.py`.
- Function naming: snake_case; private helpers have no underscore prefix.
- Class naming: PascalCase dataclasses (`HarnessDoc`, `SommaireEntry`).
- Import organization: stdlib, blank line, third-party, local.
- Ruff: single quotes, line length 120 (lint tolerance 320), target Python
  3.10.
- Skill references: one EARS sentence per instruction, command/script first;
  pointers instead of copied commands.
- Acceptance tests: pytest functions in Arrange / Act / Assert order,
  `test_<action>_should_<expected_result>`, one `Rule:` docstring per test,
  files named after the feature.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| `harness-verify-agents` CLI | `skills/harness/scripts/verify_agents.py` | Console script | Click command with `PROJECT_ROOT`, `--fix`, `--quiet`; prints text and exits 0/1 |
| Warning path | `verify_agents.py(229:319)`, `(457:470)` | Python API | Warnings returned separately from errors and suppressed by `--quiet` |
| Fix path | `verify_agents.py(443:455)` | Python API | Calls `verify()` again but drops warnings; test plan requires warnings under `--fix` too |
| `/harness.audit` scope list | `skills/harness/references/harness.audit.md(9:15)` | Agent instruction | Source of truth for scope names; `all` excludes `weight` |
| Audit report format | `skills/harness/references/harness.audit.md(146:182)` | Output template | Score-based report for existing scopes; weight needs a score-free format |
| Command wrapper | `skills/harness/commands/harness.audit.md` | Command file | Forwards `$ARGUMENTS`; no scope list to update |
| Test harness | `tests/acceptances/test_harness_verify_agents.py` | Subprocess | Runs installed command; writes real files under `tmp_path` |
| Skill install | `skills/harness/INSTALL.md` | Documentation | `uv tool install --force .` installs CLI and prints install rules |

### Anti-patterns and Known Pitfalls

- **`verify()` discards warnings in `--fix` mode**: `main()` line 448 unpacks
  `errors, _`; adding budget warnings only to the normal branch would make
  `--fix` silent and fail the Test Plan scenario.
- **`--quiet` currently hides warnings**: `main()` prints warnings only when
  `not quiet`. Decide and document whether budget warnings follow the same rule
  or stay visible; the existing help text says "Only output on errors."
- **Early returns skip budget measurement**: `verify()` returns early when
  `AGENTS.md` is missing, `harness/` is absent or `harness/` has no `.md` files.
  Budget warnings can only be measured when the files exist; they must not
  turn missing-file errors into warnings.
- **Characters/4 rounding at the boundary**: the task says characters / 4 and
  "stays silent at the limit". Define whether 4001 characters is 1000 or
  1000.25; a float comparison (`len(content) / 4 > budget`) warns at 4001,
  while integer floor waits until 4004.
- **`--fix` branch exits 1 only on errors**: budget warnings printed after fix
  must leave the exit code unchanged at 0.
- **A dedicated budget file under `harness/` is not a harness document**:
  `discover_harness_files` globs `harness/*.md` only, so a TOML file there is
  not parsed for frontmatter. Naming it `*.md` would break verification.
- **`all` must not include `weight`**: the scope is explicit because it starts
  subagents and costs more; do not let the default `repo` or `all` trigger it,
  and do not silently fall through to `weight`.
- **Weight trials leak the harness**: a subagent started in the repository, or
  with the repository's `AGENTS.md`/`harness/` present, follows the rule and
  makes the rule look useless. A user-level instruction file
  (`~/.config/opencode/AGENTS.md`, global skills or `.agents/skills`) can leak
  even in a copied directory.
- **Rules that never trigger are not evidence**: a trial task must give the
  behaviour rule a chance to be observed; 3/3 compliance on a task that does
  not exercise the rule is not proof that the rule is useless.
- **Security and irreversible-action rules override trials**: the deletion
  proposal rule must not apply to rules about secrets, destructive actions or
  irreversible operations; they stay whatever the trials show.
- **No compliance score in the weight report**: the existing report opens with
  `Global score X/total` and per-guideline pass rates; reusing that template
  would violate the weight requirements.

---

## Constraints Analysis

### Technical Constraints

- Python >= 3.10; `skills/harness/pyproject.toml` already depends on
  `tomli>=2.0` for Python < 3.11 and `scan.py` imports `tomllib`/`tomli`.
- `verify_agents.py` is Click-based; budget checks belong in `verify()` so the
  normal path and `--fix` path share them.
- Acceptance tests invoke the installed `harness-verify-agents` command via
  `subprocess.run` on real `tmp_path` files. Under `uv run pytest`, PATH
  resolves `.venv/bin/harness-verify-agents`, an editable install of
  `skills/harness` (verified import path); a bare shell command outside
  `uv run` resolves `~/.local/bin/harness-verify-agents`, a copy installed by
  `uv tool install --force .` that must be refreshed after changing the script.
- Existing acceptance helpers `write_doc`, `write_agents` and `run_verify`
  cover real frontmatter, real `AGENTS.md` generation and subprocess exit codes.
- The harness skill must stay dependency-light; TOML parsing is already
  available.
- `harness-verify-agents .` is run by the repository work review when
  `harness/` or `AGENTS.md` changes, and by skill workflows after harness doc
  changes.

### Business Constraints

- Budgets are starting values that a project can adjust; the default budgets
  are `AGENTS.md` 1000, each `harness/*.md` 1500 and total 6000 tokens.
- An overrun prints a warning and leaves the exit code unchanged.
- `weight` is explicit, stays out of `all`, starts subagents and costs more.
- Weight starts with files the size budget flags; it separates project facts
  from behaviour rules; a project fact stays unless derivable from the
  repository; each behaviour rule gets 3 trials; deletion is proposed only
  when all 3 trials follow it and the user decides.
- Security and irreversible-action rules stay whatever the trials show.
- The weight report names the tested model, lists each proposed sentence with
  its evidence and gives no compliance score.
- Default target model is the session model; an argument names another one; a
  harness shared by several models is tested on the weakest one.
- Skill instructions follow `harness/skill-instructions.md` and ADR 0003:
  command/script first, otherwise EARS.

### Organizational Constraints

- Every file and commit message is in English (`harness/guidelines.md`).
- Work review rows for changed paths: `uv run pytest`, `uv run pytest` and
  `ruff` for `*.py`, `npx skills add . --list` for `skills/`, and
  `harness-verify-agents .` for `harness/` or `AGENTS.md` changes.
- Files under `skills/` are checked against `harness/skillsh-pack.md` and
  `harness/skill-instructions.md`.
- The task Files list names `verify_agents.py`, `references/harness.audit.md`,
  `SKILL.md`, `INSTALL.md` and `tests/acceptances/test_harness_verify_agents.py`;
  a budget config file in a target project is not a new skill file.

---

## Testing Conventions

Discovered from: `AGENTS.md`, `harness/tests-guideline.md`,
`tests/acceptances/README.md`, `tests/checks/README.md`,
`tests/fixtures/README.md`, root `pyproject.toml`, `harness/technology.md`,
`harness/work-review.md`, `tests/acceptances/test_harness_verify_agents.py`.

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
  standard output. `test_harness_verify_agents.py` uses `write_doc`,
  `write_agents` and `run_verify` helpers and real `AGENTS.md`/`harness/*.md`
  content.
- **Anti-mock rule observed**: "`unittest.mock` and `monkeypatch` are never
  used in the test itself." (`tests/acceptances/README.md`); "The application
  code runs for real; `requests-mock` or an architecture-level fixture
  simulates an external system, never `unittest.mock` or `monkeypatch`."
  (`harness/tests-guideline.md`).
- **Fallback notes**: no missing category for this task. The `weight` scope is
  agent instruction text with no executable behavior and is deliberately not
  tested by the Test Plan; real-model trials run only on demand.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| A — Budget: optional project file `harness/budgets.toml` with `[budgets]` keys read by `verify_agents.py`; missing file uses defaults | Persists per target and works beside nested harnesses; cross-language; no root manifest assumption; TOML parser already available; test writes a real file in `tmp_path` | Adds a new file convention and schema; malformed config needs an error/warning policy | High — harness config lives with harness documents and `harness/*.md` glob ignores TOML | Y |
| B — Budget: CLI flags such as `--budget-agents`, `--budget-harness`, `--budget-total` | No file schema; explicit and easy to test | Every caller must repeat flags; `harness-verify-agents .` in work review cannot persist an adjustment without editing commands; less natural for "a project can adjust" | Medium — matches Click options but not persisted project config | N |
| C — Budget: read `pyproject.toml` `[tool.harness]` | Reuses existing Python project manifest; no new root file for Python repos | Assumes Python projects; harness targets can be Node, Rust or mixed; scanning a sub-project needs its own manifest; conflicts with cross-language skill | Low/Medium — repository is Python but the skill is not | N |
| D — Weight: fresh `opencode run` on target model in a temporary copy with `AGENTS.md` and `harness/` removed and an isolated home/config sandbox | Truly fresh context and model selection; removes project harness and user-level instruction files when home is isolated; reuses the `bwrap`/temporary-home approach researched in task-9 | Requires `opencode` and an isolation mechanism; costs model calls; not available on hosts without sandbox (report `not run`) | High — consistent with task-9 release runner research and external-model invocation pattern | Y |
| E — Weight: in-session subagent tool on target model pointed at a temporary copy without `AGENTS.md`/`harness/` | No new process; uses host subagent capability | Same process may still load user-level instructions and project discovery; working directory control is host-dependent; the parent harness can leak | Medium — simple but risky for the stated leak risk | N |
| F — Weight: in-session subagent tool in the repository | Simplest prompt | Subagent loads the repository `AGENTS.md`/`harness/`, so rules are followed and wrongly marked useless | Low — contradicts the task risk | N |

---

## Open Questions

1. **Question**: What exact file and keys should carry adjusted budgets, and what happens on a malformed budget file?
   - **Impact**: Defines the new config contract, test fixture, and documentation in `references/harness.audit.md` or `INSTALL.md`.
   - **Suggested Answer**: Optional `harness/budgets.toml` with `[budgets] agents = 1000`, `harness = 1500`, `total = 6000` (or `agents_md`/`harness_doc`/`total` names confirmed during plan). Missing keys fall back to defaults; a malformed file or non-positive value is an error naming the file, so the config cannot silently mislead.

2. **Question**: Does `--quiet` hide budget warnings, and does `--fix --quiet` hide them too?
   - **Impact**: The Test Plan requires `--fix` to print warnings; `--quiet` help says "Only output on errors."
   - **Suggested Answer**: Warnings follow the existing quiet rule: printed on the normal and `--fix` paths unless `--quiet`; errors are always printed; exit code stays 0 when only budget warnings remain.

3. **Question**: How is the character-to-token estimate rounded at a budget boundary?
   - **Impact**: Determines whether 4001 characters for `AGENTS.md` warns while 4000 stays silent.
   - **Suggested Answer**: Compare `len(text) / 4 > budget` (or ceiling), so the limit itself is silent and one character above the limit warns.

4. **Question**: How does the agent learn the session model, and what syntax names another model for `weight`?
   - **Impact**: The report must name the tested model, and the default is the session model.
   - **Suggested Answer**: Scope invocation `/harness.audit weight [model]`; when omitted, use the session model from the host context, and ask the user if the host does not expose it. For a harness shared by several models, ask the user for the weakest model (or accept it as the argument) and state it in the report.

5. **Question**: How is a weight trial isolated from user-level instructions and the repository harness?
   - **Impact**: Leaked instructions make a useful rule look useless and can produce a false deletion proposal.
   - **Suggested Answer**: Run the trial in a temporary copy of the project with `AGENTS.md` and `harness/` removed, with an isolated home/config (the `bwrap` recipe or temporary `HOME`/`OPENCODE_CONFIG_DIR` from task-9). If isolation cannot exclude user-level instruction files, mark the trial `not run` and propose no deletion from it. Reuse the task-9 runner findings if that task lands first, without making `weight` depend on the release-test runner being implemented.

6. **Question**: How is a trial task designed so it can actually observe the rule, and what happens when no file is over budget?
   - **Impact**: A task that never triggers the rule gives no evidence; without flagged files `weight` has no starting set.
   - **Suggested Answer**: Each behaviour rule gets a small task that creates an opportunity to follow it; if the task does not exercise the rule, the trial is invalid and no deletion is proposed. When no file exceeds the budget, report that no file is flagged and stop (or ask the user before auditing named files).

7. **Question**: What exact weight report layout should replace the score report?
   - **Impact**: The report must list the tested model and each proposed sentence with evidence, and must give no compliance score.
   - **Suggested Answer**: A new score-free section in `references/harness.audit.md` with: tested model, tested files, a table of each candidate sentence (file:line, verbatim sentence, type `project fact` or `behaviour rule`, evidence, decision proposal), protected rules kept without proposal, trial records (3 outcomes per rule), and a final user-decision prompt. No `X/total`, pass rate or global score.

---

## Preliminary Recommendation

Choose option A for the size budget and option D for the weight trials.

**Recommended Option**: A + D

**Justification**:
- A persisted `harness/budgets.toml` beside the harness documents lets each target project adjust budgets without changing commands, stays cross-language, and reuses the existing TOML dependency.
- Measuring in `verify()` makes the warnings available to both the normal and `--fix` paths; printing them without touching the exit code preserves existing CI and work-review behavior.
- Running weight trials with an isolated `opencode run` avoids the leak that invalidates in-repository subagent trials and reuses the task-9 isolation research.
- A separate score-free report format and explicit EARS instructions in `references/harness.audit.md` satisfy ADR 0003 and the weight requirements; listing `weight` only in the explicit scope list keeps it out of `repo` and `all`.

**Next Steps**:
1. Add token estimation and the three budget warnings to `verify()` in `skills/harness/scripts/verify_agents.py`, and print them on the normal and `--fix` paths according to the quiet policy.
2. Add the optional per-target budget config reader and document how to set budgets in `skills/harness/references/harness.audit.md` or `skills/harness/INSTALL.md`.
3. Extend `tests/acceptances/test_harness_verify_agents.py` with real `tmp_path` cases for each budget, boundary silence, exit code, `--fix` warnings and adjusted budgets.
4. Add the explicit `weight` scope to `references/harness.audit.md` with EARS instructions, fact/rule sorting, 3-trial isolation, protected security/irreversible rules, tested-model naming, score-free report format and user decision.
5. Update `SKILL.md` and `INSTALL.md` wherever scopes or audit commands are listed, then run the work review commands.

---

## Research Notes

- Baseline sizes on 2027-01-01: `AGENTS.md` 1436 characters (~359 tokens),
  all `harness/*.md` 15391 characters (~3848 tokens), total 16827 characters
  (~4207 tokens). Only `harness/harness-docs-adr.md` (7976 characters, ~1994
  tokens) exceeds its 1500-token budget; `AGENTS.md` and total are inside
  budget. This matches the task estimate.
- `verify_agents.py` already declares `warnings: list[str]` in `verify()` and
  returns it; the normal `main()` path prints `WARN: ...` unless `--quiet`.
  Only the `--fix` branch (line 448) drops it with `errors, _`.
- `rg -n "harness.audit" skills/harness` finds scope listings only in
  `references/harness.audit.md` lines 9-15; `SKILL.md` names `/harness.audit
  [scope]` without enumerating scopes; `commands/harness.audit.md` forwards
  `$ARGUMENTS`; `migrate-technology.md` only links the audit procedure. The
  todo check should still inspect every match after edits.
- `tests/acceptances/test_harness_verify_agents.py` runs the bare
  `harness-verify-agents` command. Inside `uv run pytest`, PATH resolves
  `.venv/bin/harness-verify-agents`, whose Python imports
  `skills/harness/scripts/verify_agents.py` through the editable install;
  outside `uv run`, it resolves `~/.local/bin/harness-verify-agents` installed
  by `uv tool install --force .`. Document/refresh the global install as the
  skill install rule requires.
- `harness-verify-agents .` on the current repository exits correctly with the
  existing sommaire; adding budget warnings must not break the exit code when
  only `harness/harness-docs-adr.md` overruns.
- The weight scope is instruction text, not executable; the Test Plan
  deliberately covers only the verifier budget behavior. The real-model trial
  runner from task-9 is separate and not implemented yet; the weight scope
  should work without it when the host can start an isolated agent, and should
  report an infrastructure limitation rather than propose deletions when it
  cannot isolate.

---

*Last updated: 2027-01-01*  
*Status: validated*
