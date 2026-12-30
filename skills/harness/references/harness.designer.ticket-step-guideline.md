# /harness.designer.ticket-step-guideline

Design a `ticket-step-guideline.md` for one harness scope: the
repo-local override that tells the ticket-splitting command (for example
`/devticket.steps`, if the `devticket` skill is installed) how to split a
ticket into autonomous steps and how to validate each major layer.

In a monorepo, several sub-projects can each own an `AGENTS.md` / `harness/`
pair. The guideline belongs to the harness that owns the scoped paths; run this
command once per harness that needs one. A nested guideline overrides its
ancestors for its subtree, and the ticket commands load every guideline on the
path of the scopes they touch.

This command writes one document and does not split tickets itself. The
resulting guideline is read by the ticket commands when it exists; it overrides
their defaults without replacing their mechanics.

## Arguments

- `[instructions]` — optional. Free-form instructions that override the
  defaults. The most common overrides are:
  - a target harness: the directory holding the `AGENTS.md` (default: the
    repository root; in a monorepo, ask which harness when the target is
    ambiguous)
  - a custom output path (default:
    `<target-harness>/ticket-step-guideline.md`)
  - layer names or boundaries to consider
  - a language for the output (default: the language of the existing harness
    documents, or English)

  When omitted, use the defaults.

## Output

- `<target-harness>/ticket-step-guideline.md` — the scoped guideline, starting
  with a frontmatter
- A regenerated `AGENTS.md` sommaire next to the targeted guideline that includes
  the new file

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before creating or modifying a
  harness document.
- Read the generic model in
  [ticket-step-guideline.template.md](ticket-step-guideline.template.md). The
  local document instantiates that model; the model itself is not copied
  verbatim.
- List every `AGENTS.md` in the repository, at the root and in nested
  directories, excluding vendored directories (`.venv`, `node_modules`, vendor,
  build output). The command targets one of them. If none exists, tell the user
  to run `/harness.init` first.
- A `harness/` directory should exist next to the targeted `AGENTS.md`. If it
  does not, create it.
- `harness/organization.md` and `harness/technology.md` are the preferred
  sources for layers and proof commands. If they are missing, derive the layers
  from the directory tree and the commands from the build files, and tell the
  user which source was missing.

## Core principle

The command references are the base; this document is the override. Write only
what the ticket-splitting command (for example `/devticket.steps`, if the
`devticket` skill is installed) cannot know from the ticket and the
targeted scope:

- the major layers of this scope and their dependency order;
- the split rules and the validation proof for each layer;
- the language and tone of the step text;
- the granularity bounds;
- the mandatory work per ticket type.

Do not restate the tracker mechanics (pull, push, `## Steps` placement,
provider-encoded blocks, preservation) or the default decomposition policy.
If the `devticket` skill is installed, link to its `references/devticket.steps.md` instead.

When installed, `/devticket.steps` already slices vertically by default, using a tracer bullet
or walking skeleton when relevant, and asks the user when the split is
ambiguous. A guideline is warranted when the scope has several major layers. In a single-layer scope, say so and ask the user whether
to continue; the ticket commands work without it. A monorepo does not need one
guideline per directory: create one for a nested harness only when its layers,
proofs or rules differ from its ancestors. A nested harness without a guideline
inherits the nearest ancestor guideline through the ticket commands.

## Workflow

### 1. Resolve the target

1. List every `AGENTS.md` in the repository, at the root and in nested
   directories. If `[instructions]` name a sub-project, select its `AGENTS.md`;
   otherwise select the root. If several candidates remain and the target is
   ambiguous, ask which harness to design with the `question` tool. Never
   silently assume the root when the user named a sub-project.
   The `<target-harness>` directory is the `harness/` directory next to the
   selected `AGENTS.md`.
2. Read the existing `<target-harness>/*.md` files, especially:
   - `organization.md` for the layers, their paths and their entry points;
   - `technology.md` for the build, test and lint commands that can serve as
     proofs;
   - the existing `ticket-step-guideline.md`, if any — this becomes an update,
     and valid content is preserved.
3. Read the guideline of the nearest ancestor harness, if any. The new document
   overrides it only where this scope differs; do not copy the ancestor.
4. If `[instructions]` give a custom output path, use it instead of the default
   `<target-harness>/ticket-step-guideline.md`.
5. Note the next free `order` value after the existing frontmatters.

### 2. Detect candidate layers

Build a short list from `organization.md`, confirmed against the directory tree:

- the major modules with distinct responsibilities (for example API, product
  core, front, infrastructure, skills);
- for each one: its name, its paths, and the proof command from
  `technology.md`;
- the dependency direction: which layer must exist before another.

Layers owned by another harness are out of scope: the ticket commands load that
harness's guideline separately. If a layer spans two harnesses, keep only the
part owned by the target and say where the boundary is.

Present the detected layers and dependencies in one short paragraph and ask the
user to confirm, add or remove layers before going into per-layer details. Use
the `question` tool. Do not invent a layer the repository does not have.

### 3. Interview the user

Ask one question at a time, at most six. Skip anything already clear from the
repository or the user's instructions. Propose defaults so the user can just
confirm.

1. **Layers and order** — "I detected these layers: …. Is the dependency order
   correct, when may one step cross several layers, and are there horizontal
   prerequisites that cannot be sliced vertically?"
2. **Language and tone** — "Which language should the step text use? (default:
   the language of the existing harness documents)"
3. **Granularity** — "How many steps per ticket? (default: 1–3, chosen by
   complexity: simple 1, normal 2, complex 3)"
4. **Per-layer rules and proofs** — "For each layer, what makes a good step, and
   which command proves it is done?" Accept a table, one row per layer.
5. **Mandatory work per ticket type** — "Does a ticket of a given type always
   require tests, harness docs, a migration, a changelog entry or a security
   review?"
6. **Validation handoff** — "Does one step map to one development task, and who
   validates the work?" (default: one step = one development task, the user
   validates at the end)

Record the answers verbatim enough to preserve intent. If an answer conflicts
with the repository (for example a proof command that does not exist), flag it
and ask again.

### 4. Draft the document

Use [ticket-step-guideline.template.md](ticket-step-guideline.template.md) as
the skeleton. Start with the frontmatter defined in
[agents.template.md](agents.template.md#frontmatter-schema):

```yaml
---
title: Ticket Step Guideline
description: Ticket steps — split rules, per-layer proofs and autonomy overrides
order: <next free>
---
```

The `description` is a pointer: front-load "Ticket steps", one line, no trailing
period. Adapt the wording to the scope's language.

Then write these sections, omitting any that carries no real content:

- **Purpose** — one paragraph: this file overrides the ticket commands' split
  and validation defaults for this scope.
- **Scope** — the sub-project or paths this guideline governs, and the
  precedence rule: a nested guideline overrides this one for its subtree.
- **Language and tone** — the language of the step text.
- **Granularity** — the bounds for this scope.
- **Layer order and dependencies** — the dependency direction, the
  vertical-slicing default, and any justified horizontal prerequisite.
- **One section per layer** — only two things: the layer's split rules and its
  proof. Paths belong to `organization.md`; commands belong to
  `technology.md`; link to them instead of copying them.
- **Step block** — optional; the exact shape written into `## Steps` when the
  default flat list is not enough.
- **Autonomy** — what makes a step executable by an LLM without a hidden
  decision, and when to ask the user instead of guessing.
- **Validation and task handoff** — who validates, when, and the step →
  development task mapping.
- **Mandatory work per ticket type** — only when the repository has such rules.

When the guideline defines one, the step block is:

```markdown
- [ ] <imperative objective>
  - Scope: <allowed files, modules or contracts>
  - Proof: <command and expected result>
```

Use the local field labels (`Périmètre` / `Preuve` in French). Keep exactly
three fields: objective, scope, proof. The layer and the dependency are carried
by the order and by the per-layer sections, so do not repeat them in every
block. The two sub-bullets are deliberate: plain indented lines are not attached
to the list item by the Jira converter of the `devticket` skill, if installed, and are lost on a pull, while sub-bullets
round-trip exactly.

### 5. Present and confirm

Show the draft, the layer table, and the defaults inherited from the ticket
commands. Ask:

> "Here is the proposed `ticket-step-guideline.md` for this scope. Does this
> look right, especially the layers, their order and their proofs? Anything to
> add, remove or change?"

Say which sibling harnesses are out of scope; the ticket commands load their
guidelines separately. Wait for confirmation before writing.

### 6. Write the file and regenerate the sommaire

Write the file, then regenerate the sommaire of the targeted `AGENTS.md`:

```bash
harness-verify-agents <target-root> --fix
```

The command reads every frontmatter and writes the entries; never hand-write
sommaire entries. Report the file path, the targeted harness, and the layers
covered.

### 7. Verify

```bash
harness-verify-agents <target-root> --quiet
```

Done only when it exits 0. Report the result to the user.

## Can Modify

- `<target-harness>/ticket-step-guideline.md` (or the user-overridden output
  path)
- the `AGENTS.md` sommaire section of the targeted harness only

## Must NOT

- Split a ticket, touch ticket files, or call the optional `/devticket.<provider>.push` command (if the `devticket` skill is installed).
- Duplicate the tracker mechanics or the default decomposition policy already
  carried by the ticket command references.
- Duplicate the directory map from `organization.md` or the command list from
  `technology.md`.
- Invent a layer, a rule, or a proof command the repository does not have.
- Write a guideline that claims repo-wide authority when it targets a nested
  harness.
- Assume the root harness is the only one in a monorepo.
- Modify the sommaire or the guideline of another harness.
- Write the document without user confirmation.
- Hand-write sommaire entries.

## When to use

- A harness scope has several major layers (API, core, front, …) and tickets are
  split with a ticket-splitting command (for example `/devticket.steps`, if the
  `devticket` skill is installed).
- A monorepo has several `AGENTS.md` / `harness/` pairs and one or more of them
  need distinct split rules, proofs or mandatory work.
- The split conventions and the validation proofs live only in the ticket
  command references and need a repo-local source of truth.
- An existing `ticket-step-guideline.md` is stale and must be refreshed after
  the layers or the build commands changed.

## When NOT to use

- The scope is single-layer and inherits everything it needs from an ancestor
  guideline or from the ticket command defaults.
- The user wants to split a ticket now — use the ticket-splitting command (for example `/devticket.steps`, if the `devticket` skill is installed).
- The user wants a generic harness document on an unrelated topic — use
  `/harness.add`.

## Example

**User:** `/harness.designer.ticket-step-guideline apps/api`

**Agent:**

1. Finds `AGENTS.md` at the root and in `apps/api/` and `apps/web/`; targets
   `apps/api` because the user named it. Reads the root guideline first, since
   it applies to shared infrastructure.
2. Reads `apps/api/harness/organization.md` and `technology.md`.
3. Detects two layers: `api/http/` (proof: `poetry run pytest tests/api/http`)
   and `api/domain/` (proof: `poetry run pytest tests/api/domain`); states that
   `domain` must exist before `http`, and that `apps/web` is out of scope.
4. Asks the six questions; the user confirms the layers, chooses French for the
   step text, keeps the default 1–3 steps, and declares that any HTTP change
   requires a contract test.
5. Drafts the guideline with a Scope section, one section per layer, each
   containing its split rules and its proof.
6. Shows the draft, gets confirmation, writes
   `apps/api/harness/ticket-step-guideline.md`, regenerates the
   `apps/api/AGENTS.md` sommaire and runs `harness-verify-agents apps/api
   --quiet`.
