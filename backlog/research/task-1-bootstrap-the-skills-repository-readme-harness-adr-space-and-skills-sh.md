---
task_id: task-1
task_title: "Bootstrap the skills repository: README, harness, ADR space and skills.sh packaging rules"
date: 2026-12-30
status: validated
---

# Research Report: Bootstrap the skills repository

## Context

The repository holds `backlog/` only. The research covers the `skills` CLI behaviour that the packaging ADR must record, the two generator commands (`/harness.init`, `/scaffold.docs.adr`) and the GitHub Pages deployment.

External source: `vercel-labs/skills` at commit `d39719a`. Paths that start with `src/` or `docs/creating-skills.md` below belong to that repository.

---

## Impact Map

### Code Zones

- `backlog/tasks/task-1-bootstrap-the-skills-repository-readme-harness-adr-space-and-skills-sh.md(32:61)` — todos
- `backlog/tasks/task-1-bootstrap-the-skills-repository-readme-harness-adr-space-and-skills-sh.md(94:120)` — packaging facts and session constraints

### Harness Rules

- `~/.config/opencode/skills/harness/references/harness.init.md(136:196)` — harness files, sommaire, confirmation and verification
- `~/.config/opencode/skills/harness/references/agents.template.md(7:50)` — frontmatter of `harness/*.md` and `AGENTS.md` shape
- `~/.config/opencode/skills/scaffold/references/scaffold.docs.adr.md(40:79)` — summary command, link check and ADR setup mode
- `~/.config/opencode/skills/scaffold/references/scaffold.docs.adr.md(126:144)` — ADR harness document
- `~/.config/opencode/skills/scaffold/references/scaffold-docs-adr-tpl.md(34:305)` — ADR, README, summary and link check models

---

## Codebase Analysis

### Dominant Architectural Patterns

No code exists. The patterns to record in the ADR come from the CLI:

- **Skill container**: `skills/`, `skills/.curated/`, `skills/.experimental/`, `skills/.system/` and the agent project folders are walked 3 levels deep (`src/skills/discovery.ts`, `getSkillSearchDirs`).
- **Required frontmatter**: `name` and `description`, both non-empty strings; an invalid file is skipped with a warning (`parseSkillMd`).
- **Name normalization**: `sanitizeName` lowercases and replaces characters outside `a-z0-9._` with `-`.
- **Install**: `copyDirectory` (`src/agents/installer.ts`) copies the skill folder except `.git`, `__pycache__`, `__pypackages__` and `metadata.json`. It runs no install script.
- **skills.sh and packs**: `src/sources/skills-sh.ts` also drops binary extensions, `dist`, `build`, `node_modules`, `.venv`, `venv`, `.next` and symlinks.

### Naming Conventions and Code Style

- ADR files: `docs/adr/<4 digits>-<capability>.md`; title is a capability, two levels maximum.
- Harness files: kebab-case with `title` and `description` frontmatter.
- The ADR models are French. Translate the prose to English; keep statuses, section names and identifiers.

### Key Integration Points

| Integration Point | Location | Type | Notes |
|-------------------|----------|------|-------|
| `skills` CLI | `skills/<name>/SKILL.md` | git clone | installs from the default branch |
| skills.sh page | `skills.sh.json` | JSON config | `groupings` changes display, `paths` changes discovery |
| GitHub Pages | `.github/workflows/pages.yml` | GitHub Actions | project site under `/devcycle-agent-skills/` |

### Anti-patterns and Known Pitfalls

- A skill committed in `.claude/skills/` or `.agents/skills/` for local development is discovered and published with the repository.
- A `SKILL.md` shadows every `SKILL.md` below it; at the repository root it changes what discovery returns.
- A skill that needs a CLI, a `commands/` wrapper or an `install.sh` is incomplete after `npx skills add`.
- With no `SKILL.md` in the repository, the documented install command finds nothing.
- The ADR link check model only follows `../../` links inside ADR files. `harness/skillsh-pack.md` must exist before the check runs on an ADR that links it.
- ADR `Reference files` cite existing files only; `skills/` does not exist yet.

---

## Constraints Analysis

### Technical Constraints

- Pack builder: binary files and files over 2 MB are omitted (https://www.skills.sh/docs/packs).
- Pages actions current in December 2026: `actions/checkout@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/deploy-pages@v5`.
- Pages permissions: `contents: read`, `pages: write`, `id-token: write`; environment `github-pages`.
- `upload-pages-artifact` omits dot files by default.

### Business Constraints

- A pack is unlisted, not access-controlled: no secret in a skill.

### Organizational Constraints

- `/harness.init` and `/scaffold.docs.adr` wait for user confirmation.
- `origin` has no branch yet: `git ls-remote origin` returns nothing. The workflow runs only after the first push.
- The owner sets the Pages source to "GitHub Actions".

---

## Testing Conventions

Discovered from: repository tree. No `AGENTS.md`, `harness/`, test folder, test config or runner exists.

| Category (project name) | Directory | Runner command | Convention source |
|-------------------------|-----------|----------------|-------------------|
| documentation checks | none | `harness-verify-agents . --quiet` | task Test Plan |
| manual check | none | `python3 -m http.server -d site` | task Test Plan |

- **Category names**: no project category exists; the two above come from the task.
- **Naming / AAA / docstring**: no existing tests.
- **Fixture & fake policy**: none.
- **Anti-mock rule observed**: none.
- **Fallback notes**: the summary check and link check commands get their names during `/scaffold.docs.adr`.

---

## Technical Options

| Option | Pros | Cons | Codebase Alignment | Recommendation |
|--------|------|------|-------------------|----------------|
| Flat `skills/<name>/` | paths stay short, documented default | no grouping on disk | High | Y |
| Catalog `skills/<category>/<name>/` | groups by cycle stage | longer paths; `skills.sh.json` already groups | Medium | N |
| Static `site/index.html` | no build, no dependency | manual update of the skill list | High | Y |
| Jekyll from `docs/` | renders Markdown | publishes the ADRs | Low | N |
| Summary command in Python under `scripts/` | standard library, readable | needs Python in CI | Medium | Y |
| Summary command in shell | no runtime | fragile frontmatter parsing | Low | N |

---

## Open Questions

None blocks the plan. The user deferred questions 1 and 3: the plan does not apply their suggested answers, adds no install rule to ADR 0002 and adds no CI check. The plan applies the answer to question 2.

1. **Question**: How does a user install a skill that ships a CLI or command wrappers?
   - **Impact**: decides whether existing skills such as `devtask` can be published unchanged.
   - **Suggested Answer**: record in the ADR that `SKILL.md` documents its own prerequisites and the agent installs them; no install step is assumed.
2. **Question**: What does the README say while no skill exists?
   - **Impact**: the install command fails today.
   - **Suggested Answer**: show the command and state that no skill is published yet. Same text on the site.
3. **Question**: Do the ADR checks run in CI?
   - **Impact**: the scaffold command creates no pipeline when none exists.
   - **Suggested Answer**: no for this task; `pages.yml` only deploys.

---

## Preliminary Recommendation

**Recommended Option**: flat `skills/<name>/SKILL.md`, static `site/`, Python summary command.

**Justification**:
- The flat layout is found by the CLI without `skills.sh.json`.
- A static page needs no build step in the workflow.

**Next Steps**:
1. README, then `/harness.init`.
2. `/scaffold.docs.adr`, then ADR 0002 and `harness/skillsh-pack.md` before running the checks.
3. Site and workflow.

---

## Research Notes

- The `skills` CLI applies an optional minimum commit age and GitHub signature check set by the installing user. Signed commits and tags help those users.
- `metadata.internal: true` hides a work-in-progress skill from default discovery.

---

*Last updated: 2026-12-30*  
*Status: validated*
