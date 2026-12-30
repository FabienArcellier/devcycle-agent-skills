---
id: task-4
depends: []
flags:
  researched: true
  planned: true
  implemented: true
  reviewed: false
  done: false
---

## Description

Remove five obsolete commands from the harness skill, with everything that only they use:

- `/harness.interview`
- `/harness.add.glossary`
- `/harness.designer.ticket-step-guideline`
- `/harness.audit.compress`
- `/harness.import`

### Benefits

- The skill description and command table are shorter, so they cost less context.
- No maintenance on unused references, wrappers, CLI code and tests.

### Risks

- Installed copies keep the old wrappers in `~/.config/opencode/commands/` and the `harness-import` executable until the user removes and reinstalls them.
- `/pkm.harness.export` (pkm skill, outside this repository) produces files for `/harness.import`. Those exports lose their importer; retiring that command is out of scope here.
- `/devticket.steps` (outside this repository) can read `ticket-step-guideline.md`. Existing files stay valid, but no command creates them anymore.

## Implementation Plan

### Todo

- [x] Delete the five wrappers in `skills/harness/commands/` and their five references in `skills/harness/references/`

`ls skills/harness/commands` lists only `harness.add.md`, `harness.audit.md`, `harness.improve.md`, `harness.init.md`, `harness.retro.md`.

- [x] Delete `skills/harness/references/ticket-step-guideline.template.md`, used only by the designer command

`ls skills/harness/references` lists only `agent-writing.md`, `agents.template.md`, `hard-limits.md` and the five `harness.*.md` files that match the remaining wrappers.

- [x] Delete `skills/harness/scripts/harness_import.py`, `tests/harness/test_harness_import.py` and the `harness-import` entry in `skills/harness/pyproject.toml`, then run `uv sync`

`ls .venv/bin/harness-*` lists five executables, without `harness-import`. Keep the `click` dependency: `scripts/verify_agents.py` imports it.

- [x] Remove the five commands from `skills/harness/SKILL.md`: frontmatter description, structure tree, command table, `WHEN` rules and References list

`grep -niE "glossary|step.guideline|interview|compress|harness\.import" skills/harness/SKILL.md` returns no match. The tree still closes with `└──` on its last entry, `security.md`. The five other `/harness.*` commands stay in the description and the table.

- [x] Remove the `harness.interview.md` link in `skills/harness/references/harness.init.md` (line 128)

The sentence ends at "the agent SHALL ask at most 3-5 concise questions."

- [x] Remove `harness-import` and `harness_library` from `skills/harness/INSTALL.md` (CLI helpers intro and executable list)

The list names the five remaining executables.

- [x] Verify that no leftover reference remains and that the suite is green

`uv run pytest` passes, and this command returns no match:
`git grep -nE "harness\.(interview|add\.glossary|designer|audit\.compress|import)|harness[-_]import|harness_library|ticket-step-guideline" -- . ':!backlog'`

### Files

- `skills/harness/SKILL.md`
- `skills/harness/INSTALL.md`
- `skills/harness/pyproject.toml`
- `skills/harness/commands/harness.{interview,add.glossary,designer.ticket-step-guideline,audit.compress,import}.md`
- `skills/harness/references/harness.{interview,add.glossary,designer.ticket-step-guideline,audit.compress,import}.md`
- `skills/harness/references/ticket-step-guideline.template.md`
- `skills/harness/references/harness.init.md`
- `skills/harness/scripts/harness_import.py`
- `tests/harness/test_harness_import.py`

### Test Plan

- Test category: check — `tests/checks/test_skill_metadata_should_follow_the_agent_skills_specification.py`
  - Scenario: the edited `SKILL.md` metadata stays valid.
  - Environment: repository files.
  - Runner: `uv run pytest tests/checks`
- Test category: skill CLI — `tests/harness/test_{changes,scan,sessions,targets,verify_agents}.py`
  - Scenario: the five remaining `harness-*` commands still work after the entry point removal.
  - Environment: existing `tmp_path` fixtures and installed executables; run `uv sync` first.
  - Runner: `uv run pytest tests/harness`
- Behavior deliberately not tested: the removal itself. The file listings and the `git grep` of the last todo prove it; a test for absent files would only guard history.

## Implementation note

- Follow `harness/skillsh-pack.md` and `harness/skill-instructions.md` for changes under `skills/`.
- Use `git grep`, not `grep -r`, for the leftover check: ignored `__pycache__/*.pyc` files still contain the old names.
- `skills/harness/uv.lock` holds no entry point, so it stays unchanged.
- The suite had 64 passing tests before the change; `test_harness_import.py` holds 7 of them.
- After the change, `uv run pytest tests/checks` passes 16 tests, `uv run pytest tests/harness` passes 41 tests and `uv run pytest` passes 57 tests.
- `git grep` leftover check returns no match, `.venv/bin/harness-*` lists five executables and `SKILL.md` has no match for the removed command keywords.

## Research

- Research report: `backlog/research/task-4-remove-the-obsolete-harness-commands.md`
- Key findings: no file outside `skills/harness/` and `tests/harness/` names the five commands, so `AGENTS.md`, `harness/`, `docs/` and `site/` need no edit.

## Further consideration
