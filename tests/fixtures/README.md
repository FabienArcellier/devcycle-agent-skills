# Test fixtures

Fixtures are shared by every test level. A unit test only uses fixtures that need no external component and no mock.

## Rules

- A fixture file is named `<subject>_fixtures.py`, never `test_*.py`, so pytest does not collect it.
- A context manager restores the state in a `finally` block, so a failing test does not affect the next one.
- A fixture that stands for an external system in an acceptance test represents a component visible on an architecture diagram. It never replaces an internal function, class or module.
- A helper that writes files writes them in a folder given by the test, such as `tmp_path`.

## Available fixtures

| Fixture | Form | Purpose |
|---------|------|---------|
| `opencode_fixtures.make_fake_opencode` | Python helper | fake opencode CLI that lists and exports sessions |
| `opencode_fixtures.make_failing_opencode` | Python helper | opencode CLI whose every command fails |
| `opencode_fixtures.make_opencode_failing_export` | Python helper | opencode CLI that fails to export some sessions |
