# /harness.interview

Runs an interactive, step-by-step interview to build an AGENTS.md that matches the repository and the user's actual intent.

WHEN the user wants to create a new AGENTS.md without guessing what should go in it, the agent SHALL use this command.

## When to use

WHEN any of the following holds, the agent SHALL use `/harness.interview`:

- The user asks for an AGENTS.md but has not provided technology, organization, or guidelines.
- The user wants universal rules kept apart from task-specific instructions.
- The project is a monorepo with multiple packages and the target location is unclear.

## Prerequisites

- WHEN the agent drafts or modifies a harness document, the agent SHALL read [agent-writing.md](agent-writing.md).

## Workflow

### 1. Discover the repo

WHEN the agent starts the interview, the agent SHALL run:

```bash
harness-scan <target-directory>
```

The command reports the config files present, the statically configured hard limits and the files to read manually. The agent SHALL read the reported config files as in the main workflow ([harness.init.md](harness.init.md)) to discover the three pillars (technology, organization, guidelines):

- `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements*.txt`
- `package.json`, `yarn.lock`, `pnpm-lock.yaml`
- `Makefile`, `justfile`, `taskfile.yml`
- `README.md` (for project name/purpose only)
- `.github/workflows/*.yml`, `bitbucket-pipelines.yml`, `.gitlab-ci.yml`
- `alfred/*.py` for task automation
- Any `tox.ini`, `.pre-commit-config.yaml`, `ruff.toml`, `mypy.ini`, `pytest.ini`
- `Dockerfile`, `docker-compose.yml`, `.tool-versions`, `.nvmrc`, `.python-version`

The agent SHALL also scan the directory tree (`glob`, `ls`) to understand the repository organization: top-level directories, module boundaries, entry points, and naming patterns.

The agent SHALL extract technology, commands, repository organization, and configured hard limits the same way as the main workflow, using [hard-limits.md](hard-limits.md) for the list of files and keys to scan.

### 2. Present a short summary

WHEN discovery is complete, the agent SHALL tell the user what it detected across the three pillars in one sentence per pillar before asking questions:

> "I see a Python 3.12 project using FastAPI + Poetry, ruff, mypy, pytest; PostgreSQL database. The repo is organized into `api/`, `domain/`, `infra/` layers. I found line length 88 and max-complexity 10 in config files."

This grounds the interview in facts and avoids asking about things that are already obvious.

### 3. Ask questions one at a time

The agent SHALL wait for the answer before moving to the next question, keep each question focused, and use sensible defaults in the question text so the user can just confirm.

The agent SHALL ask at most 6–8 questions and skip questions whose answer is already clear from the repo or the user's first message.

Suggested questions:

1. **Target location** — "Should I write the manifest at the project root (`AGENTS.md`) or in a sub-folder?"
2. **Language** — "Which language should the AGENTS.md be written in? (default English)"
3. **Project purpose** — "In one sentence, what is this project for?" (the agent SHALL propose a draft based on README)
4. **Technology confirmation** — "I detected FastAPI + Poetry + ruff + mypy + pytest + PostgreSQL. Is that correct, or is anything missing/changing?"
5. **Repository organization** — "I mapped the directory structure as `api/`, `domain/`, `infra/`. Are there module boundaries or dependency rules an agent should know? (e.g. 'domain must not import from infra')"
6. **Guidelines: hard limits & architecture** — "I scanned config files for hard limits. I found line length 88 in `pyproject.toml`. Do you want to keep it, override it, or add other limits? Are there architecture rules, design charter, or rules per namespace to encode?"
7. **Behavioral & security rules** — "Any always/never behavioral rules? (e.g. never commit secrets, always read a file before editing)"
8. **Task-specific instructions** — "Are there instructions that only apply to some tasks, like integration tests or migrations? If yes, we should put them in dedicated files under `harness/` and reference them from AGENTS.md."

The agent SHALL adapt the hard-limits question to what was actually found.

### 4. Separate universal from contextual rules

WHEN the user gives rules that only apply sometimes, the agent SHALL put them in a dedicated `harness/` file instead of the main AGENTS.md: it SHALL propose a filename like `harness/integration-tests.md` or `harness/design-charter.md` and summarize what that file should contain. The agent SHALL rely on the AGENTS.md sommaire to reference the file automatically via its frontmatter and SHALL NOT hand-write a pointer.

### 5. Draft harness documents with frontmatter

The agent SHALL read [agents.template.md](agents.template.md) and fill the harness/ files. Each file SHALL start with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema): `title` and `description` required, `order` optional.

The agent SHALL then write the H1 heading (using `title`) and the content:

- detected technology and commands → `harness/technology.md`
- repository organization → `harness/organization.md`
- guidelines: hard limits, architecture rules, design charter, rules by namespace → `harness/guidelines.md`, `harness/hard-limits.md`
- the user's answers
- only universal rules in the main files; contextual rules in dedicated harness/ files

The CLI generates the sommaire from the frontmatters at write time (see step 7); the agent SHALL NOT hand-write entries.

### 6. Present and confirm

The agent SHALL show the draft AGENTS.md and harness/ files and ask:

> "Here are the proposed files. Does this look right? Anything to add, remove or change?"

The agent SHALL wait for confirmation before writing.

### 7. Write the files and regenerate the sommaire

The agent SHALL write the files and run `harness-verify-agents <project-root> --fix`, which regenerates the sommaire and verifies it. The step is done only when the command exits 0. The agent SHALL report the file paths created.

## Example dialogue

**User:** `/harness.interview`

**Agent:** "I see a Python 3.12 project using FastAPI + Poetry, ruff, mypy, pytest; PostgreSQL database. The repo is organized into `api/`, `domain/`, `infra/` layers. I found line length 88 in `pyproject.toml`. Should I write the manifest at the project root or in a sub-folder?"

**User:** "Root is fine."

**Agent:** "Which language? Default is English."

**User:** "English."

**Agent:** "In one sentence, what is this project for? I propose: 'REST API for order management built with FastAPI.'"

**User:** "Yes."

**Agent:** "I mapped the directory structure as `api/`, `domain/`, `infra/`. Are there module boundaries or dependency rules an agent should know?"

**User:** "Domain must not import from infra. API serializers must use Pydantic."

**Agent:** "I scanned config files for hard limits. I found line length 88 in `pyproject.toml`. Do you want to keep it, override it, or add other limits?"

**User:** "Keep line length 88, and add functions ≤ 100."

**Agent:** "Any always/never behavioral rules?"

**User:** "Always read a file before editing. Never commit secrets."

**Agent:** "Any instructions that only apply to specific tasks, like integration tests or migrations?"

**User:** "No."

**Agent:** *[presents draft]* "Here is the proposed AGENTS.md..."
