# /harness.add.glossary

Extract, from the source code, a **mental model** of a domain plus the **key
concepts** and **behavioural formulas** that explain how the system works, and
write it to a `harness/glossary.md` file with the same frontmatter as every other
harness document.

This is a nested variant of `/harness.add`. Where `/harness.add` documents a
topic from the user's description, `/harness.add.glossary` performs a **static
read of the source** to build one specific document — a glossary — regardless of
what changed recently.

## Arguments

- `[instructions]` — optional. Free-form instructions that override the
  defaults. The most common overrides are:
  - a custom output path (default: `<harness>/glossary.md`, or
    `<harness>/glossary.<topic>.md` when the glossary is scoped to a domain —
    e.g. `glossary.safety.md`)
  - a scope (a namespace, a directory, or a set of files to read)
  - a language for the output (default: English, or the language of the existing
    harness documents)

  When omitted, use the defaults.

## Output

- `<harness>/glossary.md` (or `glossary.<topic>.md`) — the glossary document,
  starting with a frontmatter
- A regenerated `AGENTS.md` sommaire that includes the new file

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before creating or modifying a harness document.
- An `AGENTS.md` must exist at the project root (or sub-folder). If it does not,
  tell the user to run `/harness.init` first.
- A `harness/` directory should exist. If it does not, create it.
- The repository should be readable source code. If the target is not a code
  repository, tell the user.

## Core principle

A glossary is a **teaching document**, not a dictionary. A dictionary defines
each term in isolation; a glossary gives the reader the *mental model* of the
domain — how the pieces fit together and in what order they run — and then, entry
by entry, the precise meaning and behaviour of each piece. Someone who reads only
the opening orientation paragraph should already understand how the domain works.

Three things belong in a glossary:

- **A mental model** — one orientation paragraph at the top that gives the shape
  of the system: the actors, the concerns they juggle, the pipeline that links
  them, and the order in which the reader should walk the entries (e.g.
  "measures → evaluation → flags → reasons → commands"). It names the two or
  three central abstractions and how they interact, so every later entry slots
  into a known place.
- **Key concepts** — the domain entities, central variables, and pivotal
  functions an agent must understand to reason about the code (e.g. a `Task`, a
  `retry budget`, a `sync hash`).
- **Behavioural formulas** — the computations, thresholds, ratios, invariants,
  or derived values that explain *what the system does* (e.g. how a backoff is
  computed, how a priority is ranked, how a validity window is derived).

Rules belong in `harness/guidelines.md`; paths belong in
`harness/organization.md`. Do not duplicate them here.

Never invent a concept or a formula. Every entry must be traceable to the
source it was extracted from.

## Entry template

Each glossary entry follows this exact shape:

```markdown
* **concept** - explanation (variable + formula)

  Teaching paragraph: the *why*, a worked example with the real defaults, the
  frequent misreading, the parallel names used elsewhere in the code.

  Sources: `path/to/file.py:123`, `path/to/other.py:45`
```

Where:

- `**concept**` — the term, in bold.
- `explanation` — a one-line explanation of what it means.
- `(variable + formula)` — the variable(s) involved and the formula or
  behavioural expression, when the concept has one. Omit the parenthesised part
  for pure concepts with no formula.
- the following paragraph — **a teaching paragraph, not a filler paragraph**.
- the `Sources:` line — links (relative paths, with `:line` when useful) to the
  source files where the concept lives.

### How to teach in one paragraph

The second paragraph is where the pedagogy lives. Make it earn its place:

- Lead with the **mechanism** (the *why*), not a restatement of the definition.
- Give a **worked example using the actual default values** read from the source.
  "Threshold 100 mm over 24 h" teaches more than "a configurable threshold".
- **Pre-empt the mistake** an agent would otherwise make. Naming the trap is the
  highest-value sentence in the entry: e.g. a raw register reads `450` but means
  `45°`; 350° and 10° average to `0°`, not `180°`.
- **Connect the entry to its neighbours by name** — the alternate names used
  elsewhere in the code (`SafetyPolicy`/`SafetyFamily` for the master side,
  config-param names) — so the reader can navigate from the glossary to the
  source.
- Reach for an **analogy or a sequence of questions** when it clarifies the
  mechanism (e.g. "read them as three questions asked in order: *is the feature
  off? … is an alarm demanding safety? … is the weather itself dangerous?*").
- Keep the prose **tight and flowing**: one bold term, one-line explanation, one
  teaching paragraph, one `Sources:` line. Prefer sentences over bullet soup.

## Workflow

### 1. Resolve the target

1. Locate the `AGENTS.md` (project root, or the sub-folder if the user asked for
   a sub-project). The `<harness>` directory is the `harness/` directory next to
   it.
2. Read the existing `harness/*.md` files so the glossary:
   - does not duplicate `guidelines.md` (rules) or `organization.md` (paths)
   - matches the tone of the other documents
   - can pick a sensible `order` value (next free after the existing ones)
3. If `[instructions]` give a custom output path, use it instead of the default
   `<harness>/glossary.md`. When the user scopes the glossary to one domain,
   prefer `glossary.<topic>.md` (e.g. `glossary.safety.md`) so several domain
   glossaries can coexist.

### 2. Read the source

Explore the codebase and collect concepts and formulas. Use this
exploration strategy:

- use `glob` to list the source files (adapt to the language: `*.py`, `*.ts`,
  `*.go`, ...)
- read 10–30 representative files — entry points, core modules, the most
  imported files
- use `grep` for signals of behavioural formulas: numeric thresholds, constants
  in upper case, arithmetic on domain values, comparison operators in guards,
  `min`/`max`/`clamp`, percentage or ratio computations

For each candidate, record:

- the term and its one-line explanation
- the variable(s) and the formula (if any)
- the source location(s) (`file:line`)
- the material for the teaching paragraph: the mechanism, the default values, a
  likely misreading, the alternate names

Only keep concepts that are **consistent across the code** — a term used once is
probably not a key concept.

### 3. Build the mental model

Before ranking entries, write the orientation paragraph. This is the part that
turns a list of definitions into a glossary:

1. Identify the **central abstractions and the pressure they juggle** (e.g.
   "safety protects the trackers from two independent hazards: wind and snow").
2. Identify the **pipeline** that connects them and the **reading order** that
   mirrors it (e.g. "measures → evaluation → flags → reasons → commands").
3. State that order explicitly at the end of the paragraph ("Read the entries
   below in that order") and then order the entries to match it — not
   alphabetically, not by importance.

### 4. Rank and select

1. Rank the collected concepts by pertinence: prefer concepts that are central
   (used by many modules), that carry a formula, that an agent would otherwise
   misinterpret, and that the mental model needs in order to be coherent.
2. Aim for a **focused set** (roughly 10 entries). Keep tightly-coupled entries
   together even if that pushes past 10 — a mental model with a missing step is
   worse than one that is one entry long.
3. If the candidate set is large, present the selection with a one-line
   justification each, list the concepts left out, and ask the user with the
   `question` tool whether they want to remove any kept one or add any leftover.
   Loop until the user is satisfied with the final set.
4. Confirm the final list with the user before writing.

### 5. Draft the glossary

Write the document with a frontmatter, followed by the H1 heading (using the
`title`), a one-line standfirst, the **mental model** paragraph, and the entries
in mental-model order:

```markdown
---
title: Glossary
description: Key concepts and behavioural formulas extracted from the source
order: 6
---

# Glossary

Key concepts and behavioural formulas extracted from the source code.

**Mental model.** One orientation paragraph: the actors, the concerns they
juggle, the pipeline that links them, and the order in which to read the
entries. End with the reading order, then follow it in the entries below.

* **concept** - explanation (variable + formula)

  Teaching paragraph: the *why*, a worked example with the real defaults, the
  frequent misreading, the parallel names used elsewhere in the code.

  Sources: `path/to/file.py:123`
```

Rules for writing:

- Start with the frontmatter defined in [agents.template.md](agents.template.md#frontmatter-schema).
- Open the body with the **mental model** paragraph, bold-labelled
  (`**Mental model.**`) so it is unmistakable.
- One entry per concept, in the exact template shape (see above), in
  mental-model order.
- Keep each explanation to one line; put the teaching in the following
  paragraph, and make that paragraph teach (see "How to teach in one
  paragraph").
- Include the formula only when the concept has one — a pure concept entry has
  no parenthesised part.
- Always include the `Sources:` line, with `:line` where useful.
- Keep the document lean: no empty sections, no rules, no directory maps.

### 6. Present and confirm

Show the draft glossary to the user and ask:

> "Here is the proposed `glossary.md`. Does this look right, especially the
> mental model and the worked examples? Anything to add, remove or change?"

Wait for confirmation before writing.

### 7. Write the file and regenerate the sommaire

Write the file, then regenerate the sommaire:

```bash
harness-verify-agents <project-root> --fix
```

The command reads every frontmatter and writes the entries; never hand-write sommaire entries. Report the file path created.

### 8. Verify

```bash
harness-verify-agents <project-root> --quiet
```

Done only when it exits 0. Report the result to the user.

## Can Modify

- `harness/glossary.md` (or `glossary.<topic>.md`, or the user-overridden output
  path)
- the `AGENTS.md` sommaire section

## Must NOT

- Modify source code.
- Duplicate rules (belongs in `guidelines.md`) or directory maps (belongs in
  `organization.md`).
- Invent a concept or a formula that is not traceable to the source.
- Write a flat dictionary: a glossary without a mental model, or entries whose
  second paragraph only restates the definition, is incomplete.
- Write an empty glossary — if no useful concept is found, tell the user and
  write nothing.
- Hand-write sommaire entries.

## When to use

- The user wants a vocabulary document so an agent attaches the right meaning to
  the domain terms it meets in the code.
- The user wants the domain's mental model and its behavioural formulas
  (thresholds, ratios, invariants) captured before they are lost in the source.
- After `/harness.init`, to complete the harness with a glossary.

## When NOT to use

- To discover what changed and needs documenting — use `/harness.improve`.
- To document architecture rules — use `/harness.add`.
- To audit compliance — use `/harness.audit`.

## Example

**User:** `/harness.add.glossary`

**Agent:**

1. Locates `AGENTS.md` at the root, reads `harness/technology.md`,
   `organization.md`, `guidelines.md`, `security.md`, `molecule-tests.md`.
2. Reads 20 representative source files across `applications/` and `bin/`.
3. Collects 13 concepts, keeps the 10 most relevant, presents them with the 3
   left out, and asks the user which to remove or add.
4. Drafts the mental model, then `harness/glossary.md`:

```markdown
---
title: Glossary
description: Key concepts and behavioural formulas extracted from the source
order: 6
---

# Glossary

Key concepts and behavioural formulas extracted from the source code.

**Mental model.** A sync keeps a local copy of a remote issue in step with the
remote. Three actors: the *issue* (the data), the *sync hash* (its fingerprint),
and the *retry budget* (the resilience of the transfer). Each pull compares the
hash, and each failed attempt spends the budget. Read the entries in that order:
data → fingerprint → budget.

* **sync hash** - fingerprint used to detect that a remote issue changed since
  the last pull (variable: `synced_hash`; formula:
  `sha256(summary + "\n\n" + body)[:16]`)

  Stored in the issue frontmatter and compared on every
  `/devticket.<provider>.pull` to decide whether the local file is stale. The
  hash covers the summary and markdown body, not `flags` or unknown local keys.
  A common misreading is to treat it as a timestamp — it is a content hash, so a
  metadata-only edit on the remote still changes it while a no-op edit does not.

  Sources: `devticket/scripts/devticket_store.py:357`

* **retry budget** - number of attempts left before a sync gives up
  (variable: `remaining`; formula: `max_retries - attempts`)

  Reaches zero after five failed attempts, at which point the issue is flagged
  for manual review instead of retried. The same value is surfaced to the user as
  `attempts_left`.

  Sources: `linear/scripts/linear_sync.py:142`
```

5. Regenerates the `AGENTS.md` sommaire and runs `harness-verify-agents`.
