---
title: Skill instructions
description: How a skill carries an instruction, with a command, a script or EARS
order: 7
---

# Skill instructions

Reasons: [ADR 0003](../docs/adr/0003-skill-instructions.md).

- Carry an instruction with a command or a script when its result follows from files or command output, without judgement `[adr-0003-01]` `[adr-0003-02]`.
- Otherwise, write the instruction in EARS `[adr-0003-01]` `[adr-0003-04]`.
- Write one EARS sentence per instruction, in the fixed clause order `WHILE <preconditions>, WHEN <trigger>, the <system> SHALL <response>` `[adr-0003-04]`.
- Treat imperative prose addressed to the agent as an instruction; keep examples, placeholders, data and output formats unchanged unless they direct agent behaviour `[adr-0003-03]`.
- Apply the rule to every skill under `skills/` and to every template that holds instructions `[adr-0003-05]`.
