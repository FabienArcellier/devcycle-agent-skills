---
title: ADR
description: Find, write, review, change and deprecate the Architecture Decision Records of docs/adr
---

# ADR

An ADR documents the decisions taken about one capability of the software.

## Rules never to break

1. A capability has one active ADR: complete it instead of creating another.
2. An ADR or decision identifier is never reused. An ADR file is never renamed or deleted.
3. The ADR, its tests, linters and guidelines change in the same pull request as what they describe.
4. A request that contradicts an active decision or its guideline is raised before coding.
5. The summary of `docs/adr/README.md` is generated: do not edit it by hand.

## Find

- While researching a change (`/devtask.research` for example): search the ADRs that cite the files to change, open only those, note the ones to update.
- While coding: follow the harness guidelines. Open an ADR only to change a decision, understand a rule or handle a case it does not cover.
- Before the pull request: search again if other files changed.
- With an `[adr-xxxx-yy]` identifier: open `docs/adr/xxxx-*.md`.
- With a path: run the command below, then try the parent folder, then the capability in `docs/adr/README.md`.
- `Deprecated` ADR: do not follow it, go to its replacement.

```bash
grep -lFZ "<path>" docs/adr/[0-9]*.md | xargs -0r grep -L '^status: Deprecated'
```

## Write

When:

- The decision is hard to take, expensive to undo, or its reason cannot be read in the code.
- No ADR for a local or temporary choice, or one a guideline already covers.

Choose the capability:

- Take it from `docs/adr/README.md`. If none fits, propose one: what the software can do, without naming a library or folder.
- Two levels at most. Stay on the first while the sub-capability has no context and evolution of its own.
- A decision that touches several capabilities belongs to one ADR. The others cite it.
- Tooling and ways of working: `Engineering practices`.

Create the file:

- Identifier: the highest in `docs/adr` plus 1, on 4 digits.
- Name: `docs/adr/<id>-<capability>[-<sub-capability>].md`. Only exception: `0001-record-architecture-decisions.md`.
- Front matter: `title` (the capability, no number), `summary` (one sentence on one line saying what the ADR covers), `status: Applied`. No `Status` section.
- H1: `# <n>. <title>`, then `Date: <YYYY-MM-DD>`.
- Regenerate the summary: `python3 tests/checks/test_adr_summary_should_be_up_to_date.py`.

Fill the sections:

| Section | Content |
|---------|---------|
| Context | first the scope, covered and not covered, then the situation |
| Decision | each decision with its `[adr-xxxx-yy]` identifier, its reason and the discarded alternatives |
| Consequences | what the decisions make easier, harder or mandatory |
| Reference files | per active decision, 1 to 3 entry points: relative link, symbol, role |
| Enforcement | per active decision, its tests, linters and guidelines |

- `Reference files`: code, configuration, infra, CI, schemas or documentation. Cite a symbol, never a line number. A decision that touches no file is absent.
- Do not copy extracts of project files. A short example is useful for what is not in the repository, such as a discarded alternative.
- Cite `[adr-xxxx-yy]` in a comment where a file is surprising.

Style, following ASD-STE100 where possible:

- At most 25 words per sentence, 20 for an instruction, and 6 sentences per paragraph.
- One idea per sentence. State the decision first, then its reason.
- Active voice, name who acts. Express an action with a verb, not a noun.
- One term per thing, the same in text, figures and code.
- Write the condition before the instruction.
- Keep subjects, articles and negations. No telegraphic style in prose sections.
- Keep nuances, risks and doubts, in several short sentences.
- Do not simplify code, paths, names and values.

## Enforce

- Rule a machine can check: a test or linter, citing `[adr-xxxx-yy]` in its error message when possible.
- Rule that needs judgement or that the agent must know up front: a short imperative harness guideline citing `[adr-xxxx-yy]`. The reason stays in the ADR.
- Before the pull request: each active decision has one of these relays, or is already visible in the project.

## Illustrate

- Ask which figure would explain the decision: topology, flow, before/after, behaviour, trade-off.
- Simple diagram: mermaid. Otherwise a standalone SVG or PNG infographic.
- Files: `docs/adr/attachments/<id>-<name>.<ext>`, source next to the render under the same name. Fix the source, then regenerate.
- A figure answers one question and cites the decisions it illustrates. The text stays understandable without it.
- Invent nothing: components and numbers come from the code, a measurement or the ADR.
- Open the render and check it before inserting it. A human looks at it during review.

## Review

Review an ADR in a session that did not write it. Change nothing: report findings.

1. Read the whole ADR, then open the files of `Reference files` and `Enforcement`.
2. Check the points below, in this order.
3. Report findings, most severe first.

Blocking:

- Truth: each active decision is implemented. Compare values, names and behaviour.
- Consistency: no other active ADR or guideline says the opposite. The capability has one active ADR.
- Identifiers: none reused or removed. Compare with the previous git version.
- Anchoring: cited files and symbols exist.
- Relays: each cited test or linter fails when the decision is broken. Each guideline says the same as the decision.
- Secrets: no password, token or key in text or figures.

To fix:

- Reason: it explains the choice without repeating the decision. Discarded alternatives are cited.
- Consequences: costs and risks are written, not only benefits.
- Scope: it says what the ADR does not cover. No decision leaves it.
- Front matter: `summary` lets a reader choose the ADR without opening it. `title` and H1 agree.
- Figures: they agree with the text and the project. Their source is versioned.

Suggestion:

- Writing: flag sentences to read twice and several terms for one thing.
- Missing figure: flag a decision a figure would explain better.

Finding format:

```text
[blocking | to fix | suggestion] adr-xxxx-yy
Finding: <passage of the ADR>
Evidence: <file and symbol>
Fix: <proposal>
```

- Without evidence, ask a question instead of writing a finding.
- Missing reason: ask the author, do not invent it.
- Disagreement with the decision itself: write it apart. The team decides.
- Say what could not be checked. If there is nothing to report, say so.

## Change

Apply the style rules of "Write" to the changed passages.

| Case | What to do |
|------|------------|
| The software evolves | update the ADR and its `Reference files` |
| A decision changes | strike the old one, add `Replaced by [adr-xxxx-yy]`, write the new one |
| A decision is dropped | reduce it to `Dropped on <YYYY-MM-DD>: <reason>` |
| A decision moves to another ADR | new identifier in the target ADR, `Moved to [adr-xxxx-yy]` under the old one |
| A capability is renamed | fix `title` and H1, keep identifier and file name |
| A capability is split | create the ADR of the sub-capability, move its decisions, reduce the parent scope |
| Two capabilities merge | widen one ADR, move the active decisions of the other, deprecate it |

- Regenerate the summary when the front matter changes.
- Around 300 lines or 15 active decisions, propose a reduction, in this order: reduce invalidated decisions to one line, move reference content to `docs/`, extract a sub-capability.

## Deprecate

- Only when the scope is fully replaced or the capability removed. Otherwise change the ADR.
- Set `status` to `Deprecated` and regenerate the summary, in the pull request that adds the replacement or removes the capability.
- Add a line under the date: `Deprecated on <YYYY-MM-DD>: replaced by [<n>. <title>](<file>)` or `Deprecated on <YYYY-MM-DD>: capability removed`.
