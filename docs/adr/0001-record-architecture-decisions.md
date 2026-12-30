---
title: "Engineering practices - Record architecture decisions"
summary: "How the project records its decisions."
status: Applied
---

# 1. Engineering practices - Record architecture decisions

Date: 2026-12-30

## Context

**Scope**: how the project records architecture decisions. Out of scope: the
decisions themselves.

A contributor or an agent cannot read the reason of a choice in the files.

## Decision

* **[adr-0001-01]** The project records decisions as ADRs, one per capability, in this directory. [README.md](README.md) lists them and [harness-docs-adr.md](../../harness/harness-docs-adr.md) gives the writing rules.

> The reason stays next to the code and changes in the same pull request.
> Discarded: an external wiki, which drifts from the repository.

## Consequences

* A change of a recorded decision updates its ADR.
* The summary must be regenerated when a front matter changes.

## Reference files

| Decision | File | Role |
|----------|------|------|
| adr-0001-01 | [test_adr_summary_should_be_up_to_date.py](../../tests/checks/test_adr_summary_should_be_up_to_date.py) | `build_table`: generates the summary |
| adr-0001-01 | [test_adr_links_should_resolve.py](../../tests/checks/test_adr_links_should_resolve.py) | `test_adr_links_should_resolve`: finds dead links |

## Enforcement

| Decision | Relay |
|----------|-------|
| adr-0001-01 | [harness/harness-docs-adr.md](../../harness/harness-docs-adr.md), [test_adr_summary_should_be_up_to_date.py](../../tests/checks/test_adr_summary_should_be_up_to_date.py), [test_adr_links_should_resolve.py](../../tests/checks/test_adr_links_should_resolve.py) |
