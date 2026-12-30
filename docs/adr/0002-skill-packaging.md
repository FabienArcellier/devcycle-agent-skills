---
title: "Skill packaging"
summary: "How a skill is laid out so that the skills CLI and skills.sh packs can install it."
status: Applied
---

# 2. Skill packaging

Date: 2026-12-30

## Context

**Scope**: repository layout, `SKILL.md` requirements, files a skill holds,
installation and pack publication. Out of scope: the content of each skill, and
how a skill that needs a CLI is distributed.

Sources, read on 2026-12-30:

* <https://www.skills.sh/docs/packs>
* <https://www.skills.sh/docs/customize>
* <https://github.com/vercel-labs/skills/blob/main/docs/commands.md>
* <https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md> (commit `d39719a`)
* <https://agentskills.io/specification>

### Installation

`skills add` accepts these sources:

```bash
npx skills add FabienArcellier/devcycle-agent-skills
npx skills add https://github.com/FabienArcellier/devcycle-agent-skills
npx skills add FabienArcellier/devcycle-agent-skills@<tag-or-full-sha> --skill <name>
npx skills add https://github.com/FabienArcellier/devcycle-agent-skills/tree/main/skills/<name>
npx skills add git@github.com:FabienArcellier/devcycle-agent-skills.git
npx skills add ./local-clone
```

`--list` shows the skills of a source without installing them.

### Discovery

The CLI finds `skills/<name>/SKILL.md` and catalog layouts
`skills/<category>/<name>/SKILL.md`, up to 3 levels. It also walks
`skills/.curated/`, `skills/.experimental/`, `skills/.system/` and the project
folders of agents. The `paths` field of `skills.sh.json` adds directories.

### Packs

A pack is an unlisted collection of skills. It is created on skills.sh, not in
the repository:

1. Sign in with Vercel and open "Create pack".
2. Name the pack and choose the Vercel team.
3. Add the skills of this repository.
4. Copy the command `npx skills add https://skills.sh/p/<pack-id>`.

## Decision

* **[adr-0002-01]** Each skill lives in `skills/<name>/SKILL.md`.

> The CLI finds it without `skills.sh.json`. Discarded: the catalog layout, whose paths are longer.

* **[adr-0002-02]** `name` and `description` follow the Agent Skills specification: `name` has at most 64 lowercase letters, digits and hyphens and matches the folder name; `description` has at most 1024 characters.

> The CLI skips a skill without them. The specification keeps the skill portable across agents.

* **[adr-0002-03]** A skill holds no binary file and no file over 2 MB.

> The pack builder omits them, so the installed skill would be incomplete.

* **[adr-0002-04]** A skill holds no secret.

> A pack is unlisted, not access-controlled: anyone with its URL reads it.

* **[adr-0002-05]** No skill is committed in `.claude/skills/` or `.agents/skills/`.

> The CLI discovers these folders and would publish the skill.

* **[adr-0002-06]** The repository root holds no `SKILL.md`.

> A root `SKILL.md` changes what discovery returns.

* **[adr-0002-07]** A work-in-progress skill sets `metadata.internal: true`.

> Default discovery hides it, so it can be merged before it is ready.

* **[adr-0002-08]** `skills.sh.json` is optional and holds `groupings` only.

> `groupings` changes the display on skills.sh. `paths` changes what gets installed. Discarded: `paths`, the flat layout does not need it.

## Consequences

* A contributor adds a skill by adding one folder.
* A binary asset needs another distribution channel.
* The sources can change. A reader checks them again before changing a decision.

## Reference files

| Decision | File | Role |
|----------|------|------|
| adr-0002-01 | [harness/organization.md](../../harness/organization.md) | repository layout table |
| adr-0002-01 | [README.md](../../README.md) | `Install`: the command users run |

## Enforcement

| Decision | Relay |
|----------|-------|
| adr-0002-01 to adr-0002-08 | [harness/skillsh-pack.md](../../harness/skillsh-pack.md) |
| adr-0002-02 | [test_skill_metadata_should_follow_the_agent_skills_specification.py](../../tests/checks/test_skill_metadata_should_follow_the_agent_skills_specification.py) |
