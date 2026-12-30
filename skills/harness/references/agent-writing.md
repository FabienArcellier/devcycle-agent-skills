# Agent Writing

Reference for writing the documents an agent consumes: `harness/*.md` files and
the `AGENTS.md` sommaire. WHEN the agent creates a harness document or modifies
an existing one, the agent SHALL read this reference.

A harness document is reference material loaded on demand, not a page for a human
reader. The agent follows a process: it decides when to read the file, what to
apply, and when to stop. Writing for it means making those three decisions
predictable.

## Context pointers

A pointer is an always-loaded line that names out-of-context material and the
condition for reaching it: the frontmatter `description`, or the sommaire line
in `AGENTS.md`. The pointer's wording, not its target, decides when the agent
reaches the material.

- The agent SHALL front-load the leading word in the `description`.
- The agent SHALL use one trigger per genuinely distinct branch. Synonyms that rename one branch are the same branch written twice.
- The agent SHALL cut identity the body already carries.
- WHEN a must-have document sits behind a vague pointer, the agent SHALL sharpen the pointer before inlining the material.

## Two loads

- **Context load** is what sits in the window every turn (an `AGENTS.md` line, a `description`). Every added line costs tokens and attention whether or not it fires.
- **Cognitive load** is what the human must hold to know which document exists and when to open it. The agent SHALL spend it where human judgement matters.

A document reached only through a pointer costs one line. A document with no
pointer rides entirely on cognitive load.

## Information hierarchy

Content is either **steps** (ordered actions) or **reference** (rules and facts
consulted on demand). The agent SHALL place each piece on the ladder:

1. **In-file step** — what the agent does, in order.
2. **In-file reference** — consulted on demand; a flat peer-set of rules is a fine arrangement.
3. **Disclosed reference** — pushed into a sibling file, reached by a pointer.

- The agent SHALL inline what every branch needs and disclose what only some branches reach.
- The agent SHALL keep a concept's definition, rules and caveats under one heading (co-location) rather than scattering them.
- The agent SHALL avoid sprawl: a document too long dilutes attention even when every line is live; split by branch or by sequence.

## Completion criteria

Every step SHALL end on a condition that says "done".

- The agent SHALL make the bound checkable: "`harness-verify-agents` passes" can be checked, "the document is clear" cannot.
- The agent SHALL demand enough: "every rule in the file applied" forces the work, "produce a list" does not.
- IF the agent finishes a step too early, THEN the agent SHALL sharpen the bound before hiding the later steps.

## Leading words

A leading word is a compact concept already living in the model's pretraining,
repeated as a token rather than a sentence, that anchors behaviour in few
tokens.

- The agent SHALL prefer an existing, sharp word (`tight`, `red`, `relentless`) to a three-adjective paraphrase.
- The agent SHALL hunt triads and paraphrases that collapse into one word.
- The agent SHALL state the positive target. A prohibition drags the banned behaviour into context; the agent SHALL keep a prohibition only as a hard guardrail, paired with the positive target.

## Pruning

- **Single source of truth**: one meaning, one place. Duplication costs twice in maintenance and inflates a rule's prominence past its real rank.
- The **environment** (config, scripts, `--help`, directory layout) is a source of truth too. A document that restates it is a cache: it earns its load only when the lookup is expensive. The agent SHALL write what the agent cannot find by looking.
- The agent SHALL check every line for **relevance**: does it still bear on what the document does? Without pruning, the default fate is sediment — stale layers settling because adding feels safe and removing feels risky.
- The agent SHALL hunt **no-ops**: an instruction the model already obeys by default pays load to say nothing. WHEN a sentence fails this test, the agent SHALL delete the whole sentence rather than trim words from it.

## Harness mechanics

- Frontmatter SHALL declare `title` and `description`.
- The `description` is copied verbatim into the sommaire: the agent SHALL make it self-contained, one line, with no trailing period.
- The agent SHALL use one topic per file and a lowercase hyphenated filename.
- The agent SHALL link neighbouring documents relatively: `[molecule-tests.md](molecule-tests.md)` between harness documents.
- The agent SHALL NOT hand-edit the generated block in `AGENTS.md`.
- WHEN the agent writes or changes a harness document, the agent SHALL run `harness-verify-agents . --fix`; the step is done only when the command exits 0.

## Checklist

WHEN the agent finishes a harness document, the agent SHALL check each item:

- [ ] The agent SHALL confirm that no other `harness/` file covers the topic.
- [ ] The agent SHALL confirm that the leading word of the `description` triggers reading.
- [ ] The agent SHALL give each step a checkable completion criterion.
- [ ] The agent SHALL NOT duplicate a rule from another document or from the environment.
- [ ] The agent SHALL keep every modified line relevant and SHALL delete no-op sentences.
- [ ] The agent SHALL point every relative link to an existing file.
- [ ] The agent SHALL run `harness-verify-agents` until it reports no error.
