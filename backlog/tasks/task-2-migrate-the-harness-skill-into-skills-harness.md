---
id: task-2
depends: []
flags:
  researched: true
  planned: true
  implemented: true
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
- The source mentions skills that this repository does not publish (`devticket`, `devtask`, `pkm`, `opencode`).
- One command wrapper names an agent that only exists in its author's configuration.

## Implementation Plan

### Todo

- [x] Copy `<source-skill>` into `skills/harness/`, without virtual environments, caches and `install_on_project.sh`

`npx skills add . --list` shows `harness`. `find skills/harness -name '.venv' -o -name '*cache*' -o -name '*.pyc' -o -name install_on_project.sh -o -type l` returns nothing. If the user has not given `<source-skill>`, ask for it before this step.

- [x] Replace personal paths and layout-dependent paths with `/path/to/...` placeholders or the `harness-verify-agents` and `harness-import` commands

`rg -n --hidden '/home/|/Users/' skills/harness` and `rg -n '(verify_agents|harness_import)\.py' skills/harness/references` return nothing. Where `harness.retro.md` gives a fallback for a missing CLI, it points to `INSTALL.md`. A read of the "Skills" bullet in `harness.retro.md` step 2 finds no source repository layout.

- [x] Translate the French text of the command wrappers, `scripts/harness_import.py` and the Gemini example of `INSTALL.md` into English

`rg -n '[àâçéèêëîïôùûœÀÉÈÊ]|du skill|Erreur|Avertissement' skills/harness` returns only the `Périmètre` / `Preuve` line of `harness.designer.ticket-step-guideline.md`. A read of `scripts/harness_import.py` finds English only and no logic change. The description of `harness.interview.md` matches the purpose that `SKILL.md` gives for `/harness.interview`.

- [x] Remove `agent: small-model` from `skills/harness/commands/harness.interview.md`

`rg -n '^agent:' skills/harness/commands` returns nothing.

- [x] Make each mention of an unpublished skill optional or remove it

Review every match of `rg -ni 'devticket|devtask|pkm|opencode' skills/harness`. Done when each match falls in one of these cases:

  - an example marked "if installed", such as `/devticket.steps` for "the command that splits a ticket into steps";
  - `opencode` as a supported agent (`INSTALL.md` tables) or as one transcript source of `/harness.retro`, whose fallback is the current conversation and the git history;
  - illustrative data in the example of `harness.add.glossary.md`.

No link targets a file of an unpublished skill. `INSTALL.md` no longer cites the `opencode` skill. The "Opencode skills" heading becomes "Skills" in `agents.template.md`, `harness.init.md` and `SKILL.md`.

- [x] Announce the skill in `README.md`, `site/index.html` and `harness/organization.md`

`rg -n 'No skill is published|none yet' README.md site harness` returns nothing. `README.md` and `site/index.html` name `harness` and hold the same install command. `README.md` links to `skills/harness/INSTALL.md` for the CLI.

- [x] Run every Test Plan entry

Each runner gives the result its scenario states, and `git status --porcelain --ignored skills/harness` lists no `!!` entry.

- [x] Commit with a message that names the skill and not its origin

A read of `git log -1` and of `git diff HEAD~1` finds no origin location.

### Files

- `skills/harness/`
- `README.md`
- `site/index.html`
- `harness/organization.md`

### Test Plan

The CLI runners use `export UV_PROJECT_ENVIRONMENT=$(mktemp -d)/venv PYTHONDONTWRITEBYTECODE=1` to keep the working tree clean.

- Test category: packaging checks — no test file
  - Scenario: the CLI discovers `harness` and only it, and the skill follows `harness/skillsh-pack.md`
  - Environment: working tree
  - Runner: `npx skills add . --list`
- Test category: CLI smoke check — no test file
  - Scenario: the migrated package verifies the `AGENTS.md` of this repository and exits 0
  - Environment: isolated `uv` environment built from `skills/harness`
  - Runner: `uv run --locked --project skills/harness harness-verify-agents . --quiet`
- Test category: CLI smoke check — no test file
  - Scenario: the translated `harness-import` writes `testing.md` with `title`, `description` and `order`, and exits 0
  - Environment: same `uv` environment; `$T` is a temporary directory with an empty `out/` and a `testing.md` that holds `harness_library: x`, a `# Testing` heading and one paragraph
  - Runner: `uv run --locked --project skills/harness harness-import --source $T/testing.md --target-dir $T/out`
- Test category: CLI smoke check — no test file
  - Scenario: a missing target directory gives an English error on stderr and exit code 1
  - Environment: same as above
  - Runner: `uv run --locked --project skills/harness harness-import --source $T/testing.md --target-dir $T/missing`
- Behavior deliberately not tested: the content of the `/harness.*` commands. The edits touch paths, language and optional mentions, not the procedures.
- Behavior deliberately not tested: automated tests of the two CLI scripts. Out of scope, the repository has no test runner.

## Implementation note

- Packaging rules: `harness/skillsh-pack.md`.
- CLI distribution stays as the skill ships it (`pyproject.toml`, `uv.lock`, `.python-version`, `INSTALL.md`). How a skill with a CLI is distributed needs its own ADR, outside this task. ADR 0002 does not change.
- `install_on_project.sh` is dropped: `npx skills add` replaces it, and `INSTALL.md` states that there is no installer script.
- The skill's own `.gitignore` hides `.venv` and caches from `git status`. Use `find` or `--ignored` to detect them.
- ADR 0002 cites the `Install` heading of `README.md` and the layout table of `harness/organization.md`: keep both.
- `npx skills add . --list` lists only `harness`.
- CLI smoke checks passed with `UV_PROJECT_ENVIRONMENT` in a temporary directory and `PYTHONDONTWRITEBYTECODE=1`: verify exited 0; import wrote `title`, `description` and `order`; a missing target printed `Error: target directory not found` on stderr and exited 1.
- `git status --porcelain --ignored skills/harness` lists no ignored entry; the skill's `.gitignore` still covers `.venv`, caches and bytecode.
- No file records the source location or its surrounding layout.

## Research

- Research report: `backlog/research/task-2-migrate-the-harness-skill-into-skills-harness.md`
- Key findings: the "Anti-patterns and Known Pitfalls" section lists the lines to edit. It misses the `agent: small-model` line, the capitalized "Opencode skills" headings and the `devtask` mentions. The root of this repository has no `.gitignore`.

## Further consideration
