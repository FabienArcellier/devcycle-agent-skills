# Code Review: task-6-harden-harness-sommaire-verification-and-audit-every-harness-target

**Task**: `backlog/tasks/task-6-harden-harness-sommaire-verification-and-audit-every-harness-target.md`
**Branch**: `main`
**Base**: `db36e6c..607f0df`
**Date**: 2026-12-31
**Files reviewed**: 4
**Auto-fixed**: 1
**Questions**: 3
**Verification**: `uv run pytest tests/acceptances/test_harness_verify_agents.py` - pass
**Verification**: `uv run pytest` - pass
**Verification**: `uv run ruff check .` - pass
**Verification**: `uv run ruff format --check .` - pass
**Verdict**: APPROVE

## Auto-fix logs

- **Optional** | `tests/acceptances/test_harness_verify_agents.py` | Add the empty description test. `uv run pytest tests/acceptances/test_harness_verify_agents.py` passes.

## Human in the loop + decision

- **Optional** | `skills/harness/references/harness.audit.md:74` | **Question**: Which targets does the structure step check for `sommaire` and `guidelines` scopes?
  - **Options**: Discover targets for every scope / Check only the project root for these scopes
  - **Decision**: Discover targets for every scope
  - **Action**: The audit now runs `harness-targets` for every scope.
- **Optional** | `skills/harness/references/harness.audit.md:62` | **Question**: What score does the audit report when no target has a harness?
  - **Options**: Report no score and propose migration / Keep the `0/1` score
  - **Decision**: Report no score and propose migration
  - **Action**: The audit now reports no score and proposes each migration.
- **Optional** | `skills/harness/references/harness.audit.md:46` | **Question**: What does the audit do when `harness-targets` is not installed?
  - **Options**: Search for `AGENTS.md` files manually / Stop and ask for the CLI install
  - **Decision**: Search for `AGENTS.md` files manually
  - **Action**: The audit now searches manually when `harness-targets` is missing.
