# /harness.add

Adds a single harness document to an existing harness by analyzing the codebase from the user's description. The agent explores the code, extracts patterns, proposes rules, and structures the knowledge into a new `harness/*.md` file.

WHEN the manifest already exists and the user wants to document a specific topic, the agent SHALL use this command and SHALL NOT regenerate the whole manifest.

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

- `harness/<topic>.md` — the new harness document. It SHALL start with a frontmatter.
- Updated `AGENTS.md` sommaire — regenerated automatically to include the new file.

## Prerequisites

- WHEN the agent creates the document or touches an existing `harness/*.md` file, the agent SHALL read [agent-writing.md](agent-writing.md).
- IF no `AGENTS.md` exists at the project root (or sub-folder), THEN the agent SHALL tell the user to run `/harness.init` first.
- IF no `harness/` directory exists, THEN the agent SHALL create it.

## Frontmatter schema

Every output file SHALL start with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema). The AGENTS.md sommaire is generated from these frontmatters.

## Workflow

### 1. Parse the user's description

The agent SHALL identify:

- **Topic** — what is the subject? (error handling, testing, API conventions, deployment, etc.)
- **Scope** — is it project-wide or specific to a namespace/directory?
- **Intent** — is the user documenting existing conventions, or proposing new rules?

IF the description is too vague to determine a topic, THEN the agent SHALL ask one clarifying question and use the codebase exploration to fill the gaps.

### 2. Read existing harness documents

The agent SHALL run:

```bash
harness-targets <project-root>
```

The command reports the existing `AGENTS.md`, its `harness/` directory and the next free `order` value. The agent SHALL read all existing `harness/*.md` files (if any) to:

- avoid duplicating content that is already documented;
- determine whether this should be a new file or an update to an existing one;
- use the next free `order` value reported by the command, or leave `order` unset to fall back to alphabetical sorting;
- match the tone and structure of existing documents.

IF the topic overlaps significantly with an existing file, THEN the agent SHALL propose updating that file instead of creating a new one. The agent SHALL create a new file only when the topic is distinct enough to warrant its own document.

### 3. Explore the codebase

Based on the user's description, the agent SHALL search for relevant patterns. The exploration strategy depends on the topic:

**Topic-driven exploration:**

- The agent SHALL use `grep` to find keywords related to the topic (e.g. `raise`, `try/except`, `logger` for error handling).
- The agent SHALL use `glob` to find files that match the topic (e.g. `test_*.py`, `*_test.py` for testing).
- The agent SHALL read 5–15 representative files to identify consistent patterns.
- The agent SHALL look at config files for tool-enforced rules related to the topic.

**Namespace-driven exploration:**

- The agent SHALL use `glob` to list files in the specified directory.
- The agent SHALL read entry points, main modules, and frequently-imported files.
- The agent SHALL identify naming conventions, architecture patterns, code patterns.

**What to look for:**

- Naming conventions (file, class, function, variable)
- Architecture patterns (layers, dependencies, design patterns)
- Code patterns (error handling, logging, validation, serialization)
- Testing patterns (structure, fixtures, mocks, assertions)
- Import conventions
- API conventions (if applicable)
- Security patterns (if applicable)

The agent SHALL extract only patterns that are **consistent across multiple files**. WHEN inconsistencies appear, the agent SHALL note them and SHALL NOT invent rules.

### 4. Structure the knowledge

The agent SHALL organize the findings into a well-structured document:

1. The agent SHALL group related patterns into sections with clear headings.
2. The agent SHALL distinguish hard limits from soft guidelines:
   - Hard limits — non-negotiable rules that would break the codebase if violated (architecture invariants, security-critical rules, tool-enforced constraints)
   - Soft guidelines — should be followed but have exceptions (naming conventions, style preferences)
3. The agent SHALL wrap hard limits in `<HARD LIMIT>` blocks for visibility.
4. The agent SHALL include brief code examples only when a pattern is non-obvious.
5. The agent SHALL remove sections with no findings to keep the document lean.

### 5. Determine the filename

The agent SHALL choose a filename based on the topic:

- kebab-case: `error-handling.md`, `api-conventions.md`, `testing.md`
- namespace-specific topic: `repo.harness.<namespace>.md`
- process topic: `deployment.md`, `migration.md`
- WHEN the topic overlaps with an existing file, the agent SHALL update that file instead.

The agent SHALL check that the filename does not conflict with an existing `harness/*.md` file.

### 6. Draft the document

The agent SHALL write the file with a frontmatter, followed by the H1 heading (using the `title`) and the structured content:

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

- The document SHALL start with a frontmatter — `title` and `description` are required.
- Each section SHALL describe patterns found, then optionally wrap non-negotiable rules in `<HARD LIMIT>` blocks.
- A section SHALL include a `<HARD LIMIT>` block only when a rule is truly inviolable.
- The agent SHALL keep descriptions concise and include brief code examples only when a pattern is non-obvious.
- The agent SHALL remove sections that have no findings.

### 7. Present and confirm

The agent SHALL show the draft document to the user and ask:

> "Here is the proposed `harness/<filename>.md`. Does this look right? Anything to add, remove or change?"

The agent SHALL wait for confirmation before writing.

### 8. Write the file and regenerate the sommaire

WHEN the user confirms, the agent SHALL write the file and run `harness-verify-agents <project-root> --fix`. The command reads every frontmatter, writes the entries and verifies them; the agent SHALL NOT hand-write sommaire entries, and the step is done only when the command exits 0. The agent SHALL report the file path created and the result to the user.

## Example

**User:** `/harness.add error handling patterns across the API layer`

**Agent:**

1. Reads existing `harness/*.md` files — finds `technology.md`, `organization.md`, `guidelines.md`. No error-handling document exists yet.
2. Runs `harness-targets` and reads the next free `order` value.
3. Searches the codebase for error handling patterns:
   - `grep` for `try/except`, `raise`, `HTTPException` in `src/api/`
   - Reads 8 representative API handler files
   - Finds consistent patterns: custom exception classes, error response format, logging on errors
4. Drafts `harness/error-handling.md`:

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

5. Presents the draft to the user for confirmation.
6. Writes the file and runs `harness-verify-agents <project-root> --fix` to regenerate and verify the AGENTS.md sommaire.
