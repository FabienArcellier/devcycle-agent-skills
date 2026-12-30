# Detecting Hard Limits from Config Files

WHEN the agent builds or updates an `AGENTS.md`, the agent SHALL scan the repository for already-configured hard limits, compare them with the limits the user or an existing `AGENTS.md` claims, and report conflicts explicitly.

## Files and keys to scan

WHEN the agent scans for hard limits, the agent SHALL run:

```bash
harness-scan <project-root>
```

The command reports the config files present, every statically readable limit with its source, and each JavaScript ESLint config as a file the agent SHALL read.

| Limit | Files / Keys |
|-------|--------------|
| Line length | `pyproject.toml` `[tool.ruff].line-length`, `[tool.black].line-length`; `ruff.toml`/`ruff.cfg` `line-length`; `.editorconfig` `max_line_length`; `setup.cfg` / `tox.ini` `flake8` `max-line-length`; `package.json` `prettier.printWidth`; `.prettierrc` / `.prettierrc.json` `printWidth`; ESLint `max-len` |
| Max file length | ESLint `max-lines`; Pylint `pyproject.toml` `[tool.pylint.messages_control]` `max-module-lines` |
| Function/method length | Pylint `max-args`, `max-statements`; ESLint `max-lines-per-function`; Ruff rules `PLR0915`, `PLR0913` |
| Cyclomatic complexity | `pyproject.toml` `[tool.ruff.lint.mccabe].max-complexity`; `setup.cfg` / `tox.ini` `flake8` `max-complexity`; ESLint `complexity` |
| Indentation | `.editorconfig` `indent_size`; `pyproject.toml` `[tool.ruff].indent-width` |

WHEN `harness-scan` lists an entry in `manual_reads`, the agent SHALL read that file and extract only the listed keys that are explicitly set.

WHEN `harness-scan` lists an entry in `unreadable`, the agent SHALL report the file and its reason to the user.

## What to do with detected limits

1. The agent SHALL extract only values that are explicitly set in config files and SHALL NOT guess defaults.
2. WHEN the user or an existing `AGENTS.md` also gave a limit, the agent SHALL compare the two.
3. IF the two values conflict, THEN the agent SHALL tell the user exactly where the conflict is and ask which value wins.
4. IF the limit exists only in the config file and the user has not stated one, THEN the agent SHALL propose adopting the config value in `AGENTS.md`.
5. IF the limit is stated only by the user and not enforced by a tool, THEN the agent SHALL note that it is a manual rule.

## Inconsistency report format

WHEN the agent finds conflicts, the agent SHALL present them like this before drafting the AGENTS.md:

```
I found these configured limits:
- Line length: 100 (from ruff.toml)
- Max file lines: 500 (from ESLint max-lines)

Inconsistencies with your request:
- You asked for line length 88, but ruff.toml sets 100.
  Which value should AGENTS.md use?
```

The agent SHALL proceed with the draft only after the user resolves the conflict or explicitly asks the agent to pick one.

## Example

User says: "Functions should be ≤ 100 lines."
The agent runs `harness-scan`. Pylint in `pyproject.toml` sets `max-statements = 50`, which is stricter.
Action: difference reported, with a proposal to use the stricter value or revise the tool config.
