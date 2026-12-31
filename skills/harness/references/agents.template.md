# AGENTS.md Template

AGENTS.md is a lean sommaire. All detailed content goes in `harness/` files. The agent SHALL create only files that have useful content and SHALL remove empty ones.

Every `harness/*.md` file SHALL start with a YAML frontmatter (see [Frontmatter schema](#frontmatter-schema) below). The AGENTS.md sommaire is **generated** from these frontmatters — the agent SHALL NOT hand-write sommaire entries.

## Frontmatter schema

```yaml
---
title: <document title>          # Required. Used as the H1 inside the document.
description: <one-line summary>  # Required. Used as the description in the AGENTS.md sommaire.
---
```

The `description` is a pointer copied verbatim into the sommaire: the agent SHALL front-load the topic word, keep one line of at most 100 characters and omit the trailing period.

## AGENTS.md (sommaire)

The sommaire is generated from the frontmatters. The agent SHALL regenerate it with `harness-verify-agents <project-root> --fix` and SHALL NEVER hand-edit the list. Each entry is one line, sorted by filename:

```
- [harness/<filename>](harness/<filename>) - <frontmatter.description>
```

```markdown
# AGENTS.md - [Short project name]

One-sentence description of what this project contains and why it exists.

## Harness

<!-- AUTO-GENERATED from harness/*.md frontmatters — do not edit by hand -->

- [harness/agent-setup.md](harness/agent-setup.md) - Agent setup: prerequisites, install, configuration and boot command
- [harness/agent-verifier.md](harness/agent-verifier.md) - Agent verifier: checks to run after a change and how to fix errors
- [harness/guidelines.md](harness/guidelines.md) - Architecture rules, design charter, rules by namespace
- [harness/hard-limits.md](harness/hard-limits.md) - Hard limits no tool enforces
- [harness/organization.md](harness/organization.md) - Repository organization, directory structure, module boundaries
- [harness/security.md](harness/security.md) - Security rules

## Agent capabilities

- **Set up the environment:** follow [harness/agent-setup.md](harness/agent-setup.md).
- **Verify a change:** follow [harness/agent-verifier.md](harness/agent-verifier.md).
- **Browser testing:** the `chrome-devtools` MCP (configured in the project's MCP config) can open and drive the running app in a browser — only if the MCP is actually configured.
- **Skills:** the agent skills available in this project are documented in [harness/guidelines.md](harness/guidelines.md) → "Skills".
```

WHEN the manifest is nested, the agent SHALL adjust the relative links to its own `harness/` directory.

The `## Agent capabilities` section is a **generic template** used when setting up new harnesses. It tells an agent how to set up the environment and verify a change through the two linked documents. The agent SHALL keep the links to `harness/agent-setup.md` and `harness/agent-verifier.md`, SHALL NOT copy a command from them, and SHALL omit any bullet that does not apply (e.g. browser testing when no `chrome-devtools` MCP is configured or there is no browser-testable app).

## harness/ file contents

Each file SHALL start with frontmatter, then the H1 heading (using the `title`), then the content.

### harness/agent-setup.md

See [agent-setup.template.md](agent-setup.template.md) for the frontmatter and the document shape.

### harness/agent-verifier.md

See [agent-verifier.template.md](agent-verifier.template.md) for the frontmatter, the document shape and the open project checks.

### harness/organization.md

```markdown
---
title: Organization
description: Repository organization, directory structure, module boundaries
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
description: Hard limits no tool enforces
---

# Hard Limits

- Functions: <= N lines
- Line length: N characters
- Files: <= N lines
```

The agent SHALL include only the manual rules of [hard-limits.md](hard-limits.md).

### harness/security.md

```markdown
---
title: Security
description: Security rules
---

# Security

- The agent SHALL NOT commit secrets or credentials
- [other universal project-specific rule]
```

## Rules

- IF two topics are small enough, THEN the agent SHALL merge them into one file (e.g. hard-limits inside guidelines.md).
- WHEN the project has task-specific instructions (integration tests, migrations, deployment), the agent SHALL put them in `harness/`.
- The agent SHALL keep AGENTS.md a sommaire: links and one-line descriptions, no detailed content.
