---
title: Test guidelines
description: Test levels, fixtures, pytest writing conventions and test commands
---

# Test guidelines

## Check tests

Check tests live in `tests/checks/` at the project root. A check test verifies an invariant of the repository or the architecture of the code by reading files: source code with `ast`, manifests, configuration or documentation. It does not import the application, start a container or use the network. The rules and their exception, `test_check_infos_erase.py`, live in [tests/checks/README.md](../tests/checks/README.md).

- `uv run pytest tests/checks`

## Acceptance tests

Acceptance tests live in `tests/acceptances/` at the project root. An acceptance test checks one feature from the business point of view through a public entry point: an API endpoint, a web page or a CLI command. The rules live in [tests/acceptances/README.md](../tests/acceptances/README.md); external components come from [tests/fixtures/README.md](../tests/fixtures/README.md). The application code runs for real; `requests-mock` or an architecture-level fixture simulates an external system, never `unittest.mock` or `monkeypatch`.

- `uv run pytest tests/acceptances`

## Fixtures

Shared fixtures live in `tests/fixtures/`. The fixture rules and the available fixtures live in [tests/fixtures/README.md](../tests/fixtures/README.md).

- Fixtures are shared by every test level; a unit test only uses fixtures that need no external component and no mock.

## Choosing a test level

| Level | Entry | Checks | External components |
|-------|-------|--------|---------------------|
| [Check](../tests/checks/README.md) | repository or architecture invariant: source, manifest, config or docs | files read without importing the application | none |
| [Acceptance](../tests/acceptances/README.md) | public entry point: API endpoint, web page or CLI command | one feature from the business point of view | real code, shared fixtures, `requests-mock` at the HTTP exchange |

## Writing conventions

- Tests are pytest functions, not classes, in Arrange / Act / Assert order.
- Names follow `test_<action>_should_<expected_result>`.
- Each test has a `Rule:` docstring and checks one rule.
- Exceptions are checked with `pytest.raises()`.
- Check tests follow the rules of their README.
