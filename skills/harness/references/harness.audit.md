# /harness.audit

Check how well the repository complies with the rules documented in its harness — `AGENTS.md` and the `harness/*.md` files. For each guideline it reports a **X/total** pass rate, and for every non-compliant area it proposes an **improvement plan** (add a CI check, fix all occurrences, etc.).

This is the audit counterpart of `/harness.init` (which author) and `/harness.improve` (which discovers what to document). `/harness.audit` assumes the harness is complete and checks whether the code actually respects it.

## Arguments

- `[scope]` — optional. What to audit:
  - `sommaire` — audit only the AGENTS.md sommaire vs the `harness/*.md` frontmatters (structural integrity)
  - `repo` (default) — audit the whole repository: structure, plus every machine-checkable guideline, plus sampled read of representative files
  - `guidelines` — audit only the guideline documents (`harness/guidelines.md`, `hard-limits.md`, any `*.harness.md`) against the code
  - `all` — structural + full code audit (most thorough, slowest)

When omitted, default to `repo`.

## Output

- Per-guideline pass rate **`X/total`** and a global **`X/total`** for the repository
- For each guideline: a checklist of the checks performed, what passed/failed, with evidence (file:line)
- An **improvement plan** per non-compliant guideline, ordered by impact:
  - add a CI/test check to enforce the guideline automatically
  - fix all existing occurrences
  - split or clarify the guideline if it cannot be measured
- A final recommendation

## Prerequisites

- An `AGENTS.md` must exist at the project root (or sub-folder). If it does not, tell the user to run `/harness.init` first and stop.
- A `harness/` directory should exist. If it does not, tell the user.
- The repository should be a git repository (helps identify the base, scope, and blame).

## Core principle

Not every guideline can be checked by machine. Harness content is a mix of:

- **Machine-checkable rules** — directory must exist, file must exist, a config key must be present, an explicit hard limit (never use X, always name Y), CI runs Z.
- **Narrative rules** — architecture principles, design charter, "prefer this pattern". These cannot be counted exactly; audit them **by sampling** representative files and reasoning, then report the sample coverage rather than an exact count.

For every guideline you must **explicitly mark its checkable type** (`exact` or `sample`) — never present a guessed number as an exact one.

## Workflow

### 1. Load the guidelines

1. Read `AGENTS.md` — build the list of documented topics (sommaire) and any inline hard limits.
2. Read all `harness/*.md` files. For each, extract:
   - the document title and frontmatter
   - every **rule** (bullet, `<HARD LIMIT>` block, "must"/"never"/"always" statements)
   - every **organization** statement (directory tree, module boundaries, entry points)
   - every **technology** statement (commands, tooling, pinned versions)
3. Normalize the rules into a checklist. Group rules that share a topic into one **guideline** with multiple **checks**.

If no rules at all are found in the harness documents, report an audit score of `0/1` with a recommendation to run `/harness.init`.

### 2. Audit structure (always)

Verify the mechanical integrity of the harness:

- `AGENTS.md` exists at the root, has the `<!-- AUTO-GENERATED -->` marker.
- Every `harness/*.md` has valid frontmatter (`title`, `description` ≤ 100 chars, optional `order`).
- Every `harness/*.md` has a sommaire entry matching its frontmatter description.
- The sommaire is sorted by `order` then alphabetically.
- Every sommaire entry points to an existing file.

If the `harness-verify-agents` CLI is installed, run it instead:

```bash
harness-verify-agents [PROJECT_ROOT]
```

This yields a **structural score** `X/total`. These are always `exact`.

### 3. Audit organization

For each organization statement in the harness:

- **Directory/module exists** — `glob`/`ls` the declared path. `exact`.
- **Entry points exist** — check the declared entry files/scripts exist. `exact`.
- **Boundary respected** — e.g. "no imports from module A in module B" — resolve with targeted `grep` across the boundary. Mark `exact` if deterministic, else `sample`.
- **Naming of directories** — check declared names match. `exact`.

If the harness does not document organization, mark this section `N/A` (skipped, contribute 0 to the denominator) rather than failing it.

### 4. Audit technology

For each technology statement:

- **Commands runnable** — verify the documented build/test/lint commands exist and succeed where cheap (e.g. `--version`, a config parse). Do not run long builds unless asked.
- **Tooling present** — `pyproject.toml`, `package.json`, `Makefile`, CI workflow present with the declared tool. `exact`.
- **Pinned versions** — runtime version files (`.tool-versions`, `.python-version`, `.nvmrc`) match the declared version. `exact`.
- **Dependency declared** — a documented dependency is present in the lock/config file. `exact`.

### 5. Audit guidelines

For each guideline (architecture rules, hard limits, per-namespace rules, security rules):

- If it is **machine-checkable** (explicit hard limit, naming pattern, forbidden construct, required file/label), check it exhaustively with `grep`/`glob`/`read` and report an **exact** `X/total` with evidence.
- If it is **narrative**, sample 5–15 representative files across the affected namespace (or the whole repo for global rules), evaluate each sampled file against the rule, and report a **sample** `X/total` — naming the files seen, not claiming to cover the whole tree.

For hard limits in `<HARD LIMIT>` blocks, be strict: a single violation fails that check.

### 6. Compute the scores

For each guideline, produce:

| Guideline | Checkable type | Pass | Total | Rate |
|-----------|----------------|------|-------|------|
| Structure (sommaire) | exact | 8 | 10 | 80% |
| Organization | exact | 3 | 3 | 100% |
| Naming conventions | sample | 11 | 15 | 73% |

Global score:

```
global = sum(pass across all guidelines) / sum(total across all guidelines)
```

N/A sections contribute nothing to either numerator or denominator. State clearly that the global score is a blend of exact and sampled checks.

### 7. Propose improvement plans

For every guideline below 100%, produce an improvement plan ordered by impact. Each plan should include **concrete, actionable remediation steps**, e.g.:

- **Add a CI check** — a lint rule, a test, or a script that fails the pipeline when the guideline is violated (reference `harness-verify-agents`, a pre-commit hook, a unit test that inspects the tree).
- **Fix all occurrences** — enumerate the offending `file:line` list and the fix pattern.
- **Clarify the guideline** — if the rule cannot be measured, propose rewording it so it becomes checkable, or demote it to an explicit "advisory".
- **Prioritize** — mark each step `HIGH`/`MEDIUM`/`LOW` by impact and effort.

### 8. Present the report

Present the full report to the user:

```
## Harness audit report

Audit: repo · 42 files · base <branch>

### Global score
**31/38 (82%)**  —  exact 20/24 · sample 11/14 · structural pass

### Guidelines
| # | Guideline | Type | Scope | Pass | Total | Rate | Status |
|---|-----------|------|-------|------|-------|------|--------|
| 1 | Structural integrity | exact | repo | 8 | 10 | 80% | WARN |
| 2 | organization.md layout | exact | repo | 3 | 3 | 100% | PASS |
| 3 | Naming conventions | sample | src/ | 11 | 15 | 73% | WARN |
| 4 | Hard limit: no raw SQL | exact | src/repo | 2 | 2 | 100% | PASS |

### Failed checks
- **3. Naming** — `src/api/handler.py:44` uses `def GetUser` (expected `get_user`)
  ...

### Improvement plans
**HIGH** — 3. Naming conventions (73%)
1. Add CI check: `ruff` + a naming lint rule in `pyproject.toml`; add `.pre-commit` hook.
2. Fix all occurrences: 4 files `handler.py`,`client.py`... rename to snake_case.
3. Clarify: make the exception to acronyms explicit (e.g. `API` allowed).

### Recommendation
3 guidelines below 100%. Apply the HIGH plans first.
```

## Manual action, not a CI gate

This is a **manual action** — it produces a report for the user to read and act on, it is not a CI gate. No exit status or threshold is applied.

After presenting the report, offer to start remediation:

> "Want me to apply the HIGH-priority improvement plans now?"

## When to use

- The user wants to know **how compliant** the repo is with its documented rules.
- Before a release or PR, as a manual pre-flight check.
- After `/harness.init` or `/harness.add` to verify the authored rules hold against real code.

## When NOT to use

- To *author* or *improve* the harness itself — use `/harness.init`, `/harness.add`, or `/harness.improve`.
- When the goal is only to verify the sommaire/layout — a structural check; the `harness-verify-agents` CLI alone may suffice.

## Example

**User:** `/harness.audit all`

**Agent:**

1. Reads `AGENTS.md` + `harness/*.md` — extracts a sommaire, 3 organization entries, 4 technology statements, 6 guideline rules (2 hard limits, 4 narrative).
2. Runs `harness-verify-agents` → structural check passes 8/8.
3. Verifies directories `src/`, `apps/web/`, `tests/` exist → 3/3. Confirms `src/main.py` entry point exists.
4. Checks `pyproject.toml` declares `ruff`, `pytest`, `uv` → 3/3. Verifies commands run.
5. Samples 12 files in `src/` for naming conventions → 11/12 follow snake_case (`handler.py:44` is the exception). Hard limits on raw SQL → passes 2/2 (grep for `cursor.execute` in `src/repo`).
6. Computes global score `27/30 (90%)`, structural 8/8.
7. Improvement plan for naming: add ruff naming rules + fix `handler.py`.
8. Presents the report, then offers to apply the HIGH-priority plans.
