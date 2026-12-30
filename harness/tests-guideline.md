---
title: Test guidelines
description: Test levels, pytest writing conventions and test commands
---

# Test guidelines

## Check tests

Check tests live in `tests/checks/` at the project root. A check test verifies an invariant of the repository or the architecture of the code by reading files: source code with `ast`, manifests, configuration or documentation. It does not import the application, start a container or use the network. The rules and their exception, `test_check_infos_erase.py`, live in [tests/checks/README.md](../tests/checks/README.md).

- `uv run pytest tests/checks`

## Choosing a test level

| Level | Entry | Checks | External components |
|-------|-------|--------|---------------------|
| [Check](../tests/checks/README.md) | repository or architecture invariant: source, manifest, config or docs | files read without importing the application | none |

## Writing conventions

- Tests are pytest functions, not classes, in Arrange / Act / Assert order.
- Names follow `test_<action>_should_<expected_result>`.
- Each test has a `Rule:` docstring and checks one rule.
- Exceptions are checked with `pytest.raises()`.
- Check tests follow the rules of their README.
