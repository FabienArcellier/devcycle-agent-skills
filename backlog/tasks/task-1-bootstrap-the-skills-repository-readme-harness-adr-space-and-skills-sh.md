---
id: task-1
depends: []
flags:
  researched: true
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

This repository distributes a set of agent skills that manage the development cycle. Users install the skills with the `skills` CLI (skills.sh). The repository follows https://www.skills.sh/docs/packs and has a dedicated GitHub Pages site.

This task lays the foundation: an English repository, a short README, a harness, an ADR space, one ADR on the packaging format, the matching harness guideline and a first GitHub Pages site. It writes no skill.

### Benefits

- Contributors and agents share one documented packaging format before the first skill lands.
- The packaging decision has a recorded reason and an enforceable guideline.
- Visitors find the purpose and the install command on one public page.

### Risks

- A pack is created in the skills.sh web UI with a Vercel sign-in. It is not a repository file format. The ADR must separate repository rules from pack publication.
- The skills.sh documentation changes over time. The ADR records the source URLs and the access date.
- The repository owner must set the GitHub Pages source to "GitHub Actions" in the repository settings.

## Implementation Plan

### Todo

- [ ] Write a short `README.md` in English: purpose, install command (`npx skills add <owner>/<repo>`), link to the documentation

`README.md` exists, names the purpose and shows the install command.

- [ ] Run `/harness.init` for the repository root, in English

`AGENTS.md` and `harness/` exist and `harness-verify-agents . --quiet` exits 0.

- [ ] Run `/scaffold.docs.adr` to set up the ADR space in `docs/adr`

`docs/adr/0001-record-architecture-decisions.md`, `docs/adr/README.md` and `harness/harness-docs-adr.md` exist, and the summary check and link check of the command exit 0.

- [ ] Write an ADR on the packaging format of the skills

The ADR is listed in `docs/adr/README.md` and states the repository layout, the `SKILL.md` requirements, the `skills` CLI source formats and install commands from https://github.com/vercel-labs/skills/blob/main/docs/commands.md, the discovery rules from https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md, the role of `skills.sh.json`, the pack publication process and the source URLs, each decision with an `[adr-xxxx-yy]` identifier and a reason.

- [ ] Write `harness/skillsh-pack.md`: the guidelines a contributor follows, derived from the packaging ADR

The file links the ADR, every guideline cites an `[adr-xxxx-yy]` identifier, `AGENTS.md` references the file and `harness-verify-agents . --quiet` exits 0.

- [ ] Create the GitHub Pages site in `site/`, in English: purpose, install command (`npx skills add FabienArcellier/devcycle-agent-skills`), link to the repository

`site/index.html` shows the three elements when opened in a browser and loads its assets through relative paths.

- [ ] Add `.github/workflows/pages.yml` to deploy `site/` to GitHub Pages on each push to `main`, and link the site from `README.md`

The workflow uploads `site/` only, and `README.md` links the site URL.

### Files

- `README.md`
- `AGENTS.md`
- `harness/skillsh-pack.md`
- `harness/harness-docs-adr.md`
- `docs/adr/README.md`
- `docs/adr/0001-record-architecture-decisions.md`
- `docs/adr/0002-skill-packaging.md`
- `site/index.html`
- `.github/workflows/pages.yml`

### Test Plan

- Test category: documentation checks — no test file, the repository holds documents only
  - Scenario: the harness manifest is consistent, the ADR summary is current and relative links resolve
  - Environment: working tree of the repository
  - Runner: `harness-verify-agents . --quiet`, then the summary check and link check commands created by `/scaffold.docs.adr`
- Test category: manual check — no test file
  - Scenario: the page renders the purpose, the install command and the repository link
  - Environment: local browser
  - Runner: `python3 -m http.server -d site`
- Behavior deliberately not tested: installation through `npx skills add`, because the repository holds no skill yet; the Pages deployment, because it runs only after a push to `main`

## Implementation note

- Packaging facts, read on 2026-12-30:
  - https://www.skills.sh/docs/packs: each skill needs a `SKILL.md` with `name` and `description` frontmatter. The pack builder skips invalid skill files, binary files and files larger than 2 MB. A pack is unlisted, not access-controlled: it holds no secret. Install with `npx skills add https://skills.sh/p/<pack-id>`.
  - https://github.com/vercel-labs/skills/blob/main/docs/commands.md: the CLI reference named by the user. `skills add` accepts `owner/repo`, a tag or SHA pin (`owner/repo@v1.2.3`) and a direct skill path (`.../tree/main/skills/<name>`); `--list` previews the skills of a source. It does not specify the full repository discovery rules.
  - https://www.skills.sh/docs/customize: an optional root `skills.sh.json` groups skills on the repository page.
  - https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md: the repository format (read at commit `d39719a`). `name` and `description` frontmatter are required; `metadata.internal: true` hides a skill. `skills/<name>/SKILL.md` and catalog layouts `skills/<category>/<name>/SKILL.md` are discovered, up to 3 levels. The `paths` field of `skills.sh.json` adds discovery directories, so this file also affects installation.
- The site lives in `site/`, not in `docs/`, so that GitHub Pages does not publish the ADRs.
- `/harness.init` and `/scaffold.docs.adr` ask questions and wait for confirmation. Run this task in an interactive session, not through `/devtask.workflow.full`.

## Research

- Research report: none
- Key findings: see the implementation note

## Further consideration

- List the skills on the GitHub Pages site once they exist.
- Add the development-cycle skills and name the list to ship.
- Create the pack in the skills.sh web UI once the skills are published.
- Deferred by the user: how a skill that needs a CLI is distributed. ADR 0002 records no rule on this point.
- Deferred by the user: a CI workflow for the ADR summary and link checks.
