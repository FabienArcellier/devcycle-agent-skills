# /harness.audit.compress

Walks the entire harness (`AGENTS.md` + `harness/*.md`) to lighten it as much as possible and reduce the size it occupies in the model's context.

The agent SHALL classify each documented rule/decision as `inferable standard` or `project-specific` (see [Core principle](#core-principle)); only inferable standards are candidates for removal or compression.

**This command modifies nothing.** It only produces a report.

## Arguments

- `[scope]` — optional. What to review:
  - `repo` (default) — walk the whole `AGENTS.md` + `harness/*.md`
  - `AGENTS.md` — review only the root sommaire
  - `<file>` — review only a specific harness document

WHEN the scope is omitted, the agent SHALL default to `repo`.

## Output

The agent SHALL produce a report listing **up to 10 changes**, ordered by impact (largest context savings first), with for each item:

- **#** — sequential number
- **Priority** — `HIGH` / `MEDIUM` / `LOW` (impact on context size)
- **Target file** — which `harness/*.md` or `AGENTS.md`
- **Decision** — the content concerned
- **Classification** — `inferable standard` (remove/compress) or `project-specific` (keep)
- **Estimated savings** — number of lines / tokens freed
- **Proposed action** — remove, compress (concise rewrite), or keep (with justification)

The report ends with a short summary and a question: "Do you want to apply some of these changes?" — without any modification being made at this stage.

## Prerequisites

- IF no `AGENTS.md` exists at the root (or subdirectory), THEN the agent SHALL ask the user to run `/harness.init` first and stop.
- IF no `harness/` directory exists, THEN the agent SHALL report it.
- The agent SHALL keep this command **read-only**: no file modification.

## Core principle

The harness is a **lean sommaire** that points to detailed documents. It contains only what an agent **cannot infer** on its own. Compression consists of removing what the model already knows, strictly keeping what is project-specific.

Two classes:

- **Inferable standard** — a rule the model already knows: naming of a known ecosystem (Python snake_case, Go, JS), generic structure (`src/`, `tests/`, `README.md`), a standard command (`pytest`, `npm run test`), anything redundant with the repo's config files. → remove or compress.
- **Project-specific** — a choice the agent cannot guess: specific architecture rule, proprietary naming, project-imposed limit, design decision, non-trivial library choice, deployment conventions, internal processes. → keep.

## Workflow

### 1. Load the harness

1. The agent SHALL read `AGENTS.md` — the sommaire and inline rules.
2. The agent SHALL read all `harness/*.md` — every title, frontmatter, rule, structure, technology.
3. The agent SHALL note each **documented element** (bullets, `<HARD LIMIT>` blocks, "must"/"never"/"always" statements, trees, commands).

### 2. Classify each element

The agent SHALL apply the two classes from [Core principle](#core-principle) to every documented element. WHEN in doubt, the agent SHALL lean toward `project-specific` (removal must be safe).

### 3. Evaluate savings

The agent SHALL estimate the number of lines and token impact of each proposed removal/compression. The `harness/*.md` files are only loaded on demand, but the **sommaire loaded every turn** (in context) is the most expensive: the agent SHALL prioritize elements of `AGENTS.md` itself.

### 4. Select the 10 changes

The agent SHALL sort all candidates by decreasing savings and keep the **10 most profitable**. IF there are fewer than 10 candidates, THEN the agent SHALL report the actual number. Each candidate SHALL have at least one element classified `inferable standard`; otherwise the agent SHALL exclude it and SHALL NEVER remove project-specific content.

### 5. Present the report

The agent SHALL present the report in the following format:

```
## Harness compression report

Audit: repo · N elements examined · ~M lines

### Top 10 changes

| # | Prio | File | Decision | Class | Savings | Action |
|---|------|------|----------|-------|---------|--------|
| 1 | HIGH | AGENTS.md | snake_case naming rules | standard | ~12 lines | remove |
| 2 | MED | technology.md | `pytest` command | standard | ~8 lines | compress |
| ... |

### Detail
1. **[HIGH] AGENTS.md** — snake_case naming rules (inferable standard)
   - Savings: ~12 lines / ~150 tokens
   - Action: remove — the model already knows Python naming.
2. ...

### Recommendation
X elements identified as inferable standards (extensible to ~Y lines).
No modification performed.

> Do you want to apply some of these changes? (answer "no" to close, or list the numbers)
```

### 6. Modify nothing

The agent SHALL NOT modify any file; this command is read-only. IF the user wants to apply the changes, THEN the user SHALL run a separate modification command (e.g. `/harness.improve`) or do it manually.

## Can Modify

Nothing — read-only command.

## Must NOT

- The agent SHALL NOT modify `AGENTS.md` or `harness/*.md`.
- The agent SHALL NOT remove an element classified `project-specific`.
- The agent SHALL NOT present a `standard` change as if it were specific, or the reverse.
- The agent SHALL NOT propose a removable element without notable savings (unnecessary noise).

## When to use

- Before a large harness refactor, to visualize the compression effort
- To reduce the size of the context loaded by the harness (especially `AGENTS.md`)
- To avoid documenting standards the model already knows

## When NOT to use

- WHEN the goal is to modify the harness, the agent SHALL use `/harness.init`, `/harness.add`, or `/harness.improve`.
- WHEN the goal is to check guideline compliance, the agent SHALL use `/harness.audit`.
- WHEN there is no existing harness to compress, the agent SHALL NOT run this command.

## Example

**User:** `/harness.audit.compress`

**Agent:**

1. Reads `AGENTS.md` + `harness/technology.md`, `harness/organization.md`, `harness/guidelines.md`.
2. Classifies:
   - `AGENTS.md`: rule "Python files follow snake_case" → inferable standard (the model knows).
   - `guidelines.md`: "no raw SQL outside the repo layer" → project-specific (architectural choice).
   - `technology.md`: "use `pytest`" → inferable standard.
3. Estimates savings, sorts by impact.
4. Keeps the 10 most profitable changes (those classified standard).
5. Presents the report, without modifying anything.
