---
title: Work review
description: Work review commands and checks that validate a change before reporting it done
---

# Work review

The pre-commit hooks run only the `INFOS_ERASE` guard, `tests/checks`, `ruff check` and `ruff format --check`. No CI validates a change.

## Commands

WHEN a change is complete, the agent SHALL run every row that matches a changed path, until each command exits 0 [adr-0004-03].

| Changed | Run |
|---------|-----|
| any file | `uv run pytest` |
| `*.py` | `uv run ruff check .` and `uv run ruff format --check .` |
| `skills/` | `npx skills add . --list` |
| `harness/` or `AGENTS.md` | `harness-verify-agents .` |

## Manual checks

- WHEN a file under `site/` changes, the agent SHALL serve the site, open each changed page and confirm that its links and assets load without console errors.
- WHEN a file under `skills/` changes, the agent SHALL check the change against [skillsh-pack.md](skillsh-pack.md) and [skill-instructions.md](skill-instructions.md).

## Report

- WHEN the agent reports a task as done, the agent SHALL list each command run with its result.
- IF a command fails or is not run, THEN the agent SHALL report it with the reason.
