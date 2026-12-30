# AGENTS.md - devcycle-agent-skills

Agent skills that manage the development cycle, installed with the `skills` CLI (skills.sh).

## Harness

<!-- AUTO-GENERATED from harness/*.md frontmatters — do not edit by hand -->

- [harness/guidelines.md](harness/guidelines.md) - Writing rules for language, secrets, site and README
- [harness/harness-docs-adr.md](harness/harness-docs-adr.md) - Find, write, review, change and deprecate the Architecture Decision Records of docs/adr
- [harness/organization.md](harness/organization.md) - Repository layout, what each directory holds and what gets published
- [harness/skill-instructions.md](harness/skill-instructions.md) - How a skill carries an instruction, with a command, a script or EARS
- [harness/skillsh-pack.md](harness/skillsh-pack.md) - Skill packaging rules to apply before adding or changing a file under skills/
- [harness/technology.md](harness/technology.md) - Tooling and commands for setup, tests, git hooks, site preview and published skills
- [harness/tests-guideline.md](harness/tests-guideline.md) - Test levels, fixtures, pytest writing conventions and test commands
- [harness/work-review.md](harness/work-review.md) - Work review commands and checks that validate a change before reporting it done

## Agent capabilities

- **Boot the app:** `python3 -m http.server -d site` serves the site (see [harness/technology.md](harness/technology.md) → "Agent workflow").
