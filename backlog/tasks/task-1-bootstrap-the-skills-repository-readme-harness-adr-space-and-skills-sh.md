---
id: task-1
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

This repository distributes a set of agent skills that manage the development cycle. Users install the skills with the `skills` CLI (skills.sh). The repository follows https://www.skills.sh/docs/packs and will have a dedicated GitHub Pages site.

This task lays the foundation: an English repository, a short README, a harness, an ADR space, one ADR on the packaging format and the matching harness guideline. It writes no skill and no GitHub Pages site.

### Benefits

- Contributors and agents share one documented packaging format before the first skill lands.
- The packaging decision has a recorded reason and an enforceable guideline.

### Risks

- A pack is created in the skills.sh web UI with a Vercel sign-in. It is not a repository file format. The ADR must separate repository rules from pack publication.
- The skills.sh documentation changes over time. The ADR records the source URLs and the access date.

## Implementation Plan

### Todo

- [ ] Write a short `README.md` in English: purpose, install command (`npx skills add <owner>/<repo>`), link to the documentation

`README.md` exists, names the purpose and shows the install command.

- [ ] Run `/harness.init` for the repository root, in English

`AGENTS.md` and `harness/` exist and `harness-verify-agents . --quiet` exits 0.

- [ ] Run `/scaffold.docs.adr` to set up the ADR space in `docs/adr`

`docs/adr/0001-record-architecture-decisions.md`, `docs/adr/README.md` and `harness/harness-docs-adr.md` exist, and the summary check and link check of the command exit 0.

- [ ] Write an ADR on the packaging format of the skills

The ADR is listed in `docs/adr/README.md` and states the repository layout, the `SKILL.md` requirements, the role of `skills.sh.json`, the pack publication process and the source URLs, each decision with an `[adr-xxxx-yy]` identifier and a reason.

- [ ] Write `harness/skillsh-pack.md`: the guidelines a contributor follows, derived from the packaging ADR

The file links the ADR, every guideline cites an `[adr-xxxx-yy]` identifier, `AGENTS.md` references the file and `harness-verify-agents . --quiet` exits 0.

### Files

- `README.md`
- `AGENTS.md`
- `harness/skillsh-pack.md`
- `harness/harness-docs-adr.md`
- `docs/adr/README.md`
- `docs/adr/0001-record-architecture-decisions.md`
- `docs/adr/0002-skill-packaging.md`

### Test Plan

- Test category: documentation checks — no test file, the repository holds documents only
  - Scenario: the harness manifest is consistent, the ADR summary is current and relative links resolve
  - Environment: working tree of the repository
  - Runner: `harness-verify-agents . --quiet`, then the summary check and link check commands created by `/scaffold.docs.adr`
- Behavior deliberately not tested: installation through `npx skills add`, because the repository holds no skill yet

## Implementation note

- Packaging facts, read on 2026-12-30:
  - https://www.skills.sh/docs/packs: each skill needs a `SKILL.md` with `name` and `description` frontmatter. The pack builder skips invalid skill files, binary files and files larger than 2 MB. A pack is unlisted, not access-controlled: it holds no secret. Install with `npx skills add https://skills.sh/p/<pack-id>`.
  - https://www.skills.sh/docs/customize: an optional root `skills.sh.json` groups skills on the repository page. It changes the display only.
  - The `skills/<skill-name>/SKILL.md` layout is the common convention. Confirm it against https://github.com/vercel-labs/skills before the ADR states it.
- `/harness.init` and `/scaffold.docs.adr` ask questions and wait for confirmation. Run this task in an interactive session, not through `/devtask.workflow.full`.

## Research

- Research report: none
- Key findings: see the implementation note

## Further consideration

- Build the dedicated GitHub Pages site.
- Add the development-cycle skills and name the list to ship.
- Create the pack in the skills.sh web UI once the skills are published.
