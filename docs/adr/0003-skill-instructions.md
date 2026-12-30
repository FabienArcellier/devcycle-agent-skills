---
title: "Skill instructions"
summary: "How a skill carries an instruction: a command or script first, EARS otherwise."
status: Applied
---

# 3. Skill instructions

Date: 2026-12-30

## Context

**Scope**: instructions that a skill under `skills/` gives to an agent,
templates included. Out of scope: skill packaging (ADR 0002), the distribution
of a skill CLI (ADR 0002) and an EARS linter.

A skill mixes procedures, rules, examples, templates and data. A mechanical
procedure written in prose depends on the agent reading it the same way on each
run. Imperative prose with an implicit condition hides the trigger and the
expected response.

Public sources, read on 2026-12-30:

* <https://alistairmavin.com/ears/>
* <https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax>

EARS writes one sentence per instruction, in a fixed clause order:
`WHILE <preconditions>, WHEN <trigger>, the <system> SHALL <response>`.

The EARS patterns:

| Pattern | Keyword | Use |
|---------|---------|-----|
| Ubiquitous | none | always true |
| Event-driven | `WHEN` | something happens at a point in time |
| State-driven | `WHILE` | a state lasts |
| Optional feature | `WHERE` | a variant includes the feature |
| Unwanted behaviour | `IF` / `THEN` | error or unwanted situation |
| Complex | combination | several conditions |

An EARS sentence introduces a list or a table:

> `WHEN a skill writes an instruction, the skill SHALL use the EARS pattern that matches the following table:`

## Decision

* **[adr-0003-01]** A skill prefers a command or a script to carry an
  instruction. The skill ships the command or script and tells the agent to run
  it. When no command or script can carry the instruction, the skill writes the
  instruction in EARS.

> A script gives the same result on every run and keeps the procedure out of the
> agent context. Discarded: prose only, which drifts between runs; script only,
> which cannot carry judgement.

* **[adr-0003-02]** A command or script can carry an instruction when its
  result follows from files or command output, without judgement.

> The input and the result are reproducible and testable. Discarded: a rule
> that needs judgement, which depends on context the script does not hold.

* **[adr-0003-03]** An instruction is imperative prose addressed to the agent.
  Examples, placeholders, data and output formats stay as they are, unless they
  direct agent behaviour.

> Rewriting data or an example breaks templates and reports. Discarded:
> rewriting every prose block, which turns data into requirements.

* **[adr-0003-04]** EARS has no exception. Every instruction that no command or
  script carries is written in EARS.

> EARS names the condition, the actor and the response. An `IF` / `THEN`
> sentence makes an error case visible. Discarded: a documented exception for
> templates and complex conditions, which hides untestable prose. An
> instruction that does not fit EARS moves to a script or splits into several
> sentences.

* **[adr-0003-05]** The rule covers every skill under `skills/` and every
  template that holds instructions.

> The local skills are the repository output and follow one authoring rule.
> Discarded: the root harness documents only, which leaves the published
> content uncovered.

## Consequences

* A command or script adds a runtime dependency. `INSTALL.md` documents the
  prerequisites.
* An instruction that does not fit EARS becomes a script or several sentences.
* A rewrite can change the behaviour of a skill without a failing check. Review
  compares each file with the previous version.
* EARS checks the form, not the content.

## Reference files

| Decision | File | Role |
|----------|------|------|
| adr-0003-01 | [harness/skill-instructions.md](../../harness/skill-instructions.md) | guideline that relays the decisions |
| adr-0003-02 | [skills/harness/pyproject.toml](../../skills/harness/pyproject.toml) | declared skill commands |
| adr-0003-03 | [harness/skill-instructions.md](../../harness/skill-instructions.md) | definition of an instruction |
| adr-0003-04 | [harness/skill-instructions.md](../../harness/skill-instructions.md) | EARS rule |
| adr-0003-05 | [skills/harness/SKILL.md](../../skills/harness/SKILL.md) | first skill under `skills/` |

## Enforcement

| Decision | Relay |
|----------|-------|
| adr-0003-01 to adr-0003-05 | [harness/skill-instructions.md](../../harness/skill-instructions.md) |
