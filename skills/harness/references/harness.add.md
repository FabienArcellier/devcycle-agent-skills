# /harness.add

Add a single harness document to an existing harness by analyzing the codebase from the user's description. The agent explores the code, extracts patterns, proposes rules, and structures the knowledge into a new `harness/*.md` file.

Use this when the manifest already exists and the user wants to document a specific topic — not regenerate the whole manifest.

## Arguments

- `<description>` — natural-language description of what the user wants to document. Can be a topic, a rule, a namespace, or a combination.

  Examples:

  ```
  /harness.add error handling patterns across the API layer
  /harness.add how we structure tests — fixtures, mocks, naming
  /harness.add conventions for the ansible roles/ directory
  /harness.add deployment process and rollback rules
  ```

## Output

- `harness/<topic>.md` — the new harness document. Must start with a frontmatter.
- Updated `AGENTS.md` sommaire — regenerated automatically to include the new file.

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before creating the document or touching an existing `harness/*.md` file.
- An `AGENTS.md` must exist at the project root (or sub-folder). If it does not exist, tell the user to run `/harness.init` first.
- A `harness/` directory should exist. If it does not, create it.

## Frontmatter schema

Every output file starts with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema). The AGENTS.md sommaire is generated from these frontmatters.

## Workflow

### 1. Parse the user's description

Understand what the user wants to document. Identify:

- **Topic** — what is the subject? (error handling, testing, API conventions, deployment, etc.)
- **Scope** — is it project-wide or specific to a namespace/directory?
- **Intent** — is the user documenting existing conventions, or proposing new rules?

If the description is too vague to determine a topic, ask one clarifying question; use the codebase exploration to fill the gaps.

### 2. Read existing harness documents

Read all existing `harness/*.md` files (if any) to:

- Avoid duplicating content that is already documented
- Determine whether this should be a new file or an update to an existing one
- Find the right `order` value — look at what order values are already used and pick the next available, or leave it unset to fall back to alphabetical sorting
- Match the tone and structure of existing documents

If the topic overlaps significantly with an existing file, propose updating that file instead of creating a new one. Only create a new file if the topic is distinct enough to warrant its own document.

### 3. Explore the codebase

Based on the user's description, search for relevant patterns. The exploration strategy depends on the topic:

**Topic-driven exploration:**

- Use `grep` to find keywords related to the topic (e.g. `raise`, `try/except`, `logger` for error handling)
- Use `glob` to find files that match the topic (e.g. `test_*.py`, `*_test.py` for testing)
- Read 5–15 representative files to identify consistent patterns
- Look at config files for tool-enforced rules related to the topic

**Namespace-driven exploration:**

- Use `glob` to list files in the specified directory
- Read entry points, main modules, and frequently-imported files
- Identify naming conventions, architecture patterns, code patterns

**What to look for:**

- Naming conventions (file, class, function, variable)
- Architecture patterns (layers, dependencies, design patterns)
- Code patterns (error handling, logging, validation, serialization)
- Testing patterns (structure, fixtures, mocks, assertions)
- Import conventions
- API conventions (if applicable)
- Security patterns (if applicable)

Only extract patterns that are **consistent across multiple files**. Inconsistencies reveal either contextual rules or the absence of a guideline — note them but do not invent rules.

### 4. Structure the knowledge

Organize the findings into a well-structured document:

1. **Group related patterns into sections** with clear headings
2. **Distinguish hard limits from soft guidelines:**
   - Hard limits — non-negotiable rules that would break the codebase if violated (architecture invariants, security-critical rules, tool-enforced constraints)
   - Soft guidelines — should be followed but have exceptions (naming conventions, style preferences)
3. **Wrap hard limits in `<HARD LIMIT>` blocks** for visibility
4. **Include brief code examples** only when a pattern is non-obvious
5. **Remove sections with no findings** — keep the document lean

### 5. Determine the filename

Choose a filename based on the topic:

- Use kebab-case: `error-handling.md`, `api-conventions.md`, `testing.md`
- If the topic is namespace-specific: `repo.harness.<namespace>.md`
- If the topic is a process: `deployment.md`, `migration.md`
- If the topic overlaps with an existing file, update that file instead

Check that the filename does not conflict with an existing `harness/*.md` file.

### 6. Draft the document

Write the file with a frontmatter, followed by the H1 heading (using the `title`) and the structured content:

```markdown
---
title: <Topic>
description: <one-line summary for the sommaire>
order: <integer, optional>
---

# <Topic>

<one-sentence introduction>

## <Section 1>

<description of patterns found>

<HARD LIMIT>
- <non-negotiable rule>
</HARD LIMIT>

## <Section 2>

<description of patterns found>
```

Rules for writing:

- Start with a frontmatter — `title` and `description` are required
- Each section describes patterns found, then optionally wraps non-negotiable rules in `<HARD LIMIT>` blocks
- Not every section needs a `<HARD LIMIT>` block — only include one when a rule is truly inviolable
- Keep descriptions concise; let the rules speak for themselves
- Include brief code examples only when a pattern is non-obvious
- Remove sections that have no findings

### 7. Present and confirm

Show the draft document to the user and ask:

> "Here is the proposed `harness/<filename>.md`. Does this look right? Anything to add, remove or change?"

Wait for confirmation before writing.

### 8. Write the file and regenerate the sommaire

Write the file, then regenerate the sommaire:

```bash
harness-verify-agents <project-root> --fix
```

The command reads every frontmatter and writes the entries; never hand-write sommaire entries. Report the file path created.

### 9. Verify

```bash
harness-verify-agents <project-root> --quiet
```

Done only when it exits 0. Report the result to the user.

## Example

**User:** `/harness.add error handling patterns across the API layer`

**Agent:**

1. Reads existing `harness/*.md` files — finds `technology.md`, `organization.md`, `guidelines.md`. No error-handling document exists yet.
2. Searches the codebase for error handling patterns:
   - `grep` for `try/except`, `raise`, `HTTPException` in `src/api/`
   - Reads 8 representative API handler files
   - Finds consistent patterns: custom exception classes, error response format, logging on errors
3. Drafts `harness/error-handling.md`:

```markdown
---
title: Error Handling
description: Error handling conventions, exception hierarchy, and response format
order: 6
---

# Error Handling

Conventions for handling errors across the API layer, extracted from existing code.

## Exception Hierarchy

All API errors inherit from `APIError`. Domain errors are mapped to HTTP status codes
via a handler in `src/api/middleware/errors.py`.

<HARD LIMIT>
- Never raise raw `HTTPException` in handlers — use the custom exception hierarchy
- All exceptions must include a machine-readable error code
</HARD LIMIT>

## Error Response Format

Errors return a consistent JSON structure:

    {"error": {"code": "VALIDATION_FAILED", "message": "...", "details": {...}}}

<HARD LIMIT>
- Error responses must never include stack traces in production
</HARD LIMIT>

## Logging

All caught exceptions are logged at `WARNING` level with the request ID.
Unhandled exceptions are logged at `ERROR` level.
```

4. Regenerates the AGENTS.md sommaire to include the new file.
5. Presents the draft to the user for confirmation.
