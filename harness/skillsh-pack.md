---
title: Skill packaging
description: Skill packaging rules to apply before adding or changing a file under skills/
order: 5
---

# Skill packaging

Reasons: [ADR 0002](../docs/adr/0002-skill-packaging.md).

- Put each skill in `skills/<name>/SKILL.md` `[adr-0002-01]`.
- Set `name` to the folder name: at most 64 lowercase letters, digits and hyphens `[adr-0002-02]`.
- Write a `description` of at most 1024 characters `[adr-0002-02]`.
- Keep every file of a skill textual and under 2 MB `[adr-0002-03]`.
- Keep secrets out of skills `[adr-0002-04]`.
- Develop skills under `skills/`, never commit one in `.claude/skills/` or `.agents/skills/` `[adr-0002-05]`.
- Keep the repository root free of `SKILL.md` `[adr-0002-06]`.
- Mark an unfinished skill with `metadata.internal: true` `[adr-0002-07]`.
- In `skills.sh.json`, use `groupings` only `[adr-0002-08]`.

Check what the CLI finds with `npx skills add . --list`.
