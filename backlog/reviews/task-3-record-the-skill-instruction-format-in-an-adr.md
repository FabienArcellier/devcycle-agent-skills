# Code Review: task-3-record-the-skill-instruction-format-in-an-adr

**Task**: `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md`
**Branch**: `main`
**Base**: `fb27a60^..fb27a60`
**Date**: 2026-12-30
**Files reviewed**: 49
**Auto-fixed**: 12
**Questions**: 7
**Verification**: `uv run --locked pytest` - pass
**Verification**: `python3 scripts/adr_summary.py --check` - pass
**Verification**: `python3 scripts/adr_check_links.py` - pass
**Verification**: `uv run harness-verify-agents . --quiet` - pass
**Verification**: `npx skills add . --list` - pass
**Verdict**: APPROVE

## Auto-fix logs

- **Required** | `skills/harness/scripts/changes.py` | Lists files from the repository root. `pytest -k subdirectory` passes.
- **Required** | `skills/harness/scripts/changes.py` | Reads NUL-separated Git output, so paths stay unquoted. `pytest -k non_ascii` passes.
- **Required** | `skills/harness/scripts/scan.py` | Omits ESLint rules that set only a severity. `pytest -k severity` passes.
- **Required** | `skills/harness/scripts/scan.py` | Reports an unparsable `.eslintrc.json` for manual reading. `pytest -k unparsable` passes.
- **Required** | `tests/harness/test_scan.py` | Covers `ruff.toml`, `tox.ini`, `.prettierrc` and JSON ESLint. `pytest -k read_limit` passes.
- **Required** | `skills/harness/scripts/harness_import.py` | Ignores fenced code blocks in the title search. `pytest -k code_blocks` passes.
- **Required** | `skills/harness/references/harness.retro.md` | Restores the completion bound of step 1. `grep -n 'knows their time range'` passes.
- **Required** | `skills/harness/references/harness.designer.ticket-step-guideline.md` | Rewrites the table instruction in EARS. `grep -n 'SHALL accept a table'` passes.
- **Required** | `skills/harness/references/agents.template.md` | Rewrites the secrets rule in EARS. `grep -n 'SHALL NOT commit'` passes.
- **Optional** | `tests/harness/test_changes.py` | Isolates the outside-repository test from Git variables. `GIT_DIR=$PWD/.git pytest -k outside` passes.
- **Nit** | `skills/harness/scripts/targets.py` | Reads an `order` value that a comment follows. `pytest -k comment` passes.
- **Nit** | `skills/harness/INSTALL.md` | Rewrites the Gemini prompt in EARS. `tomllib.load` passes.

## Human in the loop + decision

- **Required** | `skills/harness/scripts/sessions.py:114` | **Question**: A failed export leaves private transcripts in an unreported directory; delete them?
  - **Options**: Delete the directory on failure (recommended) / Keep it and print its path
  - **Decision**: Delete the directory on failure.
  - **Action**: `harness-sessions` deletes the directory on any export failure. `test_failed_export_should_delete_the_temporary_directory` passes.
- **Required** | `skills/harness/references/harness.retro.md:38` | **Question**: The stop rule blocks both session fallbacks; which side changes?
  - **Options**: Stop only for an invalid scope (recommended) / Give unavailable sessions a distinct exit code
  - **Decision**: Use a dedicated exit code for missing `opencode`. Other errors stop.
  - **Action**: A missing `opencode` exits 3 and leads to the fallbacks. `test_missing_opencode_should_exit_three` passes.
- **Required** | `skills/harness/references/agent-writing.md:81` | **Question**: The checklist stays unchanged; is each item an instruction under `adr-0003-03`?
  - **Options**: Rewrite the items in EARS (recommended) / Keep them and correct the audit
  - **Decision**: Rewrite the checklist in EARS.
  - **Action**: Each checklist item of `agent-writing.md` is now an EARS sentence.
- **Required** | `skills/harness/scripts/scan.py:233` | **Question**: Unreadable files cause silent omissions or tracebacks; what must the commands do?
  - **Options**: Exit 1 and name the file (recommended) / Continue and list the file in the output
  - **Decision**: Continue and list the files.
  - **Action**: `harness-scan` lists broken files under `unreadable`. `test_scan_should_list_unreadable_config_and_continue` passes.
- **Required** | `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md:1` | **Question**: The commit changes 3059 lines; do you accept one commit?
  - **Options**: Accept the merged commit (recommended) / Split the history before the push
  - **Decision**: Keep one commit. Do not rewrite history.
  - **Action**: The branch keeps commit `fb27a60`. A new commit holds the review fixes.
- **Optional** | `skills/harness/references/harness.import.md:32` | **Question**: The import lost user-specified `order` values; how do we restore them?
  - **Options**: Add an `--order` option (recommended) / Tell the agent to edit the frontmatter
  - **Decision**: Remove the notion of `order` from the skill and the repository.
  - **Action**: No `order` field remains. The sommaire sorts by file name. `uv run pytest` passes.
- **Optional** | `skills/harness/references/harness.import.md:32` | **Question**: The description rule lost "topic word first"; do we restore it?
  - **Options**: Tell the agent to check the description (recommended) / Drop the rule
  - **Decision**: Drop the rule.
  - **Action**: The import reference stays unchanged.
