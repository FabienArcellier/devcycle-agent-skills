# /harness.init

Generate or update an AGENTS.md manifest by discovering the three pillars (technology, organization, guidelines) from the repository configs and the user's prompt.

## Workflow

Run discovery and confirmation before drafting.

### 1. Identify the target location

Check whether the user's initial prompt already specifies the target location, language or rules. If so, use those answers and skip the corresponding question.

If not specified, ask the user where the manifest should live:

- **Project root** (`AGENTS.md`) for single-package projects
- **Sub-folder** (`apps/web/AGENTS.md`) for monorepos, sub-applications or packages with different toolchains
- **Update** an existing `AGENTS.md` if one already exists

If the user did not specify, default to the project root.

### 2. Set the output language

Check the prompt for an explicit language request. If none, ask the user once. If no answer is provided (for example in an autonomous run), default to English.

### 3. Discover the technology

Use `glob` and `read` to inspect the relevant files. Focus on files in the target directory and its immediate parent if you are writing a sub-project manifest.

Always look for config files:

- `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements*.txt`
- `package.json`, `yarn.lock`, `pnpm-lock.yaml`
- `Makefile`, `justfile`, `taskfile.yml`
- `README.md` (for project name/purpose only)
- `.github/workflows/*.yml`, `bitbucket-pipelines.yml`, `.gitlab-ci.yml`
- `alfred/*.py` for task automation
- Any `tox.ini`, `.pre-commit-config.yaml`, `ruff.toml`, `mypy.ini`, `pytest.ini`
- `Dockerfile`, `docker-compose.yml`, `.tool-versions`, `.nvmrc`, `.python-version`

Extract:

- **Language + runtime version** (Python 3.12, Node 20, Go 1.22)
- **Framework** (Django, FastAPI, React, Vue, Next.js, Spring Boot)
- **Package manager** (poetry, uv, pip, npm, yarn, pnpm)
- **Linter/formatter** (ruff, black, flake8, pylint, eslint, prettier, biome)
- **Type checker** (mypy, pyright, ty, tsc)
- **Test runner** (pytest, vitest, jest, mocha)
- **Database** (PostgreSQL, SQLite, Redis, MongoDB)
- **Build/run commands** (`make tests`, `poetry run pytest`, `npm run build`)
- **CI pipeline commands**

Include only tools actually present in the config files.

Quick lookup (verify against the actual config files):

| File | What to extract |
|------|-----------------|
| `pyproject.toml` | `[tool.poetry.dependencies]` → poetry; `[project.dependencies]` → pep621; `[tool.ruff]` → ruff; `[tool.mypy]` → mypy; `[tool.pytest.ini_options]` → pytest |
| `package.json` | `scripts` → build/test/lint; `devDependencies` → eslint, prettier, vitest, jest, tsc |
| `Makefile` | Targets for `test`, `lint`, `format`, `build`, `install` |
| `bitbucket-pipelines.yml` / `.github/workflows/*.yml` | CI steps that run checks |
| `alfred/` or `alfred.json` | Named tasks (prefixed with `alfred ` or `make `) |
| `requirements*.txt` | pip-based dependencies |
| `Dockerfile` / `docker-compose.yml` | Runtime, services, base image |
| `.tool-versions` / `.python-version` / `.nvmrc` | Language/runtime versions |

Default assumptions (only if explicitly confirmed):

| Stack | Defaults |
|-------|----------|
| Python Poetry | `poetry install`, `poetry run pytest`, `poetry run ruff check .`, `poetry run ruff format .` |
| Python uv | `uv sync`, `uv run pytest`, `uv run ruff check .` |
| Node npm | `npm install`, `npm run test`, `npm run lint`, `npm run format` |

### 4. Discover the repository organization

Scan the directory tree to understand how the codebase is structured. Use `glob` with limited-depth patterns or `ls` on top-level directories.

Capture:

- **Top-level directory layout** — what each directory contains and its role
- **Module boundaries** — how packages/modules relate, what depends on what
- **Entry points** — main application entry, CLI entry, test entry
- **Key files** — routing, config, schema definitions, migration directories
- **Naming patterns** — how directories and files are named (feature-based, layer-based, domain-based)

Capture only the structure an agent needs to navigate the codebase without guessing, not every file.

Example output:

```
src/
├── api/         # HTTP routes and serializers
├── domain/      # Business logic and domain models
├── infra/       # Database, external services, persistence
└── cli/         # CLI entry points
```

### 5. Discover guidelines

Read `[references/hard-limits.md](hard-limits.md)` first.

Scan config files for explicit hard limits:

- `.editorconfig` (`indent_size`, `max_line_length`)
- `pyproject.toml` (`[tool.ruff].line-length`, `[tool.black].line-length`, `[tool.pylint.messages_control].max-module-lines`)
- `ruff.toml`, `ruff.cfg`
- `setup.cfg`, `tox.ini` (`flake8` section)
- `.prettierrc`, `.prettierrc.json`, `package.json` (`prettier.printWidth`)
- `eslint.config.js`, `.eslintrc.*` (`max-len`, `max-lines`, `max-lines-per-function`, `complexity`)

For each limit that the user provided or that exists in a current `AGENTS.md`, compare it with the value found in config files. If they conflict, report the inconsistency and ask which value to keep. If the user did not provide a limit but config files do, propose adopting the configured value.

Then capture guidelines that are **implicit** — not enforced by a tool but followed by the team:

- **Architecture rules** — layer dependencies, separation of concerns, dependency direction (e.g. "domain must not import from infra"), patterns used (repository, service, factory)
- **Design charter** (for UI projects) — component conventions, styling approach (CSS modules, Tailwind, styled-components), design tokens, theming rules
- **Rules per namespace** — conventions that apply to specific directories or modules (e.g. "everything in `src/api/` must use Pydantic schemas", "models in `src/domain/` must not reference ORM types")
- **Behavioral rules** — always/never rules (never commit secrets, always read before editing, always prefer editing over creating)
- **Security rules** — secrets handling, allowed registries, dependency pinning

If you are in an interactive session and the user has not specified these rules, ask at most 3-5 concise questions (see [references/harness.interview.md](harness.interview.md) for suggested questions).

Do not wait indefinitely. If a question is unanswered, proceed with the default.

### 6. Read existing AGENTS.md + harness documents

If an `AGENTS.md` already exists at the target path:

1. Read it completely.
2. Read all files in the `harness/` directory if it exists.
3. Note sections that look hand-written (custom behavioral rules, project-specific conventions).
4. Preserve those sections in the updated files.
5. Update only stale tooling, missing commands and structure changes.

### 7. Draft harness documents with frontmatter

Read [agent-writing.md](agent-writing.md) and [agents.template.md](agents.template.md) first. Each file starts with the frontmatter defined in [Frontmatter schema](agents.template.md#frontmatter-schema): `title` and `description` required, `order` optional. Write the H1 heading (using `title`), then the content for the relevant pillar:

- `harness/technology.md` — detected technology, tooling, build/test/lint commands
- `harness/organization.md` — directory structure, module boundaries, entry points
- `harness/guidelines.md` — architecture rules, design charter, rules by namespace, behavioral rules
- `harness/hard-limits.md` — hard limits from config files and user rules
- `harness/security.md` — security rules

Only create files that have useful content. Merge small topics into a single file if needed. Fill in placeholders with facts from the config files and codebase, not generic boilerplate.

### 8. Generate AGENTS.md sommaire from frontmatters

Regenerate the sommaire section under `## Harness` in AGENTS.md:

```bash
harness-verify-agents <project-root> --fix
```

The command reads each frontmatter and writes the entries; never hand-write sommaire entries. See [agents.template.md](agents.template.md) → "AGENTS.md (sommaire)" for the entry format.

### 9. Add the `## Agent capabilities` section

After the `## Harness` sommaire, add a `## Agent capabilities` section (see [agents.template.md](agents.template.md) → "Agent capabilities"). This is a generic template that tells an agent how to work autonomously: boot the app, run the CI, run unit tests, and test the application.

Fill each bullet with the **actual** commands of the target repo (analyze the repo and document the commands identified):

- **Boot the app** — the real command(s) to boot/run the app (e.g. `make install`, `docker compose up -d`, `poetry run <app>`).
- **Browser testing** — only if the `chrome-devtools` MCP is actually configured in the project's MCP config and there is a browser-testable app; otherwise omit.
- **CI / Ruff** — the real CI command(s) and the actual Ruff scope.
- **Skills** — the agent skills documented in `harness/guidelines.md` → "Skills".

Also add the corresponding detailed content to `harness/technology.md` (an "Agent workflow" subsection) and `harness/guidelines.md` (a "Skills" subsection), per the template. Omit any bullet that does not apply to the target repo.

### 10. Present and confirm (interactive only)

If you are in a conversation with a human user, show the draft and ask:

> "Here are the proposed AGENTS.md and harness/ files. Does this look right? Anything to add, remove or change?"

Wait for explicit confirmation before writing the file.

If you are running autonomously (for example as a subagent with a fixed prompt), write the file directly after completing the draft and report the path.

### 11. Write the files

Use the `write` tool to create AGENTS.md at the target path and each file in the `harness/` directory. If existing files were read, prefer `edit` to preserve hand-written rules where possible.

After writing, tell the user the file paths and give them one concise summary of what was captured.

### 12. Verify

Run the structural check; done only when it exits 0:

```bash
harness-verify-agents <project-root> --fix
harness-verify-agents <project-root> --quiet
```

Fix any reported frontmatter or sommaire error before reporting success.
