# Agent Writing

Reference for writing the documents an agent consumes: `harness/*.md` files and
the `AGENTS.md` sommaire. Read it before creating a harness document and every
time you modify an existing one.

A harness document is reference material loaded on demand, not a page for a human
reader. The agent follows a process: it decides when to read the file, what to
apply, and when to stop. Writing for it means making those three decisions
predictable.

## Context pointers

A pointer is an always-loaded line that names out-of-context material and the
condition for reaching it: the frontmatter `description`, or the sommaire line
in `AGENTS.md`. The pointer's wording, not its target, decides when the agent
reaches the material.

- Front-load the leading word in the `description`.
- One trigger per genuinely distinct branch. Synonyms that rename one branch are
  the same branch written twice.
- Cut identity the body already carries.
- A must-have document behind a vague pointer is a variance bug: sharpen the
  pointer before inlining the material.

## Two loads

- **Context load** is what sits in the window every turn (an `AGENTS.md` line, a
  `description`). Every added line costs tokens and attention whether or not it
  fires.
- **Cognitive load** is what the human must hold to know which document exists
  and when to open it. Spend it where human judgement matters.

A document reached only through a pointer costs one line. A document with no
pointer rides entirely on cognitive load.

## Information hierarchy

Content is either **steps** (ordered actions) or **reference** (rules and facts
consulted on demand). Place each piece on the ladder:

1. **In-file step** — what the agent does, in order.
2. **In-file reference** — consulted on demand; a flat peer-set of rules is a
   fine arrangement.
3. **Disclosed reference** — pushed into a sibling file, reached by a pointer.

- Inline what every branch needs; disclose what only some branches reach.
- Keep a concept's definition, rules and caveats under one heading
  (co-location) rather than scattering them.
- Avoid sprawl: a document too long dilutes attention even when every line is
  live. Split by branch or by sequence.

## Completion criteria

Every step ends on a condition that says "done".

- Make the bound checkable: "`harness-verify-agents` passes" can be checked, "the
  document is clear" cannot.
- Demand enough: "every rule in the file applied" forces the work, "produce a
  list" does not.
- If the agent finishes a step too early, sharpen the bound before hiding the
  later steps.

## Leading words

A leading word is a compact concept already living in the model's pretraining,
repeated as a token rather than a sentence, that anchors behaviour in few
tokens.

- Prefer an existing, sharp word (`tight`, `red`, `relentless`) to a three-
  adjective paraphrase.
- Hunt triads and paraphrases that collapse into one word.
- State the positive target. A prohibition drags the banned behaviour into
  context; keep it only as a hard guardrail, paired with the positive target.

## Pruning

- **Single source of truth**: one meaning, one place. Duplication costs twice in
  maintenance and inflates a rule's prominence past its real rank.
- The **environment** (config, scripts, `--help`, directory layout) is a source
  of truth too. A document that restates it is a cache: it earns its load only
  when the lookup is expensive. Write what the agent cannot find by looking.
- Check every line for **relevance**: does it still bear on what the document
  does? Without pruning, the default fate is sediment — stale layers settling
  because adding feels safe and removing feels risky.
- Hunt **no-ops**: an instruction the model already obeys by default pays load
  to say nothing. When a sentence fails this test, delete the whole sentence
  rather than trimming words from it.

## Harness mechanics

- Frontmatter requires `title` and `description`; `order` is optional.
- The `description` is copied verbatim into the sommaire: self-contained, one
  line, no trailing period.
- One topic per file; lowercase hyphenated filename.
- Link neighbouring documents relatively: `[molecule-tests.md](molecule-tests.md)` between harness documents.
- Never hand-edit the generated block in `AGENTS.md`.

```bash
harness-verify-agents . --fix
harness-verify-agents . --quiet
```

## Checklist

- [ ] The topic is not already covered by another `harness/` file.
- [ ] The `description` triggers reading through its leading word.
- [ ] Steps carry a checkable completion criterion.
- [ ] No rule duplicates another document or the environment.
- [ ] Every modified line stays relevant; no-op sentences are deleted.
- [ ] Relative links point to existing files.
- [ ] `harness-verify-agents` passes without error.
