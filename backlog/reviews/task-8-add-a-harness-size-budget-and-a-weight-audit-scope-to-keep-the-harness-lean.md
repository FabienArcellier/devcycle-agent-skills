# Code Review: task-8-add-a-harness-size-budget-and-a-weight-audit-scope-to-keep-the-harness-lean

**Task**: `backlog/tasks/task-8-add-a-harness-size-budget-and-a-weight-audit-scope-to-keep-the-harness-lean.md`
**Branch**: `main`
**Base**: `1d5244b^..1d5244b`
**Date**: 2027-01-01
**Files reviewed**: 5
**Auto-fixed**: 4
**Questions**: 7
**Verification**: `uv run pytest` - pass
**Verification**: `uv run ruff check .` - pass
**Verification**: `uv run ruff format --check .` - pass
**Verification**: `npx skills add . --list` - pass
**Verification**: `harness-verify-agents .` - pass
**Verdict**: APPROVE

## Auto-fix logs

- **Required** | `skills/harness/references/harness.audit.weight.md` | Step 4 now copies files before the first commit. `git rev-list --count HEAD` passes.
- **Required** | `skills/harness/references/harness.audit.md` | The scope summary now matches the step 1 order. `rg -n "size-flagged" skills/harness/references` passes.
- **Required** | `skills/harness/references/harness.audit.weight.md` | The nested target instruction now uses EARS. `rg -n "WHEN a target is nested" skills/harness/references` passes.
- **Required** | `skills/harness/references/harness.audit.weight.md` | Trials now exclude and reject quoted rules. `rg -n "quotes a rule|shows the tested rule" skills/harness` passes.

## Human in the loop + decision

- **Required** | `skills/harness/references/harness.audit.weight.md:18` | **Question**: Which files does the scope audit when no single document exceeds its budget?
  - **Options**: Audit all harness documents (recommended) / Ask the user to name files
  - **Decision**: Audit all harness documents
  - **Action**: Step 1 now audits all harness documents when no document is flagged.

- **Optional** | `backlog/tasks/task-8-add-a-harness-size-budget-and-a-weight-audit-scope-to-keep-the-harness-lean.md:176` | **Question**: The leak check refused, but the trial proposes a deletion. Run the trial again?
  - **Options**: Run the trial again (recommended) / Record the proposal as invalid / Keep the record
  - **Decision**: Run the trial again
  - **Action**: A clean run gives 3 followed trials. The task records it.

- **Optional** | `skills/harness/references/harness.audit.weight.md:32` | **Question**: Must the leak check use the same model and command as the trials?
  - **Options**: Require the same model and command (recommended) / Keep the current text
  - **Decision**: Require the same model and command
  - **Action**: Step 5 now requires the trial model and command.

- **Optional** | `skills/harness/references/harness.audit.weight.md:25` | **Question**: Must the user gate say that trials run on the host without a sandbox?
  - **Options**: Add the warning (recommended) / Keep the current text
  - **Decision**: Add the warning
  - **Action**: Step 3 now warns that trials run without a sandbox.

- **Optional** | `skills/harness/references/harness.audit.weight.md:27` | **Question**: What does the scope do in a project without git?
  - **Options**: Stop and report (recommended) / Copy the files without git / Keep the current text
  - **Decision**: Stop and report
  - **Action**: Step 1 now stops in a project without git.

- **Optional** | `skills/harness/SKILL.md:80` | **Question**: Does a budget warning start the weight scope without a user request?
  - **Options**: Propose the scope and wait (recommended) / Keep the current text
  - **Decision**: Propose the scope and wait
  - **Action**: `SKILL.md` now proposes the scope and waits.

- **Nit** | `skills/harness/references/harness.audit.weight.md:31` | **Question**: Remove the words "tried on this repository" from the installed skill?
  - **Options**: Remove the words (recommended) / Keep the words
  - **Decision**: Remove the words
  - **Action**: The reference no longer holds these words.
