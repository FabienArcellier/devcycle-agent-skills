# Detecting Hard Limits from Config Files

WHEN the agent builds or updates an `AGENTS.md`, the agent SHALL scan the repository for already-configured hard limits, and compare them with the limits the user or a harness document states.

## Files and keys to scan

WHEN the agent scans for hard limits, the agent SHALL run:

```bash
harness-scan <project-root>
```

The command reports the config files present, the active git hooks (`hooks`), every statically readable limit with its source, and each JavaScript ESLint config as a file the agent SHALL read.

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

A limit lives in one place: the tool config when a tool enforces it, `harness/` otherwise.

1. The agent SHALL treat only values explicitly set in config files as configured limits.
2. WHEN a tool enforces a limit, the agent SHALL leave it out of `AGENTS.md` and `harness/`.
3. IF a limit stated by the user or a harness document conflicts with the configured value, THEN the tool SHALL win: the agent SHALL remove the harness line and report both values with their sources, without asking.
4. WHEN no tool enforces a limit stated by the user, the agent SHALL record it in `harness/` as a manual rule.

## Example

User says: "Line length is 88." `harness-scan` reports 100 from `ruff.toml`.
Action: report that `ruff.toml` sets 100 and keep it. Neither value goes into `harness/`.
