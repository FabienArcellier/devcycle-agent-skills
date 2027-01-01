# /harness.audit

Checks how well the repository complies with the rules documented in its harness — `AGENTS.md` and the `harness/*.md` files. For each guideline it reports a **X/total** pass rate, and for every non-compliant area it proposes an **improvement plan** (add a CI check, fix all occurrences, etc.).

This is the audit counterpart of `/harness.init` (which author) and `/harness.improve` (which discovers what to document). `/harness.audit` assumes the harness is complete and checks whether the code actually respects it.

## Arguments

- `[scope]` — optional. What to audit:
  - `sommaire` — audit only the AGENTS.md sommaire vs the `harness/*.md` frontmatters (structural integrity)
  - `repo` (default) — audit the whole repository: structure, plus every machine-checkable guideline, plus sampled read of representative files
  - `guidelines` — audit only the guideline documents (`harness/guidelines.md`, `hard-limits.md`, any `*.harness.md`) against the code
  - `all` — structural + full code audit (most thorough, slowest)
  - `weight [model]` — find the harness sentences that the target model does not need, starting with the size-flagged documents; follow [harness.audit.weight.md](harness.audit.weight.md). This scope is explicit, starts agents and costs more; neither `repo` nor `all` runs it.

WHEN the scope is omitted, the agent SHALL default to `repo`.
WHEN the scope is `weight`, the agent SHALL follow [harness.audit.weight.md](harness.audit.weight.md) instead of sections 1 to 8.
WHEN the scope is `repo` or `all`, the agent SHALL NOT run the `weight` scope.

## Output

- Per-guideline pass rate **`X/total`** and a global **`X/total`** for the repository
- For each guideline: a checklist of the checks performed, what passed/failed, with evidence (file:line)
- An **improvement plan** per non-compliant guideline, ordered by impact:
  - a CI/test check enforcing the guideline automatically
  - a fix for all existing occurrences
  - a split or clarification of the guideline if it cannot be measured
- A final recommendation

## Prerequisites

- IF no `AGENTS.md` exists at the project root (or sub-folder), THEN the agent SHALL tell the user to run `/harness.init` first and stop.
- WHEN a target has no `harness/` directory, the agent SHALL list it as `not audited: no harness/ directory` and SHALL NOT stop the audit.
- A git repository helps identify the base, scope, and blame.

## Core principle

Not every guideline can be checked by machine. Harness content is a mix of:

- **Machine-checkable rules** — directory must exist, file must exist, a config key must be present, an explicit hard limit (never use X, always name Y), CI runs Z.
- **Narrative rules** — architecture principles, design charter, "prefer this pattern". These cannot be counted exactly; the agent SHALL audit them **by sampling** representative files and reasoning, then report the sample coverage rather than an exact count.

The agent SHALL **explicitly mark every guideline's checkable type** (`exact` or `sample`) and SHALL NEVER present a guessed number as an exact one.

## Workflow

### 0. Discover targets

WHEN an audit starts, whatever its scope, the agent SHALL run `harness-targets [PROJECT_ROOT]` before loading the guidelines, then SHALL audit each target that has a `harness/` directory against its own documents.

IF `harness-targets` is not installed, THEN the agent SHALL search manually for every `AGENTS.md` under the project root, outside dependency and build directories, and SHALL check each one for a sibling `harness/` directory.

WHEN a target is not audited, the agent SHALL list it as "not audited" with its reason.

WHEN a target has `harness_exists: false`, the agent SHALL list it as "not audited: no harness/ directory", SHALL keep it out of the scores, and SHALL propose its migration with `/harness.init` in the improvement plans.

IF no target has a `harness/` directory, THEN the agent SHALL report no score and SHALL still list each target and propose its migration.

### 1. Load the guidelines

1. The agent SHALL read `AGENTS.md`, building the list of documented topics (sommaire) and any inline hard limits.
2. The agent SHALL read all `harness/*.md` files and, for each, extract:
   - the document title and frontmatter
   - every **rule** (bullet, `<HARD LIMIT>` block, "must"/"never"/"always" statements)
   - every **organization** statement (directory tree, module boundaries, entry points)
   - every **environment** statement (setup, verification, commands, tooling, pinned versions)
3. The agent SHALL normalize the rules into a checklist and group rules that share a topic into one **guideline** with multiple **checks**.

IF no rules at all are found in the harness documents of the audited targets, THEN the agent SHALL report an audit score of `0/1` with a recommendation to run `/harness.init`.

### Deprecated and missing documents

WHEN the target holds `harness/technology.md`, the agent SHALL report it as deprecated and SHALL link [migrate-technology.md](migrate-technology.md) as its migration. The agent SHALL change nothing before the user accepts.

WHEN `harness/agent-setup.md` or `harness/agent-verifier.md` is missing, the agent SHALL list it as an improvement plan, outside the scores.

### 2. Audit structure (always)

The agent SHALL verify the mechanical integrity of the harness:

- `AGENTS.md` exists at the root, has the `<!-- AUTO-GENERATED -->` marker.
- Every `harness/*.md` has valid frontmatter (`title`, `description` ≤ 100 chars).
- Every `harness/*.md` has a sommaire entry matching its frontmatter description.
- The sommaire is sorted by filename.
- Every sommaire entry points to an existing file.

WHEN the `harness-verify-agents` CLI is installed, the agent SHALL run `harness-verify-agents <target root>` for each audited target instead.

WHEN the CLI is not installed, the agent SHALL check the listed conditions manually and count each one.

The CLI also measures the harness volume in estimated tokens (`characters / 4`) against three starting budgets:

| Target | Default budget (tokens) | `harness/budgets.toml` key |
|--------|-------------------------|----------------------------|
| `AGENTS.md` | 1000 | `agents` |
| each `harness/*.md` | 1500 | `document` |
| `AGENTS.md` and `harness/*.md` together | 6000 | `total` |

A project adjusts the budgets in the optional `harness/budgets.toml`; a key missing from the file keeps its default.

WHEN `harness-verify-agents` reports a budget warning, the agent SHALL call for the `weight` scope ([harness.audit.weight.md](harness.audit.weight.md)) instead of compressing or splitting the document.

This yields a **structural score** `X/total`. These are always `exact`.

### 3. Audit organization

For each organization statement in the harness, the agent SHALL check:

- **Directory/module exists** — the declared path exists (`glob`/`ls`). `exact`.
- **Entry points exist** — the declared entry files/scripts exist. `exact`.
- **Boundary respected** — e.g. "no imports from module A in module B" — targeted `grep` across the boundary. Marked `exact` if deterministic, else `sample`.
- **Naming of directories** — the declared names match. `exact`.

IF the harness does not document organization, THEN the agent SHALL mark this section `N/A` (skipped, contribute 0 to the denominator) rather than failing it.

### 4. Audit the agent documents

For each environment statement in `harness/agent-setup.md` and `harness/agent-verifier.md`, the agent SHALL check:

- **Commands runnable** — the documented build/test/lint commands exist and succeed where cheap (e.g. `--version`, a config parse). The agent SHALL NOT run long builds unless asked.
- **Tooling present** — `pyproject.toml`, `package.json`, `Makefile`, CI workflow present with the declared tool. `exact`.
- **Pinned versions** — runtime version files (`.tool-versions`, `.python-version`, `.nvmrc`) match the declared version. `exact`.
- **Dependency declared** — a documented dependency is present in the lock/config file. `exact`.

### 5. Audit guidelines

For each guideline (architecture rules, hard limits, per-namespace rules, security rules), the agent SHALL:

- IF it is **machine-checkable** (explicit hard limit, naming pattern, forbidden construct, required file/label), THEN the agent SHALL check it exhaustively with `grep`/`glob`/`read` and report an **exact** `X/total` with evidence.
- IF it is **narrative**, THEN the agent SHALL sample 5–15 representative files across the affected namespace (or the whole repo for global rules), evaluate each sampled file against the rule, and report a **sample** `X/total` — naming the files seen, not claiming to cover the whole tree.

For hard limits in `<HARD LIMIT>` blocks, the agent SHALL be strict: a single violation fails that check.

### 6. Compute the scores

For each guideline, the agent SHALL produce:

| Guideline | Checkable type | Pass | Total | Rate |
|-----------|----------------|------|-------|------|
| Structure (sommaire) | exact | 8 | 10 | 80% |
| Organization | exact | 3 | 3 | 100% |
| Naming conventions | sample | 11 | 15 | 73% |

Global score:

```
global = sum(pass across all guidelines) / sum(total across all guidelines)
```

N/A sections contribute nothing to either numerator or denominator. The agent SHALL state clearly that the global score is a blend of exact and sampled checks.

### 7. Propose improvement plans

For every guideline below 100%, the agent SHALL produce an improvement plan ordered by impact. Each plan SHALL include **concrete, actionable remediation steps**, e.g.:

- **CI check** — a lint rule, a test, or a script that fails the pipeline when the guideline is violated (reference `harness-verify-agents`, a pre-commit hook, a unit test that inspects the tree).
- **Occurrence fixes** — the offending `file:line` list and the fix pattern.
- **Guideline clarification** — if the rule cannot be measured, a rewording that makes it checkable, or a demotion to an explicit "advisory".
- **Priority** — each step marked `HIGH`/`MEDIUM`/`LOW` by impact and effort.

### 8. Present the report

The agent SHALL present the full report to the user:

```
## Harness audit report

Audit: repo · 42 files · base <branch>

### Targets
- `.` — audited
- `apps/web` — not audited: no harness/ directory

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
1. CI check: `ruff` + a naming lint rule in `pyproject.toml`; `.pre-commit` hook added.
2. Occurrence fixes: 4 files `handler.py`,`client.py`... renamed to snake_case.
3. Clarification: exception to acronyms made explicit (e.g. `API` allowed).

### Recommendation
3 guidelines below 100%; HIGH plans first.
```

## Manual action, not a CI gate

This is a **manual action** — it produces a report for the user to read and act on, not a CI gate. No exit status or threshold is applied.

After presenting the report, the agent SHALL offer to start remediation:

> "Want me to apply the HIGH-priority improvement plans now?"

## When to use

- The user wants to know **how compliant** the repo is with its documented rules.
- Before a release or PR, as a manual pre-flight check.
- After `/harness.init` or `/harness.add` to verify the authored rules hold against real code.

## When NOT to use

- WHEN the goal is to *author* or *improve* the harness itself, the agent SHALL use `/harness.init`, `/harness.add`, or `/harness.improve`.
- WHEN the goal is only to verify the sommaire/layout, the `harness-verify-agents` CLI alone may suffice.

## Example

**User:** `/harness.audit all`

**Agent:**

1. Runs `harness-targets` — targets: `.` (audited) and `apps/web` (not audited: no harness/ directory). Reads `AGENTS.md` + `harness/*.md` — extracts a sommaire, 3 organization entries, 4 environment statements, 6 guideline rules (2 hard limits, 4 narrative).
2. Runs `harness-verify-agents .` → structural check passes 8/8.
3. Verifies directories `src/`, `apps/web/`, `tests/` exist → 3/3. Confirms `src/main.py` entry point exists.
4. Checks `pyproject.toml` declares `ruff`, `pytest`, `uv` → 3/3. Verifies commands run.
5. Samples 12 files in `src/` for naming conventions → 11/12 follow snake_case (`handler.py:44` is the exception). Hard limits on raw SQL → passes 2/2 (grep for `cursor.execute` in `src/repo`).
6. Computes global score `27/30 (90%)`, structural 8/8; `apps/web` stays out of the scores.
7. Improvement plan for naming: add ruff naming rules + fix `handler.py`; proposes migrating `apps/web` with `/harness.init`.
8. Presents the report with its `Targets` block, then offers to apply the HIGH-priority plans.
