# Code Review: task-2-migrate-the-harness-skill-into-skills-harness

**Task**: `backlog/tasks/task-2-migrate-the-harness-skill-into-skills-harness.md`
**Branch**: `main`
**Base**: `ad5fa8d..796a1ab`
**Date**: 2026-12-30
**Files reviewed**: 36
**Auto-fixed**: 2
**Questions**: 9
**Verification**: `npx skills add . --list` - pass
**Verification**: `uv run --locked --project skills/harness harness-verify-agents . --quiet` - pass
**Verification**: `uv run --locked --project skills/harness harness-import --source $T/src.md --target-dir $T/harness` - pass
**Verification**: `uv run --locked --project skills/harness harness-import --source $T/src.md --target-dir $T/missing` - pass
**Verdict**: APPROVE

## Auto-fix logs

- **Required** | `skills/harness/references/harness.init.md` | Replace a private-looking project name in an example path. `rg -n 'apps/web/AGENTS.md' skills/harness/references/harness.init.md` passes.
- **Nit** | `skills/harness/references/` | Mark both Jira converter mentions as part of an optional skill. `rg -n 'Jira converter' skills/harness` passes.

## Human in the loop + decision

- **Required** | `skills/harness/references/harness.init.md:16` | **Question**: Commit `77b855e` still holds the old name. Rewrite it before you push?
  - **Options**: Rewrite the unpushed commit (recommended) / Keep the history
  - **Decision**: Rewrite the unpushed commit
  - **Action**: Rewrote `796a1ab` with the neutral path and replayed task-3.
- **Required** | `skills/harness/scripts/harness_import.py:110` | **Question**: The verifier rejects imported files for the empty `order` line. Fix it?
  - **Options**: Omit the empty `order` line (recommended) / Make the verifier accept an empty value
  - **Decision**: Evolve `harness-import` and omit the empty `order` line
  - **Action**: Updated `harness-import` to omit `order` and verified the imported output.
- **Required** | `skills/harness/references/harness.add.glossary.md:324` | **Question**: Do the example paths at lines 324 and 333 reveal the source layout?
  - **Options**: Use neutral paths (recommended) / Keep them as illustrative data
  - **Decision**: Use neutral paths
  - **Action**: Replaced both example paths with neutral `src/` paths.
- **Optional** | `skills/harness/scripts/harness_import.py:89` | **Question**: The import allows 120 characters, but the verifier allows 100. Align them?
  - **Options**: Truncate at 100 and update the template (recommended) / Raise the verifier limit
  - **Decision**: Truncate at 100 and update the template
  - **Action**: Cut descriptions at 100 characters and updated the template.
- **Optional** | `skills/harness/scripts/harness_import.py:57` | **Question**: A non-Latin title produces the hidden file `.md`. Add a fallback name?
  - **Options**: Fall back to `imported` (recommended) / Keep non-ASCII letters
  - **Decision**: Fall back to `imported`
  - **Action**: Updated `harness-import` to fall back to `imported` for empty filenames.
- **Optional** | `skills/harness/scripts/harness_import.py:102` | **Question**: A file without a heading gets the title `Imported`. Use the filename stem?
  - **Options**: Use the stem, as the reference states (recommended) / Change the reference
  - **Decision**: Use the stem, as the reference states
  - **Action**: Updated `harness-import` to fall back to the source filename stem.
- **Optional** | `skills/harness/references/harness.retro.md:48` | **Question**: Transcripts that may hold secrets go to a fixed `/tmp` path. Change it?
  - **Options**: Use `mktemp -d` and delete after use (recommended) / Keep the path
  - **Decision**: Use `mktemp -d` and delete after use
  - **Action**: Updated `harness.retro` to use a temporary directory and clean it.
- **Nit** | `skills/harness/references/agents.template.md:47` | **Question**: The link `../harness/guidelines.md` leaves a root project. Which target applies?
  - **Options**: Use `harness/guidelines.md` and explain nested manifests (recommended) / Keep the link
  - **Decision**: Use `harness/guidelines.md` and explain nested manifests
  - **Action**: Updated the link and added a nested-manifest note.
- **Nit** | `skills/harness/references/agent-writing.md:92` | **Question**: This line requires `order`, but the verifier treats it as optional. Correct it?
  - **Options**: Mark `order` optional (recommended) / Keep the line
  - **Decision**: Mark `order` optional
  - **Action**: Updated `agent-writing.md` to make `order` optional.
