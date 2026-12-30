# /harness.improve

Scan code changes (branch diff, uncommitted changes) and the current agent session to propose harness improvements — new guidelines, updated organization, technology changes, content refactoring, or conflict resolution.

Use this when the user has made code changes and wants to check whether the harness should be updated to reflect them. Unlike `/harness.add` which starts from a user description, `/harness.improve` starts from the actual git diff and the session context — what was discussed, decided, and established during the conversation.

## Arguments

- `[scope]` — optional. What changes to analyze:
  - `branch` (default) — committed changes on the current branch vs base branch, plus uncommitted changes
  - `session` — uncommitted changes only (staged + unstaged + untracked files)
  - `<ref>..<ref>` — a custom git revision range (e.g. `HEAD~5..HEAD`)

  When omitted, auto-detect: if on a feature branch (not main/master), use `branch`; if on the base branch, use `session`.

## Output

- A set of proposals presented to the user, grouped by priority
- After confirmation: updated/created `harness/*.md` files + regenerated AGENTS.md sommaire

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before editing any existing `harness/*.md` file.
- An `AGENTS.md` must exist at the project root (or sub-folder). If it does not, tell the user to run `/harness.init` first.
- The repository must be a git repository. If it is not, tell the user.
- If no changes are detected, tell the user and stop.

## Workflow

### 1. Detect git context

Determine the current git state by running:

- **Current branch**: `git branch --show-current`
- **Base branch**: try `main`, then `master`, then `origin/main`, then `origin/master` — use `git rev-parse --verify <ref>` to check each
- **Uncommitted changes**: `git status --porcelain`
- **Untracked files**: `git ls-files --others --exclude-standard`

Determine the scope:

- If the user provided a scope argument, use it.
- If not, and the current branch is not the base branch → use `branch`
- If on the base branch → use `session`
- If on the base branch and no uncommitted changes → look at recent commits via `git log --oneline -10` and ask the user which commits to analyze

### 2. Gather the changed files

Get a file-level overview before reading diffs. Use `--name-status` to get the status (A/M/D/R) for each file.

**For `branch` scope:**

```bash
# Merge base (fork point)
merge_base=$(git merge-base <base> HEAD)

# Changed files (committed + uncommitted since fork point)
git diff $merge_base --name-status

# Untracked files
git ls-files --others --exclude-standard
```

**For `session` scope:**

```bash
# Uncommitted changes (staged + unstaged)
git diff HEAD --name-status

# Untracked files
git ls-files --others --exclude-standard
```

**For a custom range `<ref>..<ref>`:**

```bash
git diff <ref>..<ref> --name-status
```

If no files are changed, tell the user and stop.

For large diffs (50+ files), work at the file level first. Read specific files that are likely to reveal patterns — do not attempt to read the entire diff at once.

### 3. Categorize changed files

Group the changed files by type to guide the analysis:

| Category | What to look for |
|----------|-----------------|
| Config files | `pyproject.toml`, `package.json`, `Makefile`, `ruff.toml`, `.pre-commit-config.yaml`, `Dockerfile`, `docker-compose.yml` |
| New directories/modules | Any `A` status files in new directories — signals structural changes |
| Source code | New patterns, conventions, architectural changes |
| Test files | Testing conventions, fixtures, naming patterns |
| CI/CD files | `.github/workflows/*`, `bitbucket-pipelines.yml` — build/deploy changes |
| Harness files | `AGENTS.md`, `harness/*.md` — already-documented changes |
| Documentation | `README.md`, `*.md` — usually not harness-relevant |

### 4. Read existing harness

Read all existing harness content to understand what is already documented:

1. Read `AGENTS.md`
2. Read all `harness/*.md` files
3. Build a map of:
   - What technology is documented (tools, dependencies, commands)
   - What organization is documented (directory tree, module boundaries)
   - What guidelines are documented (architecture rules, conventions, hard limits)
   - What security rules are documented

This map is used to identify gaps: things in the diff that are not yet in the harness, and things in the harness that are now outdated.

### 5. Read session context

Review the current agent session (conversation history) to extract context that is not visible in the git diff alone. The git diff shows WHAT changed; the session shows WHY it changed and what rules, conventions, or decisions were established during the conversation.

Look for:

- **Decisions**: architecture decisions, tool choices, naming conventions agreed upon during the session (e.g. "we decided to use httpx instead of requests", "we're naming all async handlers with an `Async` suffix")
- **Rules**: hard limits or guidelines discussed but not yet documented (e.g. "never use raw SQL outside of the repository layer", "all new endpoints must have integration tests")
- **Context**: rationale behind changes — why a migration happened, why a pattern was chosen, what trade-off was made (e.g. "migrating from pip to uv because uv resolves faster", "new notifications module replaces the deprecated email service")
- **Established patterns**: code patterns that were discussed and applied during the session — may not yet be consistent across the codebase but are now the intended convention
- **Rejected approaches**: things the user explicitly rejected — valuable to encode as "do not" rules (e.g. "we're not using Celery, we chose RQ instead")
- **User preferences**: how the user wants things done going forward (e.g. "prefer dataclasses over Pydantic for internal models")

Some of these may not be visible in the git diff at all — they were discussed but apply to future work. Include them as proposals with evidence cited from the session (quote the relevant part of the conversation).

If the session has no conversation history (e.g. running as a subagent with a fresh context), skip this step.

### 6. Analyze changes for harness gaps

Examine the changed files to identify harness-relevant changes. Read specific files that are likely to reveal patterns — use `git diff <ref> -- <path>` for individual files when you need to see what changed, and `read` for new files.

**Technology changes:**

- New/modified config files → new dependencies, new tools, changed build commands
- New linter/formatter config → new hard limits (see [hard-limits.md](hard-limits.md) for keys to scan)
- New CI steps → new build/test/deploy commands
- Changed runtime version → update technology.md
- Deleted config files → tool removed, update technology.md

**Organization changes:**

- New directories or modules → update organization.md directory tree
- Renamed/moved directories → update organization.md paths
- Deleted directories → remove from organization.md
- New entry points → add to organization.md

**Guideline changes:**

Read 5–15 representative changed/new source files and look for:

- New naming conventions (file, class, function, variable)
- New architectural patterns (layers, dependencies, design patterns)
- New code patterns (error handling, logging, validation, serialization)
- New testing patterns (structure, fixtures, mocks, naming)
- New import conventions

Only extract patterns that are **consistent across multiple changed files**. A single file does not establish a convention — note it but do not propose a guideline unless the pattern appears in at least 3 files or is clearly intentional.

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

**Session-derived insights (from step 5):**

- Decisions or rules discussed in the session that are not yet in the harness but should be (e.g. a new convention was agreed upon, a tool migration was decided)
- Rationale for changes that should be captured as context in the harness (e.g. "we migrated to uv because..." belongs in technology.md as a note)
- Rejected approaches that should be documented as "do not" rules
- Patterns that were established during the session but may not yet be visible in enough files to trigger a diff-based proposal — the session context lowers the evidence threshold because the intent is confirmed by the conversation
- Cross-reference: if a session decision aligns with a pattern found in the diff, strengthen the proposal's priority — the intent is confirmed by both code and conversation

### 7. Generate proposals

For each finding, create a structured proposal:

| Field | Description |
|-------|-------------|
| **#** | Sequential number |
| **Priority** | `HIGH` — correctness-breaking or contradicts existing docs · `MEDIUM` — improves agent effectiveness · `LOW` — nice-to-have |
| **Type** | `new-guideline` · `update-existing` · `new-file` · `organization` · `technology` · `security` · `refactor` · `conflict` |
| **Target** | Which `harness/*.md` file(s) are affected |
| **Summary** | One-line description |
| **Evidence** | Which files/changes in the diff and/or which session decisions support this proposal. Cite both when available. |
| **Action** | What to add/change in the harness |

### 8. Present proposals

Present all proposals grouped by priority (HIGH first). Use this format:

```
## Harness improvement proposals

I analyzed N changed files and found M proposals.

### HIGH

1. **[update-existing] technology.md** — Migration from pip to uv
   - Evidence: `pyproject.toml` modified — `[tool.uv]` section added, `requirements.txt` deleted
   - Action: Replace pip commands with uv commands in technology.md

2. **[conflict] guidelines.md** — New async pattern contradicts documented sync-only convention
   - Evidence: 5 new files use `async def`, guidelines.md says "all handlers are sync"
   - Action: Update guidelines.md to reflect async conventions

### MEDIUM

3. **[organization] organization.md** — New `src/notifications/` module
   - Evidence: `src/notifications/__init__.py`, `src/notifications/sender.py` added
   - Action: Add entry to the directory tree

4. **[new-guideline] testing.md** — Async test fixtures pattern
   - Evidence: 4 new test files share a `conftest.py` with `@pytest_asyncio.fixture`
   - Action: Create `harness/testing.md` with async testing conventions

### LOW

5. **[refactor] guidelines.md** — Error handling section duplicated in repo.harness.md
   - Action: Keep in one file, cross-reference from the other
```

Ask the user:

> "Which proposals would you like to apply? You can say 'all', specific numbers (1, 3, 4), or 'none'."

### 9. Apply selected proposals

For each selected proposal:

1. **new-guideline / update-existing** — edit the target `harness/*.md` file using the `edit` tool. Follow [agent-writing.md](agent-writing.md) and the document shape in [agents.template.md](agents.template.md); match the existing document's style.
2. **new-file** — create a new `harness/*.md` file with a frontmatter, following the same structure as existing files. Pick a kebab-case filename and an appropriate `order` value. See [harness.add.md](harness.add.md) for the file creation workflow.
3. **organization** — update the directory tree and descriptions in `harness/organization.md`.
4. **technology** — update tooling, dependencies, and commands in `harness/technology.md`.
5. **security** — update `harness/security.md`.
6. **refactor** — restructure, merge, or clean up existing content across files. Prefer `edit` to preserve content.
7. **conflict** — resolve the contradiction. If the code change is intentional, update the harness. If the harness is correct and the code change is a mistake, flag it to the user and do not change the harness.

When editing existing files, prefer the `edit` tool to preserve hand-written content. When creating new files, use `write` with a frontmatter.

### 10. Regenerate AGENTS.md sommaire

After applying all selected proposals, regenerate the sommaire:

```bash
harness-verify-agents <project-root> --fix
```

The command reads every frontmatter and writes the entries; never hand-write sommaire entries.

### 11. Verify

```bash
harness-verify-agents <project-root> --quiet
```

Done only when it exits 0. Report the result to the user.

## When to use /harness.improve vs /harness.add

- `/harness.add` — the user knows what they want to document and provides a description. The agent explores the codebase to fill in the details.
- `/harness.improve` — the user wants to discover what needs documenting based on code changes and session context. The agent starts from the git diff and the conversation history, then identifies gaps.

## Example

**User:** `/harness.improve`

**Agent:**

1. Detects current branch is `feature/notifications`, base is `main`.
2. Gathers changed files: `git diff $(git merge-base main HEAD) --name-status` → 12 modified, 3 new, 1 deleted.
3. Reads existing harness: `technology.md`, `organization.md`, `guidelines.md`, `security.md`.
4. Reviews session context: during the conversation, the user decided to use `httpx` (not `requests`), rejected Celery in favor of RQ for background jobs, and stated that all new modules must expose a `register()` function.
5. Analyzes the changes and presents 6 proposals (2 HIGH, 2 MEDIUM, 2 LOW) using the step 8 format.
6. User selects "all".
7. Agent applies the selected proposals, regenerates the sommaire (`--fix`), and verifies (`--quiet`).
