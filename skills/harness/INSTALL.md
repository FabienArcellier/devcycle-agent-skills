# Installing the harness skill

The harness skill has two parts, installed independently:

1. the **CLI helpers** that script the mechanical steps (AGENTS.md sommaire
   verification and regeneration, `harness_library` import, change scope,
   session export, config scan and target discovery);
2. the **command wrappers** in `commands/` that expose `/harness.*` in your agent.

## 1. CLI helpers

Install once from this skill directory:

```bash
uv tool install .
```

or with pipx:

```bash
pipx install .
```

Both install the same executables:

- `harness-verify-agents [PROJECT_ROOT] [--fix] [--quiet]` - verify the
  AGENTS.md sommaire against the `harness/*.md` frontmatters; `--fix`
  regenerates the sommaire and then verifies it
- `harness-import --source <file> --target-dir <harness-dir> [--dry-run]` -
  import an exported `harness_library` file into a project's `harness/`
  directory; the source must be a `.md` file
- `harness-changes [scope]` - report the base branch, the scope and the changed
  files with status as JSON; `scope` is `branch`, `session` or `<ref>..<ref>`
- `harness-sessions [scope]` - select sessions and export them to a temporary
  directory; `scope` is `current`, `ses_<id>`, `last <n>` or
  `since <YYYY-MM-DD>`
- `harness-scan [dir]` - report the config files present and the statically
  configured hard limits with their source as JSON; it lists a JavaScript
  ESLint config for the agent to read
- `harness-targets [dir]` - report every `AGENTS.md` and its `harness/`
  directory as JSON

The JSON commands (`harness-changes`, `harness-sessions`, `harness-scan`,
`harness-targets`) print a JSON object on stdout and exit 1 with a message on
stderr when they cannot answer. `harness-sessions` exits 3 when `opencode` is
missing, so that `/harness.retro` can fall back to the local session store.
`harness-scan` does not fail on an unreadable or malformed config file: it
lists the file under `unreadable`.

Prerequisites:

- Python 3.10 or later. `uv` or `pipx` installs the Python dependencies (click,
  and tomli on Python 3.10).
- `git` on `PATH` for `harness-changes`.
- `opencode` on `PATH` for `harness-sessions`, which calls
  `opencode session list --format json` and `opencode session export <id>`.

Reinstall after editing the skill with `uv tool install --force .`. If the skill
was previously installed via pipx, uninstall that package first to avoid stale
symlinks.

## 2. Command wrappers

The wrappers are plain Markdown files in `commands/`, one per command. Copy them
into your agent's commands directory. There is no installer script: the target
directory and file format differ per agent, so copy the files with the shell,
with `git`, or by hand.

### Where to copy

| Agent | Scope | Directory | Wrapper format |
|-------|-------|-----------|----------------|
| opencode | global | `~/.config/opencode/commands/` | Markdown |
| opencode | project | `<project>/.opencode/commands/` | Markdown |
| Claude Code | global | `~/.claude/commands/` | Markdown |
| Claude Code | project | `<project>/.claude/commands/` | Markdown |
| Codex CLI | global | `~/.codex/prompts/` | Markdown |
| Gemini CLI | global | `~/.gemini/commands/` | TOML |
| Gemini CLI | project | `<project>/.gemini/commands/` | TOML |
| Cursor | project | `<project>/.cursor/commands/` | Markdown |
| GitHub Copilot (VS Code) | project | `<project>/.github/prompts/` | `*.prompt.md` |
| Windsurf | project | `<project>/.windsurf/workflows/` | Markdown |
| Cline | project | `<project>/.clinerules/workflows/` | Markdown |

The exact directories and file extensions evolve; check your agent's
documentation if a path no longer exists. The table above reflects the common
layout.

### Copy examples

opencode, global:

```bash
mkdir -p ~/.config/opencode/commands
cp -f commands/*.md ~/.config/opencode/commands/
```

Claude Code, project:

```bash
mkdir -p .claude/commands
cp -f /path/to/harness/commands/*.md .claude/commands/
```

Codex CLI, global:

```bash
mkdir -p ~/.codex/prompts
cp -f /path/to/harness/commands/*.md ~/.codex/prompts/
```

Gemini CLI expects TOML instead of Markdown; convert each wrapper, for example
`commands/harness.init.md`:

```bash
mkdir -p ~/.gemini/commands
printf 'prompt = """\nWHEN the user invokes this command, the agent SHALL run the /harness.init command of the harness skill.\n/harness.init $ARGUMENTS\n"""\n' \
  > ~/.gemini/commands/harness.init.toml
```

Cursor, project:

```bash
mkdir -p .cursor/commands
cp -f /path/to/harness/commands/*.md .cursor/commands/
```

Replace `/path/to/harness` with the absolute path of this skill directory, or run
the copy from inside it (`cp -f commands/*.md <target>/`).

### Notes

- The wrappers only declare the `/harness.*` commands; the CLI helpers from
  step 1 must be on `PATH` for the commands that run them.
- Renaming the wrappers changes the command name in your agent. Keep the
  `harness.*` file names so the `/harness.*` invocations keep working.
