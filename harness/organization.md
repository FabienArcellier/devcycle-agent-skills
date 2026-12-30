---
title: Organization
description: Repository layout, what each directory holds and what gets published
---

# Organization

| Path | Holds | Published |
|------|-------|-----------|
| `skills/<name>/` | one distributed skill, `SKILL.md` at its root (`harness`) | through the `skills` CLI |
| `site/` | static GitHub Pages site, no build step | on the public website |
| `docs/adr/` | Architecture Decision Records | repository only |
| `harness/` | rules for agents working in this repository | repository only |
| `scripts/` | maintenance commands, Python standard library only | repository only |
| `tests/` | check tests in `tests/checks/`, including the tests of `scripts/`, skill CLI tests in `tests/acceptances/` and shared fixtures in `tests/fixtures/` | repository only |
| `backlog/` | devtask tasks and research reports | repository only |
