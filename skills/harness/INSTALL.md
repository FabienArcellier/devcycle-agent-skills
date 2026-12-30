# Installing the harness skill

- WHEN installing or editing the skill, the agent SHALL run `uv tool install --force .` here.
- IF a pipx install exists, THEN the agent SHALL uninstall it first (stale symlinks).
- WHEN copying `commands/*.md` to the agent's commands directory, the agent SHALL
  keep the file names (they name `/harness.*`).
- WHERE the agent is Gemini CLI, the agent SHALL convert the wrappers to TOML.

Needs Python 3.10+, `git`, and `opencode` for `harness-sessions` (exit 3 without
it). Also installed: `harness-changes`, `harness-scan`, `harness-targets`,
`harness-verify-agents`.
