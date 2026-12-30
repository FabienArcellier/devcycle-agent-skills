---
task_id: task-4
task_title: Remove the obsolete harness commands
date: 2026-12-30
status: validated
---

# Research Report: Remove the obsolete harness commands

## Context

The harness skill still ships five commands that are no longer maintained:
`/harness.interview`, `/harness.add.glossary`,
`/harness.designer.ticket-step-guideline`, `/harness.audit.compress` and
`/harness.import`. This research maps every file and line that must change or
disappear so the removal leaves no dangling reference, no dead CLI entry point
and no failing test or check.

---

## Impact Map

### Code Zones

- `skills/harness/SKILL.md(3:9)` — frontmatter description lists the five commands and the glossary / ticket step guideline topics
- `skills/harness/SKILL.md(55:66)` — structure tree shows `glossary.md` and `ticket-step-guideline.md`
- `skills/harness/SKILL.md(72:83)` — command table rows for the five removed commands
- `skills/harness/SKILL.md(85:90)` — WHEN rules pointing to `harness.interview`, `harness.add.glossary`, `harness.designer.ticket-step-guideline`
- `skills/harness/SKILL.md(96:101)` — References list entry for `ticket-step-guideline.template.md`
- `skills/harness/INSTALL.md(5:7)` — CLI helpers intro mentions the `harness_library` import helper
- `skills/harness/INSTALL.md(29:31)` — documented `harness-import` executable
- `skills/harness/pyproject.toml(11:17)` — `[project.scripts]` table holds the `harness-import` entry
- `skills/harness/references/harness.init.md(128:128)` — link to the deleted `harness.interview.md` reference
- `skills/harness/commands/harness.interview.md(1:6)` — wrapper to delete
- `skills/harness/commands/harness.add.glossary.md(1:10)` — wrapper to delete
- `skills/harness/commands/harness.designer.ticket-step-guideline.md(1:10)` — wrapper to delete
- `skills/harness/commands/harness.audit.compress.md(1:7)` — wrapper to delete
- `skills/harness/commands/harness.import.md(1:10)` — wrapper to delete
- `skills/harness/references/harness.interview.md(1:133)` — reference to delete
- `skills/harness/references/harness.add.glossary.md(1:285)` — reference to delete
- `skills/harness/references/harness.designer.ticket-step-guideline.md(1:213)` — reference to delete
- `skills/harness/references/harness.audit.compress.md(1:137)` — reference to delete
- `skills/harness/references/harness.import.md(1:64)` — reference to delete
- `skills/harness/references/ticket-step-guideline.template.md(1:173)` — template used only by the designer command, to delete
- `skills/harness/scripts/harness_import.py(1:177)` — import script used only by `harness-import`, to delete
- `tests/harness/test_harness_import.py(1:132)` — tests of the deleted `harness-import` executable, to delete
- `skills/harness/uv.lock(1:40)` — no entry-point data; stays unchanged when `pyproject.toml` drops a script

### Harness Rules

- `AGENTS.md(5:15)` — generated sommaire; no command name appears there and it regenerates from `harness/*.md` frontmatters
- `harness/skillsh-pack.md(10:16)` — packaging rules for `skills/`, including `description` of at most 1024 characters
- `harness/technology.md(11:16)` — agent commands, including the two test runners
- `harness/tests-guideline.md(20:25)` — pytest conventions for tests
- `harness/skill-instructions.md(10:14)` — EARS sentence rules for instructions kept in `skills/`
- `harness/guidelines.md(8:12)` — English-only files and commit messages

---

## Codebase Analysis

### Dominant Architectural Patterns

- **Skill folder**: each skill is a Markdown `SKILL.md` plus `commands/` wrappers, `references/` instructions and an optional Python package with CLI scripts (`skills/harness/`).
- **Wrapper → reference pair**: each `commands/harness.<name>.md` is a thin 6-10 line file that names the command and delegates to `references/harness.<name>.md`.
- **Installed CLI tested in subprocess**: `tests/harness/test_*.py` run the installed `harness-*` console scripts from the uv environment against `tmp_path` fixtures.
- **Check tests**: `tests/checks/` holds repository invariant tests that read files only, never import the application.
- **Lockstep deletion**: nothing in the repository indexes commands dynamically; every consumer is listed explicitly in `SKILL.md`, `INSTALL.md`, `pyproject.toml`, `harness.init.md` or the matching wrapper/reference pair.

### Naming Conventions and Code Style

- File naming: wrappers `skills/harness/commands/harness.<name>.md`; references `skills/harness/references/harness.<name>.md`; scripts `snake_case.py`; tests `test_<action>_should_<expected_result>.py` or `test_<module>.py` in `tests/harness/`.
- Function naming: `snake_case`; pytest functions `test_<action>_should_<expected>`.
- Class naming: not used in the touched files.
- Import organization: standard library → third-party → local, blank-line separated.
- Frontmatter: `SKILL.md` carries `name` and folded `description`; `references/` files carry no frontmatter; harness docs under `harness/` carry `title` and one-line `description`.
- Prose in skills follows EARS (`WHILE`, `WHEN`, `the agent SHALL`).

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| Console script entry point | `skills/harness/pyproject.toml(13:13)` | setuptools/hatch `[project.scripts]` | Removing `harness-import` drops the command after reinstall |
| Wrapper install directory | `~/.config/opencode/commands/` (outside repo) | file copy | Old wrappers remain until user removes and reinstalls |
| `harness-import` invocation | `skills/harness/references/harness.import.md(27:27)` | shell command | Deleted with the reference |
| Skills CLI metadata check | `tests/checks/test_skill_metadata_should_follow_the_agent_skills_specification.py(51:72)` | pytest check | Validates edited description length ≤ 1024 |
| Skill CLI tests | `tests/harness/` | pytest subprocess | Installed package editable via root `pyproject.toml` `[tool.uv.sources]` |
| `harness/` sommaire | `AGENTS.md(5:15)` | generated | Unaffected; no `harness/*.md` file changes |

### Anti-patterns and Known Pitfalls

- **Partial removal**: deleting a wrapper without its reference (or the reverse) leaves dangling links in `SKILL.md` and `harness.init.md`; the task's final grep must return nothing.
- **Stale installed package**: `tests/harness` invokes installed executables, so `harness-import` can still resolve from the env if the package is not reinstalled; the repo-side check is the grep, not a missing-binary test.
- **Leftover doc concepts**: `SKILL.md` mentions `glossary` and `ticket step guideline` in the description and structure tree, even beyond the command rows; the plan removes them there too.
- **Editing generated sommaire by hand**: `AGENTS.md` is auto-generated from `harness/*.md`; do not edit it for this task.

---

## Constraints Analysis

### Technical Constraints

- Python `>=3.10`, scripts tested through the editable `harness` package in `.venv`.
- `SKILL.md` description must stay within 1024 characters (`[adr-0002-02]`, enforced by a check test). Current description is about 360 characters; removing the five commands shortens it further.
- `skills/harness/uv.lock` holds no entry-point names; it stays valid without `uv lock`, or may be refreshed.
- Repository runs on branch `main`, ahead of `origin/main` (not pushed).

### Business Constraints

- All files and commit messages in English.
- `skills/` files must stay textual and under 2 MB.
- Existing `harness/glossary.md` / `harness/ticket-step-guideline.md` files in downstream projects stay valid; only creation commands disappear.

### Organizational Constraints

- `/pkm.harness.export` (pkm skill, outside this repo) produces files for `/harness.import`; losing it is an accepted risk listed in the task.
- `/devticket.steps` (outside this repo) may read `ticket-step-guideline.md`; accepted risk listed in the task.
- Commit policy: research report gets its own commit through `/git.commit.auto`; task file flag change goes with it.

---

## Testing Conventions

Discovered from: `AGENTS.md(5:15)`, `harness/tests-guideline.md`, `harness/technology.md(11:16)`, `harness/organization.md(15:15)`, `tests/checks/README.md`, root `pyproject.toml(20:21)`, `tests/checks/test_skill_metadata_should_follow_the_agent_skills_specification.py`, `tests/harness/test_targets.py` and `tests/harness/test_harness_import.py`.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| check test (short name "check") | `tests/checks/` | `uv run pytest tests/checks` | `harness/tests-guideline.md(8:12)`, `tests/checks/README.md` |
| skill CLI test | `tests/harness/` | `uv run pytest tests/harness` | `harness/technology.md(15:15)`, `harness/organization.md(15:15)` |
| full suite | `tests/` | `uv run pytest` | `harness/technology.md(13:13)`, `pyproject.toml(20:21)` |

- **Category names**: "check tests" (a check test) and "skill CLI tests"; these are the only two categories the project declares. No unit, integration or acceptance category exists.
- **Naming / AAA / docstring**: pytest functions, not classes, in Arrange / Act / Assert order, `test_<action>_should_<expected_result>`, each with a `Rule:` docstring. Check tests: one module per rule named `test_<property>_should_<expectation>.py`, module docstring states rule, rationale and alternative with good and bad examples, exceptions listed in a module constant.
- **Fixture & fake policy**: `tmp_path` for throwaway files; skill CLI tests run the installed `harness-*` executable in a `subprocess.run` and assert on return code, stdout and stderr; check tests read files from the repository resolved from the test file path, skip `.venv`, `node_modules`, caches and generated files.
- **Anti-mock rule observed**: no mock library is used anywhere in `tests/`; tests exercise real CLI binaries and real temporary files. The project does not state a written anti-mock sentence; behavior follows the real-executable/real-file pattern of `tests/harness/`.
- **Fallback notes**: `tests/harness/` has no README; its declared purpose comes from `harness/organization.md` and `harness/technology.md`. No Open Question is raised because both sources name the category explicitly.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| A. Delete the five commands, their references, the template, the script, the test and the entry point | No dead files, shorter skill metadata, no extra dependencies; matches the task's stated goal | Downstream export/importer pair breaks (accepted risk) | High | Y |
| B. Keep deprecation stubs for the five commands | Avoids breaking installed wrappers immediately | Keeps context cost and maintenance; contradicts task goal | Low | N |
| C. Delete only the command wrappers, keep references and script | Smaller diff | Leaves dangling docs and unused executable; grep bound fails | Low | N |

---

## Open Questions

1. **Question**: The task note says `skills/harness/SKILL.md` had uncommitted changes when the task was created and to keep them. The working tree is clean at HEAD `409c4e3`, and the last `SKILL.md` change is committed in `0c047a5`.
   - **Impact**: No action needed unless the user expected uncommitted content to exist somewhere else.
   - **Suggested Answer**: Proceed; nothing uncommitted remains to preserve, and the deletion edits will be made on top of the committed file.

---

## Preliminary Recommendation

Delete the five commands and everything exclusively used by them, then verify with the task's grep and both test runners.

**Recommended Option**: Option A.

**Justification**:
- All five names appear only in their own wrapper/reference pairs, `SKILL.md`, `INSTALL.md`, `pyproject.toml`, `harness.init.md`, the template, the script and its test; no dynamic index needs updating.
- `tests/checks` guards the `SKILL.md` description bound; `tests/harness` covers the five remaining executables.
- The final grep from the task (`harness\.(interview|add\.glossary|designer|audit\.compress|import)|harness[-_]import|harness_library|ticket-step-guideline`) is a complete, checkable bound once `SKILL.md` and `INSTALL.md` are edited.

**Next Steps**:
1. Delete the five wrappers, five references, the template, `harness_import.py` and `test_harness_import.py`.
2. Remove `harness-import` from `skills/harness/pyproject.toml`.
3. Edit `SKILL.md` (description, tree, command table, WHEN rules, References), `harness.init.md` sentence and `INSTALL.md` intro and executable bullet.
4. Run the task's grep (must be empty), `uv sync` then `uv run pytest tests/checks` and `uv run pytest tests/harness`, and `uv run pytest` for the full suite.

---

## Research Notes

- Baseline before edits: `uv run pytest -q` reports 64 passed.
- `skills/harness/commands/harness.add.glossary.md`, `harness.designer.ticket-step-guideline.md` and `harness.import.md` are 10 lines each; `harness.audit.compress.md` is 7 lines; `harness.interview.md` is 6 lines.
- `references/ticket-step-guideline.template.md` is linked only from `SKILL.md(100:100)` and `references/harness.designer.ticket-step-guideline.md(42:42,124:124)`.
- `harness_import.py` imports only stdlib and `click`; `pyproject.toml` keeps `click` because `scripts/verify_agents.py(24:24)` imports it.
- `skills/harness/references/harness.init.md(128:128)` must keep the "ask at most 3-5 concise questions" clause without the deleted link.
- `skills/harness/INSTALL.md(43:48)` mentions only the remaining JSON commands; after removing the `harness-import` bullet at lines 29-31 no other edit is required there besides line 6.
- No file under `harness/`, `docs/`, `site/`, `README.md`, `scripts/` or `.github/` references the five commands.

---

*Last updated: 2026-12-30*
*Status: validated*
