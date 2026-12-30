# /harness.interview

Run an interactive, step-by-step interview to build an AGENTS.md that matches the repository and the user's actual intent.

Use this when the user wants to create a new AGENTS.md but does not want to guess what should go in it.

## When to use

Use `/harness.interview` when:

- The user asks for an AGENTS.md but has not provided technology, organization, or guidelines.
- You need to distinguish between universal rules and task-specific instructions.
- The project is a monorepo with multiple packages and the target location is unclear.

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before drafting or modifying a harness document.

## Workflow

### 1. Discover the repo

Read the same files as the main workflow ([harness.init.md](harness.init.md)) to discover the three pillars (technology, organization, guidelines):

- `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements*.txt`
- `package.json`, `yarn.lock`, `pnpm-lock.yaml`
- `Makefile`, `justfile`, `taskfile.yml`
- `README.md` (for project name/purpose only)
- `.github/workflows/*.yml`, `bitbucket-pipelines.yml`, `.gitlab-ci.yml`
- `alfred/*.py` for task automation
- Any `tox.ini`, `.pre-commit-config.yaml`, `ruff.toml`, `mypy.ini`, `pytest.ini`
- `Dockerfile`, `docker-compose.yml`, `.tool-versions`, `.nvmrc`, `.python-version`

Also scan the directory tree (`glob`, `ls`) to understand the repository organization: top-level directories, module boundaries, entry points, and naming patterns.

Extract technology, commands, repository organization, and configured hard limits the same way as the main workflow. Read [hard-limits.md](hard-limits.md) for the list of files and keys to scan.

### 2. Present a short summary

Before asking questions, tell the user what you detected across the three pillars in one sentence per pillar:

> "I see a Python 3.12 project using FastAPI + Poetry, ruff, mypy, pytest; PostgreSQL database. The repo is organized into `api/`, `domain/`, `infra/` layers. I found line length 88 and max-complexity 10 in config files."

This grounds the interview in facts and avoids asking about things that are already obvious.

### 3. Ask questions one at a time

Wait for the answer before moving to the next question. Keep each question focused. Use sensible defaults in the question text so the user can just confirm.

Ask at most 6–8 questions. Skip questions whose answer is already clear from the repo or the user's first message.

Suggested questions:

1. **Target location** — "Should I write the manifest at the project root (`AGENTS.md`) or in a sub-folder?"
2. **Language** — "Which language should the AGENTS.md be written in? (default English)"
3. **Project purpose** — "In one sentence, what is this project for?" (propose a draft based on README)
4. **Technology confirmation** — "I detected FastAPI + Poetry + ruff + mypy + pytest + PostgreSQL. Is that correct, or is anything missing/changing?"
5. **Repository organization** — "I mapped the directory structure as `api/`, `domain/`, `infra/`. Are there module boundaries or dependency rules an agent should know? (e.g. 'domain must not import from infra')"
6. **Guidelines: hard limits & architecture** — "I scanned config files for hard limits. I found line length 88 in `pyproject.toml`. Do you want to keep it, override it, or add other limits? Are there architecture rules, design charter, or rules per namespace to encode?" (adapt to what was actually found)
7. **Behavioral & security rules** — "Any always/never behavioral rules? (e.g. never commit secrets, always read a file before editing)"
8. **Task-specific instructions** — "Are there instructions that only apply to some tasks, like integration tests or migrations? If yes, we should put them in dedicated files under `harness/` and reference them from AGENTS.md."

### 4. Separate universal from contextual rules

If the user gives rules that only apply sometimes, put them in a dedicated `harness/` file instead of the main AGENTS.md:

1. Propose a filename like `harness/integration-tests.md` or `harness/design-charter.md`.
2. Summarize what that file should contain.
3. The file will be referenced automatically in the AGENTS.md sommaire via its frontmatter — no need to hand-write a pointer.

### 5. Draft harness documents with frontmatter

Read [agents.template.md](agents.template.md) and fill the harness/ files. Each file starts with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema): `title` and `description` required, `order` optional.

Then write the H1 heading (using `title`) and the content:

- detected technology and commands → `harness/technology.md`
- repository organization → `harness/organization.md`
- guidelines: hard limits, architecture rules, design charter, rules by namespace → `harness/guidelines.md`, `harness/hard-limits.md`
- the user's answers
- only universal rules in the main files; contextual rules in dedicated harness/ files

The sommaire is generated from the frontmatters by the CLI at write time (see step 7); never hand-write entries.

### 6. Present and confirm

Show the draft AGENTS.md and harness/ files and ask:

> "Here are the proposed files. Does this look right? Anything to add, remove or change?"

Wait for confirmation before writing.

### 7. Write the files and regenerate the sommaire

Write the files, then regenerate the sommaire:

```bash
harness-verify-agents <project-root> --fix
```

Report the file paths created.

### 8. Verify

```bash
harness-verify-agents <project-root> --quiet
```

Done only when it exits 0.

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
