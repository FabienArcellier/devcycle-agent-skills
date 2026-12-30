---
title: Technology
description: Tooling and commands for setup, tests, git hooks, site preview and published skills
---

# Technology

The repository holds Markdown skills, a static HTML site and Python 3 scripts. The root `pyproject.toml` declares the development tools, installed by uv in `.venv`. Tests run with pytest. There is no CI check.

## Agent workflow

- Install the environment and the git hooks: `uv sync && uv run pre-commit install`
- Run the tests: `uv run pytest`
- Run the check tests: `uv run pytest tests/checks`
- Run the skill CLI tests: `uv run pytest tests/acceptances` (covers the installed `harness-*` commands)
- Run the git hooks without committing: `uv run pre-commit run --all-files`
- Preview the site: `python3 -m http.server -d site`
- List the skills the CLI finds in the working tree: `npx skills add . --list`
