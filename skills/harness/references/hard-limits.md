# Detecting Hard Limits from Config Files

When building or updating an `AGENTS.md`, scan the repository for already-configured hard limits. Compare them with whatever limits the user (or an existing `AGENTS.md`) claims. Report conflicts explicitly.

## Files and keys to scan

| Limit | Files / Keys |
|-------|--------------|
| Line length | `pyproject.toml` `[tool.ruff].line-length`, `[tool.black].line-length`; `ruff.toml`/`ruff.cfg` `line-length`; `.editorconfig` `max_line_length`; `setup.cfg` / `tox.ini` `flake8` `max-line-length`; `package.json` `prettier.printWidth`; `.prettierrc` / `.prettierrc.json` `printWidth`; ESLint `max-len` |
| Max file length | ESLint `max-lines`; Pylint `pyproject.toml` `[tool.pylint.messages_control]` `max-module-lines` |
| Function/method length | Pylint `max-args`, `max-statements`; ESLint `max-lines-per-function`; Ruff rules `PLR0915`, `PLR0913` |
| Cyclomatic complexity | `pyproject.toml` `[tool.ruff.lint.mccabe].max-complexity`; `setup.cfg` / `tox.ini` `flake8` `max-complexity`; ESLint `complexity` |
| Indentation | `.editorconfig` `indent_size`; `pyproject.toml` `[tool.ruff].indent-width` |

## What to do with detected limits

1. Extract only values that are explicitly set in config files. Do not guess defaults.
2. If the user (or existing `AGENTS.md`) also gave a limit, compare the two.
3. If they conflict, tell the user exactly where the conflict is and ask which value wins.
4. If the limit is only in the config file and the user has not stated one, propose adopting the config value in `AGENTS.md`.
5. If the limit is only stated by the user and not enforced by a tool, note that it is a manual rule.

## Inconsistency report format

When you find conflicts, present them like this before drafting the AGENTS.md:

```
I found these configured limits:
- Line length: 100 (from ruff.toml)
- Max file lines: 500 (from ESLint max-lines)

Inconsistencies with your request:
- You asked for line length 88, but ruff.toml sets 100.
  Which value should AGENTS.md use?
```

Only proceed with the draft after the user resolves the conflict or explicitly asks you to pick one.

## Example

User says: "Functions should be ≤ 100 lines."
You detect: Pylint in `pyproject.toml` sets `max-statements = 50`, which is stricter.
Action: Report the difference and propose using the stricter value or revising the tool config.
