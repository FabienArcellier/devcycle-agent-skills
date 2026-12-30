---
task_id: task-3
task_title: "Record the skill instruction format in an ADR"
date: 2026-12-30
status: validated
---

# Research Report: Record the skill instruction format in an ADR

## Context

The `harness` skill is the only published skill and its Markdown files mix
mechanical procedures, judgment instructions, conditional branches, templates
and examples. This task records an ADR that makes a skill prefer a command or
script to carry an instruction, and otherwise writes the instruction in EARS.
The ADR must also drive a harness guideline, an audit of every skill Markdown
file, and a rewrite of non-conforming instructions with tests for every changed
or new script. This report maps the existing ADR machinery, writing rules,
skill content and test setup before implementation.

---

## Impact Map

### Code Zones

- `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md(12:121)` — task goal, EARS decision, todos, file list, test plan and constraints
- `docs/adr/0001-record-architecture-decisions.md(1:41)` — ADR front matter, section layout, Reference files and Enforcement tables
- `docs/adr/0002-skill-packaging.md(11:15)` — ADR 0002 scope; skill content and CLI distribution are explicitly out of scope
- `docs/adr/0002-skill-packaging.md(17:90)` — public-source style, decision identifiers, reasons, discarded alternatives and Enforcement table
- `docs/adr/README.md(9:14)` — generated ADR summary table rewritten by `scripts/adr_summary.py`
- `README.md(9:19)` — public entry point; install command must stay consistent with site
- `site/index.html(16:20)` — public site; install command must stay consistent with README
- `AGENTS.md(5:13)` — generated harness index; must list `harness/skill-instructions.md`
- `harness/guidelines.md(7:12)` — English-only files, public repository, identical install command, relative site assets
- `harness/organization.md(9:16)` — repository layout and publication boundary
- `harness/technology.md(9:14)` — Markdown skills, static site, Python 3 scripts, no test runner or CI check
- `harness/harness-docs-adr.md(11:17)` — ADR invariants and same-pull-request relay rule
- `harness/harness-docs-adr.md(32:84)` — ADR writing, sections, reference files, style and enforcement relay
- `harness/harness-docs-adr.md(138:159)` — ADR change and deprecation rules
- `harness/skillsh-pack.md(11:19)` — packaging checklist relay for ADR 0002
- `scripts/adr_summary.py(1:58)` — parses ADR front matter, writes or checks generated summary table
- `scripts/adr_check_links.py(1:24)` — checks relative links in non-Deprecated ADRs
- `skills/harness/SKILL.md(1:120)` — skill entry point; frontmatter, writing rules, structure, command table and references
- `skills/harness/INSTALL.md(1:108)` — CLI helper install and command-wrapper setup instructions
- `skills/harness/commands/harness.add.md(1:7)` — representative thin `/harness.*` command wrapper
- `skills/harness/commands/harness.add.glossary.md(1:10)` — representative wrapper with a `Precision:` line
- `skills/harness/references/agent-writing.md(12:110)` — writing and harness mechanics rules referred by task 3
- `skills/harness/references/hard-limits.md(1:43)` — imperative steps and inconsistency report format
- `skills/harness/references/harness.init.md(1:196)` — representative workflow reference with steps, branches and commands
- `skills/harness/references/harness.add.md(1:224)` — representative workflow reference with examples and command calls
- `skills/harness/references/harness.interview.md(1:143)` — judgment-heavy workflow reference
- `skills/harness/references/harness.improve.md(1:289)` — workflow reference with git commands and proposals
- `skills/harness/references/harness.retro.md(1:188)` — workflow reference with opencode export and commands
- `skills/harness/references/harness.audit.md(1:196)` — workflow reference with checks and report output
- `skills/harness/references/harness.audit.compress.md(1:137)` — workflow reference with pruning steps and report output
- `skills/harness/references/harness.import.md(1:91)` — mechanical conversion steps already implemented by `harness-import`
- `skills/harness/references/harness.add.glossary.md(1:336)` — long workflow reference with template and examples
- `skills/harness/references/harness.designer.ticket-step-guideline.md(1:298)` — long workflow reference with template and quality checks
- `skills/harness/references/agents.template.md(1:183)` — instruction-bearing template for AGENTS.md and harness documents
- `skills/harness/references/ticket-step-guideline.template.md(1:177)` — instruction-bearing template for step guidelines
- `skills/harness/scripts/verify_agents.py(1:498)` — CLI verifying generated AGENTS.md summary and frontmatter
- `skills/harness/scripts/harness_import.py(1:165)` — CLI performing mechanical Markdown/frontmatter conversion
- `skills/harness/pyproject.toml(1:19)` — skill CLI package metadata, Python >= 3.10, click dependency, scripts
- `skills/harness/.gitignore(1:5)` — ignored virtualenv and Python cache paths

### Harness Rules

- `AGENTS.md(5:13)` — generated harness index and agent capability pointer
- `harness/guidelines.md(7:12)` — English-only files and commits, public repository, install command consistency, relative site assets
- `harness/organization.md(9:16)` — layout, roles and published/repository-only boundary
- `harness/technology.md(9:14)` — tooling constraints and preview/list commands
- `harness/harness-docs-adr.md(11:17)` — ADR rules: one active ADR per capability, stable identifiers, same-PR relays, generated summary
- `harness/harness-docs-adr.md(32:84)` — ADR writing, reference files, ASD-STE100 style, enforcement relay and illustrations
- `harness/harness-docs-adr.md(94:159)` — ADR review, change and deprecation workflow
- `harness/skillsh-pack.md(11:19)` — packaging rules for skills under `skills/`
- `skills/harness/references/agent-writing.md(12:110)` — instruction-writing and harness mechanics conventions

---

## Codebase Analysis

### Dominant Architectural Patterns

- **Two-level skill instruction carrier**: the task prefers a shipped command or script for deterministic procedure, then EARS for the remaining agent instructions.
- **Flat published skill**: `skills/harness/` holds `SKILL.md`, `INSTALL.md`, ten thin `commands/harness.*.md` wrappers, fourteen references and a small Python CLI package.
- **Thin command wrappers**: command files are 6–10 lines and delegate to the `/harness.<command>` reference, with `$ARGUMENTS` and occasionally a `Precision:` line.
- **Prose workflow references**: each `references/harness.*.md` uses numbered steps, imperative bullets, conditional branches, shell blocks and output templates. Mechanical actions (regenerate index, import Markdown, inspect git state) coexist with judgment actions (interview, proposal ranking, document drafting).
- **Instruction-bearing templates**: `agents.template.md` and `ticket-step-guideline.template.md` contain both placeholders and imperative instructions; they are explicitly in task scope.
- **ADR as decision record**: each capability has one active ADR with `[adr-xxxx-yy]` decisions, reasons, discarded alternatives, reference files and an enforcement relay in a harness guideline.
- **Generated indexes**: `AGENTS.md` is generated from `harness/*.md` frontmatter by `harness-verify-agents`; `docs/adr/README.md` is generated from ADR frontmatter by `scripts/adr_summary.py`.
- **Public Markdown repository**: skill content and site are published; `docs/adr/`, `harness/`, `scripts/` and `backlog/` stay repository-only.

### Naming Conventions and Code Style

- **Harness documents**: lowercase kebab-case file names under `harness/`, with YAML `title`, `description`, optional `order`.
- **ADR files**: `docs/adr/<4-digit-id>-<capability>.md`, front matter `title`, one-line `summary`, `status: Applied`, H1 `# <n>. <title>`, then `Date: YYYY-MM-DD`.
- **Decision identifiers**: `[adr-0003-yy]` format; each active decision needs a reason, discarded alternatives and a relay.
- **Skill command wrappers**: dotted file names `commands/harness.<command>.md`; front matter `description`; body runs `/harness.<command> $ARGUMENTS`.
- **Scripts**: repository maintenance scripts use standard library only; `skills/harness/scripts/` uses Python >= 3.10, `click` for `verify_agents.py`, `argparse` for `harness_import.py`.
- **CLI names**: `harness-verify-agents` and `harness-import`, exposed through `[project.scripts]`.
- **Writing style**: English only; short ASD-STE100-style prose for ADRs; one term per thing; active voice; condition before instruction.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| ADR summary generation | `scripts/adr_summary.py`, `docs/adr/README.md` | Python CLI + generated Markdown | New ADR must be added by running the script, never by hand-editing the table; `--check` exists |
| ADR link checking | `scripts/adr_check_links.py` | Python CLI | Checks relative `../../...` links in non-Deprecated ADRs |
| Harness index verification | `harness-verify-agents` / `skills/harness/scripts/verify_agents.py` | CLI | Reads `harness/*.md` frontmatter and rewrites `AGENTS.md` with `--fix`; `--quiet` verifies |
| Skill discovery | `skills/harness/SKILL.md`, `npx skills add . --list` | `skills` CLI | Currently lists one skill, `harness` |
| Mechanical Markdown import | `harness-import` / `skills/harness/scripts/harness_import.py` | CLI | Already performs conversion described by `references/harness.import.md` |
| EARS references | public `alistairmavin.com/ears/` and Wikipedia page | External documentation | Public sources only because the repository is public |

### Anti-patterns and Known Pitfalls

- **Instruction duplication**: the same procedure appears in `SKILL.md`, command references and templates; a rewrite can leave stale copies or contradictory wording.
- **Vague prose instructions**: references use broad imperatives and conditional branches that do not name preconditions, trigger or expected response.
- **Mechanical prose vs existing CLIs**: `harness.import.md` documents conversion steps that `harness-import` already performs; several references tell the agent to run `harness-verify-agents` instead of making the call deterministic where a script can act.
- **Data mistaken for instructions**: examples include quoted French labels (`Périmètre`, `Preuve`), sample paths, dialogue and report templates; these are data, not agent instructions, and should not be rewritten as EARS.
- **Template placeholders**: templates describe what an agent must fill or produce; rewriting placeholders as literal EARS sentences may make them unusable.
- **Description limit mismatch**: the skill verifier enforces a description of at most 100 characters (not the ADR 0002 1024-character packaging limit); any frontmatter change must satisfy `harness-verify-agents`.
- **No test infrastructure**: there is no root `pyproject.toml`, `pytest.ini`, `tox.ini`, `Makefile`, `tests/` directory, existing test or test guideline, and `skills/harness/pyproject.toml` has no test dependency or pytest configuration. The task Test Plan names `tests/TODO` and `uv run pytest` for new or changed scripts, so the implementation must settle test location and pytest setup.
- **ADR numbering and scope**: ADR 0003 is the next identifier. ADR 0002 explicitly excludes skill content and CLI distribution from its scope, so ADR 0003 must not contradict it.
- **Generated summary order**: `adr_summary.py` sorts rows by front matter title, so a new `Skill instructions` title may sort before `Skill packaging`; regenerate instead of assuming append-only order.
- **Public repository**: no private paths, credentials or non-public sources may enter the ADR or skill files.

---

## Constraints Analysis

### Technical Constraints

- Python >= 3.10 for the skill CLI; `click>=8.4.1`; standard-library-only root maintenance scripts.
- Skill package layout and metadata must keep satisfying ADR 0002 and `npx skills add . --list`.
- `harness-verify-agents . --quiet` enforces required frontmatter, generated index entries, ordering and the 100-character description limit.
- ADR checks must pass: `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py`, `harness-verify-agents . --quiet`.
- No automated EARS conformance check is in scope; human review verifies EARS form.
- Test runner for new or changed scripts is `uv run pytest`, but the repository currently has no pytest configuration or dev dependency.

### Business Constraints

- The repository is fully public: cite only public EARS sources and keep all content in English.
- The decision applies to every skill under `skills/` and to templates that hold instructions.
- The ADR must explain reasons and discarded alternatives for each decision and document EARS exceptions.
- Scripts carrying instructions add a runtime dependency; ADR 0002 leaves skill CLI distribution out of scope, so new scripts must fit the existing skill CLI packaging.
- Rewriting instructions can change skill behavior without a failing check; the audit and second read are the required safety net.

### Organizational Constraints

- Follow `harness/harness-docs-adr.md` for ADR structure, style, identifiers, enforcement relay and same-pull-request update.
- Follow `harness/guidelines.md`, `harness/organization.md`, `harness/technology.md` and `harness/skillsh-pack.md`.
- Keep `README.md` and `site/index.html` install commands identical if touched.
- Do not create or switch branches during devtask commands.
- All files, comments and commits use English.

---

## Testing Conventions

Discovered from: `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md`, `AGENTS.md`, `harness/technology.md`, `harness/skillsh-pack.md`, `skills/harness/pyproject.toml`, repository tree inspection (`tests/`, root `pyproject.toml`, `pytest.ini`, `tox.ini`, `Makefile` absent), and `backlog/reviews/task-2-migrate-the-harness-skill-into-skills-harness.md`.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| Documentation checks (task Test Plan) | no test file | `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py`, `harness-verify-agents . --quiet` | `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md` Test Plan; `harness/technology.md` |
| Unit tests for new/changed scripts (task Test Plan) | `tests/TODO` (not yet created) | `uv run pytest` | `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md` Test Plan and file list |
| Smoke check for modified skills (task Test Plan) | no test file | `npx skills add . --list` | `backlog/tasks/task-3-record-the-skill-instruction-format-in-an-adr.md` Test Plan; `harness/skillsh-pack.md` |

- **Category names**: task Test Plan names documentation checks, script unit tests and modified-skill smoke; no project-level test taxonomy exists.
- **Naming / AAA / docstring**: no repository test files or testing guideline exist.
- **Fixture & fake policy**: task Test Plan specifies `tmp_path` for new or changed script tests; no existing fixture or fake convention was found.
- **Anti-mock rule observed**: no project anti-mock rule found.
- **Fallback notes**: the repository has no test folder, README, config, runner, dev dependency or existing tests. `harness/technology.md` states the repository has no package manager, test runner or CI check. The test location `tests/TODO`, pytest setup and test dependency must be resolved during implementation; raise as an Open Question. EARS conformance is deliberately untested and reviewed by a human.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|--------------------|----------------|
| Prose-only EARS ADR without script extraction or audit rewrite | Small change, no new scripts or dependencies | Leaves mechanical prose in skills; no enforcement relay; does not satisfy task todos; behavior remains unverified | Low | N |
| Reuse and extend existing skill CLIs, then EARS for judgment instructions, with full audit and rewrite | Matches two-level preference; keeps deterministic work in tested scripts; preserves human judgment instructions; aligns with existing `harness` CLI package | Requires audit of 26 Markdown files, new or changed script tests and EARS rewrites; risk of behavior drift | High | Y |
| Standalone EARS linter added now | Automated conformance check | Task defers linter; EARS checks form not content; adds parser/runtime scope; not required by todos | Medium | N |
| Rewrite all skill prose, templates and examples uniformly in EARS | Uniform surface syntax | Breaks placeholders, examples, data and templates; ignores exception cases; high behavior risk | Low | N |
| Add ADR and guideline only, audit recorded but rewrites deferred | Low immediate effort | Fails todos 4 and 5, leaves breaking instructions and no tests | Low | N |

---

## Open Questions

1. **Question**: Which Markdown blocks count as agent instructions rather than data, examples, report formats or placeholder templates?
   - **Impact**: Determines what is rewritten as EARS and what becomes a documented exception; over-rewriting breaks templates and examples.
   - **Suggested Answer**: Treat imperative prose addressed to the agent as instructions; keep placeholders, quoted data, examples, dialogue and output formats as data unless they direct agent behavior.

2. **Question**: Should new capabilities extend the existing `harness` CLI package or introduce separate scripts, and how is the skill CLI distributed?
   - **Impact**: Affects runtime dependency risk, `pyproject.toml` scripts, packaging checks and whether skill users have prerequisites.
   - **Suggested Answer**: Extend `skills/harness/scripts/` only when a command can carry a deterministic step; document the prerequisite through `INSTALL.md` and `pyproject.toml`, without changing ADR 0002 scope.

3. **Question**: Where should pytest configuration, test dependency and the `tests/TODO` unit tests live?
   - **Impact**: Task Todo 4 requires passing tests for every new or changed script, but the repository has no test setup and `harness/technology.md` says no test runner.
   - **Suggested Answer**: Add the minimal pytest setup and unit tests at the location chosen during planning; update documentation if the repository gains a test runner.

4. **Question**: Which EARS exceptions should ADR 0003 document as allowed?
   - **Impact**: Preconditions above three, formulas, state machines, templates/placeholders, examples and human documentation cannot always be expressed cleanly in EARS.
   - **Suggested Answer**: Record explicit exceptions with reasons and require a documented exception label in the audit and in skill text.

5. **Question**: Does the harness guideline apply only to `skills/` and instruction-bearing templates, or also to root `harness/*.md` and skill references?
   - **Impact**: Changes the audit coverage and future authoring rules.
   - **Suggested Answer**: Bind it to every skill under `skills/` and templates that hold instructions, matching the task description; root harness rules remain governed by `harness/harness-docs-adr.md` unless they carry agent instructions under a skill.

6. **Question**: What is the relationship between this research report and `backlog/research/task-3-audit-of-skill-instructions.md`?
   - **Impact**: Two research-named files could duplicate or diverge.
   - **Suggested Answer**: Keep this file as the task-3 research report; create the audit file as the per-file audit deliverable required by Todo 3.

---

## Preliminary Recommendation

Adopt the two-level instruction policy and implement it through the existing ADR and harness machinery. Write ADR 0003 with `[adr-0003-yy]` decisions for the command/script preference, the EARS fallback, the scope over every skill and instruction-bearing template, documented exceptions, public sources and the enforcement relay. Add `harness/skill-instructions.md` as the short imperative relay linked from the ADR `Enforcement` table. Audit all 26 Markdown files under `skills/` into `backlog/research/task-3-audit-of-skill-instructions.md`, classify each breaking instruction as `command`, `script`, `EARS` or documented exception, then apply the rewrites. Prefer extending the existing `harness` CLI for deterministic steps, and add minimal pytest coverage with `tmp_path` for every new or changed script. Finish by regenerating the ADR summary and AGENTS index, then run the three documentation checks and the skill smoke check.

**Recommended Option**: Reuse and extend existing skill CLIs, then EARS for judgment instructions, with full audit and rewrite.

**Justification**:
- It satisfies both levels of the requested preference and keeps mechanical procedure testable outside agent context.
- It reuses the existing CLI package, ADR enforcement model and generated indexes rather than adding a parallel mechanism.
- It keeps templates, data and examples usable through documented EARS exceptions while still auditing every skill Markdown file.

**Next Steps**:
1. Create `docs/adr/0003-skill-instructions.md` and `harness/skill-instructions.md`, then regenerate the ADR summary and AGENTS index.
2. Produce `backlog/research/task-3-audit-of-skill-instructions.md` covering every `find skills -name '*.md'` file with targets and exceptions.
3. Apply command/script findings, add passing `tmp_path` tests for new or changed scripts, then apply EARS rewrites and do a second read.
4. Run `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py`, `harness-verify-agents . --quiet`, `uv run pytest` and `npx skills add . --list`.

---

## Research Notes

- `python3 scripts/adr_summary.py --check`, `python3 scripts/adr_check_links.py` and `harness-verify-agents . --quiet` pass before implementation.
- `npx skills add . --list` currently reports one skill, `harness`.
- `find skills -name '*.md'` lists 26 files: `SKILL.md`, `INSTALL.md`, 10 command wrappers and 14 references.
- EARS public source confirms the clause rules and six patterns: ubiquitous, event-driven, state-driven, optional feature, unwanted behaviour and complex.
- The ADR 0002 packaging limit for `description` is 1024 characters, while the harness verifier enforces 100 characters; obey the stricter verifier on harness documents.
- The EARS linter is deliberately deferred; task 3 records it only as a possible later enforcement relay.
- No secrets or private data were found in scope; citations must stay on public EARS sources.

---

*Last updated: 2026-12-30*  
*Status: validated*
