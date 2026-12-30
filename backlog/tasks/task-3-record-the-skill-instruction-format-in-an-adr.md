---
id: task-3
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Add an ADR that sets how a skill writes the instructions it gives to an agent.

The decision, in order of preference:

1. When a command or a script can carry the instruction, the skill ships it and tells the agent to run it.
2. Otherwise, the skill writes the instruction in EARS (Easy Approach to Requirements Syntax).

EARS writes one sentence per instruction, in a fixed clause order: `WHILE <preconditions>, WHEN <trigger>, the <system> SHALL <response>`.

| Pattern | Keyword | Use |
|---------|---------|-----|
| Ubiquitous | none | always true |
| Event-driven | `WHEN` | something happens at a point in time |
| State-driven | `WHILE` | a state lasts |
| Optional feature | `WHERE` | a variant includes the feature |
| Unwanted behaviour | `IF` / `THEN` | error or unwanted situation |
| Complex | combination | several conditions |

The rule applies to every skill under `skills/`. This task audits the existing skills and modifies each instruction that breaks the rule.

Public sources: <https://alistairmavin.com/ears/> and <https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax>.

### Benefits

- A script gives the same result on every run and keeps the procedure out of the agent context.
- EARS forces the author to name the condition, the actor and the response.
- An `IF` / `THEN` sentence makes error cases visible.

### Risks

- EARS checks the form, not the content: a well-formed instruction can stay unverifiable.
- EARS fits badly with more than three preconditions, formulas and state machines.
- A script adds a runtime dependency. ADR 0002 leaves the distribution of a skill CLI out of scope.
- Rewriting an existing instruction can change the behaviour of a skill without any check failing.

## Implementation Plan

### Todo

- [ ] Write the ADR of the capability "Skill instructions", following `harness/harness-docs-adr.md`

Done when `docs/adr/0003-skill-instructions.md` holds the two-level preference with `[adr-0003-yy]` identifiers, the reason and discarded alternatives of each decision, the EARS patterns, the cases where EARS does not apply, the application to every skill under `skills/`, and the public sources.

- [ ] Add the harness guideline that relays the ADR

Done when `harness/skill-instructions.md` states each active decision in short imperative form with its identifier, and the ADR `Enforcement` table links to it.

- [ ] Audit every skill under `skills/` against the ADR

Done when `backlog/research/task-3-audit-of-skill-instructions.md` lists every file of `find skills -name '*.md'`, and each instruction that breaks the rule with its target: command, script, EARS or documented EARS exception.

- [ ] Replace the instructions that a command or a script can carry

Done when every `command` and `script` finding of the audit is applied, each new or changed script has a passing test, and each rewritten step runs that command or script.

- [ ] Rewrite the remaining instructions in EARS

Done when every `EARS` finding of the audit is applied, and a second read of the listed files finds no instruction outside the rule or its documented exceptions.

- [ ] Regenerate the ADR summary and the `AGENTS.md` harness list

Done when `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py` and `harness-verify-agents . --quiet` succeed, and both lists name the new files.

### Files

- `docs/adr/0003-skill-instructions.md`
- `harness/skill-instructions.md`
- `docs/adr/README.md`
- `AGENTS.md`
- `backlog/research/task-3-audit-of-skill-instructions.md`
- `skills/harness/SKILL.md`
- `skills/harness/commands/`
- `skills/harness/references/`
- `skills/harness/scripts/`
- `skills/harness/pyproject.toml`
- `tests/TODO`

### Test Plan

- Test category: documentation checks — no test file, the change holds no code
  - Scenario: the ADR is listed, its links resolve and the harness list is consistent
  - Environment: the repository working tree
  - Runner: `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py`, `harness-verify-agents . --quiet`
- Test category: unit, for each new or changed script — `tests/TODO`
  - Scenario: the script produces the result of the instruction it replaces
  - Environment: `tmp_path`
  - Runner: `uv run pytest`, to set up: the repository has no test yet
- Test category: smoke, for the modified skills
  - Scenario: the CLI still finds every skill after the rewrite
  - Environment: the repository working tree
  - Runner: `npx skills add . --list`
- Behavior deliberately not tested: conformance of skill instructions to EARS, checked by reading; no linter is in scope

## Implementation note

- ADR 0002 (`docs/adr/0002-skill-packaging.md`) excludes skill content from its scope: this is a separate capability.
- `harness` is the only skill under `skills/` as of 2026-12-30.
- Related writing rules live in `skills/harness/references/agent-writing.md`.
- The repository is public (`harness/guidelines.md`): cite only the public EARS sources.

## Research

- Research report: `backlog/research/task-3-record-the-skill-instruction-format-in-an-adr.md`
- Key findings: none yet

## Further consideration

- Decide whether the rule also covers the templates that a skill copies into a target project (`skills/harness/references/*.template.md`).
- A linter for EARS sentences could become a later enforcement relay.
