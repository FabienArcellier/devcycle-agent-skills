---
id: task-6
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Fix three defects of the `harness` skill, found while reviewing one `/harness.audit` session on another repository:

1. `harness-verify-agents` accepts invalid YAML frontmatter. `description: Sécurité : secrets` returns `OK`, exit 0.
2. `harness-verify-agents --fix` removes the sommaire entry of a document that has a frontmatter error.
3. `/harness.audit` reports the `repo` scope without auditing nested `AGENTS.md` targets, and does not say so.

Decision from the user: the `order` frontmatter field is abandoned. The skill gives it no support; the sommaire stays sorted by filename.

### Benefits

- A frontmatter that a YAML parser rejects fails the check.
- `--fix` never loses a sommaire entry.
- An audit report states which harness targets it covered.

### Risks

- A repository that passes today can fail: a real YAML parser rejects unquoted values containing `: `.
- PyYAML becomes a runtime dependency of the skill; installed CLIs need a reinstall.
- Auditing every target makes `/harness.audit` longer on repositories with many nested manifests.

## Implementation Plan

### Todo

- [ ] Parse the frontmatter with PyYAML in `verify_agents.py`

A document with `description: Sécurité : secrets` makes `harness-verify-agents` exit 1 and name the file. The same value quoted exits 0. An unknown key such as `order` stays accepted. `pyyaml` is declared in `skills/harness/pyproject.toml` and both `uv.lock` files are up to date.

- [ ] Keep the existing sommaire entry of an errored document in `--fix`

After `--fix`, the entry line of a document with a frontmatter error is unchanged, the command exits 1, and no sorting error is reported for a sommaire sorted by filename.

- [ ] Make `/harness.audit` start from `harness-targets` in `references/harness.audit.md`

For the `repo` and `all` scopes, the reference requires each target to be audited or listed as "not audited" with its reason, and the report template has a line for the targets.

- [ ] Reinstall the CLI and run the work review

`uv tool install --force skills/harness` succeeds and each matching command of `harness/work-review.md` exits 0.

### Files

- `skills/harness/scripts/verify_agents.py`
- `skills/harness/references/harness.audit.md`
- `skills/harness/pyproject.toml`
- `skills/harness/uv.lock`
- `uv.lock`
- `tests/acceptances/test_harness_verify_agents.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: unquoted `: ` in a description exits 1 and names the file; the quoted form exits 0
  - Environment: `tmp_path` repository, installed `harness-verify-agents`
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: `--fix` keeps the entry of an errored document, rewrites the valid ones, exits 1 and reports no sorting error
  - Environment: `tmp_path` repository, installed `harness-verify-agents`
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Behavior deliberately not tested: the audit reference change; it is agent instruction text with no executable behaviour.

## Implementation note

- `verify_agents.py`: `parse_frontmatter` is a regex parser; `fix_sommaire` and the sorting check of `verify` both keep only documents without errors.
- `harness-targets` (`skills/harness/scripts/targets.py`) already returns every `AGENTS.md` and its harness directory.
- The reference change follows `harness/skill-instructions.md`.
- Out of scope: removing the `order` fields from the `linux_user_env` repository, which lives outside this one. Its sommaire fails the check until `harness-verify-agents . --fix` runs there.

## Further consideration

- Other findings of the same review, not selected: a secret scan that masks values, the contradiction between `SKILL.md` and the audit reference on code execution, and the audit global score that hides severity.
