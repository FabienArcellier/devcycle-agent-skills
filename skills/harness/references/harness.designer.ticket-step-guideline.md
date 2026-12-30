# /harness.designer.ticket-step-guideline

Designs a `ticket-step-guideline.md` for one harness scope: the
repo-local override that tells the ticket-splitting command (for example
`/devticket.steps`, if the `devticket` skill is installed) how to split a
ticket into autonomous steps and how to validate each major layer.

In a monorepo, several sub-projects can each own an `AGENTS.md` / `harness/`
pair. The guideline belongs to the harness that owns the scoped paths; WHEN a
harness needs one, the agent SHALL run this command once per harness. A nested
guideline overrides its ancestors for its subtree, and the ticket commands load
every guideline on the path of the scopes they touch.

This command writes one document and does not split tickets itself. The
resulting guideline is read by the ticket commands when it exists; it overrides
their defaults without replacing their mechanics.

## Arguments

- `[instructions]` — optional. Free-form instructions that override the
  defaults. The most common overrides are:
  - a target harness: the directory holding the `AGENTS.md` (default: the
    repository root; WHEN the target is ambiguous in a monorepo, the agent
    SHALL ask which harness)
  - a custom output path (default: `<target-harness>/ticket-step-guideline.md`)
  - layer names or boundaries to consider
  - a language for the output (default: the language of the existing harness
    documents, or English)

WHEN `[instructions]` is omitted, the agent SHALL use the defaults.

## Output

- `<target-harness>/ticket-step-guideline.md` — the scoped guideline, starting
  with a frontmatter
- A regenerated `AGENTS.md` sommaire next to the targeted guideline that includes
  the new file

## Prerequisites

- WHEN the agent creates or modifies a harness document, the agent SHALL read [agent-writing.md](agent-writing.md).
- The agent SHALL read the generic model in [ticket-step-guideline.template.md](ticket-step-guideline.template.md). The local document instantiates that model; the model itself is not copied verbatim.
- The agent SHALL list every `AGENTS.md` in the repository with `harness-targets`:

  ```bash
  harness-targets <project-root>
  ```

  The command reports every `AGENTS.md` at the root and in nested directories, excluding vendored directories (`.venv`, `node_modules`, vendor, build output). The command targets one of them. IF none exists, THEN the agent SHALL tell the user to run `/harness.init` first.
- IF no `harness/` directory exists next to the targeted `AGENTS.md`, THEN the agent SHALL create it.
- `harness/organization.md` and `harness/technology.md` are the preferred sources for layers and proof commands. IF they are missing, THEN the agent SHALL derive the layers from the directory tree and the commands from the build files, and tell the user which source was missing.

## Core principle

The command references are the base; this document is the override. The agent
SHALL write only what the ticket-splitting command (for example
`/devticket.steps`, if the `devticket` skill is installed) cannot know from the
ticket and the targeted scope:

- the major layers of this scope and their dependency order;
- the split rules and the validation proof for each layer;
- the language and tone of the step text;
- the granularity bounds;
- the mandatory work per ticket type.

The agent SHALL NOT restate the tracker mechanics (pull, push, `## Steps`
placement, provider-encoded blocks, preservation) or the default decomposition
policy. IF the `devticket` skill is installed, THEN the agent SHALL link to its
`references/devticket.steps.md` instead.

When installed, `/devticket.steps` already slices vertically by default, using a
tracer bullet or walking skeleton when relevant, and asks the user when the split
is ambiguous. A guideline is warranted when the scope has several major layers.
IF the scope has a single layer, THEN the agent SHALL say so and ask the user
whether to continue; the ticket commands work without it. A monorepo does not
need one guideline per directory: the agent SHALL create one for a nested harness
only when its layers, proofs or rules differ from its ancestors. A nested harness
without a guideline inherits the nearest ancestor guideline through the ticket
commands.

## Workflow

### 1. Resolve the target

The agent SHALL run `harness-targets <project-root>` and:

1. The agent SHALL select the `AGENTS.md` named by `[instructions]` when they name a sub-project; otherwise it SHALL select the root. IF several candidates remain and the target is ambiguous, THEN the agent SHALL ask which harness to design with the `question` tool. The agent SHALL NOT silently assume the root when the user named a sub-project. The `<target-harness>` directory is the `harness/` directory next to the selected `AGENTS.md`, reported by the command.
2. The agent SHALL read the existing `<target-harness>/*.md` files, especially:
   - `organization.md` for the layers, their paths and their entry points;
   - `technology.md` for the build, test and lint commands that can serve as proofs;
   - the existing `ticket-step-guideline.md`, if any — this becomes an update, and valid content is preserved.
3. The agent SHALL read the guideline of the nearest ancestor harness, if any. The new document overrides it only where this scope differs; the agent SHALL NOT copy the ancestor.
4. IF `[instructions]` give a custom output path, THEN the agent SHALL use it instead of the default `<target-harness>/ticket-step-guideline.md`.
5. The agent SHALL use the next free `order` value reported by `harness-targets` after the existing frontmatters.

### 2. Detect candidate layers

The agent SHALL build a short list from `organization.md`, confirmed against the directory tree:

- the major modules with distinct responsibilities (for example API, product core, front, infrastructure, skills);
- for each one: its name, its paths, and the proof command from `technology.md`;
- the dependency direction: which layer must exist before another.

Layers owned by another harness are out of scope: the ticket commands load that
harness's guideline separately. IF a layer spans two harnesses, THEN the agent
SHALL keep only the part owned by the target and say where the boundary is.

The agent SHALL present the detected layers and dependencies in one short paragraph and ask the user to confirm, add or remove layers before going into per-layer details, using the `question` tool. The agent SHALL NOT invent a layer the repository does not have.

### 3. Interview the user

The agent SHALL ask one question at a time, at most six, skip anything already clear from the repository or the user's instructions, and propose defaults so the user can just confirm.

1. **Layers and order** — "I detected these layers: …. Is the dependency order correct, when may one step cross several layers, and are there horizontal prerequisites that cannot be sliced vertically?"
2. **Language and tone** — "Which language should the step text use? (default: the language of the existing harness documents)"
3. **Granularity** — "How many steps per ticket? (default: 1–3, chosen by complexity: simple 1, normal 2, complex 3)"
4. **Per-layer rules and proofs** — "For each layer, what makes a good step, and which command proves it is done?" Accept a table, one row per layer.
5. **Mandatory work per ticket type** — "Does a ticket of a given type always require tests, harness docs, a migration, a changelog entry or a security review?"
6. **Validation handoff** — "Does one step map to one development task, and who validates the work?" (default: one step = one development task, the user validates at the end)

The agent SHALL record the answers verbatim enough to preserve intent. IF an answer conflicts with the repository (for example a proof command that does not exist), THEN the agent SHALL flag it and ask again.

### 4. Draft the document

The agent SHALL use [ticket-step-guideline.template.md](ticket-step-guideline.template.md) as the skeleton and start with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema):

```yaml
---
title: Ticket Step Guideline
description: Ticket steps — split rules, per-layer proofs and autonomy overrides
order: <next free>
---
```

The `description` is a pointer: the agent SHALL front-load "Ticket steps", keep one line and omit the trailing period, and SHALL adapt the wording to the scope's language.

The agent SHALL then write these sections, omitting any that carries no real content:

- **Purpose** — one paragraph: this file overrides the ticket commands' split and validation defaults for this scope.
- **Scope** — the sub-project or paths this guideline governs, and the precedence rule: a nested guideline overrides this one for its subtree.
- **Language and tone** — the language of the step text.
- **Granularity** — the bounds for this scope.
- **Layer order and dependencies** — the dependency direction, the vertical-slicing default, and any justified horizontal prerequisite.
- **One section per layer** — only two things: the layer's split rules and its proof. Paths belong to `organization.md`; commands belong to `technology.md`; the agent SHALL link to them instead of copying them.
- **Step block** — optional; the exact shape written into `## Steps` when the default flat list is not enough.
- **Autonomy** — what makes a step executable by an LLM without a hidden decision, and when to ask the user instead of guessing.
- **Validation and task handoff** — who validates, when, and the step → development task mapping.
- **Mandatory work per ticket type** — only when the repository has such rules.

WHEN the guideline defines one, the step block SHALL be:

```markdown
- [ ] <imperative objective>
  - Scope: <allowed files, modules or contracts>
  - Proof: <command and expected result>
```

The agent SHALL use the local field labels (`Périmètre` / `Preuve` in French), keep exactly three fields — objective, scope, proof — and shall not repeat the layer or dependency in every block, because the order and per-layer sections carry them. The two sub-bullets are deliberate: plain indented lines are not attached to the list item by the Jira converter of the `devticket` skill, if installed, and are lost on a pull, while sub-bullets round-trip exactly.

### 5. Present and confirm

The agent SHALL show the draft, the layer table, and the defaults inherited from the ticket commands and ask:

> "Here is the proposed `ticket-step-guideline.md` for this scope. Does this
> look right, especially the layers, their order and their proofs? Anything to
> add, remove or change?"

The agent SHALL say which sibling harnesses are out of scope; the ticket commands load their guidelines separately. The agent SHALL wait for confirmation before writing.

### 6. Write the file and regenerate the sommaire

WHEN the user confirms, the agent SHALL write the file and run `harness-verify-agents <target-root> --fix`. The command reads every frontmatter, writes the entries and verifies them; the agent SHALL NOT hand-write sommaire entries, the step is done only when the command exits 0, and the agent SHALL report the file path, the targeted harness, the layers covered and the result.

## Can Modify

- `<target-harness>/ticket-step-guideline.md` (or the user-overridden output path)
- the `AGENTS.md` sommaire section of the targeted harness only

## Must NOT

- The agent SHALL NOT split a ticket, touch ticket files, or call the optional `/devticket.<provider>.push` command (if the `devticket` skill is installed).
- The agent SHALL NOT duplicate the tracker mechanics or the default decomposition policy already carried by the ticket command references.
- The agent SHALL NOT duplicate the directory map from `organization.md` or the command list from `technology.md`.
- The agent SHALL NOT invent a layer, a rule, or a proof command the repository does not have.
- The agent SHALL NOT write a guideline that claims repo-wide authority when it targets a nested harness.
- The agent SHALL NOT assume the root harness is the only one in a monorepo.
- The agent SHALL NOT modify the sommaire or the guideline of another harness.
- The agent SHALL NOT write the document without user confirmation.
- The agent SHALL NOT hand-write sommaire entries.

## When to use

- A harness scope has several major layers (API, core, front, …) and tickets are split with a ticket-splitting command (for example `/devticket.steps`, if the `devticket` skill is installed).
- A monorepo has several `AGENTS.md` / `harness/` pairs and one or more of them need distinct split rules, proofs or mandatory work.
- The split conventions and the validation proofs live only in the ticket command references and need a repo-local source of truth.
- An existing `ticket-step-guideline.md` is stale and needs refreshing after the layers or the build commands changed.

## When NOT to use

- The scope is single-layer and inherits everything it needs from an ancestor guideline or from the ticket command defaults.
- WHEN the user wants to split a ticket now, the agent SHALL use the ticket-splitting command (for example `/devticket.steps`, if the `devticket` skill is installed).
- WHEN the user wants a generic harness document on an unrelated topic, the agent SHALL use `/harness.add`.

## Example

**User:** `/harness.designer.ticket-step-guideline apps/api`

**Agent:**

1. Runs `harness-targets`; the command lists `AGENTS.md` at the root and in `apps/api/` and `apps/web/`, with their harness directories and next free orders. The agent targets `apps/api` because the user named it, and reads the root guideline first since it applies to shared infrastructure.
2. Reads `apps/api/harness/organization.md` and `technology.md`.
3. Detects two layers: `api/http/` (proof: `poetry run pytest tests/api/http`) and `api/domain/` (proof: `poetry run pytest tests/api/domain`); states that `domain` must exist before `http`, and that `apps/web` is out of scope.
4. Asks the six questions; the user confirms the layers, chooses French for the step text, keeps the default 1–3 steps, and declares that any HTTP change requires a contract test.
5. Drafts the guideline with a Scope section and one section per layer, each containing its split rules and its proof.
6. Shows the draft, gets confirmation, writes `apps/api/harness/ticket-step-guideline.md`, and runs `harness-verify-agents apps/api --fix`; the step is done only when it exits 0.
