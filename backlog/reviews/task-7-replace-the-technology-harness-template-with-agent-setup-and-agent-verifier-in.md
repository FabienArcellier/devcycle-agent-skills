# Code Review: task-7-replace-the-technology-harness-template-with-agent-setup-and-agent-verifier-in

**Task**: `backlog/tasks/task-7-replace-the-technology-harness-template-with-agent-setup-and-agent-verifier-in.md`
**Branch**: `main`
**Base**: `a5a26c4..9717bf5, retrospective, range not confirmed`
**Date**: 2027-01-01
**Files reviewed**: 14
**Auto-fixed**: 3
**Questions**: 5
**Verification**: `uv run pytest` - pass
**Verification**: `uv run ruff check .` - pass
**Verification**: `uv run ruff format --check .` - pass
**Verification**: `npx skills add . --list` - pass
**Verification**: `harness-verify-agents .` - pass
**Verdict**: APPROVE

## Auto-fix logs

- **Critical** | `skills/harness/references/agent-setup.template.md` | Quote the description values to make valid YAML in generated documents. `harness-verify-agents .` passes.
- **Critical** | `skills/harness/references/agent-verifier.template.md` | Quote the description values to make valid YAML in generated documents. `harness-verify-agents .` passes.
- **Required** | `skills/harness/references/harness.init.md` | Make step 8 apply to runs without a human. `uv run pytest` passes.

## Human in the loop + decision

- **Required** | `skills/harness/references/agent-verifier.template.md:51` | **Question**: How does the verifier cover unstaged files and every hook stage?
  - **Options**: Require changed files and each hook stage (recommended) / Keep the bare runner commands
  - **Decision**: Run pre-commit on changed and new files, plus pre-push when present. Apply to lefthook.
  - **Action**: The verifier template runs both stages on changed files and no other stage.
- **Optional** | `skills/harness/references/migrate-technology.md:7` | **Question**: Where does a rule go when it is neither setup nor verification?
  - **Options**: Move it to `harness/guidelines.md` (recommended) / Keep the two destinations
  - **Decision**: Move the rule to `harness/guidelines.md`.
  - **Action**: The migration moves other rules to `harness/guidelines.md` and creates it when missing.
- **Optional** | `skills/harness/references/migrate-technology.md:10` | **Question**: Does the migration also rewrite `## Agent capabilities` in `AGENTS.md`?
  - **Options**: Add both links and remove copied commands (recommended) / Only retarget existing links
  - **Decision**: Add both links and remove copied commands.
  - **Action**: The migration now rewrites `## Agent capabilities` in `AGENTS.md`.
- **Optional** | `skills/harness/references/agent-verifier.template.md:19` | **Question**: Do the templates need four backticks around nested code blocks?
  - **Options**: Use four backticks in both new templates (recommended) / Keep the existing style
  - **Decision**: Use four backticks for the outer fences.
  - **Action**: Both new templates use four backticks for the outer fence.
- **Nit** | `skills/harness/scripts/scan.py:406` | **Question**: How does `harness-scan` handle an unreadable hooks directory?
  - **Options**: List it under `unreadable` (recommended) / Return no hooks / Keep the crash
  - **Decision**: List the directory under `unreadable`.
  - **Action**: `harness-scan` lists it under `unreadable`; two new acceptance cases pass.
