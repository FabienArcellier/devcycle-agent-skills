# /harness.init

Generates or updates an AGENTS.md manifest by discovering the three pillars (technology, organization, guidelines) from the repository configs and the user's prompt.

## Workflow

The agent SHALL run discovery and confirmation before drafting.

### 1. Identify the target location

WHEN the user's initial prompt specifies the target location, language or rules, the agent SHALL use those answers and skip the corresponding question.

IF the prompt does not specify the target location, THEN the agent SHALL ask the user where the manifest should live:

- **Project root** (`AGENTS.md`) for single-package projects
- **Sub-folder** (`apps/web/AGENTS.md`) for monorepos, sub-applications or packages with different toolchains
- **Update** an existing `AGENTS.md` if one already exists

IF the user does not specify, THEN the agent SHALL default to the project root.

### 2. Set the output language

The agent SHALL check the prompt for an explicit language request. IF none is present, THEN the agent SHALL ask the user once. IF no answer is provided (for example in an autonomous run), THEN the agent SHALL default to English.

### 3. Discover the technology

The agent SHALL inspect the target directory and its immediate parent (for a sub-project manifest) with `glob` and `read`, using the config files reported by:

```bash
harness-scan <target-directory>
```

The command reports the config files present and the statically configured hard limits. The agent SHALL look for:

- `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements*.txt`
- `package.json`, `yarn.lock`, `pnpm-lock.yaml`
- `Makefile`, `justfile`, `taskfile.yml`
- `README.md` (for project name/purpose only)
- `.github/workflows/*.yml`, `bitbucket-pipelines.yml`, `.gitlab-ci.yml`
- `alfred/*.py` for task automation
- Any `tox.ini`, `.pre-commit-config.yaml`, `ruff.toml`, `mypy.ini`, `pytest.ini`
- `Dockerfile`, `docker-compose.yml`, `.tool-versions`, `.nvmrc`, `.python-version`

The agent SHALL extract:

- **Language + runtime version** (Python 3.12, Node 20, Go 1.22)
- **Framework** (Django, FastAPI, React, Vue, Next.js, Spring Boot)
- **Package manager** (poetry, uv, pip, npm, yarn, pnpm)
- **Linter/formatter** (ruff, black, flake8, pylint, eslint, prettier, biome)
- **Type checker** (mypy, pyright, ty, tsc)
- **Test runner** (pytest, vitest, jest, mocha)
- **Database** (PostgreSQL, SQLite, Redis, MongoDB)
- **Build/run commands** (`make tests`, `poetry run pytest`, `npm run build`)
- **CI pipeline commands**

The agent SHALL include only tools actually present in the config files.

Quick lookup (the agent SHALL verify against the actual config files):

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

Default assumptions (the agent SHALL use them only if explicitly confirmed):

| Stack | Defaults |
|-------|----------|
| Python Poetry | `poetry install`, `poetry run pytest`, `poetry run ruff check .`, `poetry run ruff format .` |
| Python uv | `uv sync`, `uv run pytest`, `uv run ruff check .` |
| Node npm | `npm install`, `npm run test`, `npm run lint`, `npm run format` |

### 4. Discover the repository organization

The agent SHALL scan the directory tree with `glob` limited-depth patterns or `ls` on top-level directories and capture:

- **Top-level directory layout** — what each directory contains and its role
- **Module boundaries** — how packages/modules relate, what depends on what
- **Entry points** — main application entry, CLI entry, test entry
- **Key files** — routing, config, schema definitions, migration directories
- **Naming patterns** — how directories and files are named (feature-based, layer-based, domain-based)

The agent SHALL capture only the structure an agent needs to navigate the codebase without guessing, not every file.

Example output:

```
src/
├── api/         # HTTP routes and serializers
├── domain/      # Business logic and domain models
├── infra/       # Database, external services, persistence
└── cli/         # CLI entry points
```

### 5. Discover guidelines

The agent SHALL read [references/hard-limits.md](hard-limits.md) first, then run:

```bash
harness-scan <target-directory>
```

The agent SHALL use the reported limits and the config files they come from:

- `.editorconfig` (`indent_size`, `max_line_length`)
- `pyproject.toml` (`[tool.ruff].line-length`, `[tool.black].line-length`, `[tool.pylint.messages_control].max-module-lines`)
- `ruff.toml`, `ruff.cfg`
- `setup.cfg`, `tox.ini` (`flake8` section)
- `.prettierrc`, `.prettierrc.json`, `package.json` (`prettier.printWidth`)
- `eslint.config.js`, `.eslintrc.*` (`max-len`, `max-lines`, `max-lines-per-function`, `complexity`)

WHEN the user or a current `AGENTS.md` provides a limit, the agent SHALL compare it with the value found in config files. IF they conflict, THEN the agent SHALL report the inconsistency and ask which value to keep. IF the user did not provide a limit but config files do, THEN the agent SHALL propose adopting the configured value.

The agent SHALL then capture guidelines that are **implicit** — not enforced by a tool but followed by the team:

- **Architecture rules** — layer dependencies, separation of concerns, dependency direction (e.g. "domain must not import from infra"), patterns used (repository, service, factory)
- **Design charter** (for UI projects) — component conventions, styling approach (CSS modules, Tailwind, styled-components), design tokens, theming rules
- **Rules per namespace** — conventions that apply to specific directories or modules (e.g. "everything in `src/api/` must use Pydantic schemas", "models in `src/domain/` must not reference ORM types")
- **Behavioral rules** — always/never rules (never commit secrets, always read before editing, always prefer editing over creating)
- **Security rules** — secrets handling, allowed registries, dependency pinning

WHEN the agent runs in an interactive session and the user has not specified these rules, the agent SHALL ask at most 3-5 concise questions (see [references/harness.interview.md](harness.interview.md) for suggested questions).

The agent SHALL NOT wait indefinitely; IF a question is unanswered, THEN the agent SHALL proceed with the default.

### 6. Read existing AGENTS.md + harness documents

IF an `AGENTS.md` already exists at the target path, THEN the agent SHALL:

1. read it completely;
2. read all files in the `harness/` directory if it exists;
3. note sections that look hand-written (custom behavioral rules, project-specific conventions);
4. preserve those sections in the updated files;
5. update only stale tooling, missing commands and structure changes.

### 7. Draft harness documents with frontmatter

The agent SHALL read [agent-writing.md](agent-writing.md) and [agents.template.md](agents.template.md) first. Each file SHALL start with the frontmatter defined in [Frontmatter schema](agents.template.md#frontmatter-schema): `title` and `description` required, `order` optional. The agent SHALL write the H1 heading (using `title`), then the content for the relevant pillar:

- `harness/technology.md` — detected technology, tooling, build/test/lint commands
- `harness/organization.md` — directory structure, module boundaries, entry points
- `harness/guidelines.md` — architecture rules, design charter, rules by namespace, behavioral rules
- `harness/hard-limits.md` — hard limits from config files and user rules
- `harness/security.md` — security rules

The agent SHALL create only files that have useful content, merge small topics into a single file if needed, and fill placeholders with facts from the config files and codebase, not generic boilerplate.

### 8. Generate AGENTS.md sommaire from frontmatters

The agent SHALL regenerate the sommaire section under `## Harness` in AGENTS.md with `harness-verify-agents <project-root> --fix`. The command reads each frontmatter and writes the entries; the agent SHALL NOT hand-write sommaire entries. See [agents.template.md](agents.template.md) → "AGENTS.md (sommaire)" for the entry format.

### 9. Add the `## Agent capabilities` section

The agent SHALL add a `## Agent capabilities` section after the `## Harness` sommaire (see [agents.template.md](agents.template.md) → "Agent capabilities"). This is a generic template that tells an agent how to work autonomously: boot the app, run the CI, run unit tests, and test the application.

The agent SHALL fill each bullet with the **actual** commands of the target repo; it SHALL analyze the repo and document the commands identified:

- **Boot the app** — the real command(s) to boot/run the app (e.g. `make install`, `docker compose up -d`, `poetry run <app>`).
- **Browser testing** — only if the `chrome-devtools` MCP is actually configured in the project's MCP config and there is a browser-testable app; omitted otherwise.
- **CI / Ruff** — the real CI command(s) and the actual Ruff scope.
- **Skills** — the agent skills documented in `harness/guidelines.md` → "Skills".

The agent SHALL also add the corresponding detailed content to `harness/technology.md` (an "Agent workflow" subsection) and `harness/guidelines.md` (a "Skills" subsection), per the template, and SHALL omit any bullet that does not apply to the target repo.

### 10. Present and confirm (interactive only)

IF the agent runs in a conversation with a human user, THEN the agent SHALL show the draft and ask:

> "Here are the proposed AGENTS.md and harness/ files. Does this look right? Anything to add, remove or change?"

The agent SHALL wait for explicit confirmation before writing the file.

IF the agent runs autonomously (for example as a subagent with a fixed prompt), THEN the agent SHALL write the file directly after completing the draft and report the path.

### 11. Write the files

The agent SHALL use the `write` tool to create AGENTS.md at the target path and each file in the `harness/` directory. IF existing files were read, THEN the agent SHALL prefer `edit` to preserve hand-written rules where possible.

After writing, the agent SHALL tell the user the file paths and give one concise summary of what was captured.

### 12. Verify

The agent SHALL run `harness-verify-agents <project-root> --fix`. The command regenerates the sommaire and verifies it; the step is done only when the command exits 0. The agent SHALL fix any reported frontmatter or sommaire error before reporting success.
