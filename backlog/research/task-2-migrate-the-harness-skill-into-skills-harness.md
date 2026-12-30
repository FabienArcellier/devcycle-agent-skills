---
task_id: task-2
task_title: "Migrate the harness skill into skills/harness"
date: 2026-12-30
status: validated
---

# Research Report: Migrate the harness skill into skills/harness

## Context

The repository publishes no skill yet. This task migrates the existing
`harness` skill into the flat `skills/harness/` layout required by ADR 0002 and
announces it. The source directory is named `<source-skill>` in the task and
given by the user at run time. This report deliberately records neither its
location nor the layout around it. All paths below are either repository paths
or target paths under `skills/harness/`.

---

## Impact Map

### Code Zones

- `backlog/tasks/task-2-migrate-the-harness-skill-into-skills-harness.md(12:89)` — migration goal, todos, test plan and constraints
- `README.md(9:19)` — published-skill status line and install command
- `site/index.html(16:20)` — published-skill status and install command
- `harness/organization.md(9:16)` — repository layout table with the `skills/` row marked "none yet"
- `docs/adr/0002-skill-packaging.md(11:15)` — scope: CLI distribution is explicitly out of scope
- `docs/adr/0002-skill-packaging.md(57:90)` — packaging decisions the migrated skill must satisfy

### Harness Rules

- `AGENTS.md(5:13)` — harness index linking the rules below
- `harness/guidelines.md(7:12)` — English-only files and commits, public-repository rule, identical install command, relative site assets
- `harness/skillsh-pack.md(11:21)` — packaging checklist derived from ADR 0002
- `harness/technology.md(9:14)` — repository has no package manager, test runner or CI check; CLI commands
- `harness/harness-docs-adr.md(11:17)` — ADR rules: decisions, tests, linters and guidelines change in the same pull request
- `harness/harness-docs-adr.md(19:24)` — find ADRs that cite changed files during research

---

## Codebase Analysis

### Dominant Architectural Patterns

- **Flat skill layout**: no `skills/` directory exists yet. ADR 0002 requires one folder per skill at `skills/<name>/SKILL.md`, discovered by the `skills` CLI without `skills.sh.json`.
- **Harness documents**: `harness/*.md` carry `title`, `description` and `order` frontmatter; `AGENTS.md` is their generated sommaire, verified by `harness-verify-agents`.
- **Static site**: `site/index.html` has no build step and must keep its install command identical to `README.md`.
- **Maintenance commands**: `scripts/adr_summary.py` and `scripts/adr_check_links.py` use Python standard library only.

### Naming Conventions and Code Style

- Skill folder and frontmatter `name`: `harness` (lowercase, matches folder, 7 chars).
- Skill description: 436 characters when joined, under the 1024 limit.
- Command wrappers: `commands/harness.<command>.md`; keep these file names because they define the `/harness.*` command names.
- Python scripts: `scripts/verify_agents.py` (already English) and `scripts/harness_import.py` (French docstrings, comments, messages and CLI help).
- Package metadata: `pyproject.toml` exposes `harness-verify-agents` and `harness-import`; Python >= 3.10; dependency `click>=8.4.1`; Hatchling build; `uv.lock` and `.python-version` (3.13) pin the CLI environment.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| Skills discovery | `skills/harness/SKILL.md` | `skills` CLI | `npx skills add . --list` currently reports no valid skills; after migration it must list `harness` |
| AGENTS.md verifier | `harness-verify-agents` (from `skills/harness/scripts/verify_agents.py`) | CLI | Used by the task's CLI smoke check; target project root is `.` |
| Harness import | `harness-import` (from `skills/harness/scripts/harness_import.py`) | CLI | Reads an exported file and writes a harness document |
| Site / README | `README.md`, `site/index.html` | static docs | Must announce `harness` and remove "No skill is published yet" |
| Repository layout docs | `harness/organization.md` | Markdown | `skills/<name>/` row currently says "none yet" |

### Anti-patterns and Known Pitfalls

- **Source layout leaked by path examples**: `skills/harness/references/agent-writing.md` and `skills/harness/references/harness.retro.md` contain a layout-dependent `python .../verify_agents.py` invocation, and `harness.retro.md` also names the source skill layout in prose. Replace them with CLI commands (`harness-verify-agents . --fix` / `--quiet`) or generic wording; never copy the source path or its layout into the repository.
- **Personal absolute paths**: `skills/harness/references/harness.import.md` has an example with a personal home path; replace it with generic `/path/to/...` placeholders.
- **Layout-dependent script path**: `skills/harness/references/harness.import.md` suggests `python scripts/harness_import.py`; prefer the `harness-import` CLI or a placeholder relative to the installed skill.
- **Virtual environments and caches**: the source contains `.venv/`, `.ruff_cache/` and `scripts/__pycache__/`; copying them would violate the packaging and test-plan bounds. `.gitignore` already lists `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `*.pyc`.
- **French command wrappers**: every wrapper in `commands/` contains the French sentence "exécuter la commande ... du skill harness"; `commands/harness.interview.md` also has a French frontmatter `description`. `skills/harness/scripts/harness_import.py` is French in docstrings, comments, CLI help and error messages. `skills/harness/INSTALL.md` has a French prompt inside the Gemini TOML example.
- **French data to keep**: `skills/harness/references/harness.designer.ticket-step-guideline.md` quotes the French field labels `Périmètre` / `Preuve` as data; keep them.
- **Unpublished skill mentions**:
  - `skills/harness/SKILL.md` makes `/devticket.steps` part of the `designer.ticket-step-guideline` description; make it optional or generic.
  - `skills/harness/references/harness.designer.ticket-step-guideline.md` and `skills/harness/references/ticket-step-guideline.template.md` depend on `/devticket.steps` and the `devticket` skill; make those references optional or remove required links.
  - `skills/harness/references/harness.import.md` cites `/pkm.harness.export` as producer; mark it as an optional example.
  - `skills/harness/references/harness.retro.md` reads transcripts through `opencode` CLI and opencode storage paths; keep it optional with a fallback to the current conversation and git history.
  - `skills/harness/references/harness.init.md` and `skills/harness/references/agents.template.md` mention opencode skills/configuration in templates; make them generic or optional.
  - `skills/harness/INSTALL.md` mentions the global `opencode` skill; mark optional or remove that note.
  - `skills/harness/install_on_project.sh` hardcodes the opencode project layout; see Open Questions.
  - `skills/harness/references/harness.add.glossary.md` quotes `devticket`/`linear` source paths inside an example glossary; these are illustrative data, not required steps.

---

## Constraints Analysis

### Technical Constraints

- ADR 0002: one `skills/<name>/SKILL.md`; name matches folder; description <= 1024 chars; no binary file; no file over 2 MB; no secret; no skill in `.claude/skills/` or `.agents/skills/`; no root `SKILL.md`.
- Source package files are all textual; the largest is `scripts/verify_agents.py` at 15,912 bytes, far below 2 MB.
- `uv run --project skills/harness harness-verify-agents . --quiet` builds an isolated environment from `skills/harness`; by default uv may create `skills/harness/.venv`, which `.gitignore` ignores. Use an external environment or clean it after verification to keep the working tree tidy.
- The `skills` CLI drops `.venv/`, `venv/`, caches and binary files when packing; still omit them from the copied tree.
- CLI distribution stays as the skill ships it (`pyproject.toml`, `INSTALL.md`); ADR 0002 leaves that question open, so no ADR decision changes in this task.
- Repository has `python3 scripts/adr_summary.py --check` and `python3 scripts/adr_check_links.py`; keep ADR links valid if any are touched.

### Business Constraints

- The repository is public: no personal path, no source location and no source layout in any file or commit message.
- The skill is published through the `skills` CLI, so `SKILL.md` must be complete and self-contained after `npx skills add`.
- The install command must stay identical in `README.md` and `site/index.html`.

### Organizational Constraints

- Keep `/harness.*` command names and content behavior unchanged; the test plan explicitly does not test their content.
- Commit message names the skill and never its origin.
- Use English in every migrated file and commit message.

---

## Testing Conventions

Discovered from: `AGENTS.md`, `harness/*.md` (notably `harness/technology.md` and `harness/skillsh-pack.md`), repository tree, `backlog/tasks/task-2-migrate-the-harness-skill-into-skills-harness.md` Test Plan, `docs/adr/0001-record-architecture-decisions.md` Enforcement. No test folder, test README, test config, runner script or existing test exists.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| packaging checks (no test file) | none | `npx skills add . --list` | task Test Plan; `harness/skillsh-pack.md` |
| CLI smoke check (no test file) | none | `uv run --project skills/harness harness-verify-agents . --quiet` | task Test Plan |

- **Category names**: names come from the task Test Plan; the project defines no test categories.
- **Naming / AAA / docstring**: no existing tests.
- **Fixture & fake policy**: none.
- **Anti-mock rule observed**: none; no mocking framework is present.
- **Fallback notes**: no harness testing guideline, no `tests/**/README*`, no `pyproject.toml`/`pytest.ini`/`tox.ini`/`molecule.yml` at repository root, no `bin/test` or `Makefile`; `harness/technology.md` states the repository has no package manager, test runner or CI check. This is a fallback inferred from the task Test Plan, not a generic test model. The ADR maintenance commands (`python3 scripts/adr_summary.py --check`, `python3 scripts/adr_check_links.py`) exist but are documentation checks, not test categories.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| Copy the whole skill file set without `.venv`, caches and `__pycache__`, then apply targeted path, language and optional-skill edits | Complete CLI and references; keeps `pyproject.toml`, `INSTALL.md`, lock files; satisfies packaging rules | Requires careful audit of every path and skill mention | High | Y |
| Copy only `SKILL.md`, `commands/` and `references/`, omit `scripts/` and package files | Smaller tree | Breaks the CLI smoke check and contradicts `INSTALL.md` | Low | N |
| Rewrite the skill content from scratch | Clean origin | Loses behavior and violates "content of `/harness.*` commands unchanged" | Low | N |
| Keep symlinks or references to the source directory | No copy effort | Leaks source layout in a public repository; pack builder drops symlinks | None | N |
| Replace layout-dependent paths with CLI commands (`harness-verify-agents`, `harness-import`) and personal paths with `/path/to/...` placeholders | Portable after `npx skills add`; satisfies both `rg` bounds | None significant | High | Y |

---

## Open Questions

1. **Question**: What should happen to `install_on_project.sh`?
   - **Impact**: It hardcodes an opencode project directory and is not referenced by `INSTALL.md`; it may count as an unpublished-skill/layout remnant.
   - **Suggested Answer**: Either remove it from the published skill or generalize it to accept a target directory without naming an unpublished agent layout. This does not block the plan.

2. **Question**: Should tool names such as `devtask` and `Jira` in handoff templates also be generalized?
   - **Impact**: The task's grep bound covers `devticket`, `pkm` and `opencode`; other names may still read as required integrations.
   - **Suggested Answer**: Keep them as optional examples and ensure no required step depends on them. This does not block the plan.

3. **Question**: Should the French prompt in `INSTALL.md`'s Gemini TOML example be translated too?
   - **Impact**: The task's translation todo names command wrappers and Python files; `harness/guidelines.md` requires English for every file.
   - **Suggested Answer**: Yes, translate it to English while preserving the example's purpose. This does not block the plan.

4. **Question**: Should `.python-version` and `uv.lock` be kept in `skills/harness/`?
   - **Impact**: They pin the CLI build environment; they are textual and small.
   - **Suggested Answer**: Keep them; the CLI distribution stays as the skill ships it. This does not block the plan.

---

## Preliminary Recommendation

Keep the migration faithful and surgical: copy the complete skill file set (excluding virtual environments, caches and `__pycache__`), fix only the portable-path, English, optional-skill and announcement points, then verify packaging and the CLI smoke check.

**Recommended Option**: full-file copy with targeted edits.

**Justification**:
- The skill's references and CLI scripts are already usable; only a small set of paths, French passages and unpublished-skill mentions need changes.
- ADR 0002's packaging rules are satisfied by the flat `skills/harness/SKILL.md` layout, and the existing `pyproject.toml`/`INSTALL.md` stay intact.
- Keeping command content unchanged limits risk and matches the task's explicit non-goal.

**Next Steps**:
1. Create `skills/harness/` and copy the skill files, omitting `.venv`, `.ruff_cache`, `__pycache__`, `.pytest_cache`, `.mypy_cache` and `*.pyc`.
2. Replace personal and layout-dependent paths with `/path/to/...` placeholders or the `harness-verify-agents` / `harness-import` CLI commands.
3. Translate the command wrappers, `scripts/harness_import.py`, the `INSTALL.md` example prompt; keep the quoted French field labels in `references/harness.designer.ticket-step-guideline.md`.
4. Make every `devticket`, `pkm` and `opencode` mention optional or generic; remove the source layout wording.
5. Announce `harness` in `README.md`, `site/index.html` and `harness/organization.md`.
6. Run `npx skills add . --list` and `uv run --project skills/harness harness-verify-agents . --quiet`, then commit with a message naming the skill and not its origin.

---

## Research Notes

- Current repository checks: `npx skills add . --list` reports no valid skills before migration; `skills/` does not exist; `git status` is clean on `main`.
- No secret was found during inspection; the source has no file over 2 MB and no binary file.
- `skills/harness/SKILL.md` frontmatter already has `name: harness` and a 436-character description; no `metadata.internal` flag is needed because the skill is published by this task.
- The source `.gitignore` already protects against committing `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/` and `*.pyc`.
- The `skills` CLI installer skips `.git`, `__pycache__`, `__pypackages__` and `metadata.json`; the skills.sh pack builder additionally drops binary files, `dist`, `build`, `node_modules`, `.venv`, `venv`, `.next` and symlinks.
- Do not create `skills.sh.json`; ADR 0002 makes it optional and the flat layout is discovered without it.
- Do not add `SKILL.md` at repository root; ADR 0002 forbids it.
- The migration must not modify ADR 0002's decision or create a new ADR; CLI distribution remains an open ADR question noted in the task.
- Keep `harness/organization.md`'s table row accurate: `skills/<name>/` is published through the `skills` CLI; remove the "none yet" marker and name `harness`.

---

*Last updated: 2026-12-30*  
*Status: validated*
