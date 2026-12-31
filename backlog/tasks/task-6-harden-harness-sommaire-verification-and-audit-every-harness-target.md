---
id: task-6
depends: []
flags:
  researched: true
  planned: true
  implemented: true
  reviewed: false
  done: false
---

## Description

Fix three defects of the `harness` skill, found while reviewing one `/harness.audit` session on another repository:

1. `harness-verify-agents` accepts invalid YAML frontmatter. `description: Sécurité : secrets` returns `OK`, exit 0.
2. `harness-verify-agents --fix` removes the sommaire entry of a document that has a frontmatter error.
3. `/harness.audit` reports the `repo` scope without auditing nested `AGENTS.md` targets, and does not say so.

Decisions from the user:

- The `order` frontmatter field is abandoned. The skill gives it no support; the sommaire stays sorted by filename.
- `--fix` creates an entry for a document in error that has none.
- `--fix` places the entry of a document in error by filename, among the other entries.
- A `title` or `description` that is not text, such as an unquoted date, is converted to text.
- The audit proposes the migration to the harness model for an `AGENTS.md` without a `harness/` directory.

### Benefits

- A frontmatter that a YAML parser rejects fails the check.
- After `--fix`, every `harness/*.md` document has a sommaire entry.
- An audit report states which harness targets it covered, and which ones need a migration.

### Risks

- A repository that passes today can fail: a real YAML parser rejects unquoted values containing `: `.
- YAML drops an unquoted ` #` and what follows it: such a description now differs from its sommaire entry until `--fix` runs.
- PyYAML becomes a runtime dependency of the skill; installed CLIs need a reinstall.
- Auditing every target makes `/harness.audit` longer on repositories with many nested manifests.

## Implementation Plan

### Todo

- [x] Declare `pyyaml` in `skills/harness/pyproject.toml` and refresh both lock files

`uv lock --check` exits 0 in `skills/harness` and at the repository root.

- [x] Parse the frontmatter with PyYAML in `parse_frontmatter`

Keep the `---` delimiter errors. Load the block with `yaml.BaseLoader`, which keeps each scalar as its source text. Return an error, not an exception, for a `yaml.YAMLError` and for a root that is not a mapping. Update the docstring that justifies the absence of PyYAML.

Done when `description: Sécurité : secrets` exits 1 and names the file, the quoted form exits 0, and an unknown key such as `order: 3` exits 0.

- [x] Convert `title` and `description` to one line of text in `discover_harness_files`

Apply `str()` to a value that is still not text (list, mapping), then collapse whitespace, so that a folded or multi-line value gives one sommaire line. Store the converted values in `HarnessDoc.frontmatter`: validation, `verify` and `fix_sommaire` read the same text.

Done when `description: 2026-12-30` exits 0 after `--fix` with the entry text `2026-12-30`, and an empty `description:` still reports `description is empty`.

- [x] Give every document an entry in `fix_sommaire`, sorted by filename

- Valid document: regenerate the entry, as today.
- Document in error with an entry: keep its raw line unchanged.
- Document in error without an entry: create one from its parsed `description`, else with the text `invalid frontmatter, fix this document`.

Remove the early return for "all documents in error", and replace the `skipped` message with one that says whether the entry was kept or created.

Done when the `--fix` scenarios of the Test Plan pass, each with exit 1 while a frontmatter error remains.

- [x] Compare the order with every document in `verify`

Build the expected order from the documents that have an entry, valid or not, so that a missing entry reports only `missing from AGENTS.md sommaire`.

Done when a sommaire sorted by filename that contains a document in error reports no order error, with and without `--fix`.

- [x] Make `/harness.audit` start from `harness-targets` in `references/harness.audit.md`

Write each instruction as one EARS sentence:

- For the `repo` and `all` scopes, run `harness-targets [PROJECT_ROOT]` before loading the guidelines, then audit each target that has a `harness/` directory against its own documents.
- List each target that is not audited as "not audited", with its reason.
- For a target with `harness_exists: false`, list it as "not audited: no harness/ directory", keep it out of the scores, and propose its migration with `/harness.init` in the improvement plans. Align the `harness/` prerequisite with this rule.
- Run `harness-verify-agents <target root>` for each audited target in the structure step.
- Add a `Targets` block to the report template, one line per target with its status, and update the example.

Done when a read of the reference finds the five points and no sentence that stops the audit on a missing `harness/` directory.

- [x] Add the acceptance tests of the Test Plan

Let `run_verify` run with and without `--fix`; its two existing callers keep `--fix`.

Done when `uv tool install --force ./skills/harness` succeeds, then `uv run pytest tests/acceptances/test_harness_verify_agents.py` exits 0.

- [x] Run the work review

Each matching command of `harness/work-review.md` exits 0, including `harness-verify-agents .`, and its manual checks for `skills/` are done.

### Files

- `skills/harness/scripts/verify_agents.py`
- `skills/harness/references/harness.audit.md`
- `skills/harness/pyproject.toml`
- `skills/harness/uv.lock`
- `uv.lock`
- `tests/acceptances/test_harness_verify_agents.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: without `--fix`, an unquoted `: ` in a description exits 1 and names the file; the quoted form exits 0
  - Environment: `tmp_path` repository with a matching sommaire
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: a frontmatter that is a YAML list exits 1 and names the file, without a traceback
  - Environment: `tmp_path` repository
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: an unknown key `order: 3` exits 0
  - Environment: `tmp_path` repository with a matching sommaire
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: `--fix` writes `2026-12-30`, `yes` and `1.10` as in the source, joins a folded description on one line, and exits 0
  - Environment: `tmp_path` repository, one document per value
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: `--fix` keeps the raw entry of a document in error, moves it to its filename position, rewrites the valid entries, exits 1 and reports no order error
  - Environment: `tmp_path` repository, unsorted sommaire, the document in error between two valid ones by filename
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: `--fix` creates the entry of a document in error that has none, with its parsed description or the fallback text, exits 1 and reports no missing entry
  - Environment: `tmp_path` repository, one document without `title` and one with invalid YAML, no valid document
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: without `--fix`, a sorted sommaire that contains a document in error reports the frontmatter error and no order error
  - Environment: `tmp_path` repository
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Behavior deliberately not tested: the audit reference change; it is agent instruction text with no executable behaviour. `tests/acceptances/test_harness_targets.py` already covers the discovery of nested targets.

## Implementation note

- `yaml.BaseLoader` against `yaml.safe_load`, checked with PyYAML: `safe_load` turns `yes` into `True` and `1.10` into `1.1`, so `str()` would not give back the source text. Both loaders reject `Sécurité : secrets`. `BaseLoader` builds only strings, lists and mappings, and reads an empty value as an empty string.
- The fallback text of a created entry is a planning choice: the sommaire format requires a description. Once the frontmatter is repaired, `verify` reports a mismatch and `--fix` replaces the text.
- `harness-targets` (`skills/harness/scripts/targets.py`) already returns every `AGENTS.md` with `harness_exists`; it needs no change.
- `/harness.init` already handles an existing `AGENTS.md` (`skills/harness/references/harness.init.md`, step 2), so it carries the migration.
- The reference change follows `harness/skill-instructions.md`.
- Out of scope: removing the `order` fields from the `linux_user_env` repository, which lives outside this one. Its sommaire fails the check until `harness-verify-agents . --fix` runs there.
- Out of scope, other findings of the same review: a secret scan that masks values, the contradiction between `SKILL.md` and the audit reference on code execution, and the audit global score that hides severity.
- Implementation observations: `uv lock` added `pyyaml` 6.0.5 to both `skills/harness/uv.lock` and `uv.lock`; `uv tool install --force ./skills/harness` reinstalled the CLI with PyYAML.
- Tests: `uv run pytest tests/acceptances/test_harness_verify_agents.py` passed 9 tests; `uv run pytest` passed 66 tests.
- Work review: `uv run ruff check .`, `uv run ruff format --check .`, `npx skills add . --list` and `harness-verify-agents .` all exited 0.

## Research

- Research report: `backlog/research/task-6-harden-harness-sommaire-verification-and-audit-every-harness-target.md`
- Superseded by the user decisions: its open questions 1 (no entry created), 3 (error on a value that is not text) and 4 (no migration proposed), and its choice of `yaml.safe_load`.

## Further consideration
