# Architecture Decision Records

Architecture decisions are recorded in `docs/adr`, by capability of the
software. Each decision has an `[adr-xxxx-yy]` identifier.
This summary is the reference list of capabilities: reuse one before creating
another. It is generated from the `title`, `summary` and `status` of each ADR:
do not edit it by hand.

<!-- adr:start -->
| ADR | Capability | Summary | Status |
|-----|------------|---------|--------|
| [0001](0001-record-architecture-decisions.md) | Engineering practices - Record architecture decisions | How the project records its decisions. | Applied |
| [0004](0004-engineering-practices-validation.md) | Engineering practices - Validation | Which validation runs in the git hooks, in the agent work review and in continuous integration. | Applied |
| [0003](0003-skill-instructions.md) | Skill instructions | How a skill carries an instruction: a command or script first, EARS otherwise. | Applied |
| [0002](0002-skill-packaging.md) | Skill packaging | How a skill is laid out so that the skills CLI and skills.sh packs can install it. | Applied |
<!-- adr:end -->
