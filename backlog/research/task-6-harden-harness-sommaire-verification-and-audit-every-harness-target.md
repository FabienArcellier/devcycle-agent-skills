---
task_id: task-6
task_title: Harden harness sommaire verification and audit every harness target
date: 2026-12-30
status: validated
---

# Research Report: Harden harness sommaire verification and audit every harness target

## Context

The `harness` skill has three defects found during a `/harness.audit` session on
another repository:

1. `harness-verify-agents` accepts invalid YAML frontmatter because
   `parse_frontmatter` uses a regex instead of a YAML parser.
2. `harness-verify-agents --fix` drops the sommaire entry of a document whose
   frontmatter has an error, because `fix_sommaire` rebuilds the sommaire from
   valid documents only.
3. `/harness.audit` with the `repo` or `all` scope does not enumerate nested
   `AGENTS.md` targets and does not state which targets it covered.

This research maps the code, references, dependency locks and tests that the
fix touches, and records the project's test conventions. The `order`
frontmatter field is abandoned: `harness` gives it no support and the sommaire
stays sorted by filename.

---

## Impact Map

### Code Zones

- `skills/harness/scripts/verify_agents.py(30:67)` — regex frontmatter parser and its docstring claiming PyYAML is avoided
- `skills/harness/scripts/verify_agents.py(123:163)` — harness document discovery and required-field validation assuming string values
- `skills/harness/scripts/verify_agents.py(248:251)` — frontmatter errors reported by `verify`
- `skills/harness/scripts/verify_agents.py(303:314)` — sorting check compares entries against valid documents only
- `skills/harness/scripts/verify_agents.py(337:350)` — `fix_sommaire` filters out errored documents before rebuilding entries
- `skills/harness/scripts/verify_agents.py(381:403)` — replacement of the sommaire entry block in `AGENTS.md`
- `skills/harness/scripts/verify_agents.py(435:447)` — `--fix` CLI path prints messages, re-runs `verify`, exits 1 on remaining errors
- `skills/harness/scripts/targets.py(36:55)` — `discover_targets` finds every `AGENTS.md` with its `harness/` directory
- `skills/harness/scripts/targets.py(58:71)` — `harness-targets` CLI output payload
- `skills/harness/references/harness.audit.md(7:15)` — scope definitions for `repo` and `all`
- `skills/harness/references/harness.audit.md(42:74)` — audit workflow: no target enumeration step
- `skills/harness/references/harness.audit.md(132:164)` — report template has no line listing audited targets
- `skills/harness/references/harness.audit.md(185:198)` — worked example
- `skills/harness/pyproject.toml(6:9)` — runtime dependency list
- `skills/harness/uv.lock(27:44)` — harness package dependencies in the skill lock file; no `pyyaml` entry
- `uv.lock(106:121)` — root workspace lock entry for the editable `harness` package
- `tests/acceptances/test_harness_verify_agents.py(7:38)` — helpers writing documents and `AGENTS.md`, and running `harness-verify-agents`
- `tests/acceptances/test_harness_verify_agents.py(41:72)` — existing `--fix` acceptance tests
- `tests/acceptances/test_harness_targets.py(26:55)` — existing discovery coverage of root and nested targets

### Harness Rules

- `AGENTS.md(5:20)` — generated sommaire and capabilities; target of the verifier
- `harness/skill-instructions.md(8:13)` — carry instructions by command/script, otherwise one EARS sentence; governs the audit reference edit
- `harness/tests-guideline.md(8:38)` — check and acceptance test levels, naming, fixtures and runner commands
- `harness/work-review.md(10:28)` — commands to run per changed path and the report requirement
- `harness/technology.md(10:17)` — setup, pytest runners and installed CLI test command
- `harness/organization.md(8:15)` — repository layout: skills, tests, backlog
- `harness/guidelines.md(8:11)` — English-only files and public-repository rule
- `harness/skillsh-pack.md(10:18)` — skill packaging rules checked when files under `skills/` change
- `skills/harness/SKILL.md(32:38)` — frontmatter is the sommaire source of truth; run `--fix` until exit 0
- `skills/harness/references/agents.template.md(7:24)` — YAML frontmatter schema and sommaire entry format
- `skills/harness/references/agent-writing.md(5:9)` — writing rules for harness documents and the sommaire
- `docs/adr/0003-skill-instructions.md(47:79)` — decisions `adr-0003-01` to `adr-0003-05` on skill instructions
- `tests/acceptances/README.md(3:17)` — acceptance test entry point, observable result and anti-mock rules

---

## Codebase Analysis

### Dominant Architectural Patterns

- **Dataclass plus pure functions per CLI module**: `verify_agents.py` holds
  `HarnessDoc` and `SommaireEntry` dataclasses, pure helpers and a Click `main`;
  `targets.py`, `changes.py`, `scan.py` and `sessions.py` use argparse instead.
- **Installed entry points are tested as subprocesses**: acceptance tests call
  `harness-verify-agents` and `harness-targets` through `subprocess.run`, never
  importing `scripts.*`.
- **Skill references carry agent instructions in EARS**: changed instructions
  in `skills/harness/references/*.md` follow `harness/skill-instructions.md`,
  while output templates stay data unless they direct agent behaviour.
- **Dependency locks tracked in two places**: `skills/harness/pyproject.toml`
  with `skills/harness/uv.lock`, and the root `pyproject.toml` editable source
  with root `uv.lock`.

### Naming Conventions and Code Style

- File naming: snake_case Python modules, `test_<feature>.py` for acceptance
  files, `test_<action>_should_<expected>` for test functions.
- Function naming: snake_case; private helpers have no underscore prefix.
- Class naming: PascalCase dataclasses (`HarnessDoc`, `SommaireEntry`).
- Import organization: stdlib, blank line, third-party (`click`, `yaml`), local.
- Ruff: single quotes, line length 120 in the project config (320 lint
  tolerance), target Python 3.10.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| `harness-verify-agents` CLI | `skills/harness/scripts/verify_agents.py` | Console script | Installed in `~/.local/bin` by `uv tool install`; imports `click` |
| `harness-targets` CLI | `skills/harness/scripts/targets.py` | Console script | Emits JSON `{directory, targets[]}` with `agents_md`, `root`, `harness_dir`, `harness_exists` |
| YAML frontmatter | `skills/harness/*.md` frontmatters | PyYAML | Runtime dependency to add to `skills/harness/pyproject.toml` |
| Acceptance tests | `tests/acceptances/test_harness_*.py` | pytest subprocess | Require the re-installed CLI on `PATH` |

### Anti-patterns and Known Pitfalls

- **Regex YAML parsing**: `parse_frontmatter` accepts `description: Sécurité :
  secrets` because it splits only on the first `:`. Reproduced against the
  installed CLI: the command prints `OK` and exits 0.
- **Dropping errored documents in `--fix`**: `fix_sommaire` computes
  `valid_docs = [d for d in docs if not d.errors]` and rebuilds the block from
  those only. Reproduced: a document missing `title` loses its existing
  sommaire line, then `verify` reports both `missing required field` and
  `missing from AGENTS.md sommaire`.
- **Sorting check excludes errored docs**: `verify` builds `expected_order`
  from `valid_docs` while `actual_filenames` keeps every entry whose file
  exists in `docs_by_filename`. Keeping an errored document's entry causes a
  spurious "not in the correct order" error unless the expected order includes
  all discovered documents.
- **Non-string YAML scalars**: `yaml.safe_load` parses an unquoted date such as
  `description: 2026-12-30` into `datetime.date`. Calling `.strip()` or `len()`
  on it raises `AttributeError`; validation must check the value type.
- **Non-mapping YAML roots**: an empty frontmatter or a list/scalar document
  yields `None` or a non-dict from `safe_load`; treat it as a frontmatter error.

---

## Constraints Analysis

### Technical Constraints

- Python >= 3.10; `yaml.safe_load` is the parser to use (no unsafe loader).
- `pyyaml` is already present in the root `uv.lock` at 6.0.5 as a transitive
  dependency of `pre-commit`, but it is absent from `skills/harness/uv.lock`.
- Both lock files must stay in sync: run `uv lock` in `skills/harness` and at
  the repository root after editing `skills/harness/pyproject.toml`.
- The installed CLI lives outside the root `.venv`; `uv tool install --force`
  must reinstall it after the dependency change, otherwise it fails to import
  `yaml` or runs stale code.
- The current `--fix` output prints skipped-document messages and then calls
  `verify`, which must still exit 1 while a frontmatter error remains.

### Business Constraints

- Unknown frontmatter keys such as `order` remain accepted; only YAML syntax
  and the required `title`/`description` fields are validated.
- The sommaire stays sorted by filename; no `order` field support is added.
- Existing repositories whose unquoted descriptions contain `: ` will now
  fail verification, as stated in the task risks.

### Organizational Constraints

- Every file and commit is in English (`harness/guidelines.md`).
- Skill references must be written in EARS per `harness/skill-instructions.md`
  and ADR 0003; report output templates remain unchanged unless they direct
  agent behaviour.
- Work review runs the rows for changed paths: `uv run pytest`,
  `uv run ruff check .`, `uv run ruff format --check .`,
  `npx skills add . --list` and `harness-verify-agents .`.

---

## Testing Conventions

Discovered from: `AGENTS.md`, `harness/tests-guideline.md`,
`tests/acceptances/README.md`, `tests/checks/README.md`,
`tests/fixtures/README.md`, root `pyproject.toml`, `harness/technology.md`,
`harness/work-review.md`, existing tests under `tests/acceptances/`.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| check | `tests/checks/` | `uv run pytest tests/checks` | `harness/tests-guideline.md`, `tests/checks/README.md` |
| acceptance | `tests/acceptances/` | `uv run pytest tests/acceptances` | `harness/tests-guideline.md`, `tests/acceptances/README.md` |
| all tests | `tests/` | `uv run pytest` | `harness/technology.md`, `harness/work-review.md` |

- **Category names**: check, acceptance (as named by the project; no unit
  category exists in this repository).
- **Naming / AAA / docstring**: pytest functions in Arrange / Act / Assert
  order, `test_<action>_should_<expected_result>`, one `Rule:` docstring per
  test checking one rule. Acceptance files are `test_<feature>.py`; check
  modules are `test_<property>_should_<expectation>.py` with a module docstring
  stating rule, rationale and alternative.
- **Fixture & fake policy**: helpers write files into `tmp_path`;
  acceptance tests run the installed CLI via `subprocess.run`; shared fixtures
  live in `tests/fixtures/` and only stand for an architecture-level external
  component.
- **Anti-mock rule observed**: "`unittest.mock` and `monkeypatch` are never
  used in the test itself." (`tests/acceptances/README.md`); "The application
  code runs for real; `requests-mock` or an architecture-level fixture
  simulates an external system, never `unittest.mock` or `monkeypatch`."
  (`harness/tests-guideline.md`).
- **Fallback notes**: no missing category for this task. No unit-test folder
  was found; the task tests belong to the acceptance category.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| A — `yaml.safe_load` parser; `--fix` merges preserved raw entries of errored docs sorted by filename and `verify` expects all documents; audit reference starts from `harness-targets` and report adds a `Targets` line | Real YAML rejection; no lost entry; no spurious sort error; nested targets visible | Adds PyYAML runtime dependency; reinstall needed; existing repos with bare `: ` fail | High — matches task decision, existing dataclass/CLI shape and EARS rules | Y |
| B — Keep regex parser and add ad-hoc checks for `: `; leave `--fix` and audit unchanged | No new dependency or reinstall | Not a real YAML parser, misses other YAML errors; leaves defects 2 and 3 | Low — contradicts task acceptance criteria | N |
| C — `yaml.safe_load`; keep errored entries at their old position without re-sorting; audit mentions nested targets in prose only | Minimal edits | A filename-sorted sommaire can still trigger the sort check when an errored entry shifts; audit requirement not enforced mechanically | Medium | N |

---

## Open Questions

1. **Question**: Should an errored document with no existing sommaire entry remain a `missing from AGENTS.md sommaire` error after `--fix`?
   - **Impact**: Determines whether `--fix` can ever exit 0 while a frontmatter error exists.
   - **Suggested Answer**: Yes. No valid description can be generated for it; keep the error and exit 1.

2. **Question**: When an errored document's existing entry is preserved, should it be placed in filename order among regenerated entries?
   - **Impact**: A merged list sorted by filename keeps the sommaire check green apart from the frontmatter error; keeping it at the old index can still report an order error.
   - **Suggested Answer**: Yes, merge valid generated entries and preserved raw entries in filename order, leaving each preserved line byte-for-byte unchanged.

3. **Question**: How should non-string YAML values for `title` or `description` (for example an unquoted date) be treated?
   - **Impact**: Avoids an `AttributeError` crash in `.strip()`/`len()`.
   - **Suggested Answer**: Report a frontmatter validation error naming the field and file; do not coerce silently.

4. **Question**: For `repo` and `all` scopes, how should a target without a `harness/` directory be reported?
   - **Impact**: `harness-targets` reports `harness_exists: false`; the audit must account for every target.
   - **Suggested Answer**: List it as "not audited" with reason "no harness/ directory".

---

## Preliminary Recommendation

Use option A. Replace the regex parser with `yaml.safe_load` inside
`parse_frontmatter`, validate that the result is a mapping with string
`title`/`description`, and declare `pyyaml` in `skills/harness/pyproject.toml`.
Preserve existing sommaire lines of errored documents during `--fix`, merge
them with regenerated entries in filename order, and make `verify`'s sorting
check compare against every discovered document. In
`skills/harness/references/harness.audit.md`, add a target enumeration step
based on `harness-targets` for `repo` and `all` scopes, requiring each target
to be audited or listed as "not audited" with its reason, and add a targets
line to the report template. Add acceptance tests covering invalid/quoted YAML
and entry preservation, then refresh both lock files, reinstall the CLI and
run the work review commands.

**Recommended Option**: Option A

**Justification**:
- It directly satisfies the three task defects and the accepted decision to
  drop `order`.
- It keeps the existing CLI shape, messages and dataclasses.
- It follows the repository's EARS rule for the audit reference edit and the
  acceptance-test conventions for the new tests.

**Next Steps**:
1. Add `pyyaml` to `skills/harness/pyproject.toml` and rewrite
   `parse_frontmatter` with `yaml.safe_load` plus mapping and string checks.
2. Update `fix_sommaire` to preserve errored entries sorted by filename and
   update `verify` sorting to include all discovered documents.
3. Add acceptance tests for unquoted/quoted descriptions and `--fix` entry
   preservation.
4. Update `harness.audit.md` with `harness-targets` enumeration and the report
   targets line, following `skill-instructions.md`.
5. Run `uv lock` in `skills/harness` and at the root, reinstall the CLI, and
   run the work review commands.

---

## Research Notes

- The current installed `harness-verify-agents` reproduces defects 1 and 2
  exactly: `description: Sécurité : secrets` prints `OK` with exit 0, and a
  document missing `title` loses its sommaire line after `--fix` while two
  errors remain.
- `parse_frontmatter`'s docstring explicitly says it avoids PyYAML; update it
  to describe the YAML parser and the accepted schema.
- `yaml.safe_load` rejects `description: Sécurité : secrets` with
  `ScannerError: mapping values are not allowed here` and accepts the quoted
  form as `{'description': 'Sécurité : secrets'}`. An unknown key `order: 3`
  is returned without error, which preserves the required acceptance.
- The test helper `run_verify` in `tests/acceptances/test_harness_verify_agents.py`
  always passes `--fix`; the new non-fix scenario needs a parameter or a
  second helper to run `harness-verify-agents <root>` without `--fix`.
- `harness-targets` output is `{"directory": ..., "targets": [{"agents_md",
  "root", "harness_dir", "harness_exists"}]}`; the root target has `root: "."`.
- The root `uv.lock` already contains the `pyyaml` 6.0.5 package block from
  `pre-commit`, so root locking only adds the harness dependency metadata,
  while `skills/harness/uv.lock` needs the package block added.
- `skills/harness/.venv` exists locally and is git-ignored; `uv tool install
  --force` uses the tool environment, so reinstall after the dependency edit.
- `harness-verify-agents .` passes on this repository today; all current
  `harness/*.md` frontmatters are valid plain YAML scalars.
- The audit reference edit is agent instruction text with no executable
  behaviour; the task's Test Plan deliberately does not test it.

---

*Last updated: 2026-12-30*  
*Status: validated*
