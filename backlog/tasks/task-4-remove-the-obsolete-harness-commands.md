---
id: task-4
depends: []
flags:
  researched: false
  planned: false
  implemented: false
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
- `/pkm.harness.export` (pkm skill, outside this repository) produces files for `/harness.import`. Those exports lose their importer.
- `/devticket.steps` (outside this repository) can read `ticket-step-guideline.md`. Existing files stay valid, but no command creates them anymore.

## Implementation Plan

### Todo

- [ ] Delete the five wrappers in `skills/harness/commands/` and their five references in `skills/harness/references/`

`ls skills/harness/commands` lists only `harness.add.md`, `harness.audit.md`, `harness.improve.md`, `harness.init.md`, `harness.retro.md`.

- [ ] Delete `skills/harness/references/ticket-step-guideline.template.md`, used only by the designer command

`ls skills/harness/references` does not list it.

- [ ] Delete `skills/harness/scripts/harness_import.py`, `tests/harness/test_harness_import.py` and the `harness-import` entry in `skills/harness/pyproject.toml`

`uv run pytest` passes. `skills/harness/uv.lock` is unchanged or refreshed with `uv lock`.

- [ ] Remove the five commands from `skills/harness/SKILL.md`: frontmatter description, structure tree, command table, `WHEN` rules and References list

Drop `glossary` and `ticket step guideline` from the description and the tree. The description stays at most 1024 characters.

- [ ] Remove the `harness.interview.md` link in `skills/harness/references/harness.init.md` (section on user rules, near line 128)

The sentence still asks at most 3-5 questions and links to no deleted file.

- [ ] Remove `harness-import` and `harness_library` from `skills/harness/INSTALL.md`

This grep returns no match:
`grep -rnE "harness\.(interview|add\.glossary|designer|audit\.compress|import)|harness[-_]import|harness_library|ticket-step-guideline" skills tests harness docs site README.md`

### Files

- `skills/harness/SKILL.md`
- `skills/harness/INSTALL.md`
- `skills/harness/pyproject.toml`
- `skills/harness/uv.lock`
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
- Test category: skill CLI — `tests/harness/`
  - Scenario: the remaining `harness-*` commands still work after the entry point removal.
  - Environment: existing fixtures; reinstall first with `uv sync`.
  - Runner: `uv run pytest tests/harness`
- Behavior deliberately not tested: command removal itself, proven by the grep of the last todo.

## Implementation note

- `skills/harness/SKILL.md` had uncommitted changes when this task was created. Keep them.
- Follow `harness/skillsh-pack.md` for changes under `skills/`.

## Research

- Research report: `backlog/research/task-4-remove-the-obsolete-harness-commands.md`
- Key findings: none yet.

## Further consideration

- Retire `/pkm.harness.export` in the pkm skill.
