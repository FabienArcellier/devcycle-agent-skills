# Agent Setup Template

`harness/agent-setup.md` tells an agent how to install and configure the project environment, and how to boot the application.

## Frontmatter

```yaml
---
title: Agent setup
description: "Agent setup: prerequisites, install, configuration and boot command"
---
```

The `description` follows the rules of [agents.template.md](agents.template.md#frontmatter-schema).

## Document shape

````markdown
---
title: Agent setup
description: "Agent setup: prerequisites, install, configuration and boot command"
---

# Agent setup

## Prerequisites

- [tool and version the user installs]

## Install

```bash
[install steps]
```

## Configuration

[configuration steps]

## Boot the application

```bash
[boot command]
```
````

- The agent SHALL list in `## Prerequisites` each tool that the user installs themselves.
- WHEN a prerequisite is missing, the agent SHALL ask the user to install it and SHALL NOT install it.
- The agent SHALL list the install steps in `## Install`, the configuration steps in `## Configuration`, and the application boot command in `## Boot the application`.
- WHEN a section has no step, the agent SHALL omit it.
