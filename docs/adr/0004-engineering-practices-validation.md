---
title: "Engineering practices - Validation"
summary: "Which validation runs in the git hooks, in the agent work review and in continuous integration."
status: Applied
---

# 4. Engineering practices - Validation

Date: 2026-12-30

## Context

**Scope**: where and when the project validates a change. It covers the git
hooks, the agent work review and continuous integration (CI). Out of scope: the
test levels, the content of each check, and the deployment of the site.

No single place can run every validation. A git hook runs early, but a
contributor can skip it or never install it. An agent can apply judgement, but
it can forget a command. CI runs on a clean checkout, but it runs after the push.

CI is not in place yet. The task
[task-5](../../backlog/tasks/task-5-add-a-continuous-integration-pipeline-in-github-actions.md)
adds it.

## Decision

* **[adr-0004-01]** The project validates a change in three layers: the git
  hooks, the agent work review and CI. A layer does not replace another one.

| Layer | When | Runs | Role |
|-------|------|------|------|
| Git hooks | commit | fast local checks | keep a bad change out of the history |
| Agent work review | before the agent reports a task done | commands for the changed paths, manual checks | give early feedback and apply judgement |
| CI | push to `main`, pull request | every command of the work review | prove the result on a clean checkout |

> Each layer covers a weakness of the others. Discarded: a single layer, either
> hooks only or CI only.

```mermaid
flowchart LR
  change[Change] --> review["Agent work review<br/>(adr-0004-03)"]
  review --> hooks["Git hooks<br/>(adr-0004-02)"]
  hooks --> push[Push]
  push --> ci["CI<br/>(adr-0004-04)"]
```

* **[adr-0004-02]** The git hooks run only fast local checks, such as Ruff and the
  check tests.

> A slow hook delays each commit, and contributors then skip it. Discarded: the
> whole test suite in the hooks.

* **[adr-0004-03]** Before an agent reports a task done, it runs the work review
  commands that match the changed paths. It reports each result. It also does
  the manual checks.

> The agent gets feedback while it can still fix the change. Some checks need
> judgement, such as reading a page of the site. Discarded: waiting for CI, which
> reports late and cannot do the manual checks.

* **[adr-0004-04]** CI runs every command of the work review table on each push
  to `main` and on each pull request. It does not filter by path.

> CI does not depend on a contributor who installs the hooks or follows the work
> review. Discarded: a path filter, which can miss a side effect of a change.

## Consequences

* A change can be committed with a failing acceptance test. The agent work
  review or CI finds it later.
* A new validation command goes into the work review table, and CI runs it too.
* The command list exists in the work review and in the CI workflow. The two can
  drift.
* The site deployment does not wait for CI. A failing change on `main` can still
  be published.
* Until task-5 is done, adr-0004-04 has no effect.

## Reference files

| Decision | File | Role |
|----------|------|------|
| adr-0004-01 | [harness/work-review.md](../../harness/work-review.md) | entry point of the agent layer |
| adr-0004-02 | [.pre-commit-config.yaml](../../.pre-commit-config.yaml) | `check-tests`, `ruff-check` and `ruff-format` hooks |
| adr-0004-03 | [harness/work-review.md](../../harness/work-review.md) | `Commands` and `Manual checks` |
| adr-0004-04 | [harness/work-review.md](../../harness/work-review.md) | `Commands`: the list CI runs |

## Enforcement

| Decision | Relay |
|----------|-------|
| adr-0004-01, adr-0004-03 | [harness/work-review.md](../../harness/work-review.md) |
| adr-0004-02 | [.pre-commit-config.yaml](../../.pre-commit-config.yaml) |
| adr-0004-04 | none until task-5 adds the CI workflow |
