# Agent Verifier Template

`harness/agent-verifier.md` tells an agent which checks to run after a change and how to fix the errors they report.

## Frontmatter

```yaml
---
title: Agent verifier
description: "Agent verifier: checks to run after a change and how to fix errors"
---
```

The `description` follows the rules of [agents.template.md](agents.template.md#frontmatter-schema).

## Document shape

````markdown
---
title: Agent verifier
description: "Agent verifier: checks to run after a change and how to fix errors"
---

# Agent verifier

WHEN the agent has just implemented a change, the agent SHALL run these checks in order and fix each error before the next check.

## Tests related to the change

The agent SHALL run each test related to the change that was just implemented, one by one, and SHALL fix a failure before the next test.

## Short tests

```bash
[fast suite commands]
```

## Syntax

```bash
[syntax check commands]
```

## Secrets

WHEN a secret scanner is configured, the agent SHALL run it (`[scanner command]`); IF no scanner is configured, THEN the agent SHALL read the diff for secrets and SHALL install nothing.

## Git hooks

The agent SHALL analyze the git hooks directory to find all configured hooks.

The agent SHALL run the hooks of the pre-commit stage, and of no other stage except pre-push.

WHEN a hook runner exists, the agent SHALL run its pre-commit stage on the changed files, new files included:

```bash
# pre-commit
{ git diff -z --relative --name-only --diff-filter=d HEAD; git ls-files -z --others --exclude-standard; } | xargs -0 -r pre-commit run --files
# lefthook
{ git diff -z --relative --name-only --diff-filter=d HEAD; git ls-files -z --others --exclude-standard; } | lefthook run pre-commit --files-from-stdin
```

WHEN a hook runner exists and pre-push hooks exist, the agent SHALL also run the pre-push stage on the same files:

```bash
# pre-commit
{ git diff -z --relative --name-only --diff-filter=d HEAD; git ls-files -z --others --exclude-standard; } | xargs -0 -r pre-commit run --hook-stage pre-push --files
# lefthook
{ git diff -z --relative --name-only --diff-filter=d HEAD; git ls-files -z --others --exclude-standard; } | lefthook run pre-push --files-from-stdin
```

IF no hook runner exists, THEN the agent SHALL run the checks that the `pre-commit` and `pre-push` hook scripts contain.

The agent SHALL read the checks from `[hook configuration file]` and SHALL NOT rely on a command list copied here.

## Fixes

WHEN a check reports an error, the agent SHALL fix it directly, with the tool's auto-fix first (`ruff check --fix`, `ruff format`) on the changed files only. IF the error comes from an unchanged file, THEN the agent SHALL report it.

## Project checks

- [project-specific check]
...
````

## Writing rules

- WHEN the agent writes the hook check, the agent SHALL keep only the commands of the hook runner that the project uses.
- WHEN the agent writes the hook check, the agent SHALL name the hook configuration file and SHALL NOT copy its command list.
- The agent SHALL keep the open `## Project checks` slot at the end for checks specific to the project.
