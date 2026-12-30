# AGENTS.md Template

AGENTS.md is a lean sommaire. All detailed content goes in `harness/` files. The agent SHALL create only files that have useful content and SHALL remove empty ones.

Every `harness/*.md` file SHALL start with a YAML frontmatter (see [Frontmatter schema](#frontmatter-schema) below). The AGENTS.md sommaire is **generated** from these frontmatters — the agent SHALL NOT hand-write sommaire entries.

## Frontmatter schema

```yaml
---
title: <document title>          # Required. Used as the H1 inside the document.
description: <one-line summary>  # Required. Used as the description in the AGENTS.md sommaire.
order: <integer>                 # Optional. Sort order in the sommaire. Defaults to alphabetical by filename.
---
```

The `description` is a pointer copied verbatim into the sommaire: the agent SHALL front-load the topic word, keep one line of at most 100 characters and omit the trailing period.

## AGENTS.md (sommaire)

The sommaire is generated from the frontmatters. The agent SHALL regenerate it with `harness-verify-agents <project-root> --fix` and SHALL NEVER hand-edit the list. Each entry is one line, sorted by `order` then alphabetically by filename:

```
- [harness/<filename>](harness/<filename>) - <frontmatter.description>
```

```markdown
# AGENTS.md - [Short project name]

One-sentence description of what this project contains and why it exists.

## Harness

<!-- AUTO-GENERATED from harness/*.md frontmatters — do not edit by hand -->

- [harness/technology.md](harness/technology.md) - Technology stack, tooling, build/test/lint commands
- [harness/organization.md](harness/organization.md) - Repository organization, directory structure, module boundaries
- [harness/guidelines.md](harness/guidelines.md) - Architecture rules, design charter, rules by namespace
- [harness/hard-limits.md](harness/hard-limits.md) - Hard limits enforced in the project
- [harness/security.md](harness/security.md) - Security rules

## Agent capabilities

- **Boot the app** for autonomous work: [the actual command(s) to boot/run the app] (see [harness/technology.md](harness/technology.md) → "Agent workflow").
- **Browser testing:** the `chrome-devtools` MCP (configured in the project's MCP config) can open and drive the running app in a browser — only if the MCP is actually configured.
- **CI / Ruff:** [the actual CI command(s)] run lint + format + tests + security. Ruff is scoped to [the actual scope].
- **Skills:** the agent skills available in this project are documented in [harness/guidelines.md](harness/guidelines.md) → "Skills".
```

WHEN the manifest is nested, the agent SHALL adjust the relative links to its own `harness/` directory.

The `## Agent capabilities` section is a **generic template** used when setting up new harnesses. It tells an agent how to work autonomously: boot the app, run the CI, run unit tests, and test the application. The agent SHALL fill each bullet with the **actual** commands of the target repo (analyze the repo and document the commands identified) and SHALL omit any bullet that does not apply (e.g. browser testing when no `chrome-devtools` MCP is configured or there is no browser-testable app).

## harness/ file contents

Each file SHALL start with frontmatter, then the H1 heading (using the `title`), then the content.

### harness/technology.md

```markdown
---
title: Technology
description: Technology stack, tooling, build/test/lint commands
order: 1
---

# Technology

- Language + runtime version
- Framework
- Package manager
- Linting + formatting
- Type checking
- Testing
- Database
- Task runner
- Build/test/lint commands (in code blocks)

## Agent workflow

How an AI agent boots the app, runs the CI, and tests the application autonomously.

### Boot the app

```bash
[the actual command(s) to boot/run the app]
```

### CI

```bash
[the actual CI command(s): lint + format + tests + security]
```

### Unit tests

```bash
[the actual unit test command(s)]
```

### Test the application

[how to test the application, or a link to the relevant harness document]
```

### harness/organization.md

```markdown
---
title: Organization
description: Repository organization, directory structure, module boundaries
order: 2
---

# Organization

[project-root]/
├── [dir]/        # [purpose]
├── [dir]/        # [purpose]
└── [dir]/        # [purpose]

Key locations: entry points, config files, schema definitions.
```

### harness/guidelines.md

```markdown
---
title: Guidelines
description: Architecture rules, design charter, rules by namespace
order: 3
---

# Guidelines

- Architecture rules — layer dependencies, dependency direction, patterns used
- Design charter (UI projects only) — component conventions, styling approach, design tokens
- Rules by namespace — conventions per directory or module
- Behavioral rules — always/never rules

## Skills

The agent skills available in this project and where they are documented. WHEN a task matches a skill description, the agent SHALL load the skill with the skill tool.
```

### harness/hard-limits.md

```markdown
---
title: Hard Limits
description: Hard limits enforced in the project
order: 4
---

# Hard Limits

- Functions: <= N lines
- Line length: N characters
- Files: <= N lines
```

The agent SHALL include only limits the team actually enforces and cannot be inferred from config files.

### harness/security.md

```markdown
---
title: Security
description: Security rules
order: 5
---

# Security

- Never commit secrets or credentials
- [other universal project-specific rule]
```

## Rules

- IF two topics are small enough, THEN the agent SHALL merge them into one file (e.g. hard-limits inside guidelines.md).
- WHEN the project has task-specific instructions (integration tests, migrations, deployment), the agent SHALL put them in `harness/`.
- The agent SHALL keep AGENTS.md a sommaire: links and one-line descriptions, no detailed content.
