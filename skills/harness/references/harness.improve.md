# /harness.improve

Scans code changes (branch diff, uncommitted changes) and the current agent session to propose harness improvements — new guidelines, updated organization, environment changes, content refactoring, or conflict resolution.

WHEN the user has made code changes and wants to check whether the harness should be updated, the agent SHALL use this command. Unlike `/harness.add`, which starts from a user description, `/harness.improve` starts from the actual git diff and the session context — what was discussed, decided, and established during the conversation.

## Arguments

- `[scope]` — optional. What changes to analyze:
  - `branch` — committed changes on the current branch vs base branch, plus uncommitted changes
  - `session` — uncommitted changes only (staged + unstaged + untracked files)
  - `<ref>..<ref>` — a custom git revision range (e.g. `HEAD~5..HEAD`)

WHEN the scope is omitted, the agent SHALL auto-detect it: on a feature branch (not main/master), use `branch`; on the base branch, use `session`.

## Output

- A set of proposals presented to the user, grouped by priority
- After confirmation: updated/created `harness/*.md` files + regenerated AGENTS.md sommaire

## Prerequisites

- WHEN the agent edits an existing `harness/*.md` file, the agent SHALL read [agent-writing.md](agent-writing.md).
- IF no `AGENTS.md` exists at the project root (or sub-folder), THEN the agent SHALL tell the user to run `/harness.init` first.
- IF the repository is not a git repository, THEN the agent SHALL tell the user.
- IF no changes are detected, THEN the agent SHALL tell the user and stop.

## Workflow

### 1. Detect git context and gather changed files

WHEN the agent starts the workflow, the agent SHALL run:

```bash
harness-changes [scope]
```

The command reports the current branch, the base branch (tried in order `main`, `master`, `origin/main`, `origin/master`), the resolved scope, and the changed files with status (`A`, `M`, `D`, `R`, `?`), including untracked files. IF the command exits non-zero, THEN the agent SHALL report its stderr message and stop.

WHEN the current branch is the base branch and the scope is `session` with no uncommitted changes, the agent SHALL inspect recent commits via `git log --oneline -10` and ask the user which commits to analyze.

IF no files are changed, THEN the agent SHALL tell the user and stop.

WHEN the diff has 50 or more files, the agent SHALL work at the file level first and SHALL read only specific files likely to reveal patterns, rather than reading the entire diff at once.

### 2. Categorize changed files

The agent SHALL group the changed files by type to guide the analysis:

| Category | What to look for |
|----------|-----------------|
| Config files | `pyproject.toml`, `package.json`, `Makefile`, `ruff.toml`, `.pre-commit-config.yaml`, `Dockerfile`, `docker-compose.yml` |
| New directories/modules | Any `A` status files in new directories — signals structural changes |
| Source code | New patterns, conventions, architectural changes |
| Test files | Testing conventions, fixtures, naming patterns |
| CI/CD files | `.github/workflows/*`, `bitbucket-pipelines.yml` — build/deploy changes |
| Harness files | `AGENTS.md`, `harness/*.md` — already-documented changes |
| Documentation | `README.md`, `*.md` — usually not harness-relevant |

### 3. Read existing harness

WHEN the agent reads the existing harness, the agent SHALL read `AGENTS.md` and all `harness/*.md` files, then build a map of the documented environment (setup, verification, tools, dependencies, commands), organization (directory tree, module boundaries), guidelines (architecture rules, conventions, hard limits) and security rules.

The agent SHALL use this map to identify gaps: things in the diff that are not yet in the harness, and things in the harness that are now outdated.

### 4. Read session context

The agent SHALL review the current agent session (conversation history) to extract context that is not visible in the git diff alone. The git diff shows WHAT changed; the session shows WHY it changed and what rules, conventions or decisions were established during the conversation.

The agent SHALL look for:

- **Decisions**: architecture decisions, tool choices, naming conventions agreed upon during the session (e.g. "we decided to use httpx instead of requests", "we're naming all async handlers with an `Async` suffix")
- **Rules**: hard limits or guidelines discussed but not yet documented (e.g. "never use raw SQL outside of the repository layer", "all new endpoints must have integration tests")
- **Context**: rationale behind changes — why a migration happened, why a pattern was chosen, what trade-off was made (e.g. "migrating from pip to uv because uv resolves faster", "new notifications module replaces the deprecated email service")
- **Established patterns**: code patterns discussed and applied during the session — may not yet be consistent across the codebase but are now the intended convention
- **Rejected approaches**: things the user explicitly rejected — valuable to encode as "do not" rules (e.g. "we're not using Celery, we chose RQ instead")
- **User preferences**: how the user wants things done going forward (e.g. "prefer dataclasses over Pydantic for internal models")

WHEN a decision, rule or preference is not visible in the git diff, the agent SHALL include it as a proposal with evidence cited from the session by quoting the relevant part of the conversation.

IF the session has no conversation history (e.g. running as a subagent with a fresh context), THEN the agent SHALL skip this step.

### 5. Analyze changes for harness gaps

The agent SHALL examine the changed files to identify harness-relevant changes, using `git diff <ref> -- <path>` for individual files and reading new files.

**Environment changes:**

- New/modified config files → new dependencies, new tools, changed build commands
- New linter/formatter config → new hard limits (see [hard-limits.md](hard-limits.md) for keys to scan)
- New CI steps → new build/test/deploy commands
- New hook configuration → update the git hook check in `harness/agent-verifier.md`
- Changed runtime version → update needed in `harness/agent-setup.md`
- Deleted config files → tool removed, update needed in `harness/agent-setup.md` and `harness/agent-verifier.md`

**Organization changes:**

- New directories or modules → addition to the organization.md directory tree
- Renamed/moved directories → update to the organization.md paths
- Deleted directories → removal from organization.md
- New entry points → addition to organization.md

**Guideline changes:**

The agent SHALL read 5–15 representative changed or new source files and look for:

- New naming conventions (file, class, function, variable)
- New architectural patterns (layers, dependencies, design patterns)
- New code patterns (error handling, logging, validation, serialization)
- New testing patterns (structure, fixtures, mocks, naming)
- New import conventions

The agent SHALL extract only patterns consistent across multiple changed files. A single file does not establish a convention: the agent SHALL note it and SHALL NOT propose a guideline unless the pattern appears in at least 3 files or is clearly intentional.

**Security changes:**

- New auth patterns
- Changes to secret handling
- New input sanitization
- Changes to dependency pinning

**Conflicts:**

- Changes that contradict existing harness documents (e.g. harness says "use poetry" but diff shows migration to uv)
- Changes that violate documented hard limits
- New code that breaks a documented architecture rule

**Content refactoring:**

- Existing harness documents that are now stale (reference deleted files, old tooling, old paths)
- Duplicated content across harness/ files
- Content that could be better structured or merged
- Missing frontmatter or stale descriptions

**Session-derived insights (from step 4):**

- Decisions or rules discussed in the session that are not yet in the harness but should be (e.g. a new convention was agreed upon, a tool migration was decided)
- Rationale for changes that should be captured as context in the harness (e.g. "we migrated to uv because..." belongs in `harness/agent-setup.md` as a note)
- Rejected approaches that should be documented as "do not" rules
- Patterns established during the session that may not yet be visible in enough files to trigger a diff-based proposal — the session context lowers the evidence threshold because the intent is confirmed by the conversation
- Cross-reference: WHEN a session decision aligns with a pattern found in the diff, the agent SHALL strengthen the proposal's priority — the intent is confirmed by both code and conversation

### 6. Generate proposals

For each finding, the agent SHALL create a structured proposal:

| Field | Description |
|-------|-------------|
| **#** | Sequential number |
| **Priority** | `HIGH` — correctness-breaking or contradicts existing docs · `MEDIUM` — improves agent effectiveness · `LOW` — nice-to-have |
| **Type** | `new-guideline` · `update-existing` · `new-file` · `organization` · `environment` · `security` · `refactor` · `conflict` |
| **Target** | Which `harness/*.md` file(s) are affected |
| **Summary** | One-line description |
| **Evidence** | Which files/changes in the diff and/or which session decisions support this proposal. Both cited when available. |
| **Action** | What to add/change in the harness |

### 7. Present proposals

The agent SHALL present all proposals grouped by priority (HIGH first), using this format:

```
## Harness improvement proposals

I analyzed N changed files and found M proposals.

### HIGH

1. **[environment] agent-setup.md** — Migration from pip to uv
   - Evidence: `pyproject.toml` modified — `[tool.uv]` section added, `requirements.txt` deleted
   - Action: Replace pip commands with uv commands in `harness/agent-setup.md` and `harness/agent-verifier.md`

2. **[conflict] guidelines.md** — New async pattern contradicts documented sync-only convention
   - Evidence: 5 new files use `async def`, guidelines.md says "all handlers are sync"
   - Action: guidelines.md updated to reflect async conventions

### MEDIUM

3. **[organization] organization.md** — New `src/notifications/` module
   - Evidence: `src/notifications/__init__.py`, `src/notifications/sender.py` added
   - Action: entry added to the directory tree

4. **[new-guideline] testing.md** — Async test fixtures pattern
   - Evidence: 4 new test files share a `conftest.py` with `@pytest_asyncio.fixture`
   - Action: `harness/testing.md` created with async testing conventions

### LOW

5. **[refactor] guidelines.md** — Error handling section duplicated in repo.harness.md
   - Action: kept in one file, cross-referenced from the other
```

The agent SHALL ask the user:

> "Which proposals would you like to apply? You can say 'all', specific numbers (1, 3, 4), or 'none'."

### 8. Apply selected proposals

WHEN the user selects proposals, the agent SHALL apply each selected proposal by type:

1. **new-guideline / update-existing** — the agent SHALL edit the target `harness/*.md` file using the `edit` tool, SHALL follow [agent-writing.md](agent-writing.md) and the document shape in [agents.template.md](agents.template.md), and SHALL match the existing document's style.
2. **new-file** — the agent SHALL create a new `harness/*.md` file with a frontmatter, following the same structure as existing files, with a kebab-case filename. See [harness.add.md](harness.add.md) for the file creation workflow.
3. **organization** — the agent SHALL update the directory tree and descriptions in `harness/organization.md`.
4. **environment** — the agent SHALL update setup, verification, tooling, dependencies, and commands in `harness/agent-setup.md` and `harness/agent-verifier.md`.
5. **security** — the agent SHALL update `harness/security.md`.
6. **refactor** — the agent SHALL restructure, merge or clean up existing content across files, preferring `edit` to preserve content.
7. **conflict** — the agent SHALL resolve the contradiction: IF the code change is intentional, THEN the agent SHALL update the harness; IF the harness is correct and the code change is a mistake, THEN the agent SHALL flag it to the user and leave the harness unchanged.

The agent SHALL prefer the `edit` tool to preserve hand-written content when editing existing files, and `write` with a frontmatter when creating new files.

### 9. Regenerate and verify the sommaire

WHEN the selected proposals are applied, the agent SHALL run `harness-verify-agents <project-root> --fix`. The command reads every frontmatter, writes the entries and verifies them; the agent SHALL NOT hand-write sommaire entries. The step is done only when the command exits 0. The agent SHALL report the result to the user.

## When to use /harness.improve vs /harness.add

- `/harness.add` — the user knows what they want to document and provides a description. The agent explores the codebase to fill in the details.
- `/harness.improve` — the user wants to discover what needs documenting based on code changes and session context. The agent starts from the git diff and the conversation history, then identifies gaps.

## Example

**User:** `/harness.improve`

**Agent:**

1. Runs `harness-changes`; the command reports current branch `feature/notifications`, base `main`, and changed files with status.
2. Reads existing harness: `harness/agent-setup.md`, `harness/agent-verifier.md`, `organization.md`, `guidelines.md`, `security.md`.
3. Reviews session context: during the conversation, the user decided to use `httpx` (not `requests`), rejected Celery in favor of RQ for background jobs, and stated that all new modules must expose a `register()` function.
4. Analyzes the changes and presents 6 proposals (2 HIGH, 2 MEDIUM, 2 LOW) using the step 7 format.
5. User selects "all".
6. Agent applies the selected proposals and runs `harness-verify-agents <project-root> --fix`; the step is done only when it exits 0.
