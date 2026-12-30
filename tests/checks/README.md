# Check tests

- A check test verifies an invariant of the repository or the architecture of the code. It does not verify a business behavior.
- It reads files: source code with `ast`, manifests, configuration, documentation. It does not import the application, start a container or use the network.
- It is fast. It scans only the folders it needs and skips `.venv`, `node_modules`, caches and generated files.
- One rule per module, in `test_<property>_should_<expectation>.py`, with one test function.
- The module docstring gives the rule, its rationale and the correct alternative, with a good and a bad example.
- The failure message lists every violation with its file and line, then says how to fix it. A developer or an agent can correct the code from this message alone.
- Exceptions are listed in a constant of the module, each with its reason.
- A check fails when it finds no file to scan or cannot parse a file. A moved folder must not turn it into a test that always passes.
- A rule that Ruff or another configured linter already covers does not become a check test.
- Paths are resolved from the test file, not from the current directory.
- A check that enforces an ADR decision cites its identifier `[adr-xxxx-yy]` in the module docstring and in the failure message.
- A check enforces at most one decision. A decision that cannot be verified by reading files keeps a guideline or another test level.
- The `Enforcement` section of an enforced ADR links to the check file.

## Exception

- `test_check_infos_erase.py` guards the repository against the `INFOS_ERASE` values. It holds several test functions and runs `check_infos_erase.py`, the command of the git hooks, on throwaway git repositories, because reading files cannot prove that the guard works. It does not follow the module, docstring and failure message rules above.
- `test_adr_summary_should_be_up_to_date.py` also regenerates the summary when run as a script, so that the check and the generator share one code.

## Run the checks

- `uv run pytest tests/checks`
