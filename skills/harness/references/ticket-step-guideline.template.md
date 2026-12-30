# Ticket Step Guideline Template

Generic model for a `ticket-step-guideline.md` inside a harness directory,
instantiated by `/harness.designer.ticket-step-guideline`. The agent SHALL fill
the placeholders and SHALL NOT copy this file verbatim into a project.

A monorepo can hold one guideline per `AGENTS.md` / `harness/` pair. The
guideline applies to the subtree of its `AGENTS.md`; a nested guideline
overrides its ancestors for that subtree, and the ticket commands load every
guideline on the path of the paths they touch.

The local document is an **override**, not a second copy of the ticket command
procedures. It answers only what the ticket-splitting command (for example
`/devticket.steps`, if the `devticket` skill is installed) cannot know from the
ticket and the scope: the layers, their split rules and proofs, the language, the
granularity, and the mandatory work.

## Inherited defaults — do not repeat

The ticket command references already carry:

- the mechanics: pull, push, `## Steps` placement, provider-encoded block
  handling, preservation of checked items, preview and confirmation;
- the default policy: vertical slicing by default (tracer bullet or walking
  skeleton when relevant), 1–3 independently verifiable steps chosen by the
  simple/normal/complex rubric, a flat checklist
  unless a guideline defines `Scope` / `Proof`, and a human-in-the-loop question
  when the decomposition is ambiguous.

The agent SHALL link to them instead of restating them:

- when installed, `/devticket.steps` → the `devticket` skill's
  `references/devticket.steps.md`

## Frontmatter

```yaml
---
title: Ticket Step Guideline
description: Ticket steps — split rules, per-layer proofs and autonomy overrides
order: <next free>
---
```

`description` is a pointer: the agent SHALL front-load "Ticket steps", keep one
line and omit the trailing period, and SHALL adapt the wording to the
repository's language.

## Skeleton

````markdown
# Ticket Step Guideline

One paragraph: this file overrides the split and validation defaults of the
ticket commands for this scope, and points to them for the mechanics.

## Scope

This guideline applies to <sub-project or paths under the AGENTS.md directory>.
A nested guideline overrides it for its subtree; outside this scope, the nearest
ancestor guideline or the ticket command defaults apply.

## Language and tone

<Language of the step text, and any tone rule.>

## Granularity

<Number of steps per ticket, and what counts as one deliverable here.>

## Layer order and dependencies

<The dependency direction between layers, and when one step may cross several
layers. Vertical slicing is the default; name any horizontal prerequisite and
the steps that depend on it. State that complexity decides, not a rigid layer
sequence.>

## <Layer 1>

**Split rules.** <What makes a good step in this layer.>

**Proof.** `<command>` — <expected result>.

## <Layer 2>

**Split rules.** <...>

**Proof.** `<command>` — <...>.

## Step block (optional — omit to keep the default flat list)

A checkbox followed by two sub-bullets:

```markdown
- [ ] <imperative objective>
  - Scope: <allowed files, modules or contracts>
  - Proof: <command and expected result>
```

The step block SHALL use the local field labels and keep exactly three fields:
objective, scope, proof. The layer and the dependency are carried by the order
and by the layer sections.

## Autonomy

A step is autonomous for an LLM when no product or architecture decision is left
open, it fits in one agent session, and it ships an executable proof. Open
questions are surfaced before the split, not during execution. WHEN the split
itself is ambiguous, the agent SHALL ask the user with a focused
human-in-the-loop question before writing the steps.

## Validation and task handoff

<Who validates, when, and the step → development task mapping. Default: the user
validates at the end; one step maps to one development task with the same title
and the step as its description.>

## Mandatory work per ticket type

<Only when the repository has such rules: tests, harness docs, migration,
changelog, security review, ...>
````

The agent SHALL omit any section that carries no real content. A layer with no
distinct rule or proof is not a layer for this document.

## Per-layer section shape

Each layer section SHALL contain exactly two things:

- **Split rules** — what makes a good step in that layer;
- **Proof** — the command and the expected result that prove a step is done.

The agent SHALL NOT put the layer's paths here: they belong to `organization.md`.
The agent SHALL NOT copy the command catalogue: it belongs to `technology.md`.
The agent SHALL link to those documents when a pointer helps.

The layer order is dependency-driven, and vertical slicing is the default. A
simple change may legitimately cross several layers in one step; the agent SHALL
state the policy in "Layer order and dependencies" rather than forcing every
ticket through every layer.

## Step block

WHEN this guideline defines a step block, it replaces the default one-sentence
shape for this repository:

```markdown
- [ ] <imperative objective>
  - Scope: <allowed files, modules or contracts>
  - Proof: <command and expected result>
```

- **Objective** — one imperative sentence naming the deliverable.
- **Scope** — the files, modules or contracts the step may touch.
- **Proof** — the command to run and the observable result that ends the step.

The two sub-bullets are deliberate: the Jira converter of the `devticket` skill,
if installed, does not attach plain indented lines to the list item and a pull
returns them as detached paragraphs, while sub-bullets round-trip exactly. The
agent SHALL use the local language for the field labels.

## Quality checklist

- [ ] The document adds only overrides; it does not restate the ticket command mechanics or defaults.
- [ ] The Scope section names the sub-project or paths and the precedence rule.
- [ ] A nested guideline does not claim repo-wide authority.
- [ ] Every layer section has a split rule and a checkable proof.
- [ ] The layer order states its dependencies, preserves the vertical-slice default, and allows justified cross-layer steps.
- [ ] If present, the step block has exactly objective, scope, proof; otherwise the default flat list stays in force.
- [ ] The language and granularity are explicit.
- [ ] The mandatory-work section exists only if the repository has such rules.
- [ ] The frontmatter `description` front-loads the topic and stays on one line.
- [ ] `harness-verify-agents` passes.
