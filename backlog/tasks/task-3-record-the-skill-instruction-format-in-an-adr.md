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

Public sources: <https://alistairmavin.com/ears/> and <https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax>.

### Benefits

- A script gives the same result on every run and keeps the procedure out of the agent context.
- EARS forces the author to name the condition, the actor and the response.
- An `IF` / `THEN` sentence makes error cases visible.

### Risks

- EARS checks the form, not the content: a well-formed instruction can stay unverifiable.
- EARS fits badly with more than three preconditions, formulas and state machines.
- A script adds a runtime dependency. ADR 0002 leaves the distribution of a skill CLI out of scope.

## Implementation Plan

### Todo

- [ ] Write the ADR of the capability "Skill instructions", following `harness/harness-docs-adr.md`

Done when `docs/adr/0003-skill-instructions.md` holds the two-level preference with `[adr-0003-yy]` identifiers, the reason and discarded alternatives of each decision, the EARS patterns, the cases where EARS does not apply, and the public sources.

- [ ] Add the harness guideline that relays the ADR

Done when `harness/skill-instructions.md` states each active decision in short imperative form with its identifier, and the ADR `Enforcement` table links to it.

- [ ] Regenerate the ADR summary and the `AGENTS.md` harness list

Done when `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py` and `harness-verify-agents . --quiet` succeed, and both lists name the new files.

### Files

- `docs/adr/0003-skill-instructions.md`
- `harness/skill-instructions.md`
- `docs/adr/README.md`
- `AGENTS.md`

### Test Plan

- Test category: documentation checks — no test file, the change holds no code
  - Scenario: the ADR is listed, its links resolve and the harness list is consistent
  - Environment: the repository working tree
  - Runner: `python3 scripts/adr_summary.py`, `python3 scripts/adr_check_links.py`, `harness-verify-agents . --quiet`
- Behavior deliberately not tested: conformance of skill instructions to EARS, no linter is in scope

## Implementation note

- ADR 0002 (`docs/adr/0002-skill-packaging.md`) excludes skill content from its scope: this is a separate capability.
- Related writing rules live in `skills/harness/references/agent-writing.md`.
- The repository is public (`harness/guidelines.md`): cite only the public EARS sources.

## Research

- Research report: `backlog/research/task-3-record-the-skill-instruction-format-in-an-adr.md`
- Key findings: none yet

## Further consideration

- Decide whether the ADR also applies to `skills/harness/`, or only to new and modified skills.
- A linter for EARS sentences could become a later enforcement relay.
