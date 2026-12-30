---
id: task-2
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Migrate the existing `harness` skill into `skills/harness/`. It is the first skill this repository publishes.

`<source-skill>` below names the directory of the skill to migrate. The user gives its location when the task runs. No file and no commit message of this repository records that location or the layout around it. This rule covers the task file, the research report, the review report and the migrated files.

### Benefits

- Users install `harness` with the `skills` CLI.
- The first skill tests the packaging rules of ADR 0002 on real content.

### Risks

- The repository is public. The source can hold personal paths or private data.
- The source assumes its original layout. Some command examples break after the move.
- The source mentions skills that this repository does not publish (`devticket`, `pkm`, `opencode`).
- ADR 0002 leaves open how a skill that needs a CLI is distributed. `harness` ships two CLI commands.

## Implementation Plan

### Todo

- [ ] Copy `<source-skill>` into `skills/harness/`, without virtual environments and caches

`npx skills add . --list` shows `harness`, and `git status --porcelain -uall skills/harness` lists no `.venv` and no cache file.

- [ ] Replace personal paths and layout-dependent paths with placeholders or CLI commands

`rg -n '/home/|/Users/' skills/harness` and `rg -n 'scripts/verify_agents\.py' skills/harness/references` return nothing.

- [ ] Translate the French text of the command wrappers, the Python docstrings, comments and messages into English

A read of `skills/harness/commands/` and `skills/harness/scripts/` finds English only. The French field labels that a reference quotes as data stay.

- [ ] Make each mention of an unpublished skill optional or remove it

A read of the `rg -n 'devticket|pkm|opencode' skills/harness` matches finds no required step that depends on an unpublished skill.

- [ ] Announce the skill in `README.md`, `site/index.html` and `harness/organization.md`

`rg -n 'No skill is published|none yet' README.md site harness` returns nothing.

- [ ] Commit with a message that names the skill and not its origin

A read of `git log -1` and of `git diff HEAD~1` finds no origin location.

### Files

- `skills/harness/`
- `README.md`
- `site/index.html`
- `harness/organization.md`

### Test Plan

- Test category: packaging checks — no test file
  - Scenario: the CLI discovers `harness`, and the skill follows `harness/skillsh-pack.md`
  - Environment: working tree
  - Runner: `npx skills add . --list`
- Test category: CLI smoke check — no test file
  - Scenario: the migrated package verifies the `AGENTS.md` of this repository
  - Environment: isolated `uv` environment built from `skills/harness`
  - Runner: `uv run --project skills/harness harness-verify-agents . --quiet`
- Behavior deliberately not tested: the content of the `/harness.*` commands, which the migration does not change

## Implementation note

- Packaging rules: `harness/skillsh-pack.md`.
- CLI distribution stays as the skill ships it (`pyproject.toml`, `INSTALL.md`). The open question belongs to ADR 0002.

## Research

- Research report: `backlog/research/task-2-migrate-the-harness-skill-into-skills-harness.md`
- Key findings: none yet

## Further consideration

- Decide in an ADR how a skill with a CLI is distributed.
- Add tests for the two CLI scripts.
