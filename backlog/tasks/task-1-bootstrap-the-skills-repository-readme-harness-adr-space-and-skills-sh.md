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

- [ ] Write a short `README.md` in English: purpose, install command `npx skills add https://github.com/FabienArcellier/devcycle-agent-skills`, a statement that no skill is published yet

A read of `README.md` finds the three elements.

- [ ] Run `/harness.init` for the repository root, in English

`AGENTS.md` and `harness/` exist and `harness-verify-agents . --quiet` exits 0.

- [ ] Run `/scaffold.docs.adr` to set up the ADR space in `docs/adr`, with the French models translated to English; propose `python3 scripts/adr_summary.py` (no-write mode `--check`) and `python3 scripts/adr_check_links.py`, standard library only

ADR 0001, `docs/adr/README.md`, `harness/harness-docs-adr.md` and both scripts exist, `README.md` links `docs/adr/README.md`, and the "documentation checks" entry for the ADR commands is satisfied.

- [ ] Write `docs/adr/0002-skill-packaging.md` as the first real ADR of `/scaffold.docs.adr`, from the decisions and reasons of the implementation note

The ADR has a row in `docs/adr/README.md`; a read finds each listed decision with an `[adr-0002-yy]` identifier and a reason, the CLI source formats and install commands, the discovery rules, the pack publication process and the source URLs with access date 2026-12-30.

- [ ] Write `harness/skillsh-pack.md`: the guidelines a contributor follows, derived from ADR 0002, then link it from the `Enforcement` section of the ADR

Every guideline cites an `[adr-0002-yy]` identifier, `harness-verify-agents . --fix` lists the file in `AGENTS.md`, and the "documentation checks" entries are satisfied.

- [ ] Create `site/index.html` in English: purpose, install command `npx skills add https://github.com/FabienArcellier/devcycle-agent-skills`, statement that no skill is published yet, link to the repository

The "manual check" entry is satisfied.

- [ ] Add `.github/workflows/pages.yml` to deploy `site/` to GitHub Pages on each push to `main`, and link `https://fabienarcellier.github.io/devcycle-agent-skills/` from `README.md`

A read finds the trigger on `main`, `path: site`, the actions and permissions listed in the research report under "Technical Constraints", and the site link in `README.md`.

### Files

- `README.md`
- `AGENTS.md`
- `harness/` (files chosen by `/harness.init`)
- `harness/harness-docs-adr.md`
- `harness/skillsh-pack.md`
- `docs/adr/README.md`
- `docs/adr/0001-record-architecture-decisions.md`
- `docs/adr/0002-skill-packaging.md`
- `scripts/adr_summary.py`
- `scripts/adr_check_links.py`
- `site/index.html`
- `site/style.css`
- `.github/workflows/pages.yml`

### Test Plan

- Test category: documentation checks — no test file
  - Scenario: two runs of the summary command give an identical `docs/adr/README.md`; `--check` fails on a changed summary and passes once restored; the link check exits 0
  - Environment: working tree of the repository
  - Runner: `python3 scripts/adr_summary.py`, `python3 scripts/adr_summary.py --check`, `python3 scripts/adr_check_links.py`
- Test category: documentation checks — no test file
  - Scenario: the harness frontmatter and the `AGENTS.md` sommaire are consistent
  - Environment: working tree of the repository
  - Runner: `harness-verify-agents . --quiet`
- Test category: manual check — no test file
  - Scenario: the page shows the purpose, the install command, the no-skill statement and the repository link, with assets loaded through relative paths
  - Environment: local HTTP server and browser
  - Runner: `python3 -m http.server -d site`
- Behavior deliberately not tested: installation through `npx skills add`, because the repository holds no skill; the Pages deployment, because it runs only after a push to `main`

## Implementation note

- Packaging facts, read on 2026-12-30:
  - https://www.skills.sh/docs/packs: each skill needs a `SKILL.md` with `name` and `description` frontmatter. The pack builder skips invalid skill files, binary files and files larger than 2 MB. A pack is unlisted, not access-controlled: it holds no secret. Install with `npx skills add https://skills.sh/p/<pack-id>`.
  - https://github.com/vercel-labs/skills/blob/main/docs/commands.md: the CLI reference named by the user. `skills add` accepts `owner/repo`, a tag or SHA pin (`owner/repo@v1.2.3`) and a direct skill path (`.../tree/main/skills/<name>`); `--list` previews the skills of a source. It does not specify the full repository discovery rules.
  - https://www.skills.sh/docs/customize: an optional root `skills.sh.json` groups skills on the repository page.
  - https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md: the repository format (read at commit `d39719a`). `name` and `description` frontmatter are required; `metadata.internal: true` hides a skill. `skills/<name>/SKILL.md` and catalog layouts `skills/<category>/<name>/SKILL.md` are discovered, up to 3 levels. The `paths` field of `skills.sh.json` adds discovery directories, so this file also affects installation.
- The site lives in `site/`, not in `docs/`, so that GitHub Pages does not publish the ADRs.
- `/harness.init` and `/scaffold.docs.adr` ask questions and wait for confirmation. Run this task in an interactive session, not through `/devtask.workflow.full`.
- Agent Skills specification (https://agentskills.io/specification): `name` is at most 64 characters of lowercase letters, digits and hyphens, and matches the folder name; `description` is at most 1024 characters.
- Decisions for ADR 0002, each with its reason. The user confirms them in the ADR preview.
  - Flat layout `skills/<name>/SKILL.md`: found without `skills.sh.json`. Discarded: catalog layout, longer paths.
  - `name` and `description` follow the specification: the CLI skips a skill without them.
  - No binary file and no file over 2 MB in a skill: the pack builder omits them.
  - No secret in a skill: a pack is unlisted, not access-controlled.
  - No committed skill in `.claude/skills/` or `.agents/skills/`: the CLI discovers and publishes it.
  - No `SKILL.md` at the repository root: it changes what discovery returns.
  - A work-in-progress skill sets `metadata.internal: true`: default discovery hides it.
  - `skills.sh.json` is optional and holds `groupings` only: `paths` changes discovery.
- ADR 0002 `Reference files` cite existing files only: `skills/` does not exist yet.
- `scripts/adr_check_links.py` implements the "Link check" model of `scaffold-docs-adr-tpl.md`, which follows only the `../../` links of active ADRs.
- The repository owner sets the Pages source to "GitHub Actions".
- Out of scope, deferred by the user: distribution of a skill that needs a CLI (no rule in ADR 0002) and a CI workflow for the ADR checks.
- Out of scope, later tasks: the list of development-cycle skills, their list on the site and the pack creation in the skills.sh web UI.
- Test Plan run on 2026-12-30, all entries satisfied: summary command stable, `--check` fails on a changed summary, link check and `harness-verify-agents . --quiet` exit 0, page checked in a browser (only `favicon.ico` returns 404).
- Not run: `npx skills add . --list`, the Pages workflow.
- Change request: install everywhere with `npx skills add https://github.com/FabienArcellier/devcycle-agent-skills`. Applies to `README.md`, `site/index.html`, the `Install` section of `docs/adr/0002-skill-packaging.md` and the `Install` example of `harness/guidelines.md`.

## Research

- Research report: `backlog/research/task-1-bootstrap-the-skills-repository-readme-harness-adr-space-and-skills-sh.md`
- Key findings: flat layout, static `site/`, Python scripts; pitfalls under "Anti-patterns and Known Pitfalls".

## Further consideration
